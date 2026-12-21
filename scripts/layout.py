"""단락·줄바꿈 검사. rules/layout.yaml 기준. scan.py가 불러 쓴다.

검사 (공통):
  LAY-WRAP-001  줄 중간에서 문장이 끊김 (글자수 제한 칸·PDF·메일 복사로 생긴 하드랩 의심)
  LAY-BLOCK-001 빈 줄 없이 이어진 긴 서술 덩어리
  LAY-MIX-001   한 단락에 합니다체와 해요체 혼재
  LAY-CONJ-001  한 단락에 문두 접속어(또한·따라서·즉·그리고) 과다
  LAY-WIDTH-001 (--width N 지정 시) 한 줄이 N칸을 넘음. 한글·전각 2칸, 나머지 1칸
검사 (모드 기준값):
  LAY-PARA-001  단락 문장 수 초과
  LAY-DEPTH-001 불릿 깊이 초과 (report)
  LAY-SLIDE-001 슬라이드당 불릿 수 초과 (presentation)
  LAY-LEN-001   불릿 한 줄 길이 초과 (presentation, cv)
  LAY-LINE-001  한 줄에 문장 2개 이상 (ui: 화면 문구는 문장마다 줄바꿈)
렌더링 후 화면 줄바꿈과 시각 배치는 텍스트에 없으므로 볼 수 없다.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((ROOT / "rules" / "layout.yaml").read_text(encoding="utf-8"))

STRUCT = re.compile(r"^\s*([-*•▪·]\s|\d+[.)]\s|#{1,6}\s|\||>|-{3,}\s*$|```)")
BULLET = re.compile(r"^(\s*)([-*•▪·]|\d+[.)])\s+(.*)$")
TERMINAL = re.compile(r"([다요죠까음함됨임][.!?]?|[.!?:;)\]*\"”'’」』>~·→]|[0-9%])\s*$")
SENT_END = re.compile(r"(?<![0-9])[.!?](?=\s|$)")
FORMAL = re.compile(r"(습니다|입니다|합니다|됩니다|십시오)\s*[.!?]?\s*$|(습니다|입니다|합니다|됩니다)[.!?]")
POLITE = re.compile(r"(해요|에요|예요|네요|어요|아요|죠|지요)\s*[.!?]")
CONJ = re.compile(r"(?:^|[.!?]\s+)(또한|따라서|즉|그리고)(?=[\s,])")


def width(s: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def _hit(ln, rule, sev, match, suggest):
    return {"line": ln, "col": 1, "rule": rule, "severity": sev, "action": "suggest",
            "match": match[:30], "suggest": suggest}


def _blocks(lines):
    """빈 줄로 구분한 블록. [(시작 줄번호, [줄...])]"""
    out, cur, start = [], [], 0
    for i, ln in enumerate(lines, 1):
        if ln.strip():
            if not cur:
                start = i
            cur.append(ln)
        elif cur:
            out.append((start, cur)); cur = []
    if cur:
        out.append((start, cur))
    return out


def _prose(block):
    return [l for l in block if not STRUCT.match(l)]


def check(text: str, mode: str, max_width: int | None = None) -> list[dict]:
    c = CFG["common"]; m = CFG["modes"].get(mode, {})
    lines = text.splitlines()
    hits = []
    # 코드 블록(```)은 줄바꿈이 의도된 것이라 검사에서 뺀다 (줄 번호는 유지)
    in_code = False
    for i, l in enumerate(lines):
        if l.strip().startswith("```"):
            in_code = not in_code
            lines[i] = ""
        elif in_code:
            lines[i] = ""
    for start, block in _blocks(lines):
        prose = _prose(block)
        # 하드랩: 같은 블록 안 서술 줄 a, 다음 줄 b가 이어서 읽힘
        for k in range(len(block) - 1):
            a, b = block[k], block[k + 1]
            if STRUCT.match(a) or STRUCT.match(b) or a[:1].isspace() or b[:1].isspace():
                continue
            if " | " in a:  # '라벨 | 제목' 머리줄은 문장이 아니므로 다음 줄과 이어 읽지 않는다
                continue
            if len(a.strip()) >= c["wrap_min_chars"] and not TERMINAL.search(a):
                hits.append(_hit(start + k, "LAY-WRAP-001", "mid", a.strip()[-12:] + " ⏎ " + b.strip()[:6],
                                 "줄 중간에서 문장이 끊김. 줄바꿈을 삭제하고 이어 붙이거나, 의미 단위(문장·구)에서 끊는다. 글자수 제한 칸이면 문장을 줄여 한 줄에 맞춘다"))
        if not prose:
            continue
        joined = " ".join(l.strip() for l in prose)
        if len(joined) > c["block_max_chars"] and len(prose) >= 2:
            hits.append(_hit(start, "LAY-BLOCK-001", "low", prose[0].strip()[:20],
                             f"빈 줄 없이 {len(joined)}자가 이어짐. 주제가 바뀌는 곳에서 단락을 나눈다"))
        if FORMAL.search(joined) and POLITE.search(joined):
            hits.append(_hit(start, "LAY-MIX-001", "mid", prose[0].strip()[:20],
                             "한 단락에 합니다체와 해요체가 섞임. 하나로 통일 (서론 한 문장만 다른 것은 허용)"))
        if len(CONJ.findall(joined)) > c["conj_max_per_para"]:
            hits.append(_hit(start, "LAY-CONJ-001", "low", prose[0].strip()[:20],
                             "문두 접속어(또한·따라서·즉·그리고)가 한 단락에 3번 이상. 필요한 것만 남긴다"))
        mx = m.get("para_max_sentences")
        if mx and not any(STRUCT.match(l) for l in block):
            n = max(len(SENT_END.findall(joined)), 1)
            if n > mx:
                hits.append(_hit(start, "LAY-PARA-001", "low", prose[0].strip()[:20],
                                 f"한 단락 {n}문장 (기준 {mx}문장). 주제별로 나눈다"))
    # 불릿 깊이
    if m.get("bullet_max_depth"):
        stack = []
        for i, l in enumerate(lines, 1):
            mm = BULLET.match(l)
            if not mm:
                if l.strip() == "":
                    stack = []
                continue
            ind = len(mm.group(1).replace("\t", "    "))
            while stack and stack[-1] >= ind:
                stack.pop()
            stack.append(ind)
            if len(stack) > m["bullet_max_depth"]:
                hits.append(_hit(i, "LAY-DEPTH-001", "low", l.strip()[:20],
                                 f"불릿 깊이 {len(stack)}단계 (기준 {m['bullet_max_depth']}단계). 위 단계로 올리거나 항목을 나눈다"))
    # 슬라이드당 불릿 수 (--- 또는 '## 슬라이드' 로 구분)
    if m.get("slide_max_bullets"):
        slide_start, count = 1, 0
        for i, l in enumerate(lines + ["---"], 1):
            if re.match(r"^\s*-{3,}\s*$", l) or re.match(r"^##\s*슬라이드", l):
                if count > m["slide_max_bullets"]:
                    hits.append(_hit(slide_start, "LAY-SLIDE-001", "mid", f"불릿 {count}개",
                                     f"슬라이드 하나에 불릿 {count}개 (기준 {m['slide_max_bullets']}개). 슬라이드를 나누거나 묶는다"))
                slide_start, count = i, 0
            elif BULLET.match(l):
                count += 1
    # 불릿 한 줄 길이
    bw = m.get("bullet_max_width")
    if bw:
        for i, l in enumerate(lines, 1):
            mm = BULLET.match(l)
            if mm and width(mm.group(3)) > bw:
                hits.append(_hit(i, "LAY-LEN-001", "low", mm.group(3)[:20],
                                 f"불릿 한 줄이 {width(mm.group(3))}칸 (기준 {bw}칸, 한글 2칸). 두 줄로 넘어가면 항목을 나눈다"))
    # 한 줄 문장 수 (ui: 화면 문구는 문장 끝에서 줄을 바꾼다, r7-04)
    lm = m.get("line_max_sentences")
    if lm:
        for i, l in enumerate(lines, 1):
            body = BULLET.match(l).group(3) if BULLET.match(l) else l
            if body.lstrip().startswith("|"):
                continue
            n = len(re.findall(r"(?<![0-9])[.!?](?=\s+\S)", body.strip())) + 1
            if n > lm:
                hits.append(_hit(i, "LAY-LINE-001", "low", body.strip()[:20],
                                 f"한 줄에 문장 {n}개. 화면 문구는 문장이 끝나는 위치에서 줄을 바꾼다 (\\n, <br>)"))
    # 줄 너비 (글자수 제한 칸)
    if max_width:
        for i, l in enumerate(lines, 1):
            if not l.lstrip().startswith("|") and width(l) > max_width:
                hits.append(_hit(i, "LAY-WIDTH-001", "mid", l.strip()[:20],
                                 f"{width(l)}칸으로 제한 {max_width}칸을 넘음 (한글 2칸). 넘친 부분이 다음 줄로 밀리므로 문장을 줄이거나 의미 단위로 나눈다"))
    hits.sort(key=lambda h: (h["line"], h["rule"]))
    return hits
