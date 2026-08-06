from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from jinja2 import Environment, FileSystemLoader
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime
import os
import re
import uvicorn
import markdown
import yaml
import glob


# Jinja2 템플릿 설정
templates = Jinja2Templates(directory="templates")

# 디렉토리 경로
articles_dir = "./templates/articles"
work_dir = "./templates/work"
awards_dir = "./templates/awards"
books_dir = "./templates/books"
games_dir = "./templates/games"
musics_dir = "./templates/musics"
movies_dir = "./templates/movies"
projects_dir = "./templates/projects"
youtubes_dir = "./templates/youtubes"
docs_dir = "./templates/docs"

# 데이터 및 HTML 캐시 저장소
articles_data = []
articles_html = {}
work_data = []
work_html = {}
awards_data = []
awards_html = {}
books_data = []
books_html = {}
games_data = []
games_html = {}
musics_data = []
musics_html = {}
movies_data = []
movies_html = {}
projects_data = []
projects_html = {}
youtubes_data = []
youtubes_html = {}
docs_data = []
docs_html = {}

# 숫자 순서대로 정렬하기 위한 함수 (역순)
def natural_sort_key(s):
    return [-int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

# 마크다운 파일에서 메타데이터와 내용을 추출하는 함수
def parse_markdown_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    parts = content.split('---', 2)
    if len(parts) > 1:
        try:
            metadata = yaml.safe_load(parts[1].strip())
            return metadata, parts[2].strip() if len(parts) > 2 else ""
        except Exception as e:
            print(f"메타데이터 파싱 오류: {e}")
    return {}, content

# 콘텐츠 로드 함수 (재사용 가능)
def load_content_data(directory, data_list, html_cache, header_value):
    try:
        md_files = glob.glob(os.path.join(directory, "*.md"))
        md_files.sort(key=natural_sort_key)
        print(f"{directory} 디렉토리 처리 시작")
        for md_file in md_files:
            print(f"마크다운 파일 처리: {md_file}")
            metadata, md_content = parse_markdown_file(md_file)
            if not metadata:
                print(f"메타데이터 없음: {md_file}")
                continue
            if 'id' not in metadata or 'title' not in metadata:
                print(f"필수 메타데이터 누락: {md_file}")
                continue
            if 'thumbnail' in metadata:
                metadata['thumbnail'] = 'static/image/' + metadata['thumbnail']
            metadata['header'] = header_value  # header 정보 추가
            metadata['filename'] = os.path.basename(md_file)
            data_list.append(metadata)
            content_number = int(metadata['id'])
            html_content = markdown.markdown(md_content, extensions=['fenced_code', 'extra'])
            html_cache[content_number] = html_content
            print(f"Markdown 파일 변환 완료: {md_file}, ID: {content_number}")
    except Exception as e:
        print(f"디렉토리 처리 오류: {e}")

# 콘텐츠 타입별 (디렉토리, 데이터, HTML 캐시) 레지스트리
content_registry = {
    "article": (articles_dir, articles_data, articles_html),
    "work": (work_dir, work_data, work_html),
    "award": (awards_dir, awards_data, awards_html),
    "book": (books_dir, books_data, books_html),
    "game": (games_dir, games_data, games_html),
    "music": (musics_dir, musics_data, musics_html),
    "movie": (movies_dir, movies_data, movies_html),
    "project": (projects_dir, projects_data, projects_html),
    "youtube": (youtubes_dir, youtubes_data, youtubes_html),
    "doc": (docs_dir, docs_data, docs_html),
}

# 콘텐츠 데이터 로드 (글 저장 후에도 재사용)
def reload_content():
    for header_value, (directory, data_list, html_cache) in content_registry.items():
        data_list.clear()
        html_cache.clear()
        load_content_data(directory, data_list, html_cache, header_value)
        data_list.sort(key=lambda x: -int(x['id']))

reload_content()

app = FastAPI()

# CORS 설정 - 배포 시 실제 도메인으로 변경 필요
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# HTML은 브라우저 캐시 금지 (CSS/JS 변경이 바로 반영되도록)
@app.middleware("http")
async def no_cache_html(request, call_next):
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Cache-Control"] = "no-cache"
    return response

# 정적 파일 서빙 설정
app.mount("/static", StaticFiles(directory="static", html=True), name="static")

@app.get("/")
@app.head("/")
def root():
    return FileResponse("templates/about.html")

@app.get("/article")
def article_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": articles_data, "header": "article"})

@app.get("/work")
def work_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": work_data, "header": "work"})

@app.get("/award")
def award_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": awards_data, "header": "award"})

@app.get("/book")
def book_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": books_data, "header": "book"})

@app.get("/game")
def game_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": games_data, "header": "game"})

@app.get("/music")
def music_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": musics_data, "header": "music"})

@app.get("/movie")
def movie_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": movies_data, "header": "movie"})

@app.get("/project")
def project_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": projects_data, "header": "project"})

@app.get("/youtube")
def youtube_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": youtubes_data, "header": "youtube"})

@app.get("/doc")
def doc_list():
    return templates.TemplateResponse("main.html", {"request": {}, "data": docs_data, "header": "doc"})

# 통합된 콘텐츠 상세 페이지 처리 함수
def get_content_detail(content_id, content_type):
    if content_type not in content_registry:
        raise HTTPException(status_code=404, detail="Invalid content type")
    _, data_list, html_cache = content_registry[content_type]
    template_name = "main_one.html"
    key = "main_number"

    content_data = next((item for item in data_list if item['id'] == content_id), None)
    if content_data is None:
        raise HTTPException(status_code=404, detail=f"{content_type.capitalize()} not found")

    idx = data_list.index(content_data)
    front = data_list[idx - 1] if idx > 0 else None
    back = data_list[idx + 1] if idx < len(data_list) - 1 else None

    html = html_cache.get(content_id, "<p>컨텐츠를 찾을 수 없습니다.</p>")

    # 썸네일 정보 추출
    thumbnail = content_data.get('thumbnail') if content_data else None

    context = {
        "request": {},
        "html": html,
        "data": content_data,
        "front": front,
        "back": back,
        key: content_id,
        "thumbnail": thumbnail,
    }
    return templates.TemplateResponse(template_name, context)

@app.get("/article/{article_id}")
def article_detail(article_id: int):
    return get_content_detail(article_id, "article")

@app.get("/work/{work_id}")
def work_detail(work_id: int):
    return get_content_detail(work_id, "work")

@app.get("/book/{book_id}")
def book_detail(book_id: int):
    return get_content_detail(book_id, "book")

@app.get("/game/{game_id}")
def game_detail(game_id: int):
    return get_content_detail(game_id, "game")

@app.get("/music/{music_id}")
def music_detail(music_id: int):
    return get_content_detail(music_id, "music")

@app.get("/movie/{movie_id}")
def movie_detail(movie_id: int):
    return get_content_detail(movie_id, "movie")

@app.get("/project/{project_id}")
def project_detail(project_id: int):
    return get_content_detail(project_id, "project")

@app.get("/youtube/{youtube_id}")
def youtube_detail(youtube_id: int):
    return get_content_detail(youtube_id, "youtube")

@app.get("/doc/{doc_id}")
def doc_detail(doc_id: int):
    return get_content_detail(doc_id, "doc")

# ---------- 게시물 작성 / 편집 ----------

FILENAME_PATTERN = re.compile(r'^[A-Za-z0-9가-힣_\-]+\.md$')
WRITE_PASSWORD = "4466"

class PostPayload(BaseModel):
    filename: str = ""
    content: str
    password: str = ""

class ActionPayload(BaseModel):
    password: str = ""
    direction: str = ""

def check_password(post):
    if post.password != WRITE_PASSWORD:
        raise HTTPException(status_code=401, detail="비밀번호가 틀렸습니다")

def get_registry_entry(content_type):
    if content_type not in content_registry:
        raise HTTPException(status_code=404, detail="Invalid content type")
    return content_registry[content_type]

@app.get("/write")
def write_page():
    return FileResponse("templates/write.html")

@app.get("/api/posts/{content_type}")
def api_post_list(content_type: str):
    _, data_list, _ = get_registry_entry(content_type)
    return [{"id": item["id"], "title": item["title"], "filename": item.get("filename", "")} for item in data_list]

@app.get("/api/posts/{content_type}/{post_id}")
def api_post_raw(content_type: str, post_id: int):
    directory, data_list, _ = get_registry_entry(content_type)
    item = next((x for x in data_list if x['id'] == post_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Post not found")
    with open(os.path.join(directory, item['filename']), 'r', encoding='utf-8') as f:
        return {"filename": item['filename'], "content": f.read()}

@app.post("/api/posts/{content_type}")
def api_post_create(content_type: str, post: PostPayload):
    check_password(post)
    directory, _, _ = get_registry_entry(content_type)
    if not FILENAME_PATTERN.match(post.filename):
        raise HTTPException(status_code=400, detail="파일명은 영문/숫자/한글/-/_ 와 .md 확장자만 가능합니다")
    file_path = os.path.join(directory, post.filename)
    if os.path.exists(file_path):
        raise HTTPException(status_code=409, detail="이미 존재하는 파일명입니다")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(post.content)
    reload_content()
    return {"ok": True, "filename": post.filename}

@app.delete("/api/posts/{content_type}/{post_id}")
def api_post_delete(content_type: str, post_id: int, payload: ActionPayload):
    check_password(payload)
    directory, data_list, _ = get_registry_entry(content_type)
    item = next((x for x in data_list if x['id'] == post_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Post not found")
    os.remove(os.path.join(directory, item['filename']))
    reload_content()
    return {"ok": True, "filename": item['filename']}

# 파일 안의 id 값을 바꿔서 다시 저장
def rewrite_post_id(file_path, new_id):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    content = re.sub(r'^id:\s*\d+', f'id: {new_id}', content, count=1, flags=re.M)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

@app.post("/api/posts/{content_type}/{post_id}/move")
def api_post_move(content_type: str, post_id: int, payload: ActionPayload):
    check_password(payload)
    directory, data_list, _ = get_registry_entry(content_type)
    item = next((x for x in data_list if x['id'] == post_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Post not found")
    idx = data_list.index(item)
    # 목록은 id 내림차순: up = 목록에서 위(더 큰 id)와 교환
    neighbor_idx = idx - 1 if payload.direction == "up" else idx + 1
    if neighbor_idx < 0 or neighbor_idx >= len(data_list):
        raise HTTPException(status_code=400, detail="더 이상 이동할 수 없습니다")
    neighbor = data_list[neighbor_idx]
    rewrite_post_id(os.path.join(directory, item['filename']), neighbor['id'])
    rewrite_post_id(os.path.join(directory, neighbor['filename']), item['id'])
    reload_content()
    return {"ok": True, "id": neighbor['id']}

IMAGE_PATTERN = re.compile(r'^[A-Za-z0-9가-힣_\-.]+\.(png|jpg|jpeg|webp|gif|ico)$', re.IGNORECASE)

@app.post("/api/upload")
async def api_upload_image(file: UploadFile = File(...), password: str = Form("")):
    if password != WRITE_PASSWORD:
        raise HTTPException(status_code=401, detail="비밀번호가 틀렸습니다")
    filename = os.path.basename((file.filename or "").replace("\\", "/"))
    # 공백/괄호 등 허용되지 않는 문자는 _로 치환
    filename = re.sub(r'[^A-Za-z0-9가-힣_\-.]', '_', filename)
    if not IMAGE_PATTERN.match(filename):
        raise HTTPException(status_code=400, detail=f"이미지 파일(png/jpg/jpeg/webp/gif/ico)만 업로드 가능합니다: {filename}")
    dest = os.path.join("static", "image", filename)
    if os.path.exists(dest):
        # 같은 이름의 이미지가 이미 있으면 그대로 사용
        return {"ok": True, "filename": filename, "existing": True}
    with open(dest, 'wb') as f:
        f.write(await file.read())
    return {"ok": True, "filename": filename}

@app.put("/api/posts/{content_type}/{post_id}")
def api_post_update(content_type: str, post_id: int, post: PostPayload):
    check_password(post)
    directory, data_list, _ = get_registry_entry(content_type)
    item = next((x for x in data_list if x['id'] == post_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Post not found")
    with open(os.path.join(directory, item['filename']), 'w', encoding='utf-8') as f:
        f.write(post.content)
    reload_content()
    return {"ok": True, "filename": item['filename']}

# 서버 실행 코드
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
