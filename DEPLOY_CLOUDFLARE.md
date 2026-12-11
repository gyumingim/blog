# Cloudflare Pages 배포 방법

결론: 이 블로그는 `python build_static.py` 한 번이면 `dist/` 에 정적 사이트가 만들어지고, Cloudflare Pages 가 그 폴더를 그대로 올린다.

## 1. 로컬에서 확인

```bash
pip install -r requirements.txt
python build_static.py      # dist/ 생성
python check_static.py      # Cloudflare 주소 규칙으로 띄워서 깨진 링크 검사
```

## 2. Pages 프로젝트 설정

Cloudflare 대시보드 → Workers & Pages → 만들기 → Pages → Git 에 연결 → 이 GitHub 저장소 선택.

| 항목 | 값 |
|---|---|
| 프로덕션 브랜치 | 배포할 브랜치 (예: `portfolio-cloudflare` 또는 `main`) |
| 프레임워크 프리셋 | 없음 (None) |
| 빌드 명령 | `pip install -r requirements.txt && python build_static.py` |
| 빌드 출력 디렉터리 | `dist` |
| 루트 디렉터리 | (비움) |
| 환경 변수 | `PYTHON_VERSION` = `3.13` |

- 저장소의 `.python-version` 에도 3.13 이 적혀 있다 (로컬 확인은 Python 3.13 에서 함).
- 푸시할 때마다 자동으로 다시 빌드된다. 다른 브랜치는 미리보기 주소(`<브랜치>.<프로젝트>.pages.dev`)로 올라간다.

## 3. 주소 규칙

- `/project` → `dist/project.html`, `/project/3` → `dist/project/3.html` (Pages 가 `.html` 을 빼고 서빙).
- 없는 주소는 `dist/404.html`.
- `/write` 와 `/api/*` (글쓰기·수정)는 서버가 필요해서 정적 사이트에는 없다. 글은 로컬에서 `templates/<종류>/*.md` 를 고치고 푸시하면 된다.

## 4. 내 도메인 연결

- Pages 프로젝트 → 사용자 지정 도메인 → 도메인 추가.
- 도메인이 Cloudflare DNS 에 있으면 자동 설정. 아니면 안내대로 CNAME 을 `<프로젝트>.pages.dev` 로 건다.
- 지금 쓰는 도메인을 옮기면 기존 라즈베리파이 서버(`.github/workflows/deploy.yml`)와 DNS 가 겹치니, 옮길 때 한쪽만 가리키게 한다.
- HTML 안의 canonical·og 주소는 지금 도메인(`www.gyumingim.kro.kr`)으로 박혀 있다. 도메인을 바꾸면 `templates/*.html` 에서 같이 바꾼다.

## 실제 배포 방식 (2026-12-11)
Cloudflare Pages 새 프로젝트 생성이 Workers 로 통합되어, **Workers 정적 자산** 으로 배포함.
- 설정: `wrangler.jsonc` (assets 디렉터리 `dist`, `/project` → `project.html`, 없는 주소 → `404.html`)
- 배포: `python build_static.py` 후 `npx wrangler deploy`
- 주소: https://gyumingim-blog.a31620504.workers.dev
