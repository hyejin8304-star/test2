"""뮤테이션 점검 — 앱 코드에 버그를 한 번에 하나만 넣고, 그 기능의 테스트가 FAIL 하는지 본다.

    .\\.venv\\Scripts\\python.exe Test\\tools\\mutate.py [번호 ...]

- 버그는 파일의 글자를 한 번 바꾸는 것이다. 끝나면 (실패해도) git restore 로 되돌리고 git diff 로 확인한다.
- 앱 파일은 git 이 추적하는 것만 대상이다. 결과는 Test/mutation-report.md 에 쓴다.
"""

import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
PY = os.path.join(ROOT, '.venv', 'Scripts', 'python.exe')
APP = 'bakerydemo/'
T = 'bakerydemo/templates/'

# (번호, 넣을 버그 설명, 파일, 바꿀 글자, 새 글자, 돌릴 테스트 모듈, 잡아야 할 테스트 이름 앞부분)
MUTATIONS = [
    ('M3', '☰ 단추의 data-toggle 값을 collapse → dropdown', T + 'includes/header.html', 'data-toggle="collapse"', 'data-toggle="dropdown"', 'test_menu', 'test_m3_'),
    ('H2', '홈 대표 빵 4개 → 5개', T + 'base/home_page.html', 'featured_section_1.specific.children|slice:"4"', 'featured_section_1.specific.children|slice:"5"', 'test_home', 'test_h2_'),
    ('H3', '홈 대표 매장 3곳 → 4곳', T + 'base/home_page.html', 'featured_section_2.specific.children|slice:"3"', 'featured_section_2.specific.children|slice:"4"', 'test_home', 'test_h3_'),
    ('H4', '홈 블로그 6개 → 5개', T + 'base/home_page.html', 'featured_section_3.specific.children|slice:"6"', 'featured_section_3.specific.children|slice:"5"', 'test_home', 'test_h4_'),
    ('B1', '블로그 목록 정렬 -date_published → date_published', APP + 'blog/models.py', "            '-date_published')", "            'date_published')", 'test_blog', 'test_b1_'),
    ('B2', '블로그 소개 15단어 → 14단어', T + 'blog/blog_index_page.html', 'truncatewords:15', 'truncatewords:14', 'test_blog', 'test_b2_'),
    ('B3', '저자 구분 쉼표 → 슬래시', T + 'blog/blog_index_page.html', '{{ author }}{% if not forloop.last %}, {% endif %}', '{{ author }}{% if not forloop.last %} / {% endif %}', 'test_blog', 'test_b3_'),
    ('B4', '태그 단추 정렬을 거꾸로', APP + 'blog/models.py', 'tags = sorted(set(tags))', 'tags = sorted(set(tags), reverse=True)', 'test_blog', 'test_b4_'),
    ('B5', '태그 화면이 태그로 거르지 않음', APP + 'blog/models.py', '            posts = posts.filter(tags=tag)', '            posts = posts', 'test_blog', 'test_b5_'),
    ('B6', '(B5와 같은 버그가 태그별 글도 깨는지)', APP + 'blog/models.py', '            posts = posts.filter(tags=tag)', '            posts = posts', 'test_blog', 'test_b6_'),
    ('B7', '끝 슬래시 자동 붙임(APPEND_SLASH)을 끔', APP + 'settings/base.py', 'ALLOWED_HOSTS = []', 'ALLOWED_HOSTS = []\nAPPEND_SLASH = False', 'test_blog', 'test_b7_'),
    ('B8', '없는 태그 안내 문구 변경', APP + 'blog/models.py', "'There are no blog posts tagged with \"{}\"'", "'No posts tagged \"{}\"'", 'test_blog', 'test_b8_'),
    ('B9', '/blog/tags/ 경로를 다른 주소로', APP + 'blog/models.py', "@route(r'^tags/$', name='tag_archive')", "@route(r'^tagz/$', name='tag_archive')", 'test_blog', 'test_b9_'),
    ('B10', '글 화면에 태그를 1개만 보임', T + 'blog/blog_page.html', '{% for tag in page.get_tags  %}', '{% for tag in page.get_tags|slice:":1" %}', 'test_blog', 'test_b10_'),
    ('R1', '빵 목록 정렬을 거꾸로', APP + 'breads/models.py', "order_by('-first_published_at')", "order_by('first_published_at')", 'test_breads', 'test_r1_'),
    ('R3', '빵 쪽 크기 12 → 13', APP + 'breads/models.py', 'Paginator(self.get_breads(), 12)', 'Paginator(self.get_breads(), 13)', 'test_breads', 'test_r3_'),
    ('R4', '쪽 번호가 숫자가 아니면 마지막 쪽', APP + 'breads/models.py', '        except PageNotAnInteger:\n            pages = paginator.page(1)', '        except PageNotAnInteger:\n            pages = paginator.page(paginator.num_pages)', 'test_breads', 'test_r4_'),
    ('L2', '영업시간에 여는 시각 대신 닫는 시각', T + 'locations/location_page.html', '{{ hours.opening_time }}', '{{ hours.closing_time }}', 'test_locations', 'test_l2_'),
    ('L3', '영업 중 판정이 늘 False', APP + 'locations/models.py', '            return True\n        except LocationOperatingHours.DoesNotExist:', '            return False\n        except LocationOperatingHours.DoesNotExist:', 'test_locations', 'test_l3_'),
    ('L4', '종료 시각 정각 제외(gte → gt)', APP + 'locations/models.py', 'closing_time__gte=current_time', 'closing_time__gt=current_time', 'test_locations', 'test_l4_'),
    ('L5', '요일을 월요일로 고정', APP + 'locations/models.py', 'day=current_day,', "day='MON',", 'test_locations', 'test_l5_'),
    ('S1', '검색어 없음 안내 문구 변경', T + 'search/search_results.html', 'You didn’t search for anything!', 'Nothing searched', 'test_search', 'test_s1_'),
    ('S2', '검색에서 블로그 제외', APP + 'search/views.py', 'blog_page_ids = [p.page_ptr.id for p in blog_results]', 'blog_page_ids = []', 'test_search', 'test_s2_'),
    ('S3', '(S2와 같은 버그가 yeast 검색도 깨는지)', APP + 'search/views.py', 'blog_page_ids = [p.page_ptr.id for p in blog_results]', 'blog_page_ids = []', 'test_search', 'test_s3_'),
    ('S4', '검색에서 매장 제외', APP + 'search/views.py', 'location_result_ids = [p.page_ptr.id for p in location_results]', 'location_result_ids = []', 'test_search', 'test_s4_'),
    ('S5', '검색에서 빵 제외', APP + 'search/views.py', 'bread_page_ids = [p.page_ptr.id for p in bread_results]', 'bread_page_ids = []', 'test_search', 'test_s5_'),
    ('S6', '결과 없음 문구 변경', T + 'search/search_results.html', 'No results found', 'Nothing here', 'test_search', 'test_s6_'),
    ('S7', '(S4와 같은 버그가 iceland 검색도 깨는지)', APP + 'search/views.py', 'location_result_ids = [p.page_ptr.id for p in location_results]', 'location_result_ids = []', 'test_search', 'test_s7_'),
    ('S8', '(S4와 같은 버그가 cake 검색도 깨는지)', APP + 'search/views.py', 'location_result_ids = [p.page_ptr.id for p in location_results]', 'location_result_ids = []', 'test_search', 'test_s8_'),
    ('S9', '검색 쪽 크기 10 → 11', APP + 'search/views.py', 'Paginator(search_results, 10)', 'Paginator(search_results, 11)', 'test_search', 'test_s9_'),
    ('S10', '범위 밖 쪽 번호면 1쪽', APP + 'search/views.py', '    except EmptyPage:\n        search_results = paginator.page(paginator.num_pages)', '    except EmptyPage:\n        search_results = paginator.page(1)', 'test_search', 'test_s10_'),
    ('S12', '제목에 검색어가 든 일반 쪽도 결과에 넣음(a 검색)', APP + 'search/views.py', 'search_results = Page.objects.live().filter(id__in=page_ids)', 'search_results = Page.objects.live().filter(id__in=page_ids) | Page.objects.live().filter(title__icontains=search_query)', 'test_search', 'test_s12_'),
    ('S13', '(S12와 같은 버그가 wagtail 검색도 깨는지)', APP + 'search/views.py', 'search_results = Page.objects.live().filter(id__in=page_ids)', 'search_results = Page.objects.live().filter(id__in=page_ids) | Page.objects.live().filter(title__icontains=search_query)', 'test_search', 'test_s13_'),
    ('C1', '문의 폼 칸 순서를 거꾸로', APP + 'base/models.py', '    thank_you_text = RichTextField(blank=True)\n',
     '    thank_you_text = RichTextField(blank=True)\n\n    def get_form(self, *args, **kwargs):\n        form = super().get_form(*args, **kwargs)\n        form.fields = dict(reversed(list(form.fields.items())))\n        return form\n', 'test_contact', 'test_c1_'),
    ('C2', '감사 화면에서 감사 문구 제거', T + 'base/form_page_landing.html', '{{ page.thank_you_text|richtext }}', '', 'test_contact', 'test_c2_'),
    ('C3', '문의를 저장하지 않고 메일도 보내지 않음', APP + 'base/models.py', '    thank_you_text = RichTextField(blank=True)\n',
     '    thank_you_text = RichTextField(blank=True)\n\n    def process_form_submission(self, form):\n        return None\n', 'test_contact', 'test_c3_'),
    ('C4', '(C3과 같은 버그가 메일도 막는지)', APP + 'base/models.py', '    thank_you_text = RichTextField(blank=True)\n',
     '    thank_you_text = RichTextField(blank=True)\n\n    def process_form_submission(self, form):\n        return None\n', 'test_contact', 'test_c4_'),
    ('C5', '모든 칸을 선택 입력으로 바꿈', APP + 'base/models.py', '    thank_you_text = RichTextField(blank=True)\n',
     '    thank_you_text = RichTextField(blank=True)\n\n    def get_form(self, *args, **kwargs):\n        form = super().get_form(*args, **kwargs)\n        for f in form.fields.values():\n            f.required = False\n        return form\n', 'test_contact', 'test_c5_'),
    ('C6', '목적 칸이 아무 글자나 받음', APP + 'base/models.py', '    thank_you_text = RichTextField(blank=True)\n',
     '    thank_you_text = RichTextField(blank=True)\n\n    def get_form(self, *args, **kwargs):\n        from django import forms as _forms\n        form = super().get_form(*args, **kwargs)\n        form.fields["purpose"] = _forms.CharField()\n        return form\n', 'test_contact', 'test_c6_'),
    ('G1', '갤러리 그림 이름 대신 번호', T + 'tags/gallery.html', '{{ img.title }}', '{{ img.id }}', 'test_misc', 'test_g1_'),
    ('X2', '사이트맵 주소 제거', APP + 'urls.py', "    path('sitemap.xml', sitemap),\n", '', 'test_misc', 'test_x2_'),
    ('X3', '404 화면 제목 변경', T + '404.html', '<h1>Page not found</h1>', '<h1>Oops</h1>', 'test_misc', 'test_x3_'),
    ('P1', 'API 쪽 목록 항목에서 detail_url 제거', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    listing_default_fields = ['id', 'type']\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p1_'),
    ('P2', '(P1과 같은 버그가 항목 값도 깨는지)', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    listing_default_fields = ['id', 'type']\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p2_'),
    ('P3', 'API 쪽 목록을 id 내림차순으로', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    def get_queryset(self):\n        return super().get_queryset().order_by('-id')\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p3_'),
    ('P4', '(P1과 같은 버그가 limit=3도 깨는지)', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    listing_default_fields = ['id', 'type']\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p4_'),
    ('P5', 'API 최대 limit 20 → 50(WAGTAILAPI_LIMIT_MAX)', APP + 'settings/base.py', 'WAGTAIL_SITE_NAME = "bakerydemo"', 'WAGTAIL_SITE_NAME = "bakerydemo"\nWAGTAILAPI_LIMIT_MAX = 50', 'test_api', 'test_p5_'),
    ('P6', '(P3과 같은 버그가 offset=29도 깨는지)', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    def get_queryset(self):\n        return super().get_queryset().order_by('-id')\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p6_'),
    ('P7', 'API 쪽 목록이 type 요청을 무시', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    def get_queryset(self):\n        from wagtail.core.models import Page\n        return Page.objects.live().public().filter(depth__gt=1)\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p7_'),
    ('P8', '(P7과 같은 버그가 search도 깨는지)', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    filter_backends = []\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p8_'),
    ('P9', '쪽 상세의 meta 항목을 type · detail_url 로 줄임', APP + 'api.py', "api_router.register_endpoint('pages', PagesAPIViewSet)", "class _M(PagesAPIViewSet):\n    meta_fields = ['type', 'detail_url']\n\n\napi_router.register_endpoint('pages', _M)", 'test_api', 'test_p9_'),
    ('P12', 'API 그림 목록 제거', APP + 'api.py', "api_router.register_endpoint('images', ImagesAPIViewSet)", '', 'test_api', 'test_p12_'),
    ('P13', 'API 문서 목록 제거', APP + 'api.py', "api_router.register_endpoint('documents', DocumentsAPIViewSet)", '', 'test_api', 'test_p13_'),
    ('P11', 'API 가 빵의 origin · bread_type 필드를 내놓음', APP + 'breads/models.py', "    ingredients = ParentalManyToManyField('BreadIngredient', blank=True)", "    ingredients = ParentalManyToManyField('BreadIngredient', blank=True)\n    from wagtail.api import APIField\n    api_fields = [APIField('bread_type'), APIField('origin')]", 'test_api', 'test_p11_'),
    ('D3', 'fixture 의 첫 공개 쪽을 비공개로', APP + 'base/fixtures/bakerydemo.json', '"live": true', '"live": false', 'test_data', 'test_d3_'),
    ('D6', 'fixture 의 저자 이름 Roberta → Robert', APP + 'base/fixtures/bakerydemo.json', '"first_name": "Roberta"', '"first_name": "Robert"', 'test_data', 'test_d6_'),
    ('D8', 'fixture 의 문의 폼 칸 이름 Subject → Subject line', APP + 'base/fixtures/bakerydemo.json', '"label": "Subject"', '"label": "Subject line"', 'test_data', 'test_d8_'),
]

TAB = chr(9)
NEWLINE = chr(10)
FAIL_RE = re.compile(r'^(?:FAIL|ERROR): (\w+) \(([\w.]+)\)', re.M)


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')


def run_tests(module):
    p = subprocess.run([PY, 'manage.py', 'test', 'Test.tests.' + module], cwd=ROOT, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return p.stdout + p.stderr


def main(wanted):
    rows = []
    for number, desc, path, old, new, module, prefix in MUTATIONS:
        if wanted and number not in wanted:
            continue
        full = os.path.join(ROOT, path)
        with open(full, encoding='utf-8', newline='') as f:
            original = f.read()
        count = original.count(old)
        if count < 1:
            rows.append((number, desc, path, '(바꿀 글자를 찾지 못함)', '-', '건너뜀'))
            continue
        mutated = original.replace(old, new, 1)
        try:
            with open(full, 'w', encoding='utf-8', newline='') as f:
                f.write(mutated)
            out = run_tests(module)
        finally:
            git('restore', path)
        failed = sorted({name for name, _cls in FAIL_RE.findall(out)})
        mine = [n for n in failed if n.startswith(prefix)]
        verdict = '잡았다' if mine else ('다른 테스트만 FAIL' if failed else 'PASS(못 잡았다)')
        rows.append((number, desc, path, ', '.join(mine) or ', '.join(failed[:4]) or '-', len(failed), verdict))
        print(number, verdict, mine, flush=True)
    dirty = git('status', '--short', '--', 'bakerydemo').stdout.strip()
    print('앱 파일 변경:', dirty or '없음')
    return rows, dirty


if __name__ == '__main__':
    rows, dirty = main(set(sys.argv[1:]))
    path = os.path.join(ROOT, 'Test', 'mutation-results.tsv')
    old = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    old[line.split(TAB)[0]] = line.rstrip(NEWLINE)
    for r in rows:
        old[str(r[0])] = TAB.join(str(x) for x in r)
    with open(path, 'w', encoding='utf-8') as f:
        for m in MUTATIONS:
            if m[0] in old:
                f.write(old[m[0]] + NEWLINE)
