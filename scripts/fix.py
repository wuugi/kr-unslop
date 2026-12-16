#!/usr/bin/env python3
"""k_unslop 자동 교정: action=replace 규칙만 기계적으로 치환하고, 나머지는 남은 위반으로 보고한다.

사용법:
    py scripts/fix.py <파일> --mode <mode> [-o 출력파일] [--json]

- 치환 결과는 -o 경로(없으면 stdout)에 쓴다. 원본 파일은 건드리지 않는다.
- 보고(stderr 또는 --json 시 stdout 끝): 적용한 치환 목록 + 모델이 고쳐야 할 남은 위반(suggest/rewrite).
- suggest/rewrite 규칙은 문맥 판단이 필요해서 자동으로 고치지 않는다.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan import MODES, load_rules, scan  # noqa: E402


def fix(text: str, mode: str) -> tuple[str, list[dict]]:
    rules = [r for r in load_rules(mode) if r["action"] == "replace"]
    applied = []
    out_lines = []
    for ln, line in enumerate(text.splitlines(keepends=True), 1):
        body = line.rstrip("\r\n")
        eol = line[len(body):]
        for r in rules:
            if r["_ex"] and r["_ex"].search(body):
                continue
            new, n = r["_re"].subn(r["replace"], body)
            if n:
                applied.append({"line": ln, "rule": r["id"], "before": body, "after": new})
                body = new
        out_lines.append(body + eol)
    return "".join(out_lines), applied


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--mode", default="general", choices=MODES)
    ap.add_argument("-o", "--out")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    text = Path(a.path).read_text(encoding="utf-8")
    fixed, applied = fix(text, a.mode)
    remaining = scan(fixed, a.mode)

    if a.out:
        Path(a.out).write_text(fixed, encoding="utf-8")
    elif not a.json:
        sys.stdout.write(fixed)

    if a.json:
        print(json.dumps({"applied": applied, "remaining": remaining}, ensure_ascii=False, indent=2))
    else:
        log = sys.stderr
        print(f"\n[자동 치환 {len(applied)}건]", file=log)
        for x in applied:
            print(f"  {x['line']}행 {x['rule']}: {x['before'].strip()} → {x['after'].strip()}", file=log)
        print(f"[남은 위반 {len(remaining)}건 — 문맥 보고 직접 고칠 것]", file=log)
        for h in remaining:
            print(f"  {h['line']}:{h['col']} [{h['rule']}|{h['severity']}|{h['action']}] {h['match']!r} → {h['suggest']}", file=log)
    return 1 if any(h["severity"] == "high" for h in remaining) else 0


if __name__ == "__main__":
    sys.exit(main())
