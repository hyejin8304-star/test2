"""L 매장 — Test/checklist.md §5 (영업 상태는 시각을 고정해서 본다)"""

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import factories as f, pages

SLUGS = ['new-york', 'reykjavik', 'london', 'wellington', 'hofn', 'akranes']  # 화면 이름: Hof Reykjavik Vik Selfoss Höfn Akranes


class LocationFeatures(LegacySiteTestCase):
    AREA = 'locations'

    def get(self, url):
        return pages.body_text(self.client.get(url))

    def status_at(self, day, hour, minute):
        """고정한 시각에 여섯 매장 화면의 영업 상태 문구. {화면 이름: 문구}"""
        with f.at(day.year, day.month, day.day, hour, minute):
            out = {}
            for slug in SLUGS:
                d = pages.location_detail(self.get('/locations/%s/' % slug))
                out[d['title']] = d['status']
            return out

    # 매장 목록은 이름(title) 순이고 주소가 보인다
    def test_l1_list_sorted_by_title_with_address(self):
        self.expect('L1', pages.location_cards(self.get('/locations/')), '매장 목록')

    # 매장 화면에 영업시간이 요일별로 보인다
    def test_l2_opening_hours_per_day(self):
        self.expect('L2', {s: pages.location_detail(self.get('/locations/%s/' % s))['hours'] for s in SLUGS}, '영업시간')

    # 지금 영업 중이면 `This location is currently open`, 아니면 `Sorry, this location is currently closed`가 보인다
    def test_l3_open_and_closed_message_at_fixed_times(self):
        self.expect('L3:wed-10:00', self.status_at(f.WED, 10, 0), '수 10:00')
        self.expect('L3:wed-23:00', self.status_at(f.WED, 23, 0), '수 23:00')

    # 영업 종료 시각 정각에는 아직 열려 있다 (경계: 정각과 한 칸 뒤)
    def test_l4_open_at_closing_time_and_closed_one_minute_later(self):
        self.expect('L4:mon-18:00', self.status_at(f.MON, 18, 0)['Reykjavik'], '월 18:00 Reykjavik(종료 정각)')
        self.expect('L4:mon-18:01', self.status_at(f.MON, 18, 1)['Reykjavik'], '월 18:01 Reykjavik(종료 1분 뒤)')
        self.expect('L4:sun-12:00', self.status_at(f.SUN, 12, 0)['Vik'], '일 12:00 Vik(noon 정각)')
        self.expect('L4:sun-12:01', self.status_at(f.SUN, 12, 1)['Vik'], '일 12:01 Vik(1분 뒤)')

    # 요일마다 열린 곳이 다르다
    def test_l5_open_locations_differ_by_weekday(self):
        self.expect('L5:sun-12:00', self.status_at(f.SUN, 12, 0), '일 12:00')
        self.expect('L5:mon-08:00', self.status_at(f.MON, 8, 0), '월 08:00')

    # 요일마다 열린 곳이 다르다 [원본버그: 화요일 · 목요일은 요일 글자(TUE · THU)가 달라 늘 닫힘]
    def test_l5_tuesday_and_thursday_are_always_closed(self):
        self.expect('L5:tue-10:00', self.status_at(f.TUE, 10, 0), '화 10:00')
        self.expect('L5:thu-10:00', self.status_at(f.THU, 10, 0), '목 10:00')

    # 영업시간이 없는 요일은 `Closed`로 보인다
    def test_l6_days_without_hours_show_closed(self):
        reykjavik = pages.location_detail(self.get('/locations/reykjavik/'))['hours']
        self.expect('L6', {'reykjavik_sun_closed': reykjavik.endswith('SUN : Closed'),
                           'closed_count_by_location': {s: pages.location_detail(self.get('/locations/%s/' % s))['hours'].count('Closed')
                                                        for s in SLUGS}}, 'Closed 칸')

    # 매장 화면에 주소가 줄마다 보인다
    def test_l7_address_lines(self):
        self.expect('L7', {s: pages.location_detail(self.get('/locations/%s/' % s))['address'] for s in SLUGS}, '주소 줄')

    # 없는 매장을 열면 404이다
    def test_l8_unknown_location_is_404(self):
        self.expect('L8', self.client.get('/locations/nope/').status_code, '없는 매장')
