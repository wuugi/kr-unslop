"""kr-unslop 패키징: claude.ai 업로드용 dist/kr-unslop.skill(zip)을 만든다.

폴더 이름과 상관없이 zip 안 최상위 폴더는 'kr-unslop'으로 고정한다.
evals/, dist/, .git/, 캐시, 평가 작업 폴더는 넣지 않는다.

사용: python scripts/package.py [출력 경로]
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "kr-unslop"
SKIP_DIRS = {"evals", "dist", ".git", "__pycache__", ".claude", ".claude-plugin"}


def files():
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if not p.is_file() or p.suffix == ".pyc":
            continue
        if any(part in SKIP_DIRS or part.endswith("-workspace") for part in rel.parts):
            continue
        yield p, rel


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / f"{NAME}.skill"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not (ROOT / "SKILL.md").exists():
        sys.exit("SKILL.md 없음: 스킬 폴더에서 실행하세요")
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in files():
            z.write(p, f"{NAME}/{rel.as_posix()}")
            n += 1
    print(f"{out} ({n}개 파일)")


if __name__ == "__main__":
    main()
