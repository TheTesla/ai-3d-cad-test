"""OOM guard for heavy subprocesses (CAD builds, validators).

Design goals:
- Never rely on `free` (shows the whole host). Use Slurm's SLURM_MEM_PER_NODE or a conservative
  default (login shell ~8 GB) and sum RSS of our own processes.
- Run each job in its own process group, cap RSS, kill the whole group if exceeded, prefer killing
  the child over the agent (oom_score_adj).
- Bound memory of parallel batches via preflight check + per-job cap + worker count.
- Capture output to files (no pipe buffering) and truncate what is returned.
"""
from __future__ import annotations
import json, os, signal, subprocess, sys, tempfile, time

PAGE_SIZE = os.sysconf("SC_PAGE_SIZE")


def _cgroup_rel():
    try:
        with open("/proc/self/cgroup") as f:
            line = f.readline().strip()
        return line.split(":", 2)[2]
    except Exception:
        return ""


def memory_limit_mb():
    """Best-effort memory budget for this process (MB)."""
    env = os.environ.get("OOM_GUARD_LIMIT_MB")
    if env:
        try:
            return float(env)
        except ValueError:
            pass
    sm = os.environ.get("SLURM_MEM_PER_NODE")
    if sm:
        try:
            return float(sm)
        except ValueError:
            pass
    rel = _cgroup_rel()
    for p in (f"/sys/fs/cgroup{rel}/memory.max", "/sys/fs/cgroup/memory.max"):
        try:
            v = open(p).read().strip()
            if v.isdigit():
                return int(v) / (1024 * 1024)
        except Exception:
            pass
    return float(os.environ.get("OOM_GUARD_DEFAULT_LIMIT_MB", "8000"))


def _proc_rss_pages(pid):
    try:
        with open(f"/proc/{pid}/statm") as f:
            parts = f.read().split()
        return int(parts[1])
    except Exception:
        return 0


def own_rss_mb():
    """Sum RSS of all processes owned by this UID (conservative; includes agent/shell)."""
    uid = os.getuid()
    total = 0
    try:
        pids = [p for p in os.listdir("/proc") if p.isdigit()]
    except Exception:
        return 0.0
    for p in pids:
        try:
            if os.stat(f"/proc/{p}").st_uid != uid:
                continue
            total += _proc_rss_pages(p)
        except Exception:
            continue
    return total * PAGE_SIZE / (1024 * 1024)


def group_rss_mb(pgid):
    total = 0
    try:
        pids = [p for p in os.listdir("/proc") if p.isdigit()]
    except Exception:
        return 0.0
    for p in pids:
        try:
            with open(f"/proc/{p}/stat") as f:
                s = f.read()
            # comm can contain spaces/parens: split after last ')'
            r = s[s.rfind(")") + 2:].split()
            pgrp = int(r[2])
            if pgrp == pgid:
                total += _proc_rss_pages(p)
        except Exception:
            continue
    return total * PAGE_SIZE / (1024 * 1024)


def available_mb():
    return max(0.0, memory_limit_mb() - own_rss_mb())


def wait_for_memory(need_mb, timeout_s=120, poll_s=1.0):
    t0 = time.time()
    while True:
        if available_mb() >= need_mb:
            return True
        if time.time() - t0 > timeout_s:
            return False
        time.sleep(poll_s)


def _kill_group(pgid):
    try:
        os.killpg(pgid, signal.SIGKILL)
    except Exception:
        pass


def run_guarded(cmd, cwd=None, env=None, timeout_s=180, max_rss_mb=None, oom_score_adj=800,
                poll_s=0.2, wait_timeout_s=60):
    """Run cmd in its own process group with RSS/time watchdog. Returns dict."""
    if max_rss_mb is None:
        max_rss_mb = float(os.environ.get("OOM_GUARD_MAX_RSS_MB", "3000"))
    max_rss_mb = min(float(max_rss_mb), max(256.0, memory_limit_mb() * 0.45))
    budget = max(512.0, max_rss_mb + 512.0)
    preflight = wait_for_memory(budget, timeout_s=wait_timeout_s)
    env = dict(os.environ if env is None else env)
    env.setdefault("OMP_NUM_THREADS", "1")
    env.setdefault("OPENBLAS_NUM_THREADS", "1")
    env.setdefault("MKL_NUM_THREADS", "1")
    env.setdefault("NUMBA_NUM_THREADS", "2")
    env.setdefault("MALLOC_ARENA_MAX", "2")

    out_f = tempfile.TemporaryFile(mode="w+b")
    err_f = tempfile.TemporaryFile(mode="w+b")
    t0 = time.time()
    rec = {
        "cmd": cmd,
        "timeout_s": timeout_s,
        "max_rss_mb_cap": round(max_rss_mb, 1),
        "memory_limit_mb": round(memory_limit_mb(), 1),
        "preflight_ok": preflight,
        "guard": "ok",
    }
    try:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                             stdout=out_f, stderr=err_f, start_new_session=True)
    except Exception as e:
        out_f.close(); err_f.close()
        rec.update({"exit_code": None, "timed_out": False, "oom_guard_killed": False,
                    "error": f"spawn: {e}", "time_s": 0.0, "guard": "spawn_error",
                    "stdout": "", "stderr": ""})
        return rec
    try:
        try:
            with open(f"/proc/{p.pid}/oom_score_adj", "w") as f:
                f.write(str(int(oom_score_adj)))
        except Exception:
            pass
        peak = 0.0
        killed_reason = None
        while p.poll() is None:
            rss = group_rss_mb(p.pid)
            if rss > peak:
                peak = rss
            elapsed = time.time() - t0
            if rss > max_rss_mb:
                killed_reason = "rss_limit"
                _kill_group(p.pid)
                break
            if elapsed > timeout_s:
                killed_reason = "timeout"
                _kill_group(p.pid)
                break
            time.sleep(poll_s)
        try:
            p.wait(timeout=10)
        except Exception:
            _kill_group(p.pid)
        rec["time_s"] = round(time.time() - t0, 3)
        rec["peak_rss_mb"] = round(peak, 1)
        rec["exit_code"] = p.returncode
        rec["timed_out"] = killed_reason == "timeout"
        rec["oom_guard_killed"] = killed_reason == "rss_limit"
        if killed_reason:
            rec["guard"] = killed_reason
        out_f.seek(0); err_f.seek(0)
        rec["stdout"] = out_f.read().decode("utf-8", "replace")[-8000:]
        rec["stderr"] = err_f.read().decode("utf-8", "replace")[-8000:]
        return rec
    finally:
        out_f.close(); err_f.close()


if __name__ == "__main__":
    # CLI: oom_guard.py --max-rss-mb 200 --timeout 30 -- cmd args...
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-rss-mb", type=float, default=None)
    ap.add_argument("--timeout", type=float, default=180)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    r = run_guarded(cmd, timeout_s=a.timeout, max_rss_mb=a.max_rss_mb)
    print(json.dumps({k: v for k, v in r.items() if k not in ("stdout", "stderr")}, ensure_ascii=False))
    print("--- stdout tail ---\n" + r["stdout"][-1500:])
    print("--- stderr tail ---\n" + r["stderr"][-1500:])
