#!/usr/bin/env python3
"""이모지 찾기·제거: 발송용 메시지를 교정하기 전에 이모지를 먼저 걷어낸다.

사용:
  python scripts/emoji.py <파일> [-o <이모지 제거본>] [--json]

출력(JSON): emojis = [{line, col, emoji, before, after}], count.
before/after는 이모지 앞뒤 글자(최대 12자)다. 교정으로 문장이 바뀌어도 이 문맥으로
원래 자리를 찾아 이모지만 되살릴 수 있다. 원본 파일은 고치지 않는다.
"""
import argparse
import json
import re
import sys

# 이모지 + 붙어 다니는 보조 문자 (변형 선택자, ZWJ, 키캡, 피부색)
# 그림 이모지만 대상이다. ✓ ★ ☎ ● ※ → 같은 일반 특수기호는 의도했을 수 있어 남긴다 (사용자 확정).
# 기호 블록의 문자는 변형 선택자(U+FE0F)가 붙었거나 기본이 그림 표시인 것만 센다.
_PICTO_BMP = "\u231A\u231B\u23E9-\u23EC\u23F0\u23F3\u25FD\u25FE\u2614\u2615\u2648-\u2653\u267F\u2693\u26A1\u26AA\u26AB\u26BD\u26BE\u26C4\u26C5\u26CE\u26D4\u26EA\u26F2\u26F3\u26F5\u26FA\u26FD\u2705\u270A\u270B\u2728\u274C\u274E\u2753-\u2755\u2757\u2795-\u2797\u27B0\u27BF\u2B1B\u2B1C\u2B50\u2B55"
_EMOJI = (
    "(?:[\U0001F000-\U0001FAFF]"           # 이모티콘·픽토그램
    "|[" + _PICTO_BMP + "]"                  # 기본이 그림인 BMP 문자 (✅ ❌ ⭐ ❗ ⏰ 등)
    "|[\u2190-\u21FF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF](?=\uFE0F)"  # 선택자가 붙은 기호(☎️ ✔️ ➡️)
    "|[0-9#*]\uFE0F?\u20E3)"               # 키캡
    "[\uFE0F\u200D\U0001F3FB-\U0001F3FF]*"
    "(?:\u200D(?:[\U0001F000-\U0001FAFF]|[" + _PICTO_BMP + "])[\uFE0F\U0001F3FB-\U0001F3FF]*)*"
)
# 슬랙·깃허브식 숏코드(:bar_chart:)도 이모지다. 시각(10:30:45)·URL은 걸리지 않게 영문자로 시작하는 것만 센다.
_SHORTCODE = r"(?<![\w:/]):[a-z][a-z0-9_+\-]*:(?![\w:/])"
_EMOJI_ALL = "(?:" + _SHORTCODE + "|" + _EMOJI + ")"
EMOJI_RE = re.compile(_EMOJI_ALL)


def find_emojis(text):
    found = []
    for m in EMOJI_RE.finditer(text):
        s, e = m.span()
        line = text.count("\n", 0, s) + 1
        col = s - (text.rfind("\n", 0, s) + 1) + 1
        found.append({
            "line": line, "col": col, "emoji": m.group(),
            "before": text[max(0, s - 12):s].split("\n")[-1],
            "after": text[e:e + 12].split("\n")[0],
        })
    return found


def strip_emojis(text):
    """이모지를 지우고, 지운 자리 앞뒤에 생기는 연속 공백·줄끝 공백을 정리한다."""
    out = re.sub(r"^([ \t]*)(?:" + _EMOJI_ALL + r")[ \t]*", r"\1", text, flags=re.M)  # 줄 머리 이모지
    out = EMOJI_RE.sub("", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"[ \t]+$", "", out, flags=re.M)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("-o", "--output", help="이모지를 뺀 텍스트를 저장할 경로")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    text = open(a.file, encoding="utf-8").read()
    found = find_emojis(text)
    if a.output:
        with open(a.output, "w", encoding="utf-8", newline="") as f:
            f.write(strip_emojis(text))
    if a.json:
        print(json.dumps({"count": len(found), "emojis": found}, ensure_ascii=False, indent=2))
    else:
        print(f"이모지 {len(found)}개")
        for x in found:
            print(f"  {x['line']}:{x['col']}  {x['emoji']}  …{x['before']}[{x['emoji']}]{x['after']}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
