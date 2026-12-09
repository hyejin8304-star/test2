"""경계값 데이터를 더하는 부품. add_child 만 쓴다(판마다 같은 Wagtail API)."""

import datetime as _dt
from unittest import mock

from django.apps import apps

from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadPage


def _aware(year, month, day, hour=12):
    from django.utils import timezone
    return timezone.make_aware(_dt.datetime(year, month, day, hour, 0))


def add_breads(count, prefix='Extra bread'):
    """빵 count 개를 더한다. 처음 공개된 날짜가 원본 빵보다 모두 나중이고, 번호가 클수록 더 나중이다."""
    index = apps.get_model('breads', 'BreadsIndexPage').objects.get()
    made = []
    for i in range(1, count + 1):
        page = index.add_child(instance=BreadPage(
            title='%s %02d' % (prefix, i), slug='extra-bread-%02d' % i, live=True,
            first_published_at=_aware(2030, 1, i)))
        made.append(page)
    return made


def add_blog_posts(count, word='zymurgy'):
    """제목에 word 가 든 블로그 글 count 개를 더한다(검색 경계값용)."""
    index = apps.get_model('blog', 'BlogIndexPage').objects.get()
    made = []
    for i in range(1, count + 1):
        page = index.add_child(instance=BlogPage(
            title='%s post %02d' % (word.capitalize(), i), slug='%s-post-%02d' % (word, i), live=True,
            introduction='Extra post %d' % i, date_published=_dt.date(2030, 1, i)))
        made.append(page)
    return made


def at(year, month, day, hour, minute):
    """LocationPage.is_open 이 쓰는 datetime.now() 를 고정한다.
    bakerydemo.locations.models 안의 `datetime` 이름만 바꾼다(앱 코드는 고치지 않는다)."""
    fixed = _dt.datetime(year, month, day, hour, minute)

    class FixedDateTime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch('bakerydemo.locations.models.datetime', FixedDateTime)


# 2020-01-01 은 수요일이다. 요일별 기준일(같은 주).
MON, TUE, WED, THU, FRI, SAT, SUN = (_dt.date(2020, 1, d) for d in (6, 7, 1, 2, 3, 4, 5))
