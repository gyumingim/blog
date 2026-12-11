"""정적 사이트 빌드 (Cloudflare Pages 용).

기존 FastAPI 앱(main.py)의 GET 페이지를 그대로 렌더링해서 dist/ 에 HTML 파일로 저장한다.
- /            -> dist/index.html
- /project     -> dist/project.html      (Cloudflare Pages 가 /project 로 서빙)
- /project/3   -> dist/project/3.html    (Cloudflare Pages 가 /project/3 로 서빙)
- static/      -> dist/static/
/write 와 /api/* 는 서버가 필요하므로 정적 빌드에서 뺀다.

실행: python build_static.py
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)  # main.py 가 상대 경로(./templates)를 쓰므로
sys.path.insert(0, ROOT)

import main  # noqa: E402  (import 시 마크다운 전체를 읽어 둔다)

DIST = os.path.join(ROOT, "dist")

# 목록 페이지: (URL 이름, main.py 함수)
LIST_PAGES = {
    "article": main.article_list,
    "work": main.work_list,
    "award": main.award_list,
    "book": main.book_list,
    "game": main.game_list,
    "music": main.music_list,
    "movie": main.movie_list,
    "project": main.project_list,
    "youtube": main.youtube_list,
    "doc": main.doc_list,
}

# 상세 페이지 타입. award 는 main.py 에 상세 라우트가 없지만 목록이 award/<id> 로 링크하므로 같이 만든다.
DETAIL_TYPES = ["article", "award", "work", "book", "game", "music", "movie", "project", "youtube", "doc"]


def write(rel_path, data):
    path = os.path.join(DIST, rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as f:
        f.write(data)


def main_build():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)

    count = 0
    # 1) 첫 화면
    with open(os.path.join("templates", "about.html"), "rb") as f:
        write("index.html", f.read())
    count += 1

    # 2) 목록 페이지
    for name, func in LIST_PAGES.items():
        write(f"{name}.html", func().body)
        count += 1

    # 3) 상세 페이지
    for ctype in DETAIL_TYPES:
        _, data_list, _ = main.content_registry[ctype]
        for item in data_list:
            body = main.get_content_detail(item["id"], ctype).body
            write(os.path.join(ctype, f"{item['id']}.html"), body)
            count += 1

    # 4) 정적 파일
    shutil.copytree("static", os.path.join(DIST, "static"))

    # 5) 없는 주소는 404 페이지
    write("404.html", "<!DOCTYPE html><html lang='ko'><meta charset='UTF-8'>"
          "<title>404</title><body style='font-family:sans-serif;text-align:center;padding:4rem'>"
          "<h2>페이지를 찾을 수 없습니다</h2><a href='/'>처음으로</a></body></html>")

    print(f"완료: HTML {count}개 -> {DIST}")


if __name__ == "__main__":
    main_build()
