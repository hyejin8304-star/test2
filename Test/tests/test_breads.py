"""R 빵 — Test/checklist.md §4"""

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages
from Test.helpers.factories import add_breads


class BreadFeatures(LegacySiteTestCase):
    AREA = 'breads'

    def get(self, url):
        return pages.body_text(self.client.get(url))

    def page_view(self, url):
        html = self.get(url)
        cards = pages.bread_cards(html)
        return {'count': len(cards), 'first': cards[0]['name'] if cards else None,
                'last': cards[-1]['name'] if cards else None, 'pagination': pages.pagination_lines(html)}

    # 빵 목록은 처음 공개된 순서의 역순이다 (저장(이름) 순서와 반대)
    def test_r1_list_is_newest_published_first(self):
        self.expect('R1', [c['name'] for c in pages.bread_cards(self.get('/breads/'))], '빵 목록 순서')

    # 빵마다 원산지와 종류가 보인다
    def test_r2_each_bread_shows_origin_and_type(self):
        self.expect('R2', pages.bread_cards(self.get('/breads/')), '빵 카드')

    # 빵 목록은 12개가 넘으면 쪽으로 나뉜다 (11개일 때는 1쪽만) — 11개와 12개: 한 칸 위가 아직 1쪽
    def test_r3_eleven_and_twelve_breads_are_one_page(self):
        self.expect('R3:11', self.page_view('/breads/'), '11개 상태')
        add_breads(1)
        self.expect('R3:12', {'page1': self.page_view('/breads/'), 'page2': self.page_view('/breads/?page=2')},
                    '12개 상태(2쪽을 열어도 1쪽과 같다)')

    # 빵 목록은 12개가 넘으면 쪽으로 나뉜다 — 13개: 1쪽 12개, 2쪽 1개
    def test_r3_thirteen_breads_split_into_two_pages(self):
        add_breads(2)
        self.expect('R3:13', {'page1': self.page_view('/breads/'), 'page2': self.page_view('/breads/?page=2')},
                    '13개 상태')

    # 쪽 번호가 이상하면 안전하게 보인다 (13개 상태에서 page=2 · 99 · abc)
    def test_r4_odd_page_numbers_are_safe(self):
        add_breads(2)
        self.expect('R4', {p: self.page_view('/breads/?page=%s' % p) for p in ('2', '99', 'abc', '0', '-1')},
                    '이상한 쪽 번호')

    # 빵 이름을 누르면 그 빵의 화면으로 간다
    def test_r5_bread_links_go_to_detail(self):
        cards = pages.bread_cards(self.get('/breads/'))
        self.expect('R5', [[c['name'], c['href']] for c in cards], '빵 링크')
        for c in cards:
            self.assertEqual(200, self.client.get(c['href']).status_code, '%s 링크가 열리지 않는다' % c['href'])

    # 빵 화면에는 이름, 설명, 원산지, 종류가 보인다
    def test_r6_anadama_detail(self):
        self.expect('R6', [l[:90] for l in pages.main_lines(self.get('/breads/anadama-bread/'))], 'Anadama 화면')

    # 다른 빵 화면도 같은 꼴이다
    def test_r7_bagel_detail(self):
        self.expect('R7', [l[:90] for l in pages.main_lines(self.get('/breads/bagel/'))], 'Bagel 화면')

    # 없는 빵을 열면 404이다
    def test_r8_unknown_bread_is_404(self):
        self.expect('R8', self.client.get('/breads/nope/').status_code, '없는 빵')
