"""update.py 단위 테스트 (네트워크 없이): python tests/test_update.py"""
import io
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update  # noqa: E402


def make_zip(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, body in entries.items():
            z.writestr(name, body)
    return buf.getvalue()


def rejects(data):
    with tempfile.TemporaryDirectory() as d:
        try:
            update.extract(data, d)
        except ValueError:
            return not any(Path(d).rglob("*.*"))  # 거부하면 아무것도 쓰지 않아야 한다
        return False


# 버전 읽기
assert update.parse_version("v0.2.0") == (0, 2, 0)
assert update.parse_version("1.10.3-rc1") == (1, 10, 3)
assert update.parse_version("abc") is None
assert update.parse_version("0.10.0") > update.parse_version("0.9.0")  # 문자열 비교면 틀리는 경우

# check: 최신 릴리스 비교
update.CACHE = Path(tempfile.gettempdir()) / "kr-unslop-update-test.json"
for tag, expect in (("v9.0.0", "UPDATE_AVAILABLE"), ("v0.0.1", "UP_TO_DATE"), (f"v{update.local_version()}", "UP_TO_DATE")):
    update.latest_release = lambda tag=tag: {"tag": tag, "url": "u", "asset": None}
    assert update.check()["status"] == expect, tag
update.latest_release = lambda: {"tag": "nightly", "url": "u", "asset": None}
assert update.check()["status"] == "CHECK_FAILED"


def boom():
    raise OSError("offline")


update.latest_release = boom
assert update.check()["status"] == "CHECK_FAILED"

# extract: 정상 패키지는 덮어쓰고, 위험한 패키지는 아무것도 쓰지 않고 거부
good = make_zip({"kr-unslop/SKILL.md": "x", "kr-unslop/rules/a.yaml": "y"})
with tempfile.TemporaryDirectory() as d:
    assert update.extract(good, d) == 2
    assert (Path(d) / "rules" / "a.yaml").read_text() == "y"
assert rejects(make_zip({"kr-unslop/SKILL.md": "x", "kr-unslop/../evil.txt": "z"}))
assert rejects(make_zip({"other/SKILL.md": "x"}))
assert rejects(make_zip({"/abs/SKILL.md": "x"}))
assert rejects(make_zip({"kr-unslop/rules/a.yaml": "y"}))  # SKILL.md 없음

print("OK")
