# Test/mutation-report.md — 일부러 깨 보기 결과

원본(`.venv`)에서 앱 파일의 글자를 **한 번에 하나만** 바꾸고 그 기능의 테스트가 FAIL 하는지 봤다. 한 번 돌린 뒤 `git restore` 로 되돌렸고, 끝난 뒤 `git status` 에서 앱 파일 변경은 없었다.
도구: `Test/tools/mutate.py`(바꿀 글자와 새 글자 목록이 그 파일에 있다). 설명 칸이 `(…와 같은 버그가 …)` 인 줄은 앞 줄과 같은 버그가 다른 기능의 테스트도 깨는지 본 것이다.

**결과: 57개 중 57개를 잡았다(FAIL). 못 잡은 것 0개.**

| 번호 | 넣은 버그 | 바꾼 파일 | FAIL한 테스트 | 같이 FAIL한 테스트 수 | 잡았나 |
|---|---|---|---|---|---|
| M3 | ☰ 단추의 data-toggle 값을 collapse → dropdown | `bakerydemo/templates/includes/header.html` | `test_m3_toggle_button_and_collapsible_menu_exist` | 1 | 잡았다 |
| H2 | 홈 대표 빵 4개 → 5개 | `bakerydemo/templates/base/home_page.html` | `test_h2_four_featured_breads` | 1 | 잡았다 |
| H3 | 홈 대표 매장 3곳 → 4곳 | `bakerydemo/templates/base/home_page.html` | `test_h3_three_featured_locations` | 1 | 잡았다 |
| H4 | 홈 블로그 6개 → 5개 | `bakerydemo/templates/base/home_page.html` | `test_h4_six_blog_posts_in_saved_order` | 1 | 잡았다 |
| B1 | 블로그 목록 정렬 -date_published → date_published | `bakerydemo/blog/models.py` | `test_b1_list_is_newest_first` | 2 | 잡았다 |
| B2 | 블로그 소개 15단어 → 14단어 | `bakerydemo/templates/blog/blog_index_page.html` | `test_b2_each_post_shows_title_intro_date_author` | 1 | 잡았다 |
| B3 | 저자 구분 쉼표 → 슬래시 | `bakerydemo/templates/blog/blog_index_page.html` | `test_b3_multiple_authors_joined_by_comma` | 2 | 잡았다 |
| B4 | 태그 단추 정렬을 거꾸로 | `bakerydemo/blog/models.py` | `test_b4_tag_buttons_sorted_with_links` | 1 | 잡았다 |
| B5 | 태그 화면이 태그로 거르지 않음 | `bakerydemo/blog/models.py` | `test_b5_tag_yeast_lists_three_posts_in_saved_order` | 2 | 잡았다 |
| B6 | (B5와 같은 버그가 태그별 글도 깨는지) | `bakerydemo/blog/models.py` | `test_b6_each_tag_lists_its_posts` | 2 | 잡았다 |
| B7 | 끝 슬래시 자동 붙임(APPEND_SLASH)을 끔 | `bakerydemo/settings/base.py` | `test_b7_tag_url_without_slash_redirects` | 1 | 잡았다 |
| B8 | 없는 태그 안내 문구 변경 | `bakerydemo/blog/models.py` | `test_b8_unknown_tag_redirects_with_message` | 1 | 잡았다 |
| B9 | /blog/tags/ 경로를 다른 주소로 | `bakerydemo/blog/models.py` | `test_b9_tags_root_redirects_without_message` | 1 | 잡았다 |
| B10 | 글 화면에 태그를 1개만 보임 | `bakerydemo/templates/blog/blog_page.html` | `test_b10_post_detail` | 1 | 잡았다 |
| R1 | 빵 목록 정렬을 거꾸로 | `bakerydemo/breads/models.py` | `test_r1_list_is_newest_published_first` | 6 | 잡았다 |
| R3 | 빵 쪽 크기 12 → 13 | `bakerydemo/breads/models.py` | `test_r3_thirteen_breads_split_into_two_pages` | 2 | 잡았다 |
| R4 | 쪽 번호가 숫자가 아니면 마지막 쪽 | `bakerydemo/breads/models.py` | `test_r4_odd_page_numbers_are_safe` | 2 | 잡았다 |
| L2 | 영업시간에 여는 시각 대신 닫는 시각 | `bakerydemo/templates/locations/location_page.html` | `test_l2_opening_hours_per_day` | 1 | 잡았다 |
| L3 | 영업 중 판정이 늘 False | `bakerydemo/locations/models.py` | `test_l3_open_and_closed_message_at_fixed_times` | 3 | 잡았다 |
| L4 | 종료 시각 정각 제외(gte → gt) | `bakerydemo/locations/models.py` | `test_l4_open_at_closing_time_and_closed_one_minute_later` | 2 | 잡았다 |
| L5 | 요일을 월요일로 고정 | `bakerydemo/locations/models.py` | `test_l5_open_locations_differ_by_weekday`, `test_l5_tuesday_and_thursday_are_always_closed` | 3 | 잡았다 |
| S1 | 검색어 없음 안내 문구 변경 | `bakerydemo/templates/search/search_results.html` | `test_s1_no_query_shows_notice` | 1 | 잡았다 |
| S2 | 검색에서 블로그 제외 | `bakerydemo/search/views.py` | `test_s2_bread_finds_breads_and_posts` | 9 | 잡았다 |
| S3 | (S2와 같은 버그가 yeast 검색도 깨는지) | `bakerydemo/search/views.py` | `test_s3_yeast_finds_one_post` | 9 | 잡았다 |
| S4 | 검색에서 매장 제외 | `bakerydemo/search/views.py` | `test_s4_location_name_finds_location` | 3 | 잡았다 |
| S5 | 검색에서 빵 제외 | `bakerydemo/search/views.py` | `test_s5_bread_name_finds_bread` | 3 | 잡았다 |
| S6 | 결과 없음 문구 변경 | `bakerydemo/templates/search/search_results.html` | `test_s6_unknown_word_shows_no_results` | 2 | 잡았다 |
| S7 | (S4와 같은 버그가 iceland 검색도 깨는지) | `bakerydemo/search/views.py` | `test_s7_mixed_kinds_in_path_order` | 3 | 잡았다 |
| S8 | (S4와 같은 버그가 cake 검색도 깨는지) | `bakerydemo/search/views.py` | `test_s8_cake_finds_locations_and_posts` | 3 | 잡았다 |
| S9 | 검색 쪽 크기 10 → 11 | `bakerydemo/search/views.py` | `test_s9_eleven_results_split_into_two_pages` | 2 | 잡았다 |
| S10 | 범위 밖 쪽 번호면 1쪽 | `bakerydemo/search/views.py` | `test_s10_odd_page_numbers_with_eleven_results` | 1 | 잡았다 |
| S12 | 제목에 검색어가 든 일반 쪽도 결과에 넣음(a 검색) | `bakerydemo/search/views.py` | `test_s12_single_letter_finds_five_posts_only` | 2 | 잡았다 |
| S13 | (S12와 같은 버그가 wagtail 검색도 깨는지) | `bakerydemo/search/views.py` | `test_s13_standard_pages_are_not_searched` | 2 | 잡았다 |
| C1 | 문의 폼 칸 순서를 거꾸로 | `bakerydemo/base/models.py` | `test_c1_form_shows_intro_and_five_fields` | 1 | 잡았다 |
| C2 | 감사 화면에서 감사 문구 제거 | `bakerydemo/templates/base/form_page_landing.html` | `test_c2_valid_post_shows_thanks` | 1 | 잡았다 |
| C3 | 문의를 저장하지 않고 메일도 보내지 않음 | `bakerydemo/base/models.py` | `test_c3_valid_post_is_saved` | 2 | 잡았다 |
| C4 | (C3과 같은 버그가 메일도 막는지) | `bakerydemo/base/models.py` | `test_c4_valid_post_sends_mail` | 2 | 잡았다 |
| C5 | 모든 칸을 선택 입력으로 바꿈 | `bakerydemo/base/models.py` | `test_c5_invalid_post_shows_errors` | 2 | 잡았다 |
| C6 | 목적 칸이 아무 글자나 받음 | `bakerydemo/base/models.py` | `test_c6_unknown_purpose_is_rejected` | 2 | 잡았다 |
| G1 | 갤러리 그림 이름 대신 번호 | `bakerydemo/templates/tags/gallery.html` | `test_g1_gallery_title_intro_and_image_names` | 1 | 잡았다 |
| X2 | 사이트맵 주소 제거 | `bakerydemo/urls.py` | `test_x2_sitemap_lists_pages_in_order` | 1 | 잡았다 |
| X3 | 404 화면 제목 변경 | `bakerydemo/templates/404.html` | `test_x3_unknown_url_shows_404_page` | 1 | 잡았다 |
| P1 | API 쪽 목록 항목에서 detail_url 제거 | `bakerydemo/api.py` | `test_p1_pages_list` | 6 | 잡았다 |
| P2 | (P1과 같은 버그가 항목 값도 깨는지) | `bakerydemo/api.py` | `test_p2_pages_list_item_values` | 6 | 잡았다 |
| P3 | API 쪽 목록을 id 내림차순으로 | `bakerydemo/api.py` | `test_p3_pages_list_order` | 7 | 잡았다 |
| P4 | (P1과 같은 버그가 limit=3도 깨는지) | `bakerydemo/api.py` | `test_p4_limit_three` | 6 | 잡았다 |
| P5 | API 최대 limit 20 → 50(WAGTAILAPI_LIMIT_MAX) | `bakerydemo/settings/base.py` | `test_p5_limit_too_high_is_400` | 1 | 잡았다 |
| P6 | (P3과 같은 버그가 offset=29도 깨는지) | `bakerydemo/api.py` | `test_p6_offset_29_gives_last_one` | 7 | 잡았다 |
| P7 | API 쪽 목록이 type 요청을 무시 | `bakerydemo/api.py` | `test_p7_type_filter` | 1 | 잡았다 |
| P8 | (P7과 같은 버그가 search도 깨는지) | `bakerydemo/api.py` | `test_p8_search_filter` | 2 | 잡았다 |
| P9 | 쪽 상세의 meta 항목을 type · detail_url 로 줄임 | `bakerydemo/api.py` | `test_p9_page_detail` | 9 | 잡았다 |
| P12 | API 그림 목록 제거 | `bakerydemo/api.py` | `test_p12_images_list` | 1 | 잡았다 |
| P13 | API 문서 목록 제거 | `bakerydemo/api.py` | `test_p13_documents_list` | 1 | 잡았다 |
| P11 | API 가 빵의 origin · bread_type 필드를 내놓음 | `bakerydemo/breads/models.py` | `test_p11_model_fields_are_not_exposed` | 1 | 잡았다 |
| D3 | fixture 의 첫 공개 쪽을 비공개로 | `bakerydemo/base/fixtures/bakerydemo.json` | `test_d3_live_pages` | 1 | 잡았다 |
| D6 | fixture 의 저자 이름 Roberta → Robert | `bakerydemo/base/fixtures/bakerydemo.json` | `test_d6_people` | 1 | 잡았다 |
| D8 | fixture 의 문의 폼 칸 이름 Subject → Subject line | `bakerydemo/base/fixtures/bakerydemo.json` | `test_d8_form_fields` | 1 | 잡았다 |

## 뮤테이션을 넣지 않은 ★ 줄과 이유

| 번호 | 이유 | 제안 |
|---|---|---|
| M4 | ☰ 열림은 JS 동작이라 자동 테스트가 skip 이다 | JS 교체 뒤 창 폭 400px 에서 ☰ 를 눌러 메뉴 6개가 열리는지 직접 본다(결정 2) |
| S11 | 약한 테스트(오류 또는 200)라 어떤 버그로도 FAIL 하지 않는다 | 결정 3 의 결과다. 약하게 둔 것을 다시 강하게 바꿀지는 사람이 정한다 |
| P10 | 없는 쪽 번호의 404 는 Wagtail 라이브러리가 내며 앱 파일에서 바꿀 곳이 없다 | 새 판에서 달라지면 테스트가 잡는다. 앱 코드 뮤테이션은 해당 없음 |
| D1 · D2 · D4 | 쪽 · 종류 · 그림 개수는 fixture 의 행을 지워야 바뀌는데, 지우면 외래키가 깨져 loaddata 자체가 실패한다 | D3(공개 상태), D6, D8 로 fixture 변경이 잡히는 것을 확인했다. 개수 줄은 fixture 가 바뀌면 바로 실패하는 단순 비교다 |

## 3. 만들면서 뮤테이션 도구를 고친 곳

- B7 처음 버그(경로 정규식)는 Django 의 `APPEND_SLASH` 가 라우팅보다 먼저 301 을 내서 못 잡았다 → 설정(`APPEND_SLASH = False`)을 바꾸는 버그로 교체해 잡았다.
- P5 처음 버그(페이지네이션 클래스 `max_limit`)는 Wagtail 이 `WAGTAILAPI_LIMIT_MAX` 설정을 읽어서 효과가 없었다 → 설정 값을 바꾸는 버그로 교체해 잡았다.
- P7 처음 버그(`filter_backends=[]`)는 `type` 이 `get_queryset` 에서 처리되어 효과가 없었다 → `get_queryset` 이 type 을 무시하는 버그로 교체해 잡았다.
- 위 셋은 테스트가 약해서가 아니라 버그가 효과가 없던 것이라 테스트는 고치지 않았다.
