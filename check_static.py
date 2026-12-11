"""dist/ 점검: Cloudflare Pages 처럼 깨끗한 주소(/project -> project.html)로 띄우고
첫 화면부터 모든 내부 링크·이미지·CSS 를 따라가 깨진 것을 찾는다.

실행: python build_static.py && python check_static.py [포트]
"""
import os
import sys
import threading
import urllib.request
import urllib.error
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urljoin, urlparse, unquote, quote

DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 0  # 0 = 빈 포트 자동


class PagesLikeHandler(SimpleHTTPRequestHandler):
    """Cloudflare Pages 의 주소 규칙 흉내: /a -> a.html, /a/ -> a/index.html, 없으면 404.html"""

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIST, **kw)

    def log_message(self, *args):
        pass

    def send_head(self):
        path = unquote(urlparse(self.path).path)
        fs = os.path.join(DIST, path.lstrip("/"))
        if not os.path.isfile(fs):
            if path.endswith("/") and os.path.isfile(os.path.join(fs, "index.html")):
                self.path = path + "index.html"
            elif os.path.isfile(fs.rstrip("/\\") + ".html"):
                self.path = path.rstrip("/") + ".html"
        return super().send_head()


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if v and ((k == "href" and tag in ("a", "link")) or (k == "src" and tag in ("img", "script"))):
                self.links.append(v)


def fetch(url):
    try:
        with urllib.request.urlopen(quote(url, safe=":/%?=&")) as r:
            return r.status, r.headers.get("content-type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, "", b""
    except Exception as e:  # 잘못된 주소 등
        return repr(e), "", b""


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), PagesLikeHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    base = f"http://127.0.0.1:{port}"
    todo, seen, broken = ["/"], set(), []
    pages = 0
    while todo:
        path = todo.pop(0)
        if path in seen:
            continue
        seen.add(path)
        status, ctype, body = fetch(base + path)
        if status != 200:
            broken.append((path, status, referrers.get(path)))
            continue
        if "text/html" not in ctype:
            continue
        pages += 1
        p = LinkParser()
        p.feed(body.decode("utf-8", "replace"))
        for link in p.links:
            u = urlparse(urljoin(base + path, link))
            if u.netloc != f"127.0.0.1:{port}":
                continue  # 외부 링크는 검사 안 함
            target = u.path or "/"
            referrers.setdefault(target, path)
            if target not in seen:
                todo.append(target)
    srv.shutdown()
    print(f"HTML 페이지 {pages}개, 검사한 주소 {len(seen)}개")
    for path, status, ref in sorted(broken, key=lambda x: str(x[0])):
        print(f"  깨짐 {status}: {unquote(path)}  (링크한 곳: {ref and unquote(ref)})")
    print("깨진 링크 없음" if not broken else f"깨진 링크 {len(broken)}개")
    return 1 if broken else 0


referrers = {}

if __name__ == "__main__":
    sys.exit(main())
