# kr-unslop

[한국어](README.md) | **English**

A Claude skill that finds and fixes AI-sounding phrasing ("AI slop") in **Korean** business documents, using rule files and scripts instead of eyeballing.

- Five modes: `general` (internal docs, wikis) / `presentation` (slide text) / `report` (internal reports) / `cv` (résumés, cover letters) / `mail` (formal email)
- Rules live as data in `rules/*.yaml`. Every rule comes from a real user correction on a generated sample (`samples/round*/`), not from the model's own guess about what sounds like AI.
- Unlike English-only unslop skills, it matches Korean verb endings and particles with regular expressions.

The skill only works on Korean text. Rule names, examples and most comments are in Korean.

## What it catches

| Pattern | Example (Korean) | Fix |
|---|---|---|
| Results that "just happen" with no actor (applies to every mode) | `a를 쓰는 순간 자동으로 b가 됩니다` ("the moment you use a, b automatically happens") | `a를 실행하면 b가 처리됩니다` ("running a processes b") |
| Abstract or figurative phrasing | `맥락이 사라집니다` ("the context disappears") | State the concrete fact |
| Casual verbs in business text | `씁니다`, `지웁니다`, `켭니다` | `사용합니다`, `삭제합니다`, `활성화합니다` |
| Vague pointers | `그 채널`, `이 기간` | `해당 채널`, a named period |
| Mode-specific issues | slide bullets ending in `~함/~됨` (`시작함`), non-honorific conditionals in email (`가능하면`) | drop the ending (`시작`), honorific form (`가능하시다면`) |

## Installation

### Claude Code: install as a plugin (recommended)

Run these two commands in Claude Code.

```
/plugin marketplace add wuugi/kr-unslop
/plugin install kr-unslop@kr-unslop
```

- Call it with `/kr-unslop:kr-unslop`. Claude also uses it on requests such as "이 보고서 AI 말투 고쳐줘" ("fix the AI tone in this report").
- The scripts need Python 3.9 or later and PyYAML. The plugin install does not install PyYAML, so run `pip install pyyaml` yourself.
- **Auto-update** is off by default for third-party marketplaces. Open `/plugin` → Marketplaces, select `kr-unslop`, and turn on auto-update. Claude Code then checks for new commits within 10 minutes after the first message of an interactive session. Updates take effect after `/reload-plugins` or on the next launch.
- To update by hand, run `claude plugin marketplace update kr-unslop`, then `claude plugin update kr-unslop@kr-unslop`.

### Claude Code: install with git clone (manual)

Claude Code recognizes a skill by its folder name, so name the folder `kr-unslop`. The repository is public, so these commands work as they are. You need Python 3.9 or later and git.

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

Restart Claude Code, then call it with `/kr-unslop`. Claude also uses it on requests such as "이 보고서 AI 말투 고쳐줘" ("fix the AI tone in this report").

To get the latest rules, pull in the skill folder:

```bash
git -C ~/.claude/skills/kr-unslop pull
```

To keep editing rules in a working folder, link that folder instead of cloning:

```powershell
# Windows: create a junction (no admin rights needed)
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\kr-unslop" -Target "C:\work\k_unslop"
```

### claude.ai (web and desktop app)

1. Download the package `kr-unslop.skill` (a zip file) from the [latest release](https://github.com/wuugi/kr-unslop/releases/latest), or from the command line with either of these. See "Packaging" to build it yourself.

   ```bash
   gh release download --repo wuugi/kr-unslop --pattern kr-unslop.skill
   curl -L -O https://github.com/wuugi/kr-unslop/releases/latest/download/kr-unslop.skill
   ```
2. The skill runs Python scripts, so turn on Code execution in claude.ai → Settings → Capabilities.
3. On the same page, go to Skills → Upload skill and upload `kr-unslop.skill`. If the extension is not accepted, rename it to `kr-unslop.zip`.

To apply rule changes on claude.ai, repackage and upload again. Organization-wide rollout is done in the admin settings.

## Usage

```
/kr-unslop report draft.md
/kr-unslop <mode> --- body   (mode = general / presentation / report / cv / mail, e.g. /kr-unslop cv --- career summary …)
/kr-unslop mail audit        (paste the email — check only, no rewrite)
```

You can also run the scripts directly:

```bash
python scripts/scan.py doc.md --mode report           # check: line, rule, suggestion (includes paragraph/line-break checks)
python scripts/scan.py doc.md --mode mail --width 60  # also flag lines over a column limit (Hangul = 2 columns)
python scripts/fix.py doc.md --mode report -o out.md  # apply safe replacements, report the rest
```

On Windows, use `py` if `python` is not available. If Korean output is garbled, prefix the command with `PYTHONIOENCODING=utf-8`.

## Adding rules (ongoing training)

1. Mark issues in a sample or a corrected output as `- (수정) original > fix`.
2. Ask Claude to "apply the feedback and add rules". Claude follows the rule-learning steps in SKILL.md:
   - record the feedback in `samples/roundN/<mode>_feedback.yaml`
   - add the rule to `rules/modes/<mode>.yaml` (promote it to `rules/common.yaml` once two modes confirm it)
   - add the examples to `tests/test_rules.py`
3. Check that `python tests/test_rules.py` prints `OK`, then commit.

The rule schema is described in the header comment of `rules/common.yaml`.

## Tests

```bash
python tests/test_rules.py
```

The tests check that each rule flags its bad examples and does not flag its good examples, sentences the user accepted, or whole documents the user accepted. For auto-replace rules, they also check that the replaced text no longer matches the same rule.

## Packaging

```bash
python scripts/package.py   # writes dist/kr-unslop.skill
```

`package.py` names the top-level folder inside the package `kr-unslop`, whatever your local folder is called. It leaves `evals/` and `dist/` out.

## Folder layout

```
├── SKILL.md            # the skill itself (instructions Claude reads)
├── CLAUDE.md           # development notes: requirements, confirmed decisions
├── rules/              # rule data
├── scripts/            # scan.py, fix.py, layout.py (paragraph/line breaks), package.py
├── tests/              # rule regression tests
├── samples/            # generated samples + user corrections (the source of every rule)
├── research/           # background research on Korean register per mode (reference only)
├── evals/              # skill comparison test cases (not packaged)
└── dist/               # upload package
```

## Moving to another PC and pushing to GitHub

[SETUP.md](SETUP.md) (Korean) lists what to copy and gives a prompt to paste into Claude Code on the new PC. To do it by hand:

```bash
cd k_unslop
git init
git add .
git commit -m "Initial kr-unslop skill"
git branch -M main
git remote add origin <new repository URL>
git push -u origin main
```

On the new PC, clone it as described in "Installation".
