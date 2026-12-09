"""M 메뉴 · ☰ — Test/checklist.md §1"""

import unittest

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages


class MenuFeatures(LegacySiteTestCase):
    AREA = 'menu'

    def get(self, url):
        return pages.body_text(self.client.get(url))

    # 어느 화면에서든 위 메뉴로 모든 화면에 간다
    def test_m1_menu_has_six_items_in_order(self):
        self.expect('M1', pages.menu_items(self.get('/')), '홈의 위 메뉴')

    # 메뉴가 모든 화면에 같은 6개로 나온다
    def test_m2_menu_is_same_on_every_screen(self):
        urls = ['/blog/', '/breads/', '/locations/', '/gallery/', '/contact-us/', '/about/',
                '/breads/bagel/', '/blog/wild-yeast/', '/locations/reykjavik/', '/search/?q=bread']
        self.expect('M2', {u: pages.menu_items(self.get(u)) for u in urls}, '화면마다의 메뉴')

    # 좁은 화면용 ☰ 단추와 접히는 메뉴가 화면에 있다 [data-toggle 또는 data-bs-toggle 둘 다 통과]
    def test_m3_toggle_button_and_collapsible_menu_exist(self):
        self.expect('M3', pages.menu_toggle_info(self.get('/')), '☰ 단추와 메뉴 영역')

    # ☰를 누르면 메뉴가 열린다 (실제 동작)
    @unittest.skip('M4 수동 확인: 창 폭 400px 에서 ☰ 를 눌러 메뉴 6개가 열리는지 직접 본다(test client 는 JS 를 실행하지 못한다)')
    def test_m4_toggle_opens_menu_manual(self):
        pass

    # 머리의 검색창에 단어를 넣고 보내면 검색 화면으로 간다
    def test_m5_header_search_form_goes_to_search(self):
        self.expect('M5', pages.search_form_info(self.get('/')), '머리의 검색 폼')

    # 로고를 누르면 홈으로 간다
    def test_m6_logo_links_home(self):
        self.expect('M6', pages.logo_links(self.get('/')), '로고 링크')
