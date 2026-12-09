"""원본 예제 데이터(fixture)를 테스트 DB에 올리는 부품.

bakerydemo/base/management/commands/load_initial_data.py 가 하는 일과 같다:
  1) 이미지 파일을 (임시) MEDIA_ROOT 로 복사한다
  2) 설치가 자동으로 만든 기본 Site · Page 를 지운다
  3) fixture 를 loaddata 한다
  4) 검색 색인을 다시 만든다(update_index)

판마다 바뀌는 import(wagtail.core 등)를 쓰지 않으려고 모델은 apps.get_model 로 얻는다.
"""

import io
import os
import shutil
import tempfile

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

from . import expected as exp

FIXTURE_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
FIXTURE_FILE = os.path.join(FIXTURE_DIR, 'bakerydemo.json')
FIXTURE_MEDIA = os.path.join(FIXTURE_DIR, 'media')

_MEDIA_TMP = None


def shared_media_root():
    """한 번의 테스트 실행 동안 함께 쓰는 임시 MEDIA_ROOT (실제 media 폴더는 건드리지 않는다)."""
    global _MEDIA_TMP
    if _MEDIA_TMP is None:
        _MEDIA_TMP = tempfile.mkdtemp(prefix='bakerydemo-test-media-')
        for root, _dirs, files in os.walk(FIXTURE_MEDIA):
            rel = os.path.relpath(root, FIXTURE_MEDIA)
            target = os.path.join(_MEDIA_TMP, '' if rel == '.' else rel)
            os.makedirs(target, exist_ok=True)
            for name in files:
                shutil.copy2(os.path.join(root, name), os.path.join(target, name))
    return _MEDIA_TMP


def load_legacy_data():
    Site = apps.get_model('wagtailcore', 'Site')
    Page = apps.get_model('wagtailcore', 'Page')
    Site.objects.filter(hostname='localhost').delete()
    Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', FIXTURE_FILE, verbosity=0)
    call_command('update_index', verbosity=0, stdout=io.StringIO())


class LegacySiteTestCase(TestCase):
    """fixture 를 올린 테스트 DB 위에서 도는 TestCase. 클래스마다 한 번 올리고 끝나면 되돌린다."""

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(MEDIA_ROOT=shared_media_root())
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        load_legacy_data()

    # ---- 기대값 비교 · 기록 ------------------------------------------------
    AREA = None

    def expect(self, key, actual, what='', subset=False):
        """key 의 기대값과 actual 을 견준다. 기록 모드에서는 actual 을 기대값으로 적는다."""
        actual = exp.normalize(actual)
        if exp.CAPTURE:
            exp.record(self.AREA, key, actual)
            return
        expected = exp.load(self.AREA, key)
        if subset:
            diff = exp.subset_diff(expected, actual)
            self.assertIsNone(diff, '%s %s — %s' % (key, what, diff))
        else:
            self.assertEqual(expected, actual, '%s %s — 원본이 낸 값과 다르다' % (key, what))
