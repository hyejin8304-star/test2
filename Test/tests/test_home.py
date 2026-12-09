"""H 홈 — Test/checklist.md §2"""

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages


class HomeFeatures(LegacySiteTestCase):
    AREA = 'home'

    def setUp(self):
        self.html = pages.body_text(self.client.get('/'))
        self.main = pages.main_html(self.html)
        self.lines = pages.to_lines(self.main)

    def anchors_of(self, prefix):
        return [a for a in pages.anchors(self.main) if a['href'].startswith(prefix) and a['href'] != prefix
                and a['href'].count('/') == 3]

    # 홈을 열면 환영 제목과 소개 문구가 보인다
    def test_h1_welcome_title_and_tagline(self):
        self.expect('H1', self.lines[:3], '홈 맨 위 글자')

    # 홈에 대표 빵 4개가 보인다 (이 순서, 5번째 이후는 안 나온다)
    def test_h2_four_featured_breads(self):
        i = self.lines.index('Our most excellent bread')
        self.expect('H2', {'heading_and_intro': self.lines[i:i + 2],
                           'breads': [[a['href'], ' '.join(a['lines'])] for a in self.anchors_of('/breads/')]},
                    '대표 빵')

    # 홈에 매장 3곳이 소개와 함께 보인다 (이 순서, 소개는 끝이 …로 잘림)
    def test_h3_three_featured_locations(self):
        self.expect('H3', {'heading_present': 'Locations' in self.lines,
                           'locations': [[a['href'], a['lines']] for a in self.anchors_of('/locations/')]},
                    '대표 매장')

    # 홈에 블로그 글 6개가 보인다 [원본버그: 블로그 목록 화면(B1)은 날짜 역순인데 홈은 저장 순서]
    def test_h4_six_blog_posts_in_saved_order(self):
        self.expect('H4', {'heading_present': 'Blog' in self.lines,
                           'posts': [[a['href'], a['lines']] for a in self.anchors_of('/blog/')]},
                    '홈의 블로그 글')

    # 홈의 탭 제목이 보인다
    def test_h5_page_title(self):
        self.expect('H5', pages.page_title(self.html), '탭 제목')
