# 다른 PC로 옮겨 설치·배포하기

이 문서는 kr-unslop을 새 PC로 옮기는 방법을 정리합니다. 새 PC에서는 Claude Code에 프롬프트 하나를 입력하면 아래 작업이 차례로 진행됩니다.

1. 로컬에 스킬 설치
2. claude.ai 업로드용 패키지 생성
3. GitHub 저장소 생성과 업로드
4. 패키지 릴리스 등록

## 1. 옮길 파일

`k_unslop` 폴더 하나만 옮깁니다. 아래 항목은 옮기지 않아도 됩니다.

| 항목 | 옮기지 않는 이유 |
|---|---|
| `dist/` | 새 PC에서 `scripts/package.py`로 다시 만듭니다. |
| `__pycache__/` | Python이 실행할 때 자동으로 만드는 캐시입니다. |
| `k_unslop-workspace/` (상위 폴더) | 비교 평가 결과입니다. 평가 기록을 보관하려는 경우에만 옮깁니다. |

`k_unslop` 폴더를 zip으로 압축해 USB, 클라우드 드라이브, 메일 등으로 전달한 뒤 새 PC에서 압축을 풉니다. 압축을 푸는 위치는 자유롭게 정해도 됩니다 (예: `C:\work\k_unslop`, `~/work/k_unslop`).

## 2. 새 PC 사전 준비

아래 항목은 직접 설치합니다. GitHub 로그인은 브라우저 인증이 필요해 Claude Code가 대신 진행할 수 없습니다.

| 항목 | 확인 명령 | 설치 |
|---|---|---|
| Claude Code | `claude --version` | https://claude.com/claude-code |
| Python 3.9 이상 | `python --version` (Windows는 `py --version`) | https://www.python.org |
| Git | `git --version` | https://git-scm.com |
| GitHub CLI | `gh --version` | https://cli.github.com |
| GitHub 로그인 | `gh auth status` | `gh auth login` 실행 후 안내에 따라 로그인 |

## 3. Claude Code에 입력할 프롬프트

압축을 푼 `k_unslop` 폴더에서 Claude Code를 실행합니다. 프롬프트 첫 줄의 저장소 이름과 공개 범위를 원하는 값으로 수정한 뒤 입력합니다.

```text
저장소 이름: kr-unslop / 공개 범위: private / 릴리스 버전: v0.1.0

이 폴더는 kr-unslop 스킬이야. CLAUDE.md와 SETUP.md를 먼저 읽고 아래 순서대로 진행해줘.
단계가 실패하면 다음 단계로 넘어가지 말고 원인과 해결 방법을 알려줘.

1. 환경 확인
   - 현재 폴더에 SKILL.md가 있는지 확인한다.
   - Python(Windows는 py, 그 외는 python3), git, gh가 있는지 확인한다.
   - gh auth status로 GitHub 로그인을 확인한다. 로그인이 안 되어 있으면 멈추고 나에게 gh auth login을 실행하라고 알려준다.

2. 의존성 설치와 테스트
   - pip install -r requirements.txt
   - python tests/test_rules.py 결과가 OK인지 확인한다.

3. Claude Code에 스킬 설치
   - 사용자 스킬 폴더(~/.claude/skills/kr-unslop)를 이 폴더에 연결한다. Windows는 정션(New-Item -ItemType Junction), macOS/Linux는 심볼릭 링크(ln -s)를 사용한다.
   - 복사하지 말고 연결한다. 그래야 이 폴더에서 규칙을 고치면 바로 반영된다.
   - 같은 이름의 폴더나 링크가 이미 있으면 삭제하기 전에 나에게 확인한다.

4. 패키징
   - python scripts/package.py 로 dist/kr-unslop.skill을 만든다.

5. GitHub 업로드
   - git 저장소가 아니면 git init 후 main 브랜치로 첫 커밋을 만든다. dist/는 .gitignore에 있어 커밋되지 않는다.
   - 저장소를 만들기 전에 저장소 이름과 공개 범위를 나에게 한 번 확인받는다.
   - gh repo create <저장소 이름> --<공개 범위> --source=. --push 로 저장소를 만들고 업로드한다.

6. 릴리스 등록
   - gh release create <릴리스 버전> dist/kr-unslop.skill --title "kr-unslop <릴리스 버전>" --notes "claude.ai 업로드용 스킬 패키지"

7. 결과 보고
   - 저장소 URL, 릴리스 URL, 스킬 설치 경로를 알려준다.
   - Claude Code를 재시작한 뒤 /kr-unslop으로 호출할 수 있는지 안내한다.
   - claude.ai 업로드 방법은 README.md의 "claude.ai (웹·데스크톱 앱)" 절을 요약해서 알려준다.
```

## 4. 이후 규칙 업데이트

규칙은 Claude Code에서만 쌓입니다. claude.ai에 올린 스킬은 업로드 시점의 고정된 복사본이라, 대화 중 지적한 내용이 스킬에 저장되지 않습니다.

이 폴더에서 Claude Code를 열고 아래처럼 요청합니다.

```text
아래 표현이 slop이야. 규칙에 반영해줘.

- 원문: ...
- 수정: ...
- 모드: mail
```

Claude Code는 SKILL.md의 "규칙 학습" 절차에 따라 다음 작업을 진행합니다.
1. `rules/*.yaml`에 규칙을 추가합니다.
2. `samples/`에 근거를 기록합니다.
3. `tests/test_rules.py`로 검증합니다.
4. 테스트가 통과하면 `CLAUDE.md`의 '릴리스 규칙'에 따라 `VERSION`을 올리고 패키징·커밋·푸시·릴리스까지 진행합니다. 버전은 변경 종류(규칙 수정 = patch, 기능 추가 = minor)로 Claude가 정하므로 직접 지정하지 않아도 됩니다. 푸시 권한이 있는 저장소 관리자에게만 해당합니다.

릴리스가 끝나면 claude.ai에 새 `kr-unslop.skill`을 다시 업로드합니다.
