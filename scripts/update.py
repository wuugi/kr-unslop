"""kr-unslop 업데이트: 최신 릴리스를 확인하고 설치 형태에 맞게 갱신한다.

사용:
  python scripts/update.py check [--cached] [--json]   # 최신 릴리스와 비교 (--cached: 하루 1회만 조회, 실패는 조용히 무시)
  python scripts/update.py apply                       # 갱신 (git clone 설치는 git pull, 그 외는 릴리스 패키지로 덮어쓰기)

check 출력 첫 단어: UPDATE_AVAILABLE | UP_TO_DATE | CHECK_FAILED

최신 릴리스는 먼저 GitHub API로 확인한다. API는 로그인 없이 같은 IP에서 시간당 60회만 받아
회사 네트워크에서 '한도 초과'(403/429)가 나기 쉽다. 그때는 릴리스 페이지(github.com/<repo>/releases/latest)가
넘겨주는 태그 주소로 다시 확인한다. API가 다른 이유로 실패해도 페이지로 한 번 더 확인한다.
"""
import argparse
import io
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "kr-unslop"
REPO = "wuugi/kr-unslop"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
PAGE = f"https://github.com/{REPO}/releases/latest"
TAG_URL = re.compile(rf"^https://github\.com/{re.escape(REPO)}/releases/tag/([^/?#]+)$")
REDIRECTS = (301, 302, 303, 307, 308)
ASSET_NAME = "kr-unslop.skill"
ASSET_PREFIX = f"https://github.com/{REPO}/releases/download/"
CACHE = Path(tempfile.gettempdir()) / "kr-unslop-update-check.json"
CACHE_TTL = 24 * 3600
MAX_BYTES = 20 * 1024 * 1024


def parse_version(text):
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)", text.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def local_version():
    p = ROOT / "VERSION"
    return p.read_text(encoding="utf-8").strip() if p.exists() else "0.0.0"


def fetch(url, limit=MAX_BYTES):
    req = urllib.request.Request(url, headers={"User-Agent": "kr-unslop-update"})
    with urllib.request.urlopen(req, timeout=10) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError("응답이 너무 큽니다")
    return data


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # 리다이렉트를 따라가지 않고 Location 헤더만 읽는다


def release_from_location(location):
    """릴리스 페이지가 넘겨준 주소(…/releases/tag/v0.3.1)에서 태그와 패키지 주소를 만든다."""
    url = urllib.parse.urljoin(PAGE, location or "")
    m = TAG_URL.match(url)
    if not m:  # 릴리스가 없으면 /releases 로 넘어간다
        raise ValueError(f"최신 릴리스 주소를 읽을 수 없음: {url}")
    raw = m.group(1)
    return {
        "tag": urllib.parse.unquote(raw),
        "url": f"https://github.com/{REPO}/releases/tag/{raw}",
        "asset": f"{ASSET_PREFIX}{raw}/{ASSET_NAME}",
    }


def latest_from_page():
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(PAGE, headers={"User-Agent": "kr-unslop-update"}, method="HEAD")
    try:
        with opener.open(req, timeout=10) as r:
            location = r.headers.get("Location")
    except urllib.error.HTTPError as e:
        if e.code not in REDIRECTS:
            raise
        location = e.headers.get("Location")
    return release_from_location(location)


def latest_from_api():
    try:
        rel = json.loads(fetch(API))
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise RuntimeError(f"GitHub API 요청 한도 초과일 수 있음 (HTTP {e.code})") from e
        raise
    asset = next((a["browser_download_url"] for a in rel.get("assets", []) if a.get("name") == ASSET_NAME), None)
    return {"tag": rel["tag_name"], "url": rel["html_url"], "asset": asset}


def latest_release():
    try:
        return latest_from_api()
    except Exception as api_err:  # 한도 초과 등으로 API가 실패하면 릴리스 페이지로 한 번 더
        try:
            return latest_from_page()
        except Exception as page_err:
            raise RuntimeError(f"API: {api_err} / 릴리스 페이지: {page_err}. 1시간쯤 뒤 다시 시도") from page_err


def check(cached=False):
    local = local_version()
    if cached and CACHE.exists():
        try:
            c = json.loads(CACHE.read_text(encoding="utf-8"))
            if time.time() - c["time"] < CACHE_TTL and c["local"] == local:
                return c["result"]
        except (OSError, ValueError, KeyError):
            pass
    try:
        rel = latest_release()
    except Exception as e:  # 네트워크·API 오류는 모두 '확인 실패'로 처리
        return {"status": "CHECK_FAILED", "local": local, "reason": str(e)}
    lv, rv = parse_version(local), parse_version(rel["tag"])
    if rv is None:
        return {"status": "CHECK_FAILED", "local": local, "reason": f"릴리스 태그를 읽을 수 없음: {rel['tag']}"}
    status = "UPDATE_AVAILABLE" if lv is None or rv > lv else "UP_TO_DATE"
    result = {"status": status, "local": local, "latest": rel["tag"].lstrip("vV"), "url": rel["url"], "asset": rel["asset"]}
    try:
        CACHE.write_text(json.dumps({"time": time.time(), "local": local, "result": result}), encoding="utf-8")
    except OSError:
        pass
    return result


def extract(data, dest):
    """릴리스 zip을 dest에 덮어쓴다. 최상위 폴더가 kr-unslop/이 아니거나 경로가 밖으로 나가면 거부한다."""
    dest = Path(dest).resolve()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        members = [i for i in z.infolist() if not i.is_dir()]
        plan = []
        for i in members:
            parts = Path(i.filename).parts
            if parts[:1] != (NAME,) or len(parts) < 2 or ".." in parts or Path(i.filename).is_absolute():
                raise ValueError(f"패키지 경로가 올바르지 않음: {i.filename}")
            target = (dest.joinpath(*parts[1:])).resolve()
            if dest not in target.parents:
                raise ValueError(f"패키지 경로가 설치 폴더를 벗어남: {i.filename}")
            plan.append((i, target))
        if not any(t.name == "SKILL.md" and t.parent == dest for _, t in plan):
            raise ValueError("패키지에 SKILL.md가 없음")
        for i, target in plan:  # 검증을 모두 마친 뒤에만 쓴다
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(i))
    return len(plan)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8")


def apply():
    res = check()
    if res["status"] == "CHECK_FAILED":
        print(f"CHECK_FAILED {res['reason']}")
        return 1
    if res["status"] == "UP_TO_DATE":
        print(f"UP_TO_DATE {res['local']}")
        return 0
    if (ROOT / ".git").exists():
        dirty = git("status", "--porcelain").stdout.strip()
        if dirty:
            print("수정 중인 파일이 있어 갱신하지 않았습니다. 커밋하거나 되돌린 뒤 다시 실행하세요:\n" + dirty)
            return 1
        out = git("pull", "--ff-only")
        print((out.stdout + out.stderr).strip())
        if out.returncode:
            return out.returncode
    else:
        if not res["asset"] or not res["asset"].startswith(ASSET_PREFIX):
            print("릴리스에 올바른 kr-unslop.skill이 없어 갱신하지 않았습니다.")
            return 1
        # shortcut: 새 패키지에서 빠진 옛 파일은 지우지 않는다. 쌓이면 폴더를 지우고 다시 설치한다.
        try:
            data = fetch(res["asset"])
        except Exception as e:
            print(f"릴리스 패키지를 받지 못해 갱신하지 않았습니다 ({res['asset']}): {e}")
            return 1
        n = extract(data, ROOT)
        print(f"{n}개 파일을 덮어썼습니다.")
    try:
        CACHE.unlink()
    except OSError:
        pass
    print(f"UPDATED {res['local']} -> {local_version()} ({res['url']})")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--cached", action="store_true")
    c.add_argument("--json", action="store_true")
    sub.add_parser("apply")
    args = ap.parse_args()
    if args.cmd == "apply":
        sys.exit(apply())
    res = check(args.cached)
    if args.json:
        print(json.dumps(res, ensure_ascii=False))
    elif res["status"] == "UPDATE_AVAILABLE":
        print(f"UPDATE_AVAILABLE {res['local']} -> {res['latest']} ({res['url']})")
    elif res["status"] == "UP_TO_DATE":
        print(f"UP_TO_DATE {res['local']}")
    elif not args.cached:  # --cached는 실패해도 조용히 넘어간다
        print(f"CHECK_FAILED {res['reason']}")


if __name__ == "__main__":
    main()
