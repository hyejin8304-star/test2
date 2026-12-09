# Test/checklist.md — 레거시 웹 앱 기능 체크리스트 (커버리지 데이터셋)

테스트 설계 규칙은 `agents.md`, 프로젝트 배경은 `../agent.md`를 따른다. 이 문서는 "무엇을 지킬지"와 "정답이 무엇인지"만 적는다.

## 0. 읽는 법

- **한 줄 = 기능 하나**: 「유저가 하는 일 → 보이는 결과」. 번호는 테스트 이름 `test_<번호>_…`로 이어진다.
- **기대값은 2022 원본이 실제로 낸 값**이다(업무 규칙으로 계산한 값이 아니다). 원본의 이상 동작은 `[원본버그]`로 표시하고 그대로 지킨다.
- **★** = 판 올리기에서 깨지기 쉬운 기능(`agents.md` §7).
- **근거 표시**
  - `실측`: 2026-12-09에 원본(`.venv`: Python 3.10.22 / Wagtail 2.16.3 / Django 4.0.10)에서 `bakerydemodb`의 **복사본**을 Django test client로 읽어 확인한 값. 실제 DB는 쓰지 않았다.
  - `코드`: 코드는 읽었지만 그 입력을 실행해 보지 못한 값. **추측**이다.
- 지금 DB(`bakerydemodb` 복사본)로 얻은 값은 fixture를 로드한 테스트 DB에서도 같다고 보지만, 그 동일성은 아직 **추측**이다(테스트 만들 때 첫 번째로 확인한다).
- URL은 경로만 적는다. 사이트 호스트(`127.0.0.1:8000`)는 비교하지 않는다.

### 데이터 이름 정리 (헷갈리기 쉬움)
매장은 **주소(slug)와 이름(title)이 서로 어긋나 있다.** 테스트는 화면에 보이는 이름(title)을 기준으로 쓴다.

| slug (URL) | 화면 이름 |
|---|---|
| `/locations/new-york/` | Hof |
| `/locations/reykjavik/` | Reykjavik |
| `/locations/london/` | Vik |
| `/locations/wellington/` | Selfoss |
| `/locations/hofn/` | Höfn |
| `/locations/akranes/` | Akranes |

---

## 1. 메뉴 · ☰ (M)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 (입력 → 정답) | ★ | 근거 |
|---|---|---|---|---|
| M1 | 어느 화면에서든 위 메뉴로 모든 화면에 간다 | `/` → 메뉴 6개를 이 순서로: Breads `/breads/`, Locations `/locations/`, Blog `/blog/`, Gallery `/gallery/`, Contact Us `/contact-us/`, About `/about/` | | 실측; `templates/includes/header.html`, `base/templatetags/navigation_tags.py:41` |
| M2 | 메뉴가 모든 화면에 같은 6개로 나온다 | `/blog/` `/breads/` `/locations/` `/gallery/` `/contact-us/` `/about/` `/breads/bagel/` 각각 → M1과 같은 6개 | | 실측(첫 6화면); 상세 화면 일부는 코드 |
| M3 | 좁은 화면용 ☰ 단추와 접히는 메뉴가 화면에 있다 | `/` → 단추 `button.navbar-toggle`(`data-toggle="collapse"`, `data-target="#main-navigation"`, `aria-label="Mobile menu"`) 1개, 메뉴 영역 `id="main-navigation"` 1개 | ★ | 실측; `header.html` |
| M4 | ☰를 누르면 메뉴가 열린다 (실제 동작) | 좁은 창(예: 폭 400px)에서 ☰ 클릭 → 메뉴 6개가 보인다. **test client는 JS를 실행하지 못한다 → 수동 또는 브라우저 자동화로 확인**(결정 필요 질문 2) | ★ | 코드; `templates/base.html:42-43`(jQuery 1.12.4, bootstrap.js 3.3.7) |
| M5 | 머리의 검색창에 단어를 넣고 보내면 검색 화면으로 간다 | `/` → `<form action="/search" method="get">`의 입력 이름 `q` | | 실측; `header.html` |
| M6 | 로고를 누르면 홈으로 간다 | `/` → 링크 `The Wagtail Bakery` → `/` | | 실측; `header.html` |

## 2. 홈 (H)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| H1 | 홈을 열면 환영 제목과 소개 문구가 보인다 | `/` → `Welcome to the Wagtail Bakery!` / `A sample site designed to demonstrate the capabilities of the Wagtail Content Management System.` | | 실측 |
| H2 | 홈에 대표 빵 4개가 보인다 | `/` → 섹션 제목 `Our most excellent bread` / 소개 `There's a lot that we can say about our bread …` / 빵 4개: Anadama, Anpan, Appam, Arepa **(이 순서)**. 5번째 이후는 안 나온다 | ★ | 실측; `home_page.html:43` `slice:"4"` |
| H3 | 홈에 매장 3곳이 소개와 함께 보인다 | `/` → 제목 `Locations`, 3곳: Hof, Reykjavik, Vik **(이 순서)**, 소개는 끝이 `…`로 잘림 | ★ | 실측; `home_page.html:83` `slice:"3"` |
| H4 | 홈에 블로그 글 6개가 보인다 | `/` → 제목 `Blog`, 6개 순서: Tracking Wild Yeast, Bread and Circuses, The Great Icelandic Baking Show, The Joy of (Baking) Soda, The Greatest Thing Since Sliced Bread, Desserts with Benefits. **[원본버그]** 블로그 목록 화면(B1)은 날짜 역순인데 홈은 저장 순서다 | ★ | 실측; `home_page.html:108`, `blog/models.py:164` |
| H5 | 홈의 탭 제목이 보인다 | `/` → `<title>`: `Wagtail demo bakery Home` | | 실측 |

## 3. 블로그 (B)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| B1 | 블로그 목록은 날짜 역순(최신 먼저)이다 | `/blog/` → 6개: The Great Icelandic Baking Show(2019-03-21), Desserts with Benefits(02-24), Bread and Circuses(02-14), The Joy of (Baking) Soda(02-08), The Greatest Thing Since Sliced Bread(02-02), Tracking Wild Yeast(01-12). **저장 순서는 이와 다르게** 만들어 넣는다 | ★ | 실측; `blog/models.py:172-174` |
| B2 | 글마다 제목, 소개 15단어, 날짜, 저자가 보인다 | `The Great Icelandic Baking Show` → 소개 `Nordic bread culture … from prehistoric time through …`(15단어에서 끊김) / `March 21, 2019 by Lightnin' Hopkins` | | 실측; `blog_index_page.html` |
| B3 | 저자가 둘 이상이면 쉼표로 이어 보인다 | `The Joy of (Baking) Soda` → `Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson` / `The Greatest Thing Since Sliced Bread` → `Feb. 2, 2019 by Roberta Johnson, Lightnin' Hopkins` (같은 두 사람이라도 **등록 순서대로**) | | 실측 |
| B4 | 태그 단추가 가나다(알파벳)순으로 보이고 누르면 태그 화면으로 간다 | `/blog/` → 8개: baking `/blog/tags/baking`, dessert, fermentation, fire, grain, sandwich, soda, yeast (링크 끝에 `/` 없음) | ★ | 실측; `blog/models.py:213-221` |
| B5 | 태그를 누르면 그 태그의 글만 남는다 | `/blog/tags/yeast/` → `Viewing all blog posts by yeast` / 글 3개: Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda **(저장 순서, 날짜 순 아님)** [원본버그] | ★ | 실측; `blog/models.py:206-211`(`order_by` 없음) |
| B6 | 태그마다 정해진 글만 나온다 | baking → [Sliced Bread] / dessert → [Desserts with Benefits] / fermentation → [Tracking Wild Yeast, Icelandic Baking Show] / fire → [Bread and Circuses] / grain → [Icelandic Baking Show, Joy of Baking Soda] / sandwich → [Sliced Bread] / soda → [Joy of Baking Soda] / yeast → B5와 같다 (글 이름은 B1의 정식 제목) | ★ | 실측 |
| B7 | 끝에 `/`가 없는 태그 주소는 `/`가 붙은 주소로 간다 | `/blog/tags/baking` → 301 `/blog/tags/baking/` | ★ | 실측 |
| B8 | 없는 태그를 열면 블로그 목록으로 돌아가고 안내 문구가 나온다 | `/blog/tags/nonexistent/` → 302 `/blog/` → 화면에 `There are no blog posts tagged with "nonexistent"` | ★ | 실측; `blog/models.py:181-191` |
| B9 | 태그 없는 `/blog/tags/`는 안내 없이 블로그 목록으로 돌아간다 | `/blog/tags/` → 302 `/blog/`, 안내 문구 없음 | ★ | 실측 |
| B10 | 글을 열면 제목, 부제, 저자, 날짜, 태그, 본문이 보인다 | `/blog/wild-yeast/` → 제목 `Tracking Wild Yeast` / 부제 `The art of cultivating yeast` / 저자 `Roberta Johnson` / `Jan. 12, 2019` / 태그 `yeast` `/blog/tags/yeast`, `fermentation` `/blog/tags/fermentation` / 본문 첫 문장 `Yeasts are eukaryotic, single-celled microorganisms …` / 소제목 `Contrast with Molds` | ★ | 실측; `blog_page.html` |
| B11 | 없는 글을 열면 404이다 | `/blog/nope/` → 404 | | 코드(Wagtail 라우팅). **추측** |

## 4. 빵 (R)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| R1 | 빵 목록은 처음 공개된 순서의 역순이다 | `/breads/` → 11개: Bolani, Black bread, Bhakri, Bazin, Bammy, Baguette, Bagel, Arepa, Appam, Anpan, Anadama. **저장(이름) 순서와 반대** | ★ | 실측; `breads/models.py:184` |
| R2 | 빵마다 원산지와 종류가 보인다 | Bolani: Afghanistan / Flatbread · Black bread: Scandinavia / Rye bread · Bhakri: India Pakistan / Unleavened Flatbread · Bazin: Libya / Unleavened bread · Bammy: Jamaica / Flatbread · Baguette: France / Yeast bread · Bagel: Polish/Ashkenazi Jewish / Yeast bread · Arepa: South America (Northern) / Cornbread · Appam: India (Kerala) Sri Lanka / Varies widely · Anpan: Japan / Sweet bun · Anadama: United States (New England) / Yeast bread | | 실측 |
| R3 | 빵 목록은 12개가 넘으면 쪽으로 나뉜다 (11개일 때는 1쪽만) | 지금 11개 → `previous / 1 (current) / next`, 1쪽에 11개. **경계값**: 12개 → 1쪽에 12개·2쪽 없음 / 13개 → 1쪽 12개, 2쪽 1개 | ★ | 실측(11개); 12·13개는 코드 `breads/models.py:197`. **추측** |
| R4 | 쪽 번호가 이상하면 안전하게 보인다 | 13개 상태에서 `?page=2` → 1개 / `?page=99` → 마지막 쪽(2쪽) / `?page=abc` → 1쪽 | ★ | 코드 `breads/models.py:195-205`. **추측** |
| R5 | 빵 이름을 누르면 그 빵의 화면으로 간다 | 목록의 링크 11개 → `/breads/bolani/`, `/breads/black-bread/`, `/breads/bhakri/`, `/breads/bazin/`, `/breads/bammy/`, `/breads/baguette-french-stick-french-bread/`, `/breads/bagel/`, `/breads/arepa/`, `/breads/appam-hoppers/`, `/breads/anpan/`, `/breads/anadama-bread/` | | 실측 |
| R6 | 빵 화면에는 이름, 설명, 원산지, 종류가 보인다 | `/breads/anadama-bread/` → `Anadama` / `It is not readily agreed exactly when or where the bread originated …` / `Origin United States (New England)` / `Type Yeast bread` | | 실측 |
| R7 | 다른 빵 화면도 같은 꼴이다 | `/breads/bagel/` → `Bagel` / `Though the origins of bagels are somewhat obscure …` / `Origin Polish/Ashkenazi Jewish` / `Type Yeast bread` | | 실측 |
| R8 | 없는 빵을 열면 404이다 | `/breads/nope/` → 404 | | 코드. **추측** |

## 5. 매장 (L)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| L1 | 매장 목록은 이름(title) 순이고 주소가 보인다 | `/locations/` → 6곳 순서: Akranes(`Skagabraut 43, 300 Akranes, Iceland`), Hof(`Hof 2, Lækjarhús, 785 Öræfi, Iceland`), Höfn(`Hafnarbraut, 780 Höfn í Hornafirði, Iceland`), Reykjavik(`Laugavegur 36, 101 Reykjavík, Iceland`), Selfoss(`Eyravegur, 800 Selfoss, Iceland`), Vik(`Klettsvegi 1, 870 Vík, Iceland`). 곳마다 `Map` 링크 | | 실측; `locations/models.py:117-119` |
| L2 | 매장 화면에 영업시간이 요일별로 보인다 | `/locations/reykjavik/` → `MON 9 a.m. - 6 p.m. / TUES 9 a.m. - 8 p.m. / WED 6 a.m. - 6 p.m. / THUR 9 a.m. - 10 p.m. / FRI 9 a.m. - 6 p.m. / SAT 9 a.m. - 1 p.m. / SUN Closed` · `/locations/london/`(Vik) → `MON 6 a.m. - 8 p.m. / TUES 5 a.m. - 9 p.m. / WED 8 a.m. - 6 p.m. / THUR 7 a.m. - 7 p.m. / FRI Closed / SAT 7 a.m. - 7 p.m. / SUN 9 a.m. - noon` · `/locations/new-york/`(Hof) → `MON 8-6 / TUES 8-8 / WED 8-8 / THUR 8-5 / FRI 8-5 / SAT Closed / SUN Closed` (p.m./a.m. 표기 그대로) · `/locations/wellington/`(Selfoss) → `MON 8-6 / TUES Closed / WED 9-6 / THUR 9-6 / FRI 9-6 / SAT 7 a.m. - 1 p.m. / SUN Closed` | ★ | 실측; `location_page.html:42-55` |
| L3 | 지금 영업 중이면 `This location is currently open`, 아니면 `Sorry, this location is currently closed`가 보인다 | **시각 고정 필수.** 수 10:00 → 6곳 모두 open / 수 23:00 → 6곳 모두 closed | ★ | 실측(시각 모의); `locations/models.py:185-196` |
| L4 | 영업 종료 시각 정각에는 아직 열려 있다 (경계) | 월 18:00 → Reykjavik open (MON 9 a.m. - 6 p.m.). 한 칸 뒤 18:01 → closed(**추측**, 18:00은 실측). 일 12:00 → Vik open (SUN 9 a.m. - noon, 정각 포함) | ★ | 실측(18:00, 일 12:00); `locations/models.py:192-193`(`lte`/`gte` 포함) |
| L5 | 요일마다 열린 곳이 다르다 | 일 12:00 → open: Vik만 / closed: Hof, Reykjavik, Selfoss, Höfn, Akranes · 월 08:00 → open: Hof, Vik, Selfoss / closed: Reykjavik, Höfn, Akranes | ★ | 실측(시각 모의) |
| L5b | **[원본버그]** 화요일과 목요일에는 모든 매장이 닫힘으로 나온다 | 시각 화 10:00, 목 10:00 → 6곳 모두 closed. 원인: `is_open()`이 `strftime('%a')`(TUE·THU)로 찾는데 DB 요일값은 TUES·THUR라 맞는 줄이 없다. 새 판에서 고쳐지면 테스트가 실패하며 그때 사람이 정한다(원본 재현 vs 수용) | ★ | 실측(`Test/test-map.md`); `locations/models.py:185-196`. 번호 재사용 금지 규칙 때문에 L5b로 두고, 테스트는 `test_l5_tuesday_and_thursday_are_always_closed` |
| L6 | 영업시간이 없는 요일은 `Closed`로 보인다 | 위 L2의 `Closed` 칸들(Reykjavik 일, Vik 금, Hof 토·일, Selfoss 화·일) | | 실측 |
| L7 | 매장 화면에 주소가 줄마다 보인다 | `/locations/reykjavik/` → `Laugavegur 36,` / `101 Reykjavík,` / `Iceland` (한국어 아닌 기호 `í` 포함 글자 그대로) | | 실측 |
| L8 | 없는 매장을 열면 404이다 | `/locations/nope/` → 404 | | 코드. **추측** |

## 6. 검색 (S)

검색 결과 항목은 `Bread <이름>`(빵), `Blog post: <제목>`, `Location: <이름>`처럼 앞말이 붙고, 결과는 **경로 순서**(빵 → 매장 → 블로그)로 나온다. 검색은 Wagtail DB 검색을 쓴다.

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| S1 | 검색어 없이 열면 안내가 나온다 | `/search/` → `Search results` / `You didn’t search for anything!` (작은따옴표가 `’`) | ★ | 실측; `search_results.html:35` |
| S2 | `bread`로 검색하면 맞는 빵과 글이 나온다 | `/search/?q=bread` → 6건: `Bread Bagel`, `Bread Black bread`, `Blog post: Bread and Circuses`, `Blog post: The Great Icelandic Baking Show`, `Blog post: The Joy of (Baking) Soda`, `Blog post: The Greatest Thing Since Sliced Bread` / `You searched for “bread”` | ★ | 실측 |
| S3 | `yeast` → 글 1건 | `/search/?q=yeast` → `Blog post: Tracking Wild Yeast` 1건 | ★ | 실측 |
| S4 | 매장 이름으로 찾으면 매장이 나온다 | `/search/?q=Reykjavik` → `Location: Reykjavik` 1건 | ★ | 실측 |
| S5 | 빵 이름으로 찾으면 빵이 나온다 | `/search/?q=Anadama` → `Bread Anadama` 1건 / `?q=bagel` → `Bread Bagel` 1건 | ★ | 실측 |
| S6 | 없는 단어는 결과 없음이 나온다 | `/search/?q=zzzz` → `No results found` | ★ | 실측 |
| S7 | 여러 종류가 섞여 나온다 | `/search/?q=iceland` → 7건: `Location: Hof`, `Reykjavik`, `Vik`, `Selfoss`, `Höfn`, `Akranes`, 그리고 `Blog post: The Great Icelandic Baking Show` (매장 6 → 블로그 1 순서) | ★ | 실측 |
| S8 | `cake` → 매장 6곳과 글 2건 | `/search/?q=cake` → `Location: …` 6곳(S7과 같은 순서) + `Blog post: The Greatest Thing Since Sliced Bread`, `Blog post: Desserts with Benefits` = 8건 | ★ | 실측 |
| S9 | 결과가 10개를 넘으면 쪽으로 나뉜다 | 지금 데이터로는 최대 8건이라 **쪽이 생기지 않는다.** 경계값 데이터를 추가해야 한다: 같은 단어를 가진 글 10개 → 1쪽 10개 · 11개 → 1쪽 10개 + 2쪽 1개 | ★ | 코드 `search/views.py:48`. **추측**(실행 못 함) |
| S10 | 쪽 번호가 이상해도 깨지지 않는다 | `?q=bread&page=abc` / `page=99` / `page=0` / `page=-1` → 모두 200 / 6건(지금 데이터에서는 모두 1쪽과 같다) | ★ | 실측(지금 데이터); 11건 이상일 때의 마지막 쪽 동작은 코드. **추측** |
| S11 | **[원본버그]** 공백만 넣고 검색하면 오류가 난다 | `/search/?q=%20` → 화면 대신 `AttributeError`(서버 오류). 원본의 Wagtail DB 검색 백엔드가 낸 오류다. 새 판에서 달라질 수 있어 **사람이 결정**(질문 3) | ★ | 실측; `search/views.py:19-35` |
| S12 | `a`처럼 짧은 글자는 글 5건만 나온다 | `/search/?q=a` → `Blog post:` 5건(Tracking Wild Yeast, Bread and Circuses, Icelandic Baking Show, Sliced Bread, Desserts with Benefits). 빵·매장은 안 나온다 **[원본 특성]** | ★ | 실측 |
| S13 | 일반 페이지(소개 등)는 검색되지 않는다 | `/search/?q=wagtail` → `No results found`(소개 화면에 `Wagtail`이 있어도 결과 0건) **[원본 특성]**: 검색 대상이 블로그·빵·매장뿐이다 | ★ | 실측; `search/views.py:23-33` |
| S14 | 검색 화면에도 메뉴와 푸터가 있다 | `/search/?q=bread` → M1의 메뉴 6개 + X1 푸터 | | 실측 |

## 7. 문의 (C)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| C1 | 문의 화면에 안내문과 입력칸 5개가 보인다 | `/contact-us/` → 안내 `We'd love to hear from you! …` / 칸 순서: `Subject *`, `Your Name *`, `Your Email *`(처음 값 `you@example.com`), `Purpose *`(선택: Comment, Question, Feedback), `Body *`(안내문 `What's on your mind?`) / 보내기 단추 | ★ | 실측; `base/models.py:330-367` |
| C2 | 올바르게 보내면 감사 화면이 뜬다 | POST `/contact-us/` `subject=Hi, your_name=Kim, your_email=k@example.com, purpose=Comment, body=Hello` → 200 / `Thanks!` / `We've received your message and will get back to you shortly.` | ★ | 실측 |
| C3 | 보낸 문의가 저장된다 | C2 뒤 → 저장된 문의 수 +1(1개 → 2개, 복사 DB 기준) | ★ | 실측 |
| C4 | 보낸 문의가 메일로 나간다 | C2 뒤(메일 보관 방식 `locmem`) → 메일 1통 / 제목 `Contact message from Wagtail Demo site` / 받는 곳 `us@example.com` / 보내는 곳 `you@example.com` | ★ | 실측; fixture의 폼 설정 |
| C5 | 빈칸·잘못된 메일로 보내면 같은 화면에 오류가 뜬다 | POST `subject=""`, `your_name=""`, `your_email=bad`, `purpose=Comment`, `body=""` → 200 / 문구 `This field is required.` / 감사 화면 아님 / 저장된 문의 수 변화 없음 | ★ | 실측 |
| C6 | 선택지에 없는 목적은 받지 않는다 | POST `purpose=Bogus`(나머지 올바름) → 감사 화면이 아님 / 저장된 문의 수 변화 없음 | ★ | 실측 |

## 8. 갤러리 · 소개 · 공통 (G / X)

| 번호 | 유저가 하는 일 → 보이는 결과 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| G1 | 갤러리에 제목, 소개, 그림 이름이 이 순서로 보인다 | `/gallery/` → `Gallery` / `Some of our best-baked images, from around the world.` / 그림 11개: Breads 1, Breads 2, Breads 3, Breads 4, Breads 5, Breads 6, Yeast, Bedouins, Ølandshvedebrød, Soda Bread, Sandwich Bread | ★ | 실측; `base/models.py:286-327`, `templatetags/gallery_tags.py` |
| G2 | 소개 화면에 제목과 본문이 보인다 | `/about/` → `About` / `Welcome to the Wagtail Demo Site!` / 본문 첫 줄 `If you've gotten this far, congratulations - you're running an instance of a killer content management system …` / 목록 첫 항목 `Focus on content creators/managers, rather than developers (but developer-friendly!)` | | 실측 |
| X1 | 모든 화면 맨 아래에 푸터 문구가 있다 | `/`, `/blog/`, `/breads/`, `/about/` … → `Copyright The Wagtail Bakery, 2019. All rights reserved.` / `"If you read a lot you're well read / If you eat a lot you're well bread."` | | 실측; `templates/includes/footer.html:32`, `navigation_tags.py:95` |
| X2 | 사이트맵 목록이 있다 | `/sitemap.xml` → 200 / `<url>` 30개 / 경로 순서: `/`, `/breads/`, 빵 11개(Anadama…Bolani 이름순 slug), `/locations/`, 매장 6개(`new-york, reykjavik, london, wellington, hofn, akranes`), `/blog/`, 글 6개(`wild-yeast, bread-circuses, icelandic-baking, joy-baking-soda, sliced-bread, desserts-benefits`), `/gallery/`, `/contact-us/`, `/about/` (호스트 `127.0.0.1:8000`은 비교하지 않는다) | ★ | 실측; `bakerydemo/urls.py:23` |
| X3 | 없는 주소는 404 화면이 뜬다 | `/nonexistent/` → 404 / `Page not found` / `Sorry, this page could not be found.` / 메뉴 6개 / 푸터(DEBUG=False일 때) | ★ | 실측(DEBUG 끈 상태) |
| X4 | 홈의 `/home/` 같은 내부 경로는 열리지 않는다 | `/home/` → 404 | | 실측 |

## 9. 외부 연동 API (P)

모두 JSON이고 `Content-Type: application/json`이다. 주소는 경로만 비교하고, `detail_url`·`html_url`의 호스트(`127.0.0.1:8000`)는 떼고 비교한다.

| 번호 | 요청 → 응답 | 정답 데이터셋 | ★ | 근거 |
|---|---|---|---|---|
| P1 | `GET /api/v2/pages/` → 쪽 목록 | 200 / `meta.total_count` = **30** / 항목은 기본 **20개** / 항목의 키: `id`, `meta`, `title` / `meta` 키: `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale` | ★ | 실측; `bakerydemo/api.py` |
| P2 | 목록 항목의 값 | 앞 3개: `{id 60, type base.HomePage, slug home, title "Welcome to the Wagtail Bakery!", html_url /}`, `{id 3, breads.BreadsIndexPage, breads, "Breads", /breads/}`, `{id 34, breads.BreadPage, anadama-bread, "Anadama", /breads/anadama-bread/, first_published_at 2019-02-10T13:00:21.882000Z, locale en}` | ★ | 실측 |
| P3 | 앞 20개의 순서 | id 순서: 60, 3, 34, 35, 36, 37, 39, 40, 42, 49, 53, 57, 59, 63, 64, 65, 66, 67, 78, 79 (홈, 빵 목록, 빵 11개, 매장 목록, 매장 6개) — 블로그·갤러리 등은 20개 밖이라 다음 쪽 | ★ | 실측 |
| P4 | `?limit=3` → 3개 | 앞 3개(P2)와 같고 `meta.total_count`는 30 그대로 | ★ | 실측 |
| P5 | `?limit=1000` → 오류 | 400 / `{"message": "limit cannot be higher than 20"}` | ★ | 실측 |
| P6 | `?offset=29` → 마지막 1개 | 200 / 항목 1개 / `total_count` 30 | ★ | 실측 |
| P7 | `?type=breads.BreadPage` → 빵만 | 200 / `total_count` 11 / 항목 11개 | ★ | 실측 |
| P8 | `?search=bread` → 검색 | 200 / `total_count` 6 / 앞 3개: Bagel(39), Black bread(57), Bread and Circuses(68) | ★ | 실측 |
| P9 | `GET /api/v2/pages/34/` → 쪽 상세 | 200 / 키: `id, meta, title` / `meta` 키: `type, detail_url, html_url, slug, show_in_menus, seo_title, search_description, first_published_at, alias_of, parent, locale` / `show_in_menus` false / `search_description` `""` / `alias_of` null / `parent` = `{id 3, type breads.BreadsIndexPage, html_url /breads/, title "Breads"}` | ★ | 실측 |
| P10 | 없는 쪽 번호 → 404 | `/api/v2/pages/9999/` → 404 / `{"message": "No Page matches the given query."}` | ★ | 실측 |
| P11 | **[원본 특성]** 모델 필드는 API에 내놓지 않는다 | `?type=breads.BreadPage&fields=origin,bread_type` → 400 / `{"message": "unknown fields: bread_type, origin"}` / `?type=blog.BlogPage&order=-date_published` → 400 / `{"message": "cannot order by 'date_published' (unknown field)"}` | ★ | 실측 |
| P12 | `GET /api/v2/images/` → 그림 목록 | 200 / `total_count` **37** / 키 `id, meta, title` / `meta` 키: `type, detail_url, tags, download_url` / 앞 2개: `{id 8, "Roberta Johnson", download_url /media/original_images/roberta_johnson.jpeg}`, `{id 9, "Breads 1", /media/original_images/breads1.jpg}` | ★ | 실측 |
| P13 | `GET /api/v2/documents/` → 문서 목록 | 200 / `total_count` 0 / `items` [] | ★ | 실측 |

## 10. 데이터 수치 (D) — "DB가 그대로"의 기준

완료 조건 3("API 응답과 DB 데이터 그대로")을 지키는 줄이다. 실측은 `bakerydemodb` 복사본 기준이다.

| 번호 | 확인할 것 | 정답 | ★ | 근거 |
|---|---|---|---|---|
| D1 | 전체 쪽 수 | **31**(뿌리 쪽 1 + 보이는 쪽 30) | ★ | 실측 |
| D2 | 쪽 종류별 수 | HomePage 1 / BreadsIndexPage 1 / BreadPage 11 / LocationsIndexPage 1 / LocationPage 6 / BlogIndexPage 1 / BlogPage 6 / GalleryPage 1 / FormPage 1 / StandardPage 1 (합 30) | ★ | 실측 |
| D3 | 공개 상태 | 위 30쪽이 모두 공개(live) | ★ | 실측 |
| D4 | 그림 수 | **37** | ★ | 실측 |
| D5 | 문서 수 | 0 | | 실측 |
| D6 | 사람(저자) | 4명: Roberta Johnson, Olivia Ava, Lightnin' Hopkins, Muddy Waters | | 실측 |
| D7 | 태그 수 | 13(블로그 글에 걸린 것은 8개: B4) | | 실측 |
| D8 | 문의 폼 필드 | `Subject`(singleline, 필수), `Your Name`(singleline, 필수), `Your Email`(email, 필수), `Purpose`(dropdown, 필수), `Body`(multiline, 필수) | ★ | 실측 |
| D9 | 푸터 문구 1개 | `FooterText` 1개 | | 실측 |
| D10 | 저장된 문의 | 1건(**fixture에 들어 있는지 복사 DB에만 있는지는 추측**; 테스트 DB에서 처음 확인) | | 실측(복사 DB) |

---

## 요약 표 (영역별 줄 수)

| 영역 | 번호 | 줄 수 | ★ 줄 수 | 비고 |
|---|---|---|---|---|
| 메뉴 · ☰ | M1~M6 | 6 | 2 | M4(실제 열림)는 JS 실행이 필요 |
| 홈 | H1~H5 | 5 | 3 | |
| 블로그 | B1~B11 | 11 | 8 | `[원본버그]` B5(+H4) |
| 빵 | R1~R8 | 8 | 3 | 12/13개 경계는 데이터 추가 필요 |
| 매장 | L1~L8, L5b | 9 | 5 | 시각 고정 필수 |
| 검색 | S1~S14 | 14 | 13 | S9는 데이터 추가 필요, `[원본버그]` S11 |
| 문의 | C1~C6 | 6 | 6 | |
| 갤러리 · 소개 · 공통 | G1~G2, X1~X4 | 6 | 3 | |
| API | P1~P13 | 13 | 13 | |
| 데이터 수치 | D1~D10 | 10 | 5 | |
| **합계** | | **88** | **61** | |

## 추측으로 남은 항목 (직접 실행해 확인하지 못함)

| 번호 | 무엇이 추측인가 | 확인하는 방법 |
|---|---|---|
| R3, R4 | 빵 12·13개일 때 쪽 나누기, `page=99/abc` 동작 | 원본에서 테스트 데이터를 넣고 실행 |
| S9, S10 | 검색 결과가 10개를 넘을 때 쪽 나누기와 마지막 쪽 | 같은 단어의 글을 11개 만들어 실행 |
| L4(18:01) | 종료 1분 뒤 닫힘 | 시각을 18:01로 고정해 실행 |
| B11, R8, L8 | 없는 글/빵/매장 404 | 원본에서 실행 |
| M2(상세 화면) | 메뉴가 모든 상세 화면에서 같은가 | 원본에서 실행 |
| D10, 전체 | fixture를 테스트 DB에 로드했을 때 복사 DB와 값이 같은가, 검색 색인(`update_index`)이 필요한가 | 테스트 단계의 첫 일 |

## 내 결정이 필요한 것 (역질문)

1. **데이터 방식**: fixture(예제 데이터)를 기본으로 쓰고 경계값만 더하는 방식(권장)으로 갈까요, fixture만 쓸까요? 근거는 `agents.md` §4입니다. 권장은 "fixture + 경계값 추가"입니다. 이유는 D1~D4의 수치와 R3·S9의 경계값을 둘 다 지키려면 둘이 모두 필요해서입니다.
2. **☰ 열림(M4)**: test client는 JS를 실행하지 못합니다. (A) 수동으로 직접 확인한다, (B) 브라우저 자동화(Playwright 등)를 별도로 만든다, (C) M3(마크업 존재)까지만 자동으로 지킨다. 권장은 **C + A**입니다(설치할 것이 없고, JS 교체 때 수동으로 한 번 보면 됩니다). 새 판에서 jQuery를 걷어내면 M3의 `data-toggle` 속성 이름이 바뀔 수 있어, M3의 기대값을 어디까지 못 박을지도 알려 주세요(예: `data-toggle`을 `data-bs-toggle`로 바꿔도 통과시킬까요?).
3. **공백만 넣은 검색(S11)**: 원본은 오류(`AttributeError`)입니다. 새 판에서 정상 응답이 되면 이 테스트가 실패합니다. (A) 오류까지 지킨다(완료 조건 2에 가장 엄격), (B) "오류가 나지 않아도 통과, 결과 화면 또는 안내가 나오면 됨"으로 약하게 둔다. 권장은 **B**입니다. 오류를 일부러 지키는 것은 유저에게 이득이 없기 때문입니다.
4. **원본 특성 줄([원본버그]/[원본 특성])**: B5(태그 화면 순서), H4(홈 블로그 순서), S12(짧은 글자 검색), S13(소개 화면 검색 제외), P11(API가 모델 필드를 안 내놓음)은 원본 그대로 지킵니다. 새 판이 달라졌을 때 "원본을 재현"으로 기본 처리할까요, 아니면 그때마다 묻기만 할까요?
5. **API `meta` 필드**: 새 판은 API 응답에 키가 더 붙을 수 있습니다. (A) 원본 키 전부가 **있고 값이 같으면** 통과(추가 키 허용), (B) 키 집합이 정확히 같아야 통과. 완료 조건 3("항목 이름과 값이 그대로")에는 B가 엄격하고 A가 현실적입니다. 권장은 **A**입니다.
6. **줄 범위**: 87줄 중 줄여야 하거나 더할 것이 있나요? 지금은 `/admin/`을 뺐고(범위 밖), 이미지 렌더링 결과(크기·파일 이름)와 `/documents/` 다운로드도 뺐습니다. 넣을까요?
