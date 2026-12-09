# 문제 기록 (초안) — Wagtail 8.1 · Django 6 · Python 3.12

`notes/gap.md`의 차이 분석을 문제로 묶은 초안이다. 무엇을 올릴지는 고르는 사람이 정한다.
- 올린 것: 올리기를 막는 줄(gap.md A1~A10, B6)과 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄(B1~B4, C의 API 비교)
- 뺀 것은 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 목표 판: Python 3.12.x, Django 6.0.x, Wagtail 8.1.x (요청: `notes/request.md`)
- 명령은 프로젝트 루트(`bakerydemo`)에서 PowerShell로 실행한다.
- `keep N`은 `notes/keep.md`의 절 번호다. 1 메뉴·공통, 2 블로그, 3 빵, 4 매장, 5 검색, 6 문의, 7 API, 8 데이터다.

## 공통 전제 (문제는 아님)
문제 9, 10, 11, 12의 완료는 "올리기 전과 같다"로 판정한다. 그래서 고치기 전에 기준값이 있어야 한다.
- `bakerydemodb` 복사본
- `/api/v2/pages/`, `/api/v2/images/`, `/api/v2/documents/` 응답 저장본
- 검색어 3~5개의 결과 제목 기록
- 페이지 31개, 이미지 37개, 문의 제출 1건, 검색 기록 3건이라는 숫자 (현재 `bakerydemodb`를 읽기 전용으로 조회한 값)

## 얽힘 한눈에 보기
- 1과 2는 함께 푼다. 3.12 환경이 있어야 새 패키지를 설치할 수 있다.
- 3과 4는 함께 푼다. 둘 다 모델 import 단계라 하나만 고치면 `check`가 계속 실패한다.
- 3, 4, 5는 모두 풀려야 서버가 뜨고, 6, 7이 화면에서 확인된다.
- 9는 3, 4가 풀린 뒤에야 시험할 수 있고, 10, 11은 9의 결과 위에서 확인한다.
- 12는 2와 9가 풀려야 의미가 있다.

---

## 문제 1. Python이 3.10이다
- **무엇이 막나**: Wagtail 8.1.1은 Python 3.11 이상을, Django 6.0은 3.12~3.14를 요구한다. 지금 환경에서는 새 패키지를 설치할 수 없다.
- **근거**: gap.md A1. `runtime.txt:1`(3.10.2), `Dockerfile:1`, `Dockerfile:33`(3.9), venv 3.10.22.
- **완료 상태**: `.venv`의 Python이 3.12.x이고, `runtime.txt`와 `Dockerfile`이 3.12를 가리킨다.
- **확인 방법**: `.\.venv\Scripts\python.exe --version`이 `Python 3.12.x`다. `Select-String runtime.txt,Dockerfile -Pattern "python"`에 3.12가 나온다.
- **얽힘**: 문제 2와 함께 푼다.

## 문제 2. 패키지 고정이 옛 판이고 디버그 툴바가 걸려 있다
- **무엇이 막나**: Django 4.0.10, Wagtail 2.16.3과 그 하위 패키지가 8.1.1의 요구 범위 밖이다. 디버그 툴바는 `<4`로 묶였는데 코드가 무조건 불러서, 없거나 판이 안 맞으면 서버가 안 뜬다. 전체 기능(keep 1~8)이 대상이다.
- **근거**: gap.md A2·B6. `requirements/base.txt:1`(Django `>=4.0,<4.1`), `:3`(wagtail `>=2.16,<2.17`), `:4`, `:5`(debug-toolbar `<4`), `urls.py:5,24`, `settings/base.py:66,78`.
- **완료 상태**: 설치판이 Django 6.0.x, Wagtail 8.1.x, django-debug-toolbar 9.x이고, `requirements/base.txt`가 같은 범위를 가리킨다.
- **확인 방법**: `py -3.12 ..\setup\kituv.py pip list -p .venv`에서 판을 대조한다. `.\.venv\Scripts\python.exe manage.py runserver 8040`이 오류 없이 뜬다.
- **얽힘**: 문제 1과 함께 푼다.

## 문제 3. `wagtail.core`가 없어졌다 (코드와 옛 마이그레이션)
- **무엇이 막나**: Wagtail 8.1.1에 `wagtail/core`가 없다. 코드와 옛 마이그레이션이 모두 이 경로를 불러 `check`와 `migrate`가 import 오류로 멈춘다. 전체 기능이 대상이다.
- **근거**: gap.md A3·A4.
  - 코드: `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`
  - 마이그레이션: `base/migrations/0001_initial.py:8-9,58`, `base/0002`, `blog/0001·0003`, `breads/0001·0003`, `locations/0001·0003`
- **완료 상태**: 코드와 마이그레이션 어디에도 `wagtail.core`가 없다. `INSTALLED_APPS`의 앱 이름은 `wagtail`이고, DB 앱 라벨 `wagtailcore`는 그대로다.
- **확인 방법**: `Select-String -Path bakerydemo\*.py,bakerydemo\*\*.py,bakerydemo\*\*\*.py -Pattern "wagtail\.core"`가 0건이다. `.\.venv\Scripts\python.exe manage.py check`가 import 오류 없이 끝난다.
- **얽힘**: 문제 4와 함께 푼다. 마이그레이션 수정은 문제 9의 DB 보존과도 맞물린다.

## 문제 4. 패널 클래스가 없어졌다
- **무엇이 막나**: `StreamFieldPanel`, `ImageChooserPanel`, `PageChooserPanel`과 `edit_handlers`가 8.1에 없다. 모델 정의가 안 떠서 앱이 시작하지 못한다. 전체 기능이 대상이다.
- **근거**: gap.md A5. `base/models.py:8-19`, `blog/models.py:13,16`, `breads/models.py:7-14`, `locations/models.py:10,13` 및 각 `content_panels`.
- **완료 상태**: 위 이름이 코드에 없고, 관리자의 모든 페이지 편집 화면이 열린다.
- **확인 방법**: `Select-String -Path bakerydemo\*\models.py -Pattern "StreamFieldPanel|ImageChooserPanel|PageChooserPanel|edit_handlers"`가 0건이다. `/admin/`에서 홈, 블로그 글, 빵, 매장, 문의 페이지의 편집 화면이 열린다.
- **얽힘**: 문제 3과 함께 푼다.

## 문제 5. `modeladmin`이 Wagtail 본체에서 빠졌다
- **무엇이 막나**: 앱이 못 뜬다. 대체하지 않으면 관리자에서 빵 원산지·종류·재료, 저자(People), 푸터 문구를 편집할 메뉴가 사라진다. 이 데이터가 keep 1(푸터), 2(저자), 3(원산지·종류)에 쓰인다.
- **근거**: gap.md A6. `settings/base.py:57`, `base/wagtail_hooks.py:1`, `base/wagtail_hooks.py:24-72`.
- **완료 상태**: 서버가 뜨고, 관리자 메뉴에 "Bread Categories", "Bakery Misc"(People, Footer text)가 있다. 푸터 문구를 고치면 사이트 아래에 반영된다. 대체 방식(별도 패키지 `wagtail-modeladmin` 또는 스니펫)은 고르는 사람이 정한다.
- **확인 방법**: `manage.py check`에 `ImproperlyConfigured`가 없다. `/admin/` 왼쪽 메뉴에 두 그룹이 보인다. 푸터 문구를 바꿔 저장하고 `/` 아래쪽에 반영되는지 본다.
- **얽힘**: 문제 2, 3, 4가 풀려야 시험할 수 있다.

## 문제 6. `wagtailfontawesome`가 새 Wagtail과 안 맞는다
- **무엇이 막나**: 최신판 1.2.1(2020-01-20)이 `wagtail.core.blocks`와 `pkg_resources`를 부른다. 모든 화면의 head가 이 패키지의 템플릿 태그를 부르므로, 안 되면 모든 화면이 오류가 난다. 푸터와 브레드크럼의 아이콘도 이 CSS에 달려 있다 (keep 1).
- **근거**: gap.md A7. `templates/includes/head.html:30-31`, `templates/includes/footer.html:8-30`, `templates/tags/breadcrumbs.html`. 패키지: `blocks.py:1`, `wagtail_hooks.py:2`.
- **완료 상태**: 모든 화면이 500 없이 열리고, 푸터의 SNS 아이콘 3개와 하위 페이지의 브레드크럼 집 아이콘이 보인다. 이 패키지를 대체했다면 설치판 목록에서도 사라져 있다.
- **확인 방법**: `/`, 블로그 글 하나, 빵 하나를 열어 푸터 아이콘을 본다. 하위 페이지에서 브레드크럼 집 아이콘을 본다. `/admin/`이 열린다.
- **얽힘**: 문제 2, 3이 풀려야 시험할 수 있다.

## 문제 7. 검색 기록 모델(`Query`)이 이사했다
- **무엇이 막나**: `wagtail.search.models.Query`가 8.1.1에 없다(`wagtail.contrib.search_promotions.models`로 이동). 검색 화면이 import 오류로 열리지 않는다 (keep 5).
- **근거**: gap.md A8. `search/views.py:6`, `:38`, `:41`. (`settings/base.py:44`에 `search_promotions` 앱은 이미 있다.)
- **완료 상태**: `/search/?q=…`가 오류 없이 열리고, 검색할 때마다 검색 기록이 쌓인다.
- **확인 방법**: `/search/?q=zzz테스트`가 "No results found"로 열린다. 검색 전후로 `py -3.12 -I -c "import sqlite3;c=sqlite3.connect('file:bakerydemodb?mode=ro',uri=True);print(c.execute('select count(*) from wagtailsearch_query').fetchone())"`의 값이 1 늘어난다. 테이블 이름이 바뀌었으면 이 명령이 실패하므로, 그때는 새 테이블 이름으로 바꿔 센다.
- **얽힘**: 문제 3이 풀려야 시험할 수 있다. 결과 내용은 문제 10에서 본다.

## 문제 8. 운영 전용 설정이 옛 방식이다
- **무엇이 막나**: 운영 설정이 Django 5.1에서 없어진 저장소 설정과 Wagtail 6.0에서 사라진 엘라스틱서치 5 백엔드를 쓴다. 운영 배포에서만 깨지고 로컬 개발에는 영향이 없다 (keep 1, 3의 정적 파일과 이미지, keep 5의 운영 검색).
- **근거**: gap.md A9·A10. `settings/production.py:92,101,110`(`STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE`), `settings/production.py:50-60`(`elasticsearch5`), `requirements/production.txt:2`(`elasticsearch==5.5.3`).
- **완료 상태**: 운영 설정에 위 이름이 없고(`STORAGES`로 대체), 운영 설정으로 `collectstatic`이 끝난다. 엘라스틱서치를 계속 쓴다면 지원되는 백엔드(es7·8·9 등)로 검색이 된다.
- **확인 방법**: `Select-String bakerydemo\settings\production.py -Pattern "STATICFILES_STORAGE|DEFAULT_FILE_STORAGE|elasticsearch5"`가 0건이다. 운영 환경에서 `manage.py collectstatic --noinput`이 끝난다. 엘라스틱서치를 쓴다면 `ELASTICSEARCH_ENDPOINT`를 넣고 `/search/?q=bread`가 결과를 준다.
- **얽힘**: 없음. 다른 문제와 따로 풀 수 있다. 운영 환경이 없으면 보류할 수 있다.

## 문제 9. 본문(StreamField)과 DB가 한 번에 안 옮겨질 수 있다
- **무엇이 깨질 수 있나**: 본문 열이 지금 text 타입의 JSON 문자열이고, 새 Wagtail은 JSON 방식이며 저장소에는 변환 마이그레이션이 없다. 공식 문서는 릴리스를 하나씩 거치라고 권한다. 실패하면 블로그(keep 2), 빵(3), 매장(4), 문의(6)의 본문이 깨지거나 DB의 페이지와 이미지가 바뀔 수 있다(8).
- **근거**: gap.md B1·B4. 정의 `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 마이그레이션 `base/migrations/0001_initial.py:58,72,87`. `.travis.yml:24`는 `makemigrations --check`를 쓴다.
- **완료 상태**: 복사본 DB에서 마이그레이션이 끝나고, 페이지 31개와 이미지 37개가 그대로이며, 미적용 마이그레이션이 없다. 블로그 6, 빵 11, 매장 6, 홈, 소개, 문의, 갤러리 페이지가 전처럼 보인다.
- **확인 방법**: 복사본 DB에서 `manage.py migrate`가 오류 없이 끝난다. `manage.py showmigrations`에 `[ ]`이 없다. `manage.py makemigrations --check --dry-run`이 "No changes detected"다. `select count(*) from wagtailcore_page`가 31, `wagtailimages_image`가 37이다. 블로그 글 6개, 빵 1개, 매장 1개, 홈, 소개, 문의 페이지를 열어 본문을 전과 비교한다.
- **얽힘**: 문제 3, 4(마이그레이션과 모델 정의)와 함께 푼다. 문제 10, 11, 12의 확인이 이 결과 위에서 이뤄진다.

## 문제 10. 검색 색인과 결과가 달라질 수 있다
- **무엇이 깨질 수 있나**: 8.1.1은 색인을 `modelsearch` 기반으로 옮겼다. 옛 색인이 쓰이지 못하면 블로그 글, 빵, 매장 검색이 비거나 달라진다 (keep 5).
- **근거**: gap.md B2. `search/views.py:21-41`. 현재 DB에 `wagtailsearch_indexentry`와 fts 테이블이 이미 있다.
- **완료 상태**: 공통 전제에서 적어 둔 검색어 3~5개의 결과 제목이 올리기 전과 같고, 블로그, 빵, 매장 세 종류가 모두 나온다.
- **확인 방법**: `.\.venv\Scripts\python.exe manage.py update_index`를 돌린 뒤, 적어 둔 검색어를 `/search/?q=…`에 넣어 결과 제목을 전과 비교한다.
- **얽힘**: 문제 7(`Query` 이사)과 문제 9(본문 이전)가 풀린 뒤에 확인한다.

## 문제 11. 문의 양식과 제출 데이터가 깨질 수 있다
- **무엇이 깨질 수 있나**: 문의 감사 화면, 제출 저장, 이메일 발송이 새 판에서도 되는지 모른다. 지금 DB에 제출 1건이 있다 (keep 6).
- **근거**: gap.md B3. `base/models.py:330-367`. 개발 설정은 메일을 콘솔로 찍는다(`settings/dev.py:5`).
- **완료 상태**: 문의를 보내면 감사 화면이 뜨고, 관리자의 폼 제출 목록에 새 제출이 쌓이고, 이전의 1건도 남아 있고, 터미널에 메일 내용이 찍힌다.
- **확인 방법**: 문의 페이지에서 양식을 보낸다. `/admin/`의 폼 제출 목록에서 새 제출과 이전 1건을 본다. 서버 터미널에 메일이 출력됐는지 본다.
- **얽힘**: 문제 4(문의 모델의 패널)와 문제 9(본문과 제출 테이블 이전)가 풀린 뒤에 확인한다.

## 문제 12. 외부 연동 API 응답이 달라질 수 있다
- **무엇이 깨질 수 있나**: `/api/v2/pages/`의 항목 이름과 값이 달라질 수 있다 (keep 7). gap.md는 이 줄을 "안전" 목록에 두고 "응답은 실제로 호출해 비교해야 한다"고만 적었다. 막는 줄이 아니라 기능을 깨뜨릴 수 있는 줄로 분류해 올렸다. 이 분류가 맞지 않으면 빼도 된다.
- **근거**: gap.md C 둘째 항목. `api.py:13-15`(pages, images, documents 세 엔드포인트). 이 프로젝트에는 `api_fields`가 없어 기본 필드만 노출된다.
- **완료 상태**: 올리기 전과 올린 뒤의 응답(pages, images, documents)이 항목 이름과 값까지 같다.
- **확인 방법**:
  - 올리기 전: `Invoke-WebRequest "http://127.0.0.1:8040/api/v2/pages/?limit=100" -UseBasicParsing | Select-Object -ExpandProperty Content | Out-File notes\api-before.json`
  - 올린 뒤 같은 명령으로 `notes\api-after.json`을 만든다.
  - `Compare-Object (Get-Content notes\api-before.json) (Get-Content notes\api-after.json)`에 차이가 없다.
  - `/images/`와 `/documents/`도 같은 방식으로 한다.
- **얽힘**: 문제 2와 문제 9가 풀린 뒤에 의미가 있다.

---

## 올리지 않은 줄
| gap.md 줄 | 이유 (한 줄) |
|---|---|
| B5 운영 의존 패키지(`dj-database-url`, `whitenoise`, `boto3` 등) | 실제로 막히는지 설치해 보지 않은 미검증이고, 유지할 기능을 직접 깨지 않는 운영 배포 문제다. |
| B7 `django-dotenv`, `USE_L10N` | 영향이 낮음으로 적혀 있고 확인 정도면 되는 항목이다. |
| C 첫째 항목 (`self` 컨텍스트 변수) | 8.1.1이 계속 넘겨 주는 것을 확인한 "안전" 줄이다. |
| C 셋째 항목 (`sitemap`, `RoutablePageMixin`, `embeds.blocks`) | 8.1.1에 있는 것을 확인한 "안전" 줄이다. |
| C 둘째 항목 중 import 부분 | import가 8.1.1에 있는 것을 확인한 안전 부분이다. 응답 비교 부분만 문제 12로 올렸다. |
| 「순서 제안」 | 문제가 아니라 작업 순서 안내다. 위의 "얽힘"이 대신한다. |
| gap.md에 없는 점검 줄 (`truncatewords` 출력 차이, 영업 중 판정이 휴무 체크를 안 봄, 검색 결과의 페이지 이동 링크 없음, 문의 필드 오류 표시 등) | 막는 줄도 gap.md의 줄도 아니라서 이 초안에는 넣지 않았다. 필요하면 별도로 올릴 수 있다. |
