"""D 데이터 수치 — Test/checklist.md §10. 완료 조건 3("DB 데이터 그대로")의 기준.
앱 모델은 apps.get_model 로 얻는다(판마다 바뀌는 import 를 쓰지 않는다)."""

from django.apps import apps

from Test.helpers.data import LegacySiteTestCase


def model(label):
    return apps.get_model(*label.split('.'))


PAGE_TYPES = ['base.HomePage', 'breads.BreadsIndexPage', 'breads.BreadPage', 'locations.LocationsIndexPage',
              'locations.LocationPage', 'blog.BlogIndexPage', 'blog.BlogPage', 'base.GalleryPage', 'base.FormPage',
              'base.StandardPage']


class DataFeatures(LegacySiteTestCase):
    AREA = 'data'

    # 전체 쪽 수
    def test_d1_total_pages(self):
        self.expect('D1', model('wagtailcore.Page').objects.count(), '전체 쪽 수')

    # 쪽 종류별 수
    def test_d2_pages_per_type(self):
        self.expect('D2', {t: model(t).objects.count() for t in PAGE_TYPES}, '쪽 종류별 수')

    # 공개 상태
    def test_d3_live_pages(self):
        Page = model('wagtailcore.Page')
        self.expect('D3', {'live': Page.objects.filter(live=True).count(), 'not_live': Page.objects.filter(live=False).count()},
                    '공개 쪽 수')

    # 그림 수
    def test_d4_images(self):
        self.expect('D4', model('wagtailimages.Image').objects.count(), '그림 수')

    # 문서 수
    def test_d5_documents(self):
        self.expect('D5', model('wagtaildocs.Document').objects.count(), '문서 수')

    # 사람(저자)
    def test_d6_people(self):
        self.expect('D6', sorted('%s %s' % (p.first_name, p.last_name) for p in model('base.People').objects.all()), '저자')

    # 태그 수
    def test_d7_tags(self):
        self.expect('D7', model('taggit.Tag').objects.count(), '태그 수')

    # 문의 폼 필드
    def test_d8_form_fields(self):
        self.expect('D8', [[f.label, f.field_type, f.required, f.choices] for f in
                           model('base.FormField').objects.order_by('sort_order')], '문의 폼 필드')

    # 푸터 문구 1개
    def test_d9_footer_text(self):
        self.expect('D9', model('base.FooterText').objects.count(), '푸터 문구 수')

    # 저장된 문의 (fixture 에 들어 있는지는 이 값이 답한다)
    def test_d10_saved_submissions_in_fixture(self):
        self.expect('D10', model('wagtailforms.FormSubmission').objects.count(), 'fixture 의 저장된 문의 수')
