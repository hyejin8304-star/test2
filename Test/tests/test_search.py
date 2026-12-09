"""S 검색 — Test/checklist.md §6"""

import logging

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages
from Test.helpers.factories import add_blog_posts


class SearchFeatures(LegacySiteTestCase):
    AREA = 'search'

    def get(self, url):
        return pages.body_text(self.client.get(url))

    def results(self, url):
        return pages.search_results(self.get(url))

    def lines(self, url):
        return pages.main_lines(self.get(url))

    # 검색어 없이 열면 안내가 나온다
    def test_s1_no_query_shows_notice(self):
        self.expect('S1', self.lines('/search/'), '검색어 없는 화면')

    # `bread`로 검색하면 맞는 빵과 글이 나온다
    def test_s2_bread_finds_breads_and_posts(self):
        self.expect('S2', {'results': self.results('/search/?q=bread'),
                           'intro': [l for l in self.lines('/search/?q=bread') if l.startswith('You searched for')]},
                    'bread 검색')

    # `yeast` → 글 1건
    def test_s3_yeast_finds_one_post(self):
        self.expect('S3', self.results('/search/?q=yeast'), 'yeast 검색')

    # 매장 이름으로 찾으면 매장이 나온다
    def test_s4_location_name_finds_location(self):
        self.expect('S4', self.results('/search/?q=Reykjavik'), 'Reykjavik 검색')

    # 빵 이름으로 찾으면 빵이 나온다
    def test_s5_bread_name_finds_bread(self):
        self.expect('S5', {q: self.results('/search/?q=%s' % q) for q in ('Anadama', 'bagel')}, '빵 이름 검색')

    # 없는 단어는 결과 없음이 나온다
    def test_s6_unknown_word_shows_no_results(self):
        self.expect('S6', {'lines': self.lines('/search/?q=zzzz'), 'results': self.results('/search/?q=zzzz')}, 'zzzz 검색')

    # 여러 종류가 섞여 나온다 (매장 → 블로그 순서)
    def test_s7_mixed_kinds_in_path_order(self):
        self.expect('S7', self.results('/search/?q=iceland'), 'iceland 검색')

    # `cake` → 매장 6곳과 글 2건
    def test_s8_cake_finds_locations_and_posts(self):
        self.expect('S8', self.results('/search/?q=cake'), 'cake 검색')

    # 결과가 10개를 넘으면 쪽으로 나뉜다 — 10개와 11개 경계
    def test_s9_ten_results_are_one_page(self):
        add_blog_posts(10)
        self.expect('S9:10', {'page1': len(self.results('/search/?q=zymurgy')),
                              'page2': self.results('/search/?q=zymurgy&page=2')}, '10건 상태')

    # 결과가 10개를 넘으면 쪽으로 나뉜다 — 11개: 1쪽 10건, 2쪽 1건
    def test_s9_eleven_results_split_into_two_pages(self):
        add_blog_posts(11)
        self.expect('S9:11', {'page1': len(self.results('/search/?q=zymurgy')),
                              'page2': self.results('/search/?q=zymurgy&page=2')}, '11건 상태')

    # 쪽 번호가 이상해도 깨지지 않는다 (지금 데이터에서 bread 6건)
    def test_s10_odd_page_numbers_do_not_break(self):
        out = {}
        for p in ('abc', '99', '0', '-1'):
            r = self.client.get('/search/?q=bread&page=%s' % p)
            out[p] = {'status': r.status_code, 'count': len(pages.search_results(pages.body_text(r)))}
        self.expect('S10', out, '이상한 쪽 번호')

    # 쪽 번호가 이상해도 깨지지 않는다 (11건일 때 마지막 쪽)
    def test_s10_odd_page_numbers_with_eleven_results(self):
        add_blog_posts(11)
        out = {}
        for p in ('abc', '99', '0', '-1', '2'):
            r = self.client.get('/search/?q=zymurgy&page=%s' % p)
            out[p] = {'status': r.status_code, 'count': len(pages.search_results(pages.body_text(r)))}
        self.expect('S10:11', out, '11건 상태의 쪽 번호')

    # [원본버그] 공백만 넣고 검색하면 오류가 난다 — 약하게: 오류가 나지 않아도 통과(결정 3)
    def test_s11_blank_query_is_error_or_ok(self):
        logging.disable(logging.CRITICAL)  # 원본이 내는 서버 오류 로그가 화면을 채우지 않게
        try:
            r = self.client.get('/search/?q=%20')
        except AttributeError:
            return  # 원본이 낸 오류. 새 판에서 정상 응답이 되어도 통과한다.
        finally:
            logging.disable(logging.NOTSET)
        self.assertEqual(200, r.status_code, 'S11 공백 검색: 오류 화면(%s)' % r.status_code)

    # `a`처럼 짧은 글자는 글 5건만 나온다 [원본 특성]
    def test_s12_single_letter_finds_five_posts_only(self):
        self.expect('S12', self.results('/search/?q=a'), 'a 검색')

    # 일반 페이지(소개 등)는 검색되지 않는다 [원본 특성]
    def test_s13_standard_pages_are_not_searched(self):
        self.expect('S13', {'lines': self.lines('/search/?q=wagtail'), 'results': self.results('/search/?q=wagtail')},
                    'wagtail 검색')

    # 검색 화면에도 메뉴와 푸터가 있다
    def test_s14_search_screen_has_menu_and_footer(self):
        html = self.get('/search/?q=bread')
        self.expect('S14', {'menu': pages.menu_items(html), 'footer': pages.footer_lines(html)}, '검색 화면의 메뉴 · 푸터')
