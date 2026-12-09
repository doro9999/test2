# Wagtail 8.1 · Django 6 · Python 3.12 업그레이드 — 막는 것과 깨질 수 있는 것

현재 설치는 Python 3.10.22, Django 4.0.10, Wagtail 2.16.3이다. 목표 판은 PyPI에서 Wagtail 8.1.1을 확인했다. 이 판의 휠을 임시 폴더에 내려받아 풀고 저장소 코드와 대조했다. 저장소 파일은 건드리지 않았다. 경로는 저장소 루트 기준이다.

## A. 올리기를 막는 것 (그대로는 시작도 안 됨)

| # | 막는 것 | 근거 (파일:줄) | 8.1.1에서 확인한 사실 | 영향 기능 |
|---|---|---|---|---|
| A1 | Python 버전이 낮다 | `runtime.txt:1` (3.10.2), `Dockerfile:1`, `Dockerfile:33` (3.9), 로컬 venv 3.10.22 | Wagtail 8.1.1은 Python 3.11 이상을 요구한다. 로컬에 3.12는 이미 깔려 있다. | 전체 |
| A2 | 의존 버전 고정이 목표와 정반대다 | `requirements/base.txt:1` (Django<4.1), `:3` (wagtail<2.17), `:4` (wagtailfontawesome<1.2), `:5` (debug-toolbar<4) | Wagtail 8.1.1은 Django 5.2 이상을 요구한다. | 전체 |
| A3 | `wagtail.core`가 없어졌다 | 앱 코드: `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60` | 8.1.1에 `wagtail/core` 폴더가 없고 앱 이름이 `wagtail`이다. DB 앱 라벨 `wagtailcore`는 그대로다. | 전체 |
| A4 | 기존 마이그레이션도 `wagtail.core`를 부른다 | `base/migrations/0001_initial.py:8-9`, `:58`(StreamField 정의), 같은 꼴로 `base/0002`, `blog/0001·0003`, `breads/0001·0003`, `locations/0001·0003` | 위와 같다. 이 파일들을 고치지 않으면 `migrate`가 import 오류로 멈춘다. | 데이터 보존 |
| A5 | 패널 클래스가 없어졌다 | `StreamFieldPanel`, `ImageChooserPanel`, `PageChooserPanel`, `wagtail.admin.edit_handlers`, `wagtail.images.edit_handlers`: `base/models.py:8-19`, `blog/models.py:13,16`, `breads/models.py:7-14`, `locations/models.py:10,13` 및 각 `content_panels` | 8.1.1의 `admin/panels`에서 `StreamFieldPanel`과 `ImageChooserPanel`을 찾지 못했다. `FieldPanel`로 대체해야 한다. | 모델 정의가 안 떠서 전체 |
| A6 | `modeladmin`이 Wagtail 본체에서 빠졌다 | `settings/base.py:57`, `base/wagtail_hooks.py:1`, `:24-72` | 8.1.1의 `contrib` 폴더에 `modeladmin`이 없다. 별도 패키지 `wagtail-modeladmin 2.5.0`이 있고, 스니펫 방식으로 바꾸는 길도 있다. | 앱이 안 뜬다. 관리자에서 빵 원산지·종류·재료, 저자(People), 푸터 문구를 편집하는 메뉴가 사라진다. |
| A7 | `wagtailfontawesome`가 최신판(1.2.1)인데도 옛 코드를 부른다 | 사용처: `templates/includes/head.html:30-31`, `templates/includes/footer.html:8-30`, `templates/tags/breadcrumbs.html` | 이 패키지의 `blocks.py:1`이 `wagtail.core.blocks`를, `wagtail_hooks.py:2`가 `pkg_resources`를 import한다. Wagtail이 `wagtail_hooks.py`를 자동으로 읽으므로, `pkg_resources`가 없으면 시작 때 멈출 수 있다. | 모든 화면의 아이콘과 CSS, 푸터 |
| A8 | 검색 기록 모델이 이사했다 | `search/views.py:6`(`wagtail.search.models.Query`), `:38`, `:41` | 8.1.1의 `wagtail/search/models.py`에는 `IndexEntry`만 있다. `Query`는 `wagtail/contrib/search_promotions/models.py:12`에 있다. | 검색 화면 전체 (import 오류) |
| A9 | `settings`의 옛 저장소 설정이 Django 6에서 없어졌다 | `settings/production.py:92` (`STATICFILES_STORAGE`), `:101`, `:110` (`DEFAULT_FILE_STORAGE`) | `STORAGES` 설정으로 바꿔야 한다. | 운영 환경의 정적 파일과 이미지 저장 |
| A10 | 운영용 검색엔진 설정이 대상이 없다 | `settings/production.py:50-60` (`elasticsearch5`, `RequestsHttpConnection`), `requirements/production.txt:2` (`elasticsearch==5.5.3`) | 8.1.1의 검색 백엔드는 `elasticsearch7·8·9`, `opensearch2·3`뿐이다. | 운영에서 엘라스틱서치를 켜는 경우의 검색. 로컬은 DB 검색(`settings/base.py:179-185`)이라 영향 없다. |

## B. 올리면 깨질 수 있는 기능 (시작은 되지만 결과가 달라질 위험)

| # | 위험 | 근거 (파일:줄) | 내용 | 영향 기능 |
|---|---|---|---|---|
| B1 | 본문(StreamField) 저장 방식이 바뀐다. 가장 큰 데이터 위험이다. | 정의 `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 마이그레이션 `base/migrations/0001_initial.py:58,72,87` | 8.1.1의 `StreamField`는 `use_json_field`를 "무시하되 옛 마이그레이션 호환용으로만 남김"(`fields.py:118`)이라고 적고 있다. 저장소에는 텍스트에서 JSON으로 바꾸는 마이그레이션이 하나도 없다. 실데이터가 든 `bakerydemodb`(SQLite, 약 1.2MB)에서 2.16이 한 번에 8.1.1로 올라갈 수 있는지는 코드만으로 확정하지 못한다. Wagtail은 보통 중간 버전을 거치게 안내한다. | 모든 페이지 본문, 홈, 블로그, 빵, 매장, 문의, 데이터 보존 |
| B2 | 검색 색인이 바뀌었다 | `search/views.py:21-41`, `settings/base.py:179-185` | 8.1.1의 검색은 `modelsearch` 패키지 기반이고 색인 테이블이 `IndexEntry`다. `wagtail/search/index.py`는 `modelsearch.index`를 그대로 가져다 쓴다. 옛 색인이 쓰이지 못해 `update_index`로 다시 만들어야 결과가 나올 가능성이 있다. 세 모델을 따로 검색해 합치는 `search/views.py:26-32`도 같은 방식으로 도는지 확인이 필요하다. | 검색 (글, 빵, 매장) |
| B3 | 문의 양식 | `base/models.py:330-367` (`AbstractEmailForm`, `AbstractFormField`) | 8.1.1에도 `AbstractEmailForm`이 있다. 이 부분은 import만 점검하면 된다. 다만 제출 데이터 테이블과 메일 발송은 마이그레이션 뒤 실제 제출로 확인해야 한다. | 문의 감사 화면, 저장된 제출 내역 |
| B4 | 새 Wagtail이 요구하는 마이그레이션이 대량으로 생긴다 | Wagtail 마이그레이션 101개 (`wagtail/migrations`). `.travis.yml:24`는 `makemigrations --check`를 쓴다 | 업그레이드마다 앱 모델 상태 변화가 생긴다. 기존 데이터를 지우지 않는 변경인지 복사본 DB에서 확인해야 한다. | 데이터 보존 |
| B5 | 옛 운영 의존 패키지가 Python 3.12 · Django 6과 맞는지 모른다 | `requirements/production.txt:4-14` (`dj-database-url 0.4.1`, `whitenoise<5.1`, `boto3 1.9.189`, `botocore<1.13`, `google-cloud-storage 1.20.0`, `django-storages<1.9`, `psycopg2<3`, `uwsgi<2.1`, `django-redis 5.2.0`, `django_cache_url 2.0.0`) | 설치해 보지 않아 미검증이다. 이 파일들은 Django 4.0이던 시절 버전이라 대부분 올려야 할 가능성이 높다. | 운영 배포 전체 (로컬 실행에는 영향 적음) |
| B6 | 디버그 툴바가 모든 환경에서 불려 온다 | `urls.py:5,24`, `settings/base.py:66,78` | 툴바 9.0.0은 Python 3.10 이상이다. 버전만 올리면 되지만, 지금 `<4` 고정은 Django 6과 맞지 않는다. | 서버 시작 |
| B7 | `django-dotenv`와 `USE_L10N` | `manage.py:5,9`, `wsgi.py:12,16`, `settings/base.py:152` | `django-dotenv` 1.4.2가 있어 대체로 안전하다. `USE_L10N`은 Django 5.0에서 설정 자체가 없어졌고 켜져 있는 것이 기본 동작이다. 지워도 날짜와 시각 표기는 같은 것으로 보인다. 확인 정도만 필요하다. | 낮음 |

## C. 확인했더니 안전한 것
- 템플릿이 쓰는 `self`: 8.1.1 `models/pages.py:1334`에서 `page`와 함께 여전히 넘겨 준다. 해당 템플릿은 `templates/base.html:7`, `includes/head.html:16-19`, `includes/header.html:12`다.
- 외부 연동 API의 import: `api.py:1-3`이 쓰는 `WagtailAPIRouter`, `PagesAPIViewSet`, `ImagesAPIViewSet`, `DocumentsAPIViewSet`은 8.1.1에도 있다(`api/v2/router.py`, `api/v2/views.py:467`, `images/api/v2/views.py`, `documents/api/v2/views.py`). 응답 항목의 이름과 값이 같은지는 실제로 호출해 비교해야 한다.
- `sitemap` 뷰(`urls.py:8,22`), `RoutablePageMixin`(블로그 태그 주소), `embeds.blocks`(`base/blocks.py`)도 8.1.1에 있다.

## 순서 제안
1. 먼저 DB 복사본으로 B1과 B2를 시험한다. `request.md`의 "DB의 페이지와 이미지가 그대로"를 가장 크게 위협한다.
2. 그다음 A3 → A5 → A8 → A6 → A7 순서로 올린다.
3. 마지막에 B5와 A9, A10을 정리한다.

코드를 읽고 휠 내용을 확인한 것이라 실제 실행 결과는 아니다.
