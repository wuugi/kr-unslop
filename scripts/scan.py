#!/usr/bin/env python3
"""k_unslop 스캐너: rules/common.yaml + rules/modes/<mode>.yaml 로 한국어 텍스트를 검사한다.

사용법:
    py scripts/scan.py <파일> [--mode general|presentation|report|cv|mail|ui] [--json]
    type 파일 | py scripts/scan.py - --mode general

출력: 위반 위치(줄:열), 규칙 id, 매치 문자열, 제안. --json 이면 JSON 배열.
판단 항목(checks)은 패턴이 없으므로 여기서 검사하지 않는다 (재작성 단계 몫).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MODES = ("general", "presentation", "report", "cv", "mail", "ui")


def load_rules(mode: str) -> list[dict]:
    files = [ROOT / "rules" / "common.yaml", ROOT / "rules" / "modes" / f"{mode}.yaml"]
    rules: list[dict] = []
    for f in files:
        if not f.exists():
            continue
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for r in data.get("rules") or []:
            r["_re"] = re.compile(r["pattern"])
            r["_ex"] = re.compile(r["exclude"]) if r.get("exclude") else None
            rules.append(r)
    return rules


def scan(text: str, mode: str = "general", width: int | None = None, layout: bool = True) -> list[dict]:
    hits = []
    rules = load_rules(mode)
    for ln, line in enumerate(text.splitlines(), 1):
        for r in rules:
            if r["_ex"] and r["_ex"].search(line):
                continue
            for m in r["_re"].finditer(line):
                hits.append({
                    "line": ln, "col": m.start() + 1, "rule": r["id"],
                    "severity": r["severity"], "action": r["action"],
                    "match": m.group(0), "suggest": r.get("suggest", ""),
                })
    if layout:
        from layout import check
        hits.extend(check(text, mode, width))
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--mode", default="general", choices=MODES)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--width", type=int, default=None, help="글자수 제한 칸(한글 2칸 기준). 넘는 줄을 LAY-WIDTH-001로 보고")
    ap.add_argument("--no-layout", action="store_true", help="단락·줄바꿈 검사 끄기")
    a = ap.parse_args()
    text = sys.stdin.read() if a.path == "-" else Path(a.path).read_text(encoding="utf-8")
    hits = scan(text, a.mode, a.width, not a.no_layout)
    if a.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        for h in hits:
            print(f"{h['line']}:{h['col']} [{h['rule']}|{h['severity']}] {h['match']!r} → {h['suggest']}")
        print(f"총 {len(hits)}건")
    return 1 if any(h["severity"] == "high" for h in hits) else 0


if __name__ == "__main__":
    sys.exit(main())
