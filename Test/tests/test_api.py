"""P 외부 연동 API — Test/checklist.md §9.
원본 키가 모두 있고 값이 같으면 통과한다(추가 키 허용, 결정 5). 호스트는 떼고 경로만 비교한다."""

import json

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages


class ApiFeatures(LegacySiteTestCase):
    AREA = 'api'

    def api(self, url):
        r = self.client.get(url)
        return {'status': r.status_code, 'content_type': r['Content-Type'].split(';')[0],
                'json': pages.strip_hosts(json.loads(r.content.decode('utf-8')))}

    # 쪽 목록: 전체 수 30, 기본 20개, 항목 키 id · meta · title
    def test_p1_pages_list(self):
        self.expect('P1', self.api('/api/v2/pages/'), '쪽 목록', subset=True)

    # 목록 항목의 값 (앞 3개)
    def test_p2_pages_list_item_values(self):
        self.expect('P2', self.api('/api/v2/pages/')['json']['items'][:3], '앞 3개 항목', subset=True)

    # 앞 20개의 순서
    def test_p3_pages_list_order(self):
        self.expect('P3', [i['id'] for i in self.api('/api/v2/pages/')['json']['items']], '앞 20개의 id 순서')

    # ?limit=3 → 3개
    def test_p4_limit_three(self):
        self.expect('P4', self.api('/api/v2/pages/?limit=3'), 'limit=3', subset=True)

    # ?limit=1000 → 오류
    def test_p5_limit_too_high_is_400(self):
        self.expect('P5', self.api('/api/v2/pages/?limit=1000'), 'limit=1000', subset=True)

    # ?offset=29 → 마지막 1개
    def test_p6_offset_29_gives_last_one(self):
        self.expect('P6', self.api('/api/v2/pages/?offset=29'), 'offset=29', subset=True)

    # ?type=breads.BreadPage → 빵만
    def test_p7_type_filter(self):
        self.expect('P7', self.api('/api/v2/pages/?type=breads.BreadPage'), 'type 필터', subset=True)

    # ?search=bread → 검색
    def test_p8_search_filter(self):
        self.expect('P8', self.api('/api/v2/pages/?search=bread'), 'search 필터', subset=True)

    # 쪽 상세
    def test_p9_page_detail(self):
        self.expect('P9', self.api('/api/v2/pages/34/'), '쪽 34 상세', subset=True)

    # 없는 쪽 번호 → 404
    def test_p10_unknown_page_is_404(self):
        self.expect('P10', self.api('/api/v2/pages/9999/'), '없는 쪽', subset=True)

    # [원본 특성] 모델 필드는 API에 내놓지 않는다
    def test_p11_model_fields_are_not_exposed(self):
        self.expect('P11', {
            'fields': self.api('/api/v2/pages/?type=breads.BreadPage&fields=origin,bread_type'),
            'order': self.api('/api/v2/pages/?type=blog.BlogPage&order=-date_published'),
        }, '모델 필드 요청', subset=True)

    # 그림 목록
    def test_p12_images_list(self):
        self.expect('P12', self.api('/api/v2/images/'), '그림 목록', subset=True)

    # 문서 목록
    def test_p13_documents_list(self):
        self.expect('P13', self.api('/api/v2/documents/'), '문서 목록', subset=True)
