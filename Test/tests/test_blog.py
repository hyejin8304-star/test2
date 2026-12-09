"""B 블로그 — Test/checklist.md §3"""

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages

TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']


class BlogFeatures(LegacySiteTestCase):
    AREA = 'blog'

    def get(self, url, **kw):
        return pages.body_text(self.client.get(url, **kw))

    # 블로그 목록은 날짜 역순(최신 먼저)이다 [저장 순서는 이와 다르다: 원본 fixture 가 그렇다]
    def test_b1_list_is_newest_first(self):
        cards = pages.blog_cards(self.get('/blog/'))
        self.expect('B1', [[c['href'], c['title'], c['footer'].split(' by ')[0]] for c in cards], '목록의 글 순서와 날짜')

    # 글마다 제목, 소개 15단어, 날짜, 저자가 보인다
    def test_b2_each_post_shows_title_intro_date_author(self):
        self.expect('B2', pages.blog_cards(self.get('/blog/')), '글 카드')

    # 저자가 둘 이상이면 쉼표로 이어 보인다 (등록 순서대로)
    def test_b3_multiple_authors_joined_by_comma(self):
        cards = {c['title']: c['footer'] for c in pages.blog_cards(self.get('/blog/'))}
        self.expect('B3', {t: cards[t] for t in ('The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread')},
                    '저자 둘인 글')

    # 태그 단추가 가나다(알파벳)순으로 보이고 누르면 태그 화면으로 간다
    def test_b4_tag_buttons_sorted_with_links(self):
        self.expect('B4', pages.blog_tag_links(self.get('/blog/')), '태그 단추')

    # 태그를 누르면 그 태그의 글만 남는다 [원본버그: 저장 순서, 날짜 순 아님]
    def test_b5_tag_yeast_lists_three_posts_in_saved_order(self):
        html = self.get('/blog/tags/yeast/')
        lines = pages.main_lines(html)
        self.expect('B5', {'heading': [l for l in lines if l.startswith('Viewing all blog posts')] + lines[1:2],
                           'titles': [c['title'] for c in pages.blog_cards(html)]}, 'yeast 태그 화면')

    # 태그마다 정해진 글만 나온다
    def test_b6_each_tag_lists_its_posts(self):
        self.expect('B6', {t: [c['title'] for c in pages.blog_cards(self.get('/blog/tags/%s/' % t))] for t in TAGS},
                    '태그별 글')

    # 끝에 /가 없는 태그 주소는 /가 붙은 주소로 간다
    def test_b7_tag_url_without_slash_redirects(self):
        r = self.client.get('/blog/tags/baking')
        self.expect('B7', {'status': r.status_code, 'location': r['Location']}, '슬래시 없는 태그 주소')

    # 없는 태그를 열면 블로그 목록으로 돌아가고 안내 문구가 나온다
    def test_b8_unknown_tag_redirects_with_message(self):
        r = self.client.get('/blog/tags/nonexistent/', follow=True)
        notice = [l for l in pages.to_lines(pages.body_text(r)) if 'There are no blog posts' in l]
        self.expect('B8', {'chain': r.redirect_chain, 'notice': notice}, '없는 태그')

    # 태그 없는 /blog/tags/는 안내 없이 블로그 목록으로 돌아간다
    def test_b9_tags_root_redirects_without_message(self):
        r = self.client.get('/blog/tags/', follow=True)
        notice = [l for l in pages.to_lines(pages.body_text(r)) if 'There are no blog posts' in l]
        self.expect('B9', {'chain': r.redirect_chain, 'notice': notice}, '/blog/tags/')

    # 글을 열면 제목, 부제, 저자, 날짜, 태그, 본문이 보인다
    def test_b10_post_detail(self):
        html = self.get('/blog/wild-yeast/')
        lines = pages.main_lines(html)
        tags = [[' '.join(a['lines']), a['href']] for a in pages.anchors(pages.main_html(html))
                if (a['href'] or '').startswith('/blog/tags/')]
        self.expect('B10', {'head': [l[:70] for l in lines[:6]], 'tags': tags,
                            'subheading_present': 'Contrast with Molds' in lines,
                            'body_starts_with': [l[:60] for l in lines if l.startswith('Yeasts are eukaryotic')]},
                    '글 화면')

    # 없는 글을 열면 404이다
    def test_b11_unknown_post_is_404(self):
        self.expect('B11', self.client.get('/blog/nope/').status_code, '없는 글')
