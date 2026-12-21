"""Sentinel file parser for LLM responses."""
from __future__ import annotations
import re

SENTINEL = re.compile(r"===FILE:\s*(.*?)\s*===\s*\n(.*?)===END FILE===", re.S)

ALLOWED = {"part.py", "part.scad", "README.md", "LICENSE", "BOM.csv", "print_settings.md"}


def clean_code(text: str) -> str:
    s = text.strip("\n")
    lines = s.splitlines()
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip().startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines) + "\n"


def parse_files(text: str):
    """Return (files_dict, meta). Sentinel blocks are authoritative; fallback to one code fence."""
    files = {}
    for m in SENTINEL.finditer(text or ""):
        name = m.group(1).strip().strip("`'\"").split("/")[-1]
        if name not in ALLOWED:
            continue
        files[name] = clean_code(m.group(2))
    meta = {"method": "sentinel", "n_blocks": len(files)}
    if not files:
        # fallback: fenced code blocks
        fences = re.findall(r"```(?:[a-zA-Z0-9_+-]+)?\s*\n(.*?)```", text or "", re.S)
        if fences:
            # pick longest block
            code = max(fences, key=len)
            ext = "scad" if re.search(r"\b(cube|cylinder|translate|difference)\s*\(", code) and "import" not in code else "py"
            files[f"part.{ext}"] = code.strip("\n") + "\n"
            meta = {"method": "fence_fallback", "n_blocks": 1}
    return files, meta
