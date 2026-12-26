"""규칙 회귀 테스트: 각 규칙의 bad 예시는 잡고, good 예시와 accepted 문장은 안 잡는다.

실행: py tests/test_rules.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import yaml  # noqa: E402
from scan import MODES, scan  # noqa: E402
from fix import fix  # noqa: E402

# 사용자가 수정 없이 수용한 문서 전체 (samples/round2/feedback.yaml)
ACCEPTED_FILES = [
    ("samples/round2/general.md", "general"),
    ("samples/round2/presentation.md", "presentation"),
    ("samples/round2/report.md", "report"),
    ("samples/round2/cv.md", "cv"),
]

# 사용자가 지적하지 않은 원문 문장 (오탐 금지)
NEGATIVES = {
    "general": [
        "**오늘의 스코어**",
        "비즈니스는 서로 연결되어 있습니다",
        "## **이번 주 요약**",
        "- **릴리스 일정**: 제품 배포 날짜입니다.",
        "변수 이름은 user_id_list 입니다.",
        "계산식은 3*4*5 입니다.",
        "- 항목 하나",
        "구체적인 접점이 이직한 팀장님을 통해 이노서스 미팅으로 이어졌습니다.",
        "프로필 표시 이름은 `한글이름 / 영문이름 / 팀` 형식으로 씁니다.",
        "전사 공지. 운영진만 글을 쓰고 나머지는 댓글로 답합니다",
        "| 이 문서에 없는 협업 도구 질문 | `#help-it` |",
        "- **릴리스 일정**: 제품 배포 날짜. 고객 공지 전에 꼭 확인하세요.",
        "데스크톱 앱과 모바일 앱을 모두 설치하세요.",
        "부재중 기간 동안 일정 초대는 자동으로 거절됩니다.",
        "소속 팀 채널에 자동으로 초대됩니다.",
        "구성원이 휴가를 신청하면 잔여 연차가 자동으로 계산됩니다.",
        "체험 종료 임박 고객 목록에 넣습니다.",
        "담당자도 결재 현황을 확인할 수 있습니다.",
        "- 지연이 주로 생기는 단계 확인 가능",
        "고객이 말한 숫자(인원, 계약 시작 시점)는 원문 그대로 입력합니다.",
        "| 상황 | 쓰는 곳 |",
        "어디에 물어야 할지 모르겠으면 버디에게 먼저 물어보세요.",
        "초대 메일이 오지 않았다면 `#help-it`에 이름과 입사일을 남겨 주세요.",
        # ui 모드 규칙이 일반 문서에 새지 않는지 (2026-12-21 검증 문장)
        "고객은 담당자에게, 담당자는 팀장에게 보고합니다.",
        "메일이 예약 시간에 자동으로 보내집니다.",
        "초대장이 전원에게 보내졌습니다.",
        "사진과 동영상을 첨부해 주세요.",
    ],
    "report": [
        "4분기 무료체험 신청은 420건, 유료 전환은 38건으로 전환율은 9.0%입니다. 3분기 11%보다 2.0%p 낮습니다.",
        "다만 이 수치는 12월 14일 기준입니다. 12월 신청자 중 상당수는 아직 체험 기간이 끝나지 않았습니다.",
        "   체험 기간 중 핵심 기능을 사용한 고객의 비율을 3분기와 비교합니다.",
        "- 체험 종료 전 연락: 12월 신청자 중 체험 종료가 2주 이내인 고객을 추려 영업 담당자가 직접 연락합니다.",
        "| 12월 셋째 주 | 3장 1~5번 데이터 확인, 체험 종료 임박 고객 연락 시작 |",
        "1분기 목표는 전환율 11% 회복으로 제안드립니다. 신청 400건 기준으로 전환 44건입니다.",
        "   기업 규모, 업종, 신청자 직무별로 전환율을 봅니다. 결정권이 없는 실무자나 소규모 기업 비중이 늘었다면 전환율이 떨어질 수 있습니다.",
        "- 미사용 계정 안내: 가입 후 3일 동안 핵심 기능을 쓰지 않은 고객에게 사용 가이드와 도입 상담 일정을 안내합니다.",
        "- 온보딩 개선: 3장 4번 확인 결과, 활성화율이 낮다면 첫 주 안에 핵심 기능을 써 보도록 온보딩 흐름을 고칩니다.",
        "계산: 38 ÷ 420 = 9.05%. 3분기 전환율을 적용한 기대 전환 건수는 420 × 11% = 46.2건입니다.",
    ],
    "cv": [
        "- 신규 계약 고객사 [N]곳의 도입 과정을 계약 직후부터 정식 사용 전환까지 관리",
        "- 월말마다 수작업으로 만들던 리포트를 대시보드로 대체해 작성 시간을 월 [N]시간 줄임",
        "- 위험 계정은 영업 담당자와 함께 대응 계획을 세웠고, 사용량이 계약 규모를 넘는 계정은 업셀 기회로 영업에 넘겼습니다.",
        "갱신 대상 리스트를 뽑으려고 하면 같은 고객사가 세 개 계정으로 나뉘어 있었고, 만기일이 비어 있는 계약도 많았습니다.",
        "계약이 실제로 어떻게 성사되고 갱신되는지 현장에서 본 경험을 바탕으로 세일즈 조직의 데이터와 프로세스를 맡고 싶습니다.",
        "영업 담당자들과 같은 계정을 놓고 일해 왔기 때문에 그들이 어떤 데이터를 필요로 하는지도 압니다.",
        "  - 갱신 파이프라인: 만기 월별 갱신 대상, 진행 상태, 예상 ARR",
        # round9: 대상이 드러나는 라벨과 STAR 라벨은 정상
        "- 백오피스 고도화: 개발자가 처리하던 작업을 줄이는 기능 기획",
        "- **상담 이관 기준 개선**: 누락되던 건이 담당자에게 넘어오도록 수정",
        "- 문제: 운영 정책이 없었음",
        "- 해결: 운영 정책을 설계",
        # round10: 종류·구분·분야를 밝히는 칸 제목은 정상 ('문제 해결 프로젝트'는 r10-01로 뒤집혀 여기서 뺌)
        "주요 프로젝트",
        "## 개인 프로젝트",
        "AI 프로젝트",
        "데이터 분석 경험",
        "경력",
        "문제 해결 프로젝트에 참여해 정산 오류를 수정했습니다.",
        "- 온보딩 가이드 작성: 신규 고객 대상",
        "- 지연이 주로 생기는 단계 확인 가능",
        "- 참고 자료를 정리해 팀에 공유",
        "- 이탈 방지를 목표로 갱신 안내 일정 수립",
    ],
    "mail": [
        "안녕하십니까. [회사명] [부서명] [이름]입니다.",
        "현재 이용 중이신 [서비스명] 계약이 2027년 1월 갱신을 앞두고 있어 갱신 조건을 안내드립니다.",
        "확인 부탁드립니다.",
        "참석을 원하시면 이 메일에 회신 부탁드립니다.",
        "준비한 소개서를 첨부해 드립니다.",
        "일정을 공유드리니, 원하시면 참여해 주시면 감사하겠습니다.",
        "온라인 교육 세션을 마련하여, 담당자님에게 일정 공유드립니다.",
        "궁금하신 점은 이 메일로 문의 부탁드립니다.",
        "[이름] 드림",
        # round2 수용
        "2026년 12월 10일 14:00부터 16:30까지 [서비스명]에 로그인할 수 없는 장애가 있었습니다. 업무에 불편을 겪으신 점 진심으로 사과드립니다.",
        "장애 원인은 저희 인증 서버의 설정 오류였습니다.",
        "다시 한번 불편을 드려 죄송합니다.",
    ],
    # ui 모드: round7 사용자 수정안·수용 문장 + 일반 문장 오탐 방지
    "ui": [
        "폰 위로 선택한 파일들을 부어주세요.",
        "폰을 평평하게 두면 파일을 받을 준비가 돼요.",
        "잔을 붓듯이 폰을 기울이면 사진을 보내요.",
        "부을 사진을 선택해요",
        "사진과 영상을 100개까지 선택할 수 있어요",
        "한 번 수락하면 그다음부터는 상대가 기울이기만 해도 사진을 바로 받아요.",
        "30초 동안 응답이 없으면 자동으로 거절돼요",
        "다른 폰 카메라로 QR을 찍으면 같은 방에 연결돼요.",
        "연결하는 중이에요",
        "근처에 Phour를 연 사람이 없어요",
        "같은 코드를 입력한 기기끼리 연결돼요",
        "받는 쪽에서 수락해요",
        "수락하면 앱을 닫기 전까지는 묻지 않고 바로 받아요.",
        "받은 사진은 저장 여부를 결정할 수 있어요.",
        "즐겨찾기 친구로 추가하면 이후 수락하지 않아도 받을 수 있어요.",
        "즐겨찾기 친구로 추가하고 다음부터 바로 받기",
        "고객은 담당자에게, 담당자는 팀장에게 보고해요.",
        "메일이 예약 시간에 자동으로 보내져요.",
        "파일이 CSV로 내보내져요.",
        "알림은 보내지 않고 기록만 남겨요.",
        "30초 동안 응답이 없으면 자동으로 거절돼요",
    ],
    # 슬라이드 텍스트만 (대본은 미검토라 넣지 않음)
    "presentation": [
        "- 보안 검토 자료를 요청받을 때마다 새로 제작",
        "- 온보딩이 늦은 고객사일수록 갱신율이 낮음",
        "- 근태 기록이 여러 시스템에 흩어져 있음",
        "- 근태 기록이 한곳에서 이어짐",
        "그 결과 기록이 여러 곳에 흩어져 있음",
        "- 연간 계약 기준, 첫해의 약 12%가 사용 없이 지나감",
        "- SSO 연동은 주요 IdP별 설정 가이드로 고객사 IT팀이 직접 진행",
        "   이관 검증 기능 [ ]주, 1분기 일정에 포함",
        "기대 효과: 킥오프 대기 [ ]일, 보안 검토 [ ]일 단축",
        "- 영업 단계 체크리스트에 \"온보딩 실무 담당자\" 항목 추가",
    ],
}


# 단락·줄바꿈 (rules/layout.yaml): (텍스트, 모드, 기대 규칙 id 또는 None=걸리면 안 됨, width)
LAYOUT_CASES = [
    ("지난 12월 10일 미팅에 시간 내어 주셔서 감사\n합니다. 말씀해 주신 연차 관리를 정리\n해 보았습니다.", "mail", "LAY-WRAP-001", None),
    ("지난 12월 10일 미팅에 시간 내어 주셔서 감사합니다.\n말씀해 주신 연차 관리를 정리해 보았습니다.", "mail", None, None),
    ("**배경**\n검색 광고와 SNS 채널 운영 효율을 높이는 일을 맡았습니다.", "cv", None, None),
    ("```\n├── SKILL.md        # 스킬 진입점과 명령어 안내 문서입니다\n├── rules/          # 규칙 데이터 파일을 모아 둔 폴더입니다\n```", "general", None, None),
    ("- 기록하세요\n접수 건수가 늘었습니다. 그래서 입력하세요.", "general", None, None),
    ("A입니다. B입니다. C입니다. D입니다.", "mail", "LAY-PARA-001", None),
    ("A입니다. B입니다. C입니다.", "mail", None, None),
    ("접수 건수가 늘었어요. 원인은 확인 중이에요.", "general", None, None),
    ("접수 건수가 늘었습니다. 원인은 확인 중이에요.", "general", "LAY-MIX-001", None),
    ("또한 A입니다. 따라서 B입니다. 즉 C입니다.", "general", "LAY-CONJ-001", None),
    ("- 가\n  - 나\n    - 다", "report", "LAY-DEPTH-001", None),
    ("- 가\n  - 나", "report", None, None),
    ("## 슬라이드 1\n- a\n- b\n- c\n- d\n- e\n- f\n- g\n---", "presentation", "LAY-SLIDE-001", None),
    ("- a\n- b\n- c\n---", "presentation", None, None),
    ("새로운 리드젠 전략 | 약속을 잡아 놓고 안 나오는 대표님\n케이엠제약은 대표님이 답장까지 하셨습니다.", "general", None, None),
    ("월평균 문의는 천백 건이고 첫 응답은 평균 4시간입니다.", "general", "LAY-WIDTH-001", 40),
    ("월평균 문의는 천백 건입니다.", "general", None, 40),
    ("연결하는 중이에요. 잠시만 기다려 주세요.", "ui", "LAY-LINE-001", None),
    ("연결하는 중이에요.\n잠시만 기다려 주세요.", "ui", None, None),
    ("버전 1.2.3을 받았어요.", "ui", None, None),
    ("연결하는 중이에요. 잠시만 기다려 주세요.", "general", None, None),
]


# 문서 구조·흐름 (rules/structure.yaml, basis: research): 스키마와 출처 연결 검사
STRUCT_NOTE = ROOT / "research" / "research_notes" / "문서 구조와 흐름" / "document_structures.md"
STRUCT_REQUIRED = ("id", "name", "modes", "basis", "signals", "skeleton", "flow", "accepted", "source")


def check_structure() -> int:
    fails = 0
    data = yaml.safe_load((ROOT / "rules" / "structure.yaml").read_text(encoding="utf-8")) or {}
    note = STRUCT_NOTE.read_text(encoding="utf-8")
    rule_ids = set()
    for f in [ROOT / "rules" / "common.yaml", *sorted((ROOT / "rules" / "modes").glob("*.yaml"))]:
        d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        rule_ids |= {r["id"] for r in (d.get("rules") or []) + (d.get("checks") or [])}
    seen = set()
    items = [("principle", x) for x in data.get("principles") or []] + [("type", x) for x in data.get("types") or []]
    if not data.get("principles") or not data.get("types"):
        print("STRUCT principles/types 비어 있음")
        return 1
    covered = set()
    for kind, it in items:
        sid = it.get("id", "?")
        need = ("id", "basis", "rule", "source") if kind == "principle" else STRUCT_REQUIRED
        missing = [k for k in need if not it.get(k)]
        if missing:
            fails += 1
            print(f"STRUCT {sid}: 빠진 키 {missing}")
            continue
        if sid in seen or sid in rule_ids:
            fails += 1
            print(f"STRUCT {sid}: id 중복")
        seen.add(sid)
        if it["basis"] != "research":
            fails += 1
            print(f"STRUCT {sid}: basis는 research여야 함 (사용자 지적이 아님)")
        for src in it["source"]:
            if f"| {src} |" not in note:
                fails += 1
                print(f"STRUCT {sid}: 출처 {src}가 연구 노트 출처 표에 없음")
        if kind == "type":
            bad_modes = [m for m in it["modes"] if m not in MODES]
            if bad_modes:
                fails += 1
                print(f"STRUCT {sid}: 없는 mode {bad_modes}")
            covered |= set(it["modes"])
            for part in it["skeleton"]:
                if not (isinstance(part, dict) and part.get("part") and part.get("does")):
                    fails += 1
                    print(f"STRUCT {sid}: skeleton 항목은 part·does가 필요함: {part}")
            for v in it.get("variants") or []:
                if not (v.get("name") and v.get("order")):
                    fails += 1
                    print(f"STRUCT {sid}: variants 항목은 name·order가 필요함: {v}")
    # 문서 형태가 있는 모드는 유형이 하나 이상 있어야 한다 (ui 화면 문구, cv는 대상 아님)
    for m in ("general", "report", "mail", "presentation"):
        if m not in covered:
            fails += 1
            print(f"STRUCT mode {m}에 해당하는 문서 유형이 없음")
    return fails


def main() -> int:
    fails = 0
    for text, mode, want, w in LAYOUT_CASES:
        ids = {h["rule"] for h in scan(text, mode, w) if h["rule"].startswith("LAY-")}
        if want and want not in ids or (not want and ids):
            fails += 1
            print(f"LAYOUT [{mode}] 기대 {want} 실제 {sorted(ids)}: {text[:30]!r}")
    for mode in MODES:
        files = [ROOT / "rules" / "common.yaml", ROOT / "rules" / "modes" / f"{mode}.yaml"]
        for f in files:
            if not f.exists():
                continue
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
            for r in data.get("rules") or []:
                for ex in r.get("examples") or []:
                    ids = {h["rule"] for h in scan(ex["bad"], mode)}
                    if r["id"] not in ids:
                        fails += 1
                        print(f"MISS [{mode}] {r['id']}: {ex['bad']}")
                    if r["action"] == "replace":
                        fixed, _ = fix(ex["bad"], mode)
                        if r["id"] in {h["rule"] for h in scan(fixed, mode)}:
                            fails += 1
                            print(f"FIX [{mode}] {r['id']} 치환 후에도 걸림: {fixed}")
                    hits = scan(ex["good"], mode)
                    if hits:
                        fails += 1
                        print(f"FALSE+ [{mode}] {r['id']} good 예시에 걸림: {ex['good']} -> {[h['rule'] for h in hits]}")
        for s in NEGATIVES.get(mode, []):
            hits = scan(s, mode)
            if hits:
                fails += 1
                print(f"FALSE+ [{mode}] accepted 문장: {s} -> {[h['rule'] for h in hits]}")
    # 사용자가 수정 없이 수용한 문서 전체 → 0건이어야 함
    for rel, mode in ACCEPTED_FILES:
        hits = scan((ROOT / rel).read_text(encoding="utf-8"), mode)
        if hits:
            fails += 1
            print(f"FALSE+ [{mode}] 수용 문서 {rel}: {[(h['line'], h['rule']) for h in hits]}")
    # 이모지 제거 (발송용 메시지)
    sys.path.insert(0, str(ROOT / "scripts"))
    import emoji as em
    src = "안녕하세요 \U0001F60A 자료 공유드립니다 \u2705\n\U0001F64F\U0001F3FD 감사합니다."
    got = em.strip_emojis(src)
    if len(em.find_emojis(src)) != 3 or em.find_emojis(got) or got != "안녕하세요 자료 공유드립니다\n감사합니다.":
        fails += 1
        print(f"EMOJI 제거 실패: {got!r}")
    fails += check_structure()
    print("OK" if not fails else f"{fails}건 실패")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
