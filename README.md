# kr-unslop

**한국어** | [English](README.en.md)

한국어 업무 문서에서 AI가 작성한 티가 나는 어색한 표현(AI slop)을 규칙 파일과 스크립트로 검출하고 교정하는 Claude 스킬입니다.

- 모드 5개: `general`(일반 문서) / `presentation`(발표 장표) / `report`(보고서) / `cv`(이력서·자기소개서) / `mail`(공식 이메일)
- 규칙은 `rules/*.yaml`에 데이터로 관리합니다. 모든 규칙은 실제 샘플에 대한 사용자 지적을 근거로 작성했습니다 (`samples/round*/`).
- 기존 영어 전용 unslop 스킬과 달리, 한국어 어미·조사 변화를 정규식으로 검출합니다.

## 설치

### Claude Code: 플러그인으로 설치 (권장)

Claude Code에서 아래 두 명령을 실행하면 설치됩니다.

```
/plugin marketplace add wuugi/kr-unslop
/plugin install kr-unslop@kr-unslop
```

- 호출 이름은 `/kr-unslop:kr-unslop`입니다. "이 보고서 AI 말투 고쳐줘"처럼 요청해도 Claude가 이 스킬을 사용합니다.
- 스크립트 실행에 Python 3.9 이상과 PyYAML이 필요합니다. 플러그인 설치는 PyYAML을 설치하지 않으므로 `pip install pyyaml`을 별도로 실행합니다.
- **자동 갱신**: 제3자 마켓플레이스는 기본값이 꺼짐입니다. `/plugin` → Marketplaces 탭에서 `kr-unslop`을 선택하고 자동 갱신(auto-update)을 활성화하면, Claude Code가 대화형 세션의 첫 메시지 이후 최대 10분 안에 최신 커밋을 확인해 갱신합니다. 갱신 내용은 `/reload-plugins` 실행 또는 다음 실행부터 적용됩니다.
- 수동 갱신은 `claude plugin marketplace update kr-unslop` 다음에 `claude plugin update kr-unslop@kr-unslop`을 실행합니다.

### Claude Code: git clone으로 설치 (수동)

Claude Code는 스킬 폴더 이름으로 스킬을 인식하므로, 폴더 이름을 `kr-unslop`으로 지정합니다. 저장소가 공개되어 있어 아래 명령으로 바로 내려받을 수 있습니다. Python 3.9 이상과 git이 필요합니다.

```bash
# macOS / Linux
git clone https://github.com/wuugi/kr-unslop.git ~/.claude/skills/kr-unslop
pip install -r ~/.claude/skills/kr-unslop/requirements.txt
```

```powershell
# Windows (PowerShell)
git clone https://github.com/wuugi/kr-unslop.git "$env:USERPROFILE\.claude\skills\kr-unslop"
pip install -r "$env:USERPROFILE\.claude\skills\kr-unslop\requirements.txt"
```

설치 후 Claude Code를 재시작하면 `/kr-unslop`으로 호출할 수 있습니다. "이 보고서 AI 말투 고쳐줘"처럼 요청해도 Claude가 이 스킬을 사용합니다.

최신 규칙으로 갱신하려면 스킬 폴더에서 `git pull`을 실행합니다.

```bash
git -C ~/.claude/skills/kr-unslop pull
```

작업 폴더에서 규칙을 계속 수정하려면 clone 대신 작업 폴더를 스킬 경로에 연결합니다.

```powershell
# Windows: 정션 생성 (관리자 권한 불필요)
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\kr-unslop" -Target "C:\작업폴더\k_unslop"
```

### claude.ai (웹·데스크톱 앱)

1. 업로드할 패키지 `kr-unslop.skill`(zip 형식)을 [Releases](https://github.com/wuugi/kr-unslop/releases/latest)에서 내려받습니다. 명령줄로 받으려면 아래 중 하나를 실행합니다. 직접 만들려면 아래 "패키징"을 참고해 주세요.

   ```bash
   gh release download --repo wuugi/kr-unslop --pattern kr-unslop.skill
   curl -L -O https://github.com/wuugi/kr-unslop/releases/latest/download/kr-unslop.skill
   ```
2. 스킬 안의 Python 스크립트를 실행하기 위해 claude.ai → 설정(Settings) → 기능(Capabilities)에서 코드 실행(Code execution)을 활성화합니다.
3. 같은 화면의 스킬(Skills) → 스킬 업로드(Upload skill)에서 `kr-unslop.skill`을 업로드합니다. 확장자가 허용되지 않으면 파일 이름을 `kr-unslop.zip`으로 변경해 업로드합니다.

claude.ai에 수정 사항을 반영하려면 규칙 수정 후 다시 패키징해 업로드합니다. 조직 단위 배포는 관리자 설정에서 진행합니다.

## 사용법

```
/kr-unslop report 보고서초안.md
/kr-unslop <mode> --- 본문   (mode = general / presentation / report / cv / mail. 예: /kr-unslop cv --- 경력기술서 …)
/kr-unslop mail audit        (메일 텍스트 붙여넣기 — 점검만)
```

스크립트를 직접 실행할 수도 있습니다.

```bash
python scripts/scan.py 문서.md --mode report          # 점검: 위치·규칙·제안 출력 (단락·줄바꿈 검사 포함)
python scripts/scan.py 문서.md --mode mail --width 60 # 글자수 제한 칸(한글 2칸 기준) 초과 줄도 점검
python scripts/fix.py 문서.md --mode report -o 결과.md # 자동 치환 + 남은 위반 보고
```

Windows에 `python` 명령이 없으면 `py`를 사용합니다. 한글 출력이 깨지면 명령 앞에 `PYTHONIOENCODING=utf-8`을 추가합니다.

## 규칙 추가 (지속 학습)

1. 샘플이나 교정 결과에 `- (수정) 원문 > 수정안` 형식으로 지적 사항을 작성합니다.
2. Claude에게 "피드백 반영해서 규칙 추가해줘"라고 요청하면, Claude가 SKILL.md의 '규칙 학습' 절차대로 처리합니다.
   - `samples/roundN/<mode>_feedback.yaml`에 기록
   - `rules/modes/<mode>.yaml`에 규칙 추가 (2개 모드에서 확인되면 `rules/common.yaml`로 승격)
   - `tests/test_rules.py`에 예시 추가
3. `python tests/test_rules.py` 결과가 `OK`인지 확인한 뒤 커밋합니다.

규칙 스키마는 `rules/common.yaml` 상단 주석에서 확인할 수 있습니다.

## 테스트

```bash
python tests/test_rules.py
```

테스트는 각 규칙이 나쁜 예는 검출하고, 좋은 예·사용자가 수용한 문장·수용된 문서 전체는 검출하지 않는지 확인합니다. 자동 치환 규칙은 치환 후 같은 규칙에 다시 검출되지 않는지도 확인합니다.

## 패키징

```bash
python scripts/package.py   # dist/kr-unslop.skill 생성
```

`package.py`는 폴더 이름과 상관없이 패키지 최상위 폴더를 `kr-unslop`으로 만들고, `evals/`와 `dist/`는 패키지에서 제외합니다.

## 폴더 구조

```
├── SKILL.md            # 스킬 본체 (Claude가 읽는 지침)
├── CLAUDE.md           # 개발 메모: 요구사항, 확정된 판단 기준
├── rules/              # 규칙 데이터
├── scripts/            # scan.py, fix.py, layout.py(단락·줄바꿈), package.py
├── tests/              # 규칙 회귀 테스트
├── samples/            # 테스트 생성물 + 사용자 지적 기록 (규칙의 근거)
├── research/           # 모드별 어투 사전 조사 (참고용)
├── evals/              # 스킬 비교 평가 케이스 (패키지에서 제외)
└── dist/               # 업로드용 패키지
```

## 다른 PC로 옮겨 GitHub에 업로드

옮길 파일과 새 PC의 Claude Code에 입력할 프롬프트는 [SETUP.md](SETUP.md)에 있습니다. 직접 진행하려면 아래 명령을 사용합니다.

```bash
cd k_unslop
git init
git add .
git commit -m "kr-unslop 스킬 초기 버전"
git branch -M main
git remote add origin <새 저장소 URL>
git push -u origin main
```

새 PC에서는 위 "설치" 절차대로 clone합니다.
