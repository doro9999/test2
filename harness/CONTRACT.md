# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「됐다」고 볼 조건, 고치는 범위를 적은 문서다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 풀 문제: `notes/problems.md` · 차이 분석: `notes/gap.md`
- 기대값은 **2022년 원본(저장소의 첫 커밋 `e6ce35a`)이 실제로 낸 출력**이다. 업무 규칙이나 코드를 읽고 계산한 값이 아니다. 기대값 파일은 `tests/expected/`에 있고 Claude는 고치지 않는다(CLAUDE.md 「폴더」). 지금은 이 폴더가 없다(2026-12-09 확인).
- 원본 코드에서는 아래 기능이 모두 통과하는 것이 정상이다. 올린 뒤에도 같아야 한다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 올리기 전 | 사람이 정한다(Claude가 초안을 쓴다) |
| 유지할 기능 표의 「기대값 파일」 칸 | 기대값을 만든 뒤 | 사람(원본을 돌려 `tests/expected/`에 둔다) |

## 목표

- Python 3.12.x · Django 6.0.x · Wagtail 8.1.x (요청: `notes/request.md`).
- Wagtail 하위 의존은 8.1.1이 요구하는 범위에 든다: django-modelcluster `>=6.5,<7`, django-taggit `>=5.0,<7`, django-treebeard `>=4.8,<6`, djangorestframework `>=3.18,<4`, django-filter `>=23.3`, Willow `>=1.11,<2`, modelsearch `>=1.3.2,<1.4`.
- 사용자가 쓰는 화면과 외부 연동 API는 올리기 전과 같다. DB의 페이지와 이미지는 그대로다.

## 유지할 기능

번호는 「기능 한 줄 → 테스트 → 테스트 출력의 한 줄」을 잇는 고리다. 사람은 기능 이름으로 읽는다. 절 번호는 `notes/keep.md`의 절이다(1 메뉴·공통, 2 블로그, 3 빵, 4 매장, 5 검색, 6 문의, 7 API, 8 데이터).

| 번호 | 절 | 유지할 기능 | 원본 출력으로 잡을 값 | 기대값 파일 |
|---|---|---|---|---|
| K1 | 1 | 위 메뉴: 홈과 메뉴 항목으로 모든 화면에 간다, 하위 항목 드롭다운, 현재 항목 표시 | 메뉴 항목 이름 · 링크 · 현재 항목 표시 | 없음 |
| K2 | 1 | 좁은 화면에서 ☰ 단추로 메뉴가 열린다 | 사람이 화면에서 확인(자동 테스트 없음) | 해당 없음 |
| K3 | 1 | 홈 구성: 첫 화면 버튼, 프로모션, 추천 구역 3곳(4 · 3 · 6개까지) | 구역별 제목 · 항목 수 · 링크 | 없음 |
| K4 | 1 | 공통: 브레드크럼, 푸터 문구와 SNS 링크 3개, 404 · 500 화면, `/sitemap.xml` | 각 화면의 글자 · 링크 | 없음 |
| K5 | 2 | 블로그 목록: 최신순, 항목(제목 · 소개 15단어 · 게시일 · 저자), 글이 없을 때 문구 | 글 순서(제목 목록) · 항목 글자 | 없음 |
| K6 | 2 | 블로그 태그: 태그 목록 이름순, 태그를 누르면 그 태그 글만, 없는 태그는 안내와 함께 목록으로 | 태그 목록 · 태그별 글 목록(순서 포함) · 안내 문구 | 없음 |
| K7 | 2 | 블로그 상세: 부제, 본문 블록 5종, 저자, 태그, 게시일 | 글마다 렌더링된 본문 · 저자 · 태그 | 없음 |
| K8 | 3 | 빵 목록: 최신 게시일순, 12개씩 페이지, 원산지 · 종류 | 페이지별 빵 순서 · 원산지 · 종류 | 없음 |
| K9 | 3 | 빵 상세: 원산지 · 종류 · 재료 · 이미지 | 빵마다 값 | 없음 |
| K10 | 4 | 매장 목록: 이름순, 주소, 지도 보기 링크 | 순서 · 주소 · 링크 | 없음 |
| K11 | 4 | 매장 상세: 영업시간 표(휴무일은 「Closed」), 주소, 지도 영역 | 요일별 표시 글자 | 없음 |
| K12 | 4 | 영업 상태 문구(영업 중 / 영업 종료) | 정해진 시각 몇 개에서의 문구 | 없음 |
| K13 | 5 | 검색 결과: 글 · 빵 · 매장이 나오고 종류 표시(Blog post: · Location: · Bread)와 검색 설명 | 검색어마다 결과 제목 · 종류 | 없음 |
| K14 | 5 | 검색 문구와 기록: 결과 없음 · 검색어 없음 문구, 검색 기록이 쌓인다, 비공개 페이지는 안 나온다 | 문구 · 기록 수 증가 | 없음 |
| K15 | 6 | 문의 양식: 질문 칸, 필수 표시(`*`) | 칸 이름 · 필수 여부 | 없음 |
| K16 | 6 | 문의 보내기: 감사 화면, 제출 저장(기존 1건 + 새 제출), 메일(콘솔 출력) | 감사 문구 · 제출 수 · 메일 내용 | 없음 |
| K17 | 7 | API `/api/v2/pages/`: 항목 이름과 값(목록 · 상세 · 필터) | 응답 JSON | 없음 |
| K18 | 7 | API `/api/v2/images/` · `/api/v2/documents/` | 응답 JSON | 없음 |
| K19 | 8 | 페이지 31개 · 이미지 37개, 페이지 트리 · slug · 주소 | 개수 · 트리 · 주소 목록 | 없음 |
| K20 | 8 | 태그 · 저자 · 원산지 · 종류 · 재료 · 영업시간 · 푸터 문구 데이터 | 테이블별 레코드 | 없음 |
| K21 | 8 | 이미지 원본 파일(`bakerydemo/media/`)과 화면의 이미지 | 파일 수 · 화면 표시 | 없음 |

원본 동작 그대로 지키는 것(버그처럼 보여도 고치지 않는다):
- 영업 중 판정은 시각만 본다. 「휴무」 체크는 판정에 쓰이지 않는다.
- 태그 화면의 글 순서는 지정이 없다. 원본이 내는 순서가 기준이다.
- 검색 결과 화면에는 페이지 이동 링크가 없다. 10개씩 나뉘는 것은 `?page=`로만 된다.
- 문의 화면은 제목 칸(`subject`)의 오류만 보여 준다.

## 완료 기준

「됐다」는 아래를 **모두 실행한 출력**으로 보이고 사람이 정한다. Claude는 출력과 「추측」을 보고하고 완료를 선언하지 않는다.

| 번호 | 확인 | 통과 조건 | 어떻게 |
|---|---|---|---|
| V1 | 판 번호 | Python 3.12.x · Django 6.0.x · Wagtail 8.1.x, 위 「목표」의 의존 범위 | `.\.venv\Scripts\python.exe --version`, `py -3.12 ..\setup\kituv.py pip list -p <환경>` |
| V2 | Django 점검 | 오류 없음, 새 deprecation 경고 없음 | `manage.py check`. 지금 원본의 경고는 `wagtailfontawesome`의 `pkg_resources` 1건이다(2026-12-09 확인) |
| V3 | 마이그레이션 | 올린 뒤 **새로** 감지되는 변경이 없다 | `manage.py makemigrations --check --dry-run`. 원본에서 이미 `blog/0004_alter_blogpagetag_tag` 1건이 감지된다(2026-12-09 확인). 이 1건을 어떻게 다룰지는 아직 정하지 않았다 — 사람이 정한다 |
| V4 | 테스트 | 「Ran N tests」에서 N이 1 이상이고, 유지할 기능 표의 번호마다(K2 제외) 테스트가 하나 이상이고, 실패 0 · 건너뜀 0 | `manage.py test`. 「Ran 0 tests / OK」는 통과가 아니다(지금 원본이 이렇다 — 2026-12-09 확인) |
| V5 | 데이터 | 복사본 DB에서 마이그레이션이 끝나고 페이지 31 · 이미지 37, 문의 제출 1건 이상, 검색 기록 3건 이상, 본문 내용이 같다 | 복사본 DB를 읽기 전용으로 조회 |
| V6 | API | 올리기 전 저장본과 올린 뒤 응답이 항목 이름과 값까지 같다 | `/api/v2/pages/` · `images/` · `documents/` 응답을 파일로 저장해 비교 |
| V7 | 화면 | K2(☰ 단추), 지도, 아이콘(푸터 · 브레드크럼), 주요 화면이 전과 같다 | 사람이 화면에서 확인 |

## 변경 범위

### 고칠 파일 (올리려면 바뀌는 것. 파일 경로와 줄은 `notes/gap.md` · `notes/problems.md`)

| 파일 | 무엇을 | 권한 |
|---|---|---|
| `requirements/base.txt` · `requirements/production.txt` | 판 범위, 옛 운영 의존 | 묻고 고친다(CLAUDE.md) |
| `runtime.txt` · `Dockerfile` | Python 3.12 | 그때마다 묻는다 |
| `bakerydemo/settings/base.py` · `production.py` | 앱 이름(`wagtail`), `modeladmin`, 저장소 설정, 엘라스틱서치 | 그때마다 묻는다 |
| `bakerydemo/base/blocks.py` · `base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` | `wagtail.core` import, 패널 클래스 | 그때마다 묻는다 |
| `bakerydemo/search/views.py` · `urls.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` | `wagtail.core` import, `Query` 이사 | 그때마다 묻는다 |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin` 대체 | 그때마다 묻는다 |
| 기존 마이그레이션(`base` 0001 · 0002, `blog` 0001 · 0003, `breads` 0001 · 0003, `locations` 0001 · 0003) | `wagtail.core` import 경로만. 동작은 바꾸지 않는다 | 그때마다 묻는다 |
| 새 마이그레이션 | 필요할 때만 | 그때마다 묻는다 |
| `bakerydemo/templates/includes/head.html` · `footer.html` · `tags/breadcrumbs.html` | `wagtailfontawesome`를 대체할 때만 | 그때마다 묻는다 |
| `notes/` · `harness/` | 기록 | `notes/`는 묻지 않고, `harness/`는 아직 규칙 없음 |

### 고치지 않을 파일

- `tests/expected/` — 기대값(CLAUDE.md)
- 기존 테스트 파일 — 테스트가 실패하면 고치지 않고 멈춘다(CLAUDE.md)
- `bakerydemodb` 원본과 `bakerydemo/media/` — 「DB의 페이지와 이미지가 그대로」(`notes/request.md`). 시험은 복사본에서 한다
- 사용자가 보는 글자 · 순서 · API 응답 항목 — `bakerydemo/templates/` 중 위에 적은 3개를 뺀 나머지, `bakerydemo/api.py`(import만 확인)
- `bakerydemo/static/` — Bootstrap · jQuery 정적 파일
- `bakerydemo/base/fixtures/` — 초기 데이터
- 커밋과 태그 — 사용자가 한다(CLAUDE.md)

### 아직 정하지 않은 것
- 원본 `.venv`를 고치지 않는다는 규칙과, 새 환경의 이름 · 자리
- 테스트 파일의 위치와 이름 규칙
- 원본 출력(기대값)을 누가 어떻게 얻어 `tests/expected/`에 두는지
- V3의 `blog/0004` 1건의 처리
