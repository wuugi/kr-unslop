#!/usr/bin/env python3
"""kr-unslop 점수: 규칙 위반 밀도로 0~100점을 낸다. 교정 전후를 나란히 비교할 수 있다.

사용:
  py scripts/score.py <교정 후 파일> --mode mail
  py scripts/score.py <교정 후 파일> --before <원문 파일> --mode mail [--json]

점수 = 100 - 100 * min(1, 가중 위반합 / (문장 수 * 3))  (밀도 방식)
가중치·등급 경계는 rules/score.yaml (사용자 확정: high 3 / mid 2 / low 1, MUST-* 필수 규칙 5).
이 점수는 스캐너가 잡는 규칙(패턴 + LAY-*)만 센다. checks(판단 항목)와 문맥 어색함은 못 센다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scan import MODES, scan  # noqa: E402

import yaml  # noqa: E402

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "rules" / "score.yaml").read_text(encoding="utf-8"))
WEIGHT = CFG["weights"]


def hit_weight(h: dict) -> int:
    if h["rule"].startswith("MUST-"):
        return CFG["must_weight"]
    return WEIGHT.get(h["severity"], 1)


def sentence_count(text: str) -> int:
    body = re.sub(r"```.*?```", "", text, flags=re.S)
    lines = [l for l in body.splitlines() if l.strip() and not re.fullmatch(r"\s*-{3,}\s*", l)]
    n = sum(max(1, len(re.findall(r"[.!?。](?:\s|$)", l))) for l in lines)
    return max(n, 1)


def score(text: str, mode: str, width=None) -> dict:
    hits = scan(text, mode, width)
    n = sentence_count(text)
    pen = sum(hit_weight(h) for h in hits)
    by = {s: sum(1 for h in hits if h["severity"] == s) for s in WEIGHT}
    val = round(100 - 100 * min(1.0, pen / (n * CFG["full_penalty_per_sentence"])))
    grade = next(g for g, lo in CFG["grades"].items() if val >= lo)
    return {"score": val, "grade": grade, "sentences": n, "hits": len(hits), "by_severity": by,
            "top_rules": sorted({h["rule"] for h in hits})[:10]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--before")
    ap.add_argument("--mode", default="general", choices=MODES)
    ap.add_argument("--width", type=int)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    after = score(Path(a.file).read_text(encoding="utf-8"), a.mode, a.width)
    out = {"after": after}
    if a.before:
        out["before"] = score(Path(a.before).read_text(encoding="utf-8"), a.mode, a.width)
        out["delta"] = after["score"] - out["before"]["score"]
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        if "before" in out:
            b, af = out["before"], after
            sv = lambda d, k: d["by_severity"][k]
            rows = [("점수", f"{b['score']}점 ({b['grade']})", f"{af['score']}점 ({af['grade']})", f"{out['delta']:+d}점"),
                    ("위반 합계", b["hits"], af["hits"], f"{af['hits'] - b['hits']:+d}")]
            for k in ("high", "mid", "low"):
                rows.append((f"  {k}", sv(b, k), sv(af, k), f"{sv(af, k) - sv(b, k):+d}"))
            print("| 항목 | 작업 전 | 작업 후 | 변화 |\n|---|---|---|---|")
            for r in rows:
                print("| " + " | ".join(str(x) for x in r) + " |")
        else:
            print(f"점수 {after['score']}점 ({after['grade']}) 문장 {after['sentences']} 위반 {after['hits']} {after['by_severity']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
