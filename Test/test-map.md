# Test/test-map.md — 기능 → 테스트 대응표와 실행 방법

`Test/checklist.md`(87줄)를 `Test/tests/`의 테스트 91개로 만들었다. 규칙은 `Test/agents.md`, 프로젝트는 `../agent.md`를 따른다.
기대값은 2022 원본(태그 `legacy-start`, `.venv`: Python 3.10.22 / Django 4.0.10 / Wagtail 2.16.3)이 실제로 낸 출력이다.

## 0. 실행 방법

PowerShell, 저장소 맨 위(`modernize\bakerydemo`)에서:

```
.\.venv\Scripts\python.exe manage.py test Test.tests                  # 전체(원본 .venv)
.\.venv\Scripts\python.exe manage.py test Test.tests.test_blog        # 영역 하나
.\.venv\Scripts\python.exe Test\tools\mutate.py [번호 ...]           # 뮤테이션(앱 파일을 잠시 고쳤다가 git restore 로 되돌린다)
```

- 새 판은 같은 명령에서 `.venv` 만 `.venv312` 로 바꾼다. 테스트는 `wagtail.core` 같은 판마다 바뀌는 import 를 쓰지 않는다.
- 테스트 DB 는 실행마다 새로 만들고 원본 fixture(`bakerydemo/base/fixtures/bakerydemo.json`)를 올린 뒤 `update_index` 를 부른다. 이미지는 임시 MEDIA_ROOT 에 복사한다. 실제 `bakerydemodb` 와 `bakerydemo/media` 는 바뀌지 않는다.
- **기대값은 한 번만 만든다.** 기록 모드는 `CAPTURE_EXPECTED=1` 이고, `Test/expected/<영역>.json` 이 이미 있으면 거부한다(두 번째 생성 금지). 기대값을 고쳐야 하면 사람이 정하고 `notes/decisions.md` 에 적는다.
- 구성: `Test/helpers/`(`data.py` 데이터 올리기 · `pages.py` 화면 읽기 · `factories.py` 경계값 데이터와 시각 고정 · `expected.py` 기대값), `Test/tests/`(영역별 테스트), `Test/expected/`(원본 출력), `Test/tools/`(`mutate.py` 뮤테이션).
- 시각은 `bakerydemo.locations.models` 의 `datetime` 이름만 `mock.patch` 로 고정한다(앱 코드는 안 고친다). 기준일: 2020-01-01(수) 주.
- 판정: API 는 "원본 키가 모두 있고 값이 같으면 통과"(추가 키 허용, 결정 5), 나머지는 값이 정확히 같아야 한다. 호스트(`http://127.0.0.1:8000`)는 비교하지 않는다.

## 1. 기능 → 테스트 대응표 (체크리스트 87줄)

| 번호 | 기능 | ★ | 테스트 (파일 · 이름) | ★가 잡으려는 실수 (넣어 본 버그) | 뮤테이션 |
|---|---|---|---|---|---|
| M1 | 어느 화면에서든 위 메뉴로 모든 화면에 간다 |  | `test_menu.py` · `test_m1_menu_has_six_items_in_order` |  |  |
| M2 | 메뉴가 모든 화면에 같은 6개로 나온다 |  | `test_menu.py` · `test_m2_menu_is_same_on_every_screen` |  |  |
| M3 | 좁은 화면용 ☰ 단추와 접히는 메뉴가 화면에 있다 | ★ | `test_menu.py` · `test_m3_toggle_button_and_collapsible_menu_exist` | ☰ 단추의 data-toggle 값을 collapse → dropdown | 잡았다 |
| M4 | ☰를 누르면 메뉴가 열린다 (실제 동작) | ★ | `test_menu.py` · `test_m4_toggle_opens_menu_manual` — **수동 확인(자동 테스트는 skip)** | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| M5 | 머리의 검색창에 단어를 넣고 보내면 검색 화면으로 간다 |  | `test_menu.py` · `test_m5_header_search_form_goes_to_search` |  |  |
| M6 | 로고를 누르면 홈으로 간다 |  | `test_menu.py` · `test_m6_logo_links_home` |  |  |
| H1 | 홈을 열면 환영 제목과 소개 문구가 보인다 |  | `test_home.py` · `test_h1_welcome_title_and_tagline` |  |  |
| H2 | 홈에 대표 빵 4개가 보인다 | ★ | `test_home.py` · `test_h2_four_featured_breads` | 홈 대표 빵 4개 → 5개 | 잡았다 |
| H3 | 홈에 매장 3곳이 소개와 함께 보인다 | ★ | `test_home.py` · `test_h3_three_featured_locations` | 홈 대표 매장 3곳 → 4곳 | 잡았다 |
| H4 | 홈에 블로그 글 6개가 보인다 | ★ | `test_home.py` · `test_h4_six_blog_posts_in_saved_order` | 홈 블로그 6개 → 5개 | 잡았다 |
| H5 | 홈의 탭 제목이 보인다 |  | `test_home.py` · `test_h5_page_title` |  |  |
| B1 | 블로그 목록은 날짜 역순(최신 먼저)이다 | ★ | `test_blog.py` · `test_b1_list_is_newest_first` | 블로그 목록 정렬 -date_published → date_published | 잡았다 |
| B2 | 글마다 제목, 소개 15단어, 날짜, 저자가 보인다 |  | `test_blog.py` · `test_b2_each_post_shows_title_intro_date_author` | 블로그 소개 15단어 → 14단어 | 잡았다 |
| B3 | 저자가 둘 이상이면 쉼표로 이어 보인다 |  | `test_blog.py` · `test_b3_multiple_authors_joined_by_comma` | 저자 구분 쉼표 → 슬래시 | 잡았다 |
| B4 | 태그 단추가 가나다(알파벳)순으로 보이고 누르면 태그 화면으로 간다 | ★ | `test_blog.py` · `test_b4_tag_buttons_sorted_with_links` | 태그 단추 정렬을 거꾸로 | 잡았다 |
| B5 | 태그를 누르면 그 태그의 글만 남는다 | ★ | `test_blog.py` · `test_b5_tag_yeast_lists_three_posts_in_saved_order` | 태그 화면이 태그로 거르지 않음 | 잡았다 |
| B6 | 태그마다 정해진 글만 나온다 | ★ | `test_blog.py` · `test_b6_each_tag_lists_its_posts` | (B5와 같은 버그가 태그별 글도 깨는지) | 잡았다 |
| B7 | 끝에 `/`가 없는 태그 주소는 `/`가 붙은 주소로 간다 | ★ | `test_blog.py` · `test_b7_tag_url_without_slash_redirects` | 끝 슬래시 자동 붙임(APPEND_SLASH)을 끔 | 잡았다 |
| B8 | 없는 태그를 열면 블로그 목록으로 돌아가고 안내 문구가 나온다 | ★ | `test_blog.py` · `test_b8_unknown_tag_redirects_with_message` | 없는 태그 안내 문구 변경 | 잡았다 |
| B9 | 태그 없는 `/blog/tags/`는 안내 없이 블로그 목록으로 돌아간다 | ★ | `test_blog.py` · `test_b9_tags_root_redirects_without_message` | /blog/tags/ 경로를 다른 주소로 | 잡았다 |
| B10 | 글을 열면 제목, 부제, 저자, 날짜, 태그, 본문이 보인다 | ★ | `test_blog.py` · `test_b10_post_detail` | 글 화면에 태그를 1개만 보임 | 잡았다 |
| B11 | 없는 글을 열면 404이다 |  | `test_blog.py` · `test_b11_unknown_post_is_404` |  |  |
| R1 | 빵 목록은 처음 공개된 순서의 역순이다 | ★ | `test_breads.py` · `test_r1_list_is_newest_published_first` | 빵 목록 정렬을 거꾸로 | 잡았다 |
| R2 | 빵마다 원산지와 종류가 보인다 |  | `test_breads.py` · `test_r2_each_bread_shows_origin_and_type` |  |  |
| R3 | 빵 목록은 12개가 넘으면 쪽으로 나뉜다 (11개일 때는 1쪽만) | ★ | `test_breads.py` · `test_r3_eleven_and_twelve_breads_are_one_page`<br>`test_breads.py` · `test_r3_thirteen_breads_split_into_two_pages` | 빵 쪽 크기 12 → 13 | 잡았다 |
| R4 | 쪽 번호가 이상하면 안전하게 보인다 | ★ | `test_breads.py` · `test_r4_odd_page_numbers_are_safe` | 쪽 번호가 숫자가 아니면 마지막 쪽 | 잡았다 |
| R5 | 빵 이름을 누르면 그 빵의 화면으로 간다 |  | `test_breads.py` · `test_r5_bread_links_go_to_detail` |  |  |
| R6 | 빵 화면에는 이름, 설명, 원산지, 종류가 보인다 |  | `test_breads.py` · `test_r6_anadama_detail` |  |  |
| R7 | 다른 빵 화면도 같은 꼴이다 |  | `test_breads.py` · `test_r7_bagel_detail` |  |  |
| R8 | 없는 빵을 열면 404이다 |  | `test_breads.py` · `test_r8_unknown_bread_is_404` |  |  |
| L1 | 매장 목록은 이름(title) 순이고 주소가 보인다 |  | `test_locations.py` · `test_l1_list_sorted_by_title_with_address` |  |  |
| L2 | 매장 화면에 영업시간이 요일별로 보인다 | ★ | `test_locations.py` · `test_l2_opening_hours_per_day` | 영업시간에 여는 시각 대신 닫는 시각 | 잡았다 |
| L3 | 지금 영업 중이면 `This location is currently open`, 아니면 `Sorry, this location | ★ | `test_locations.py` · `test_l3_open_and_closed_message_at_fixed_times` | 영업 중 판정이 늘 False | 잡았다 |
| L4 | 영업 종료 시각 정각에는 아직 열려 있다 (경계) | ★ | `test_locations.py` · `test_l4_open_at_closing_time_and_closed_one_minute_later` | 종료 시각 정각 제외(gte → gt) | 잡았다 |
| L5 | 요일마다 열린 곳이 다르다 | ★ | `test_locations.py` · `test_l5_open_locations_differ_by_weekday`<br>`test_locations.py` · `test_l5_tuesday_and_thursday_are_always_closed` | 요일을 월요일로 고정 | 잡았다 |
| L6 | 영업시간이 없는 요일은 `Closed`로 보인다 |  | `test_locations.py` · `test_l6_days_without_hours_show_closed` |  |  |
| L7 | 매장 화면에 주소가 줄마다 보인다 |  | `test_locations.py` · `test_l7_address_lines` |  |  |
| L8 | 없는 매장을 열면 404이다 |  | `test_locations.py` · `test_l8_unknown_location_is_404` |  |  |
| S1 | 검색어 없이 열면 안내가 나온다 | ★ | `test_search.py` · `test_s1_no_query_shows_notice` | 검색어 없음 안내 문구 변경 | 잡았다 |
| S2 | `bread`로 검색하면 맞는 빵과 글이 나온다 | ★ | `test_search.py` · `test_s2_bread_finds_breads_and_posts` | 검색에서 블로그 제외 | 잡았다 |
| S3 | `yeast` → 글 1건 | ★ | `test_search.py` · `test_s3_yeast_finds_one_post` | (S2와 같은 버그가 yeast 검색도 깨는지) | 잡았다 |
| S4 | 매장 이름으로 찾으면 매장이 나온다 | ★ | `test_search.py` · `test_s4_location_name_finds_location` | 검색에서 매장 제외 | 잡았다 |
| S5 | 빵 이름으로 찾으면 빵이 나온다 | ★ | `test_search.py` · `test_s5_bread_name_finds_bread` | 검색에서 빵 제외 | 잡았다 |
| S6 | 없는 단어는 결과 없음이 나온다 | ★ | `test_search.py` · `test_s6_unknown_word_shows_no_results` | 결과 없음 문구 변경 | 잡았다 |
| S7 | 여러 종류가 섞여 나온다 | ★ | `test_search.py` · `test_s7_mixed_kinds_in_path_order` | (S4와 같은 버그가 iceland 검색도 깨는지) | 잡았다 |
| S8 | `cake` → 매장 6곳과 글 2건 | ★ | `test_search.py` · `test_s8_cake_finds_locations_and_posts` | (S4와 같은 버그가 cake 검색도 깨는지) | 잡았다 |
| S9 | 결과가 10개를 넘으면 쪽으로 나뉜다 | ★ | `test_search.py` · `test_s9_ten_results_are_one_page`<br>`test_search.py` · `test_s9_eleven_results_split_into_two_pages` | 검색 쪽 크기 10 → 11 | 잡았다 |
| S10 | 쪽 번호가 이상해도 깨지지 않는다 | ★ | `test_search.py` · `test_s10_odd_page_numbers_do_not_break`<br>`test_search.py` · `test_s10_odd_page_numbers_with_eleven_results` | 범위 밖 쪽 번호면 1쪽 | 잡았다 |
| S11 | **[원본버그]** 공백만 넣고 검색하면 오류가 난다 | ★ | `test_search.py` · `test_s11_blank_query_is_error_or_ok` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| S12 | `a`처럼 짧은 글자는 글 5건만 나온다 | ★ | `test_search.py` · `test_s12_single_letter_finds_five_posts_only` | 제목에 검색어가 든 일반 쪽도 결과에 넣음(a 검색) | 잡았다 |
| S13 | 일반 페이지(소개 등)는 검색되지 않는다 | ★ | `test_search.py` · `test_s13_standard_pages_are_not_searched` | (S12와 같은 버그가 wagtail 검색도 깨는지) | 잡았다 |
| S14 | 검색 화면에도 메뉴와 푸터가 있다 |  | `test_search.py` · `test_s14_search_screen_has_menu_and_footer` |  |  |
| C1 | 문의 화면에 안내문과 입력칸 5개가 보인다 | ★ | `test_contact.py` · `test_c1_form_shows_intro_and_five_fields` | 문의 폼 칸 순서를 거꾸로 | 잡았다 |
| C2 | 올바르게 보내면 감사 화면이 뜬다 | ★ | `test_contact.py` · `test_c2_valid_post_shows_thanks` | 감사 화면에서 감사 문구 제거 | 잡았다 |
| C3 | 보낸 문의가 저장된다 | ★ | `test_contact.py` · `test_c3_valid_post_is_saved` | 문의를 저장하지 않고 메일도 보내지 않음 | 잡았다 |
| C4 | 보낸 문의가 메일로 나간다 | ★ | `test_contact.py` · `test_c4_valid_post_sends_mail` | (C3과 같은 버그가 메일도 막는지) | 잡았다 |
| C5 | 빈칸·잘못된 메일로 보내면 같은 화면에 오류가 뜬다 | ★ | `test_contact.py` · `test_c5_invalid_post_shows_errors` | 모든 칸을 선택 입력으로 바꿈 | 잡았다 |
| C6 | 선택지에 없는 목적은 받지 않는다 | ★ | `test_contact.py` · `test_c6_unknown_purpose_is_rejected` | 목적 칸이 아무 글자나 받음 | 잡았다 |
| G1 | 갤러리에 제목, 소개, 그림 이름이 이 순서로 보인다 | ★ | `test_misc.py` · `test_g1_gallery_title_intro_and_image_names` | 갤러리 그림 이름 대신 번호 | 잡았다 |
| G2 | 소개 화면에 제목과 본문이 보인다 |  | `test_misc.py` · `test_g2_about_title_and_body` |  |  |
| X1 | 모든 화면 맨 아래에 푸터 문구가 있다 |  | `test_misc.py` · `test_x1_footer_text_on_every_screen` |  |  |
| X2 | 사이트맵 목록이 있다 | ★ | `test_misc.py` · `test_x2_sitemap_lists_pages_in_order` | 사이트맵 주소 제거 | 잡았다 |
| X3 | 없는 주소는 404 화면이 뜬다 | ★ | `test_misc.py` · `test_x3_unknown_url_shows_404_page` | 404 화면 제목 변경 | 잡았다 |
| X4 | 홈의 `/home/` 같은 내부 경로는 열리지 않는다 |  | `test_misc.py` · `test_x4_internal_home_path_is_404` |  |  |
| P1 | `GET /api/v2/pages/` → 쪽 목록 | ★ | `test_api.py` · `test_p1_pages_list` | API 쪽 목록 항목에서 detail_url 제거 | 잡았다 |
| P2 | 목록 항목의 값 | ★ | `test_api.py` · `test_p2_pages_list_item_values` | (P1과 같은 버그가 항목 값도 깨는지) | 잡았다 |
| P3 | 앞 20개의 순서 | ★ | `test_api.py` · `test_p3_pages_list_order` | API 쪽 목록을 id 내림차순으로 | 잡았다 |
| P4 | `?limit=3` → 3개 | ★ | `test_api.py` · `test_p4_limit_three` | (P1과 같은 버그가 limit=3도 깨는지) | 잡았다 |
| P5 | `?limit=1000` → 오류 | ★ | `test_api.py` · `test_p5_limit_too_high_is_400` | API 최대 limit 20 → 50(WAGTAILAPI_LIMIT_MAX) | 잡았다 |
| P6 | `?offset=29` → 마지막 1개 | ★ | `test_api.py` · `test_p6_offset_29_gives_last_one` | (P3과 같은 버그가 offset=29도 깨는지) | 잡았다 |
| P7 | `?type=breads.BreadPage` → 빵만 | ★ | `test_api.py` · `test_p7_type_filter` | API 쪽 목록이 type 요청을 무시 | 잡았다 |
| P8 | `?search=bread` → 검색 | ★ | `test_api.py` · `test_p8_search_filter` | (P7과 같은 버그가 search도 깨는지) | 잡았다 |
| P9 | `GET /api/v2/pages/34/` → 쪽 상세 | ★ | `test_api.py` · `test_p9_page_detail` | 쪽 상세의 meta 항목을 type · detail_url 로 줄임 | 잡았다 |
| P10 | 없는 쪽 번호 → 404 | ★ | `test_api.py` · `test_p10_unknown_page_is_404` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| P11 | **[원본 특성]** 모델 필드는 API에 내놓지 않는다 | ★ | `test_api.py` · `test_p11_model_fields_are_not_exposed` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| P12 | `GET /api/v2/images/` → 그림 목록 | ★ | `test_api.py` · `test_p12_images_list` | API 그림 목록 제거 | 잡았다 |
| P13 | `GET /api/v2/documents/` → 문서 목록 | ★ | `test_api.py` · `test_p13_documents_list` | API 문서 목록 제거 | 잡았다 |
| D1 | 전체 쪽 수 | ★ | `test_data.py` · `test_d1_total_pages` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| D2 | 쪽 종류별 수 | ★ | `test_data.py` · `test_d2_pages_per_type` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| D3 | 공개 상태 | ★ | `test_data.py` · `test_d3_live_pages` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| D4 | 그림 수 | ★ | `test_data.py` · `test_d4_images` | (버그 넣기 해당 없음 또는 시도하지 않음) |  |
| D5 | 문서 수 |  | `test_data.py` · `test_d5_documents` |  |  |
| D6 | 사람(저자) |  | `test_data.py` · `test_d6_people` | fixture 의 저자 이름 Roberta → Robert | 잡았다 |
| D7 | 태그 수 |  | `test_data.py` · `test_d7_tags` |  |  |
| D8 | 문의 폼 필드 | ★ | `test_data.py` · `test_d8_form_fields` | fixture 의 문의 폼 칸 이름 Subject → Subject line | 잡았다 |
| D9 | 푸터 문구 1개 |  | `test_data.py` · `test_d9_footer_text` |  |  |
| D10 | 저장된 문의 |  | `test_data.py` · `test_d10_saved_submissions_in_fixture` |  |  |

- ★ 중 뮤테이션을 넣지 않은 줄: M4(수동), S11(약한 테스트라 FAIL 할 수 없음, 결정 3), P10(라이브러리가 내는 404), D1 · D2 · D4(개수는 fixture 를 깨뜨리지 않고는 바꿀 수 없다). 자세한 결과는 `Test/mutation-report.md`.

## 2. '추측'으로 남아 있던 항목의 확인 결과 (원본에서 실제로 실행)

| 번호 | 확인한 것 | 결과 |
|---|---|---|
| R3 | 빵 12개일 때 | 1쪽에 12개, 쪽 번호는 `previous / 1 (current) / next`, `?page=2` 를 열면 1쪽과 같은 12개(범위 밖 쪽은 마지막 쪽 = 1쪽) |
| R3 | 빵 13개일 때 | 1쪽 12개(쪽 번호 `1 (current) 2`), 2쪽 1개(Anadama) — 체크리스트 값과 같다 |
| R4 | 쪽 번호가 이상할 때(13개) | `page=2` · `99` · `0` · `-1` 모두 마지막 쪽(1개), `abc` 는 1쪽(12개) |
| S9 | 검색 결과 10개 / 11개 | 10개: 1쪽 10건, `?page=2` 는 같은 10건(마지막 쪽이 1쪽). 11개: 1쪽 10건, 2쪽 1건 |
| S10 | 이상한 쪽 번호 | 지금 데이터(6건): `abc` · `99` · `0` · `-1` 모두 200 / 6건. 11건 상태: `abc` 는 1쪽(10건), `99` · `0` · `-1` 은 마지막 쪽(1건) |
| L4 | 종료 1분 뒤 | 월 18:01 Reykjavik → closed, 일 12:01 Vik → closed. 18:00 · 12:00 정각은 open |
| B11 · R8 · L8 | 없는 글 · 빵 · 매장 | 모두 404 |
| M2 | 상세 화면의 메뉴 | `/breads/bagel/` · `/blog/wild-yeast/` · `/locations/reykjavik/` · 검색 화면 모두 같은 6개 |
| D10 · fixture | fixture 를 테스트 DB 에 올렸을 때 | 복사 DB 와 같은 수치가 나온다(페이지 31 · 그림 37 · 문서 0 · 저자 4 · 태그 13 · 문의 1). 문의 1건은 fixture 에 들어 있다. 검색은 `update_index` 가 있어야 결과가 나온다(테스트가 부른다) |

## 3. 체크리스트와 달랐던 값 · 새로 알게 된 것 (체크리스트는 고치지 않았다)

| 번호 | 내용 |
|---|---|
| D3 | 공개(live) 쪽이 **31개**다(뿌리 쪽도 live). 체크리스트는 "보이는 쪽 30"만 적었다. 모순은 아니다 |
| L5 (새 발견) | **[원본버그]** 화요일과 목요일은 여섯 매장이 모두 `closed` 로 나온다. `is_open()` 이 `strftime('%a')`(TUE · THU)로 찾는데 DB 요일값은 `TUES` · `THUR` 라서 맞는 줄이 없다. 체크리스트에 없던 줄이라 `test_l5_tuesday_and_thursday_are_always_closed` 로 따로 지켰다. 새 판에서 고치면 이 테스트가 실패하므로 그때 사람이 정한다 |
| H3 · H2 | 홈 대표 매장 · 빵 카드의 **소개 글(끝이 …로 잘림)은 테스트가 확인하지 않는다.** 소개 글이 링크(`<a>`) 밖에 있어 카드 글자만 읽었다. 이미 기대값이 만들어져 두 번째 생성이 금지라 고치지 않았다 → 사람이 보강 여부를 정한다 |
| M3 | 체크리스트의 `button.navbar-toggle` 클래스는 확인하지 않는다(클래스에 의존하지 않는 규칙, 결정 2). `data-toggle` · `data-bs-toggle` 와 `#main-navigation`, `aria-label` 만 본다 |
| S11 | 원본은 `AttributeError`. 테스트는 그 오류 또는 200 응답이면 통과한다(결정 3). 다른 오류가 나면 실패한다 |

나머지 체크리스트 값(S2~S8 건수와 순서, B1~B10, R1·R2·R5~R7, L1·L2·L3, C1~C6, G1·G2, X1~X4, P1~P13)은 원본 출력과 같았다.

## 4. 사람이 판단할 것

1. L5 새 발견(화·목 영업 상태 버그)을 체크리스트에 줄로 더할까요? 지금은 테스트만 있다.
2. H2 · H3 소개 글 확인 부족을 메우려면 `home.json` 의 기대값을 다시 만들어야 한다(두 번째 생성 금지 규칙의 예외). 예외로 허용할까요?
3. 베이스라인 커밋 · 태그는 사람이 한다. 권장 태그 이름은 `baseline`(`Test/agents.md` §12).
