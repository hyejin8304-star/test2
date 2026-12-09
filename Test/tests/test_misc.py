"""G 갤러리 · 소개, X 공통(푸터 · 사이트맵 · 404) — Test/checklist.md §8"""

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages


class MiscFeatures(LegacySiteTestCase):
    AREA = 'misc'

    def get(self, url):
        return pages.body_text(self.client.get(url))

    # 갤러리에 제목, 소개, 그림 이름이 이 순서로 보인다
    def test_g1_gallery_title_intro_and_image_names(self):
        self.expect('G1', pages.main_lines(self.get('/gallery/')), '갤러리')

    # 소개 화면에 제목과 본문이 보인다
    def test_g2_about_title_and_body(self):
        self.expect('G2', [l[:100] for l in pages.main_lines(self.get('/about/'))[:8]], '소개 화면 앞부분')

    # 모든 화면 맨 아래에 푸터 문구가 있다
    def test_x1_footer_text_on_every_screen(self):
        urls = ['/', '/blog/', '/breads/', '/about/', '/locations/', '/gallery/', '/contact-us/']
        self.expect('X1', {u: pages.footer_lines(self.get(u)) for u in urls}, '화면별 푸터')

    # 사이트맵 목록이 있다 (호스트는 비교하지 않는다)
    def test_x2_sitemap_lists_pages_in_order(self):
        r = self.client.get('/sitemap.xml')
        self.expect('X2', {'status': r.status_code, 'paths': pages.sitemap_paths(r.content.decode('utf-8'))}, '사이트맵')

    # 없는 주소는 404 화면이 뜬다
    def test_x3_unknown_url_shows_404_page(self):
        r = self.client.get('/nonexistent/')
        html = pages.body_text(r)
        self.expect('X3', {'status': r.status_code, 'lines': pages.main_lines(html), 'menu': pages.menu_items(html),
                           'footer': pages.footer_lines(html)}, '404 화면')

    # 홈의 /home/ 같은 내부 경로는 열리지 않는다
    def test_x4_internal_home_path_is_404(self):
        self.expect('X4', self.client.get('/home/').status_code, '/home/')
