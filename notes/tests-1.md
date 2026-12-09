# 기능 보존 테스트 대응표 (keep.md 한 줄 = 테스트 하나)

- 지키는 것은 「옳은 동작」이 아니라 「원본(태그 `legacy-start` + 원본 `.venv`)이 지금 내는 동작」이다. 원본의 버그는 지키되 표시를 달았다.
- 기대값 = 원본에서 한 번 캡처한 값. 지금은 `tests/_captured/` 에 있고, 사람이 `tests/expected/` 로 옮긴다(`.claude/settings.json` 이 내가 거기에 쓰는 것을 막는다).
- 테스트 DB = 원본 서버와 같은 예제 데이터(`bakerydemo/base/fixtures/bakerydemo.json`) + 표의 「더한 것」. 시각은 `is_open()` 이 쓰는 `datetime.now()` 를 고정한다.
- 확인은 화면에 보이는 글 · 순서 · 링크 · 응답 값으로 한다. 태그 구조 · class · 이미지 파일 이름은 보지 않는다(1.4 는 ☰ 단추의 동작 속성과 정적 JS · CSS 의 내용 해시를 본다).

| 번호 | keep.md 줄 | 테스트 (파일) | 예제 데이터에 더한 것 | 원본 버그 · 사실 표시 |
|---|---|---|---|---|
| 1.1 | 로고(`/`)를 누르면 홈으로 간다. | `test_1_1_logo_goes_home` (test_1_common.py) | — | — |
| 1.2 | 위 메뉴(`top_menu`)가 사이트 루트 바로 아래 페이지 중 메뉴 표시로 설정된 것을 보여 준다. 현재 페이지는 `active`로 표시된다. | `test_1_2_top_menu_and_active` (test_1_common.py) | 갤러리 메뉴 끔 · 빵 1개 메뉴 표시 | — |
| 1.3 | 하위 페이지가 있는 메뉴 항목은 드롭다운(`has-submenu`)으로 열리고, 항목마다 올바른 링크가 걸려 있다. | `test_1_3_dropdown_submenu` (test_1_common.py) | 빵 2개 · 블로그 글 1개를 메뉴 표시로 | — |
| 1.4 | 좁은 화면에서 ☰ 단추(`navbar-toggle`)를 누르면 `#main-navigation`이 열리고 닫힌다. (Bootstrap 3 + jQuery 1.12 기반, 정적 JS를 건드리지 않았는지 확인) | `test_1_4_hamburger_button` (test_1_common.py) | — | — |
| 1.5 | 메뉴로 모든 화면에 갈 수 있다: 홈, 블로그, 빵, 매장, 문의, 일반 페이지, 갤러리. | `test_1_5_menu_reaches_all_screens` (test_1_common.py) | — | — |
| 1.6 | 브레드크럼과 푸터 문구가 나온다 (`breadcrumbs`, `get_footer_text`). | `test_1_6_breadcrumbs_and_footer` (test_1_common.py) | — | — |
| 1.7 | 존재하지 않는 주소는 404 화면, 서버 오류는 500 화면이 뜬다. | `test_1_7_404_and_500_screens` (test_1_common.py) | 좌표가 깨진 매장 1곳(500 화면용) | — |
| 1.8 | `/sitemap.xml`이 열린다. | `test_1_8_sitemap` (test_1_common.py) | — | — |
| 1.9 | 홈에 추천 빵 · 매장 · 블로그 글이 보인다 (홈 템플릿의 `children()`). | `test_1_9_home_featured_sections` (test_1_common.py) | 블로그 글 1개 더(7개 → 6개 상한) | — |
| 2.1 | 블로그 목록은 `-date_published`(최신순)로 정렬된다. 업그레이드 전후 글 순서가 같아야 한다. | `test_2_1_list_newest_first` (test_2_blog.py) | 아주 옛 글 · 아주 새 글 · 게시일 없는 글 | 목록과 태그 화면의 게시일 표기가 다르다(목록 "March 21, 2019" · 태그 화면 "Jan. 12, 2019") — 원본 그대로 |
| 2.2 | 목록 위에 태그 목록(`get_child_tags`)이 나온다. | `test_2_2_tag_list_above` (test_2_blog.py) | 글에 안 붙은 태그 · 새 태그 "Apple" | — |
| 2.3 | 태그를 누르면 `<블로그주소>/tags/<slug>/`로 가서 그 태그가 달린 글만 남고 "Viewing all blog posts by …" 문구가 나온다. | `test_2_3_tag_click_filters` (test_2_blog.py) | — | 태그 화면에는 태그 목록이 안 나온다(템플릿에 `page`가 안 넘어간다) — 원본 그대로 |
| 2.4 | 없는 태그 주소는 안내 메시지("There are no blog posts tagged with …")와 함께 블로그 목록으로 리다이렉트된다. | `test_2_4_unknown_tag_redirects` (test_2_blog.py) | — | — |
| 2.5 | `/tags/` 주소도 목록으로 돌아간다. | `test_2_5_tags_root_goes_to_list` (test_2_blog.py) | — | — |
| 2.6 | 글 상세에 본문(StreamField: 제목·문단·이미지·인용·임베드), 저자, 태그, 게시일이 보인다. | `test_2_6_post_detail` (test_2_blog.py) | 제목·문단·이미지·인용·임베드를 모두 가진 글(임베드는 가짜 찾기로 네트워크 없이) | — |
| 2.7 | 주의: 태그 필터 화면(`get_posts`)에는 정렬 지정이 없다. 현재 순서를 먼저 기록해 두고 같게 유지한다. 임의로 바꾸지 않는다. | `test_2_7_tag_view_order` (test_2_blog.py) | 같은 태그에 게시일이 다른 글 2개 | 정렬 지정이 없어 DB가 내는 순서가 기준이다(원본 그대로 기록) — 올린 뒤 순서가 달라지면 여기서 드러난다 |
| 3.1 | 빵 목록이 12개씩 페이지로 나뉘고 `?page=` 이동이 된다. 숫자가 아니거나 범위를 벗어난 값은 첫/마지막 페이지로 처리된다. | `test_3_1_list_pages_of_12` (test_3_breads.py) | 빵 3개 더(14개 → 12 + 2) | — |
| 3.2 | 빵 목록과 빵 상세 모두 빵마다 원산지(Origin)와 종류(Type)가 보인다. | `test_3_2_origin_and_type` (test_3_breads.py) | — | — |
| 3.3 | 빵 상세에 재료와 이미지가 보인다. | `test_3_3_detail_ingredients_and_image` (test_3_breads.py) | — | — |
| 4.1 | 매장 목록과 상세가 열린다. | `test_4_1_list_and_detail_open` (test_4_locations.py) | — | — |
| 4.2 | 영업시간(요일별 시작·종료 시각)이 표로 나온다. | `test_4_2_hours_table` (test_4_locations.py) | 영업시간 없는 매장 1곳 | — |
| 4.3 | 영업 상태 문구가 맞게 나온다. 영업 중이면 "This location is currently open", 아니면 "Sorry, this location is currently closed". | `test_4_3_status_text` (test_4_locations.py) | 시각 고정 7개 | — |
| 4.4 | 주의: `is_open`은 `datetime.now()`(시간대 없는 시각)와 요일 약어 `strftime('%a').upper()`에 의존한다. Django 6의 시간대 처리와 로케일이 바뀌어도 판정이 같아야 한다. 정해진 시각 몇 개로 영업 중 · 영업 종료를 모두 확인한다. | `test_4_4_is_open_fixed_times` (test_4_locations.py) | 시각 고정 13개 × 매장 6곳 | [원본 버그] 요일을 strftime("%a").upper()로 만들어 화요일 "TUE" · 목요일 "THU" 가 되는데, 저장된 값은 "TUES" · "THUR" 이라 화 · 목에는 언제나 영업 종료다; [원본 버그] 「Closed?」 체크는 판정에 쓰이지 않고 시각만 본다 |
| 4.5 | 주소와 지도(위도·경도) 영역이 나온다. | `test_4_5_address_and_map` (test_4_locations.py) | — | — |
| 5.1 | 헤더 검색창에서 `/search?q=…`로 간다. | `test_5_1_header_search_box` (test_5_search.py) | — | — |
| 5.2 | 검색어에 맞는 블로그 글 · 빵 · 매장이 결과에 나온다 (현재 DB 검색 백엔드, 세 모델을 따로 찾아 합침). | `test_5_2_results_blog_bread_location` (test_5_search.py) | — | 종류 표시는 블로그 글 · 매장 말고는 전부 "Bread"로 나온다(원본 그대로); 결과 순서는 점수가 아니라 페이지 트리 순서다(원본 그대로) |
| 5.3 | 결과는 10개씩 페이지로 나뉘고 잘못된 `page` 값은 안전하게 처리된다. | `test_5_3_pagination_10_per_page` (test_5_search.py) | 빵 12개 더(검색 결과 12개 → 10 + 2) | 결과 화면에 페이지 이동 링크가 없다. `?page=`를 직접 써야 한다(원본 그대로) |
| 5.4 | 검색어가 없으면 빈 결과가 나온다. | `test_5_4_empty_query` (test_5_search.py) | — | — |
| 5.5 | 검색어가 검색 기록(`Query`)에 쌓인다. | `test_5_5_query_recorded` (test_5_search.py) | — | — |
| 5.6 | 비공개(`live`가 아닌) 페이지는 결과에 나오지 않는다. | `test_5_6_unpublished_hidden` (test_5_search.py) | 블로그 글 · 매장 · 빵 하나씩 비공개로 | — |
| 6.1 | 문의 페이지(`FormPage`)에 정해진 입력 칸이 나온다. | `test_6_1_form_fields` (test_6_form.py) | — | — |
| 6.2 | 필수 칸을 비우면 오류가 나온다. | `test_6_2_required_errors` (test_6_form.py) | — | 템플릿이 제목(`subject`) 칸의 오류만 그려서, 이름 · 이메일 · 본문이 틀려도 화면에는 오류 글이 안 나온다 |
| 6.3 | 문의를 보내면 감사 화면(`form_page_landing`)이 뜨고 `thank_you_text`가 보인다. | `test_6_3_thank_you_screen` (test_6_form.py) | — | — |
| 6.4 | 제출 내용이 저장된다 (관리자의 폼 제출 목록). | `test_6_4_submission_saved` (test_6_form.py) | — | — |
| 6.5 | 이메일 발송 설정이 있으면 메일도 나간다. | `test_6_5_email_sent` (test_6_form.py) | 받는 주소를 비운 경우 | — |
| 6.6 | CSRF 토큰이 정상 동작한다. | `test_6_6_csrf` (test_6_form.py) | — | — |
| 7.1 | `/api/v2/pages/` 응답의 항목 이름(키)과 값이 같다. 키: `meta`(type, detail_url, html_url, slug, first_published_at 등), `id`, `title`. | `test_7_1_pages_list_keys_and_values` (test_7_api.py) | — | — |
| 7.2 | `total_count`와 항목 수가 같다. | `test_7_2_total_count_matches_items` (test_7_api.py) | — | — |
| 7.3 | 페이지 상세(`/api/v2/pages/<id>/`)가 같다. | `test_7_3_page_detail` (test_7_api.py) | — | — |
| 7.4 | `?type=`, `?fields=`, `?limit=`, `?offset=`, `?order=`, `?search=`, `?slug=` 필터와 정렬이 같다. | `test_7_4_filters_and_order` (test_7_api.py) | — | `order=random`은 매번 달라서 시험하지 않는다; 한 번에 최대 20개까지만 준다(`limit=1000` → 400) — 원본 설정 그대로 |
| 7.5 | `/api/v2/images/`, `/api/v2/documents/` 응답이 같다. | `test_7_5_images_and_documents` (test_7_api.py) | 문서 1개 더(예제 데이터에 문서 없음) | — |
| 7.6 | 이 프로젝트에는 `api_fields`를 쓴 모델이 없어 노출 필드는 Wagtail 기본값이다. 새 버전에서 기본값이 바뀌어 키가 늘거나 줄지 않는지 반드시 비교한다. | `test_7_6_default_exposed_fields` (test_7_api.py) | — | — |
| 7.7 | 이미지와 문서의 `download_url`, `detail_url` 형식이 같다. | `test_7_7_download_and_detail_urls` (test_7_api.py) | 문서 1개 더 | — |
| 8.1 | 업그레이드 후에도 DB의 페이지 수와 트리 구조(부모·자식, 경로, slug)가 같다. | `test_8_1_page_count_and_tree` (test_8_data.py) | — | — |
| 8.2 | 이미지 레코드와 `media/` 안의 원본 파일이 그대로고, 화면에서 이미지가 보인다. 렌디션(썸네일)이 다시 만들어져도 문제없다. | `test_8_2_images_and_files` (test_8_data.py) | — | — |
| 8.3 | 블로그 태그, 저자(People), 빵 원산지 · 종류 · 재료, 매장 영업시간, 푸터 문구가 그대로다. | `test_8_3_content_data` (test_8_data.py) | — | — |
| 8.4 | 마이그레이션이 오류 없이 끝나고 기존 데이터를 지우거나 바꾸지 않는다. | `test_8_4_migrations` (test_8_data.py) | — | [원본 사실] 원본에서도 `makemigrations --check`가 blog 앱의 변경 1건(`blog/0004_alter_blogpagetag_tag`)을 감지한다. 올린 뒤 줄이 바뀌는지로 비교한다; 테스트 DB는 매번 빈 DB에서 마이그레이션을 돌려 만든다. 기존 데이터가 마이그레이션에서 그대로인지는 복사본 DB 비교(V5)로 본다 |
| 8.5 | 같은 페이지 주소(URL)가 그대로 열린다. 기존 링크와 리다이렉트가 깨지지 않는다. | `test_8_5_urls_and_redirects` (test_8_data.py) | 리다이렉트 3개(영구 · 임시 · 바깥 주소) | — |

## 테스트로 못 보는 것

- ☰ 단추를 눌러 실제로 열리고 닫히는지(브라우저 동작)는 테스트로 못 본다. 단추의 속성과 jQuery · Bootstrap 파일 해시가 같은지만 본다(1.4). 눈으로 확인할 것.
- 8.1~8.4 는 「새 DB 에 예제를 넣었을 때」의 값이다. 이미 있는 DB 를 올린 뒤에도 같은지는 DB 복사본 전후 비교(CONTRACT V5)로 따로 본다.
- 지도(Google Maps)는 외부 스크립트라 주소 · 좌표 · 스크립트 주소까지만 본다. 지도 키는 기대값에 적지 않았다.
- 500 화면은 좌표가 깨진 매장으로 만든 오류로 본다(`/test500/` 은 DEBUG 일 때만 있다).
- 임베드는 네트워크 없이 가짜 찾기로 그린다. 실제 영상 사이트 응답은 보지 않는다.
