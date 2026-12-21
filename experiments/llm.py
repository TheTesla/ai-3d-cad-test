"""Minimal OpenAI-compatible client for the two local models."""
from __future__ import annotations
import json, time, urllib.request, urllib.error, os

BASE_URL = os.environ.get("CADLAB_API_BASE", "http://127.0.0.1:4000/v1")
API_KEY = os.environ.get("CADLAB_API_KEY", "dummy")


def chat(model, messages, temperature=0.2, max_tokens=8192, timeout=300, extra=None):
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if extra:
        payload.update(extra)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL + "/chat/completions",
        data=data,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
    )
    t0 = time.time()
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", "replace")
            out = json.loads(raw)
            msg = out["choices"][0]["message"]
            return {
                "ok": True,
                "content": msg.get("content") or "",
                "reasoning": msg.get("reasoning_content") or msg.get("reasoning") or "",
                "usage": out.get("usage", {}),
                "model": out.get("model", model),
                "latency_s": round(time.time() - t0, 3),
                "attempts": attempt + 1,
                "raw_response": raw[:20000],
            }
        except Exception as e:
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    return {
        "ok": False,
        "content": "",
        "reasoning": "",
        "usage": {},
        "model": model,
        "latency_s": round(time.time() - t0, 3),
        "attempts": 3,
        "error": f"{type(last_err).__name__}: {last_err}"[:500],
    }
