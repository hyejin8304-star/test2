"""기대값 파일(Test/expected/<영역>.json) 읽기와, 원본에서 한 번만 만드는 기록 모드.

- 비교 모드(기본): 기대값 파일을 읽어 비교한다. 파일이 없으면 실패한다.
- 기록 모드(CAPTURE_EXPECTED=1): 원본(태그 legacy-start · .venv)이 낸 값을 기대값 파일로 쓴다.
  이미 파일이 있으면 두 번째 생성이므로 거부한다(Test/agents.md §6).
"""

import atexit
import json
import os
import sys

EXPECTED_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'expected'))
CAPTURE = os.environ.get('CAPTURE_EXPECTED') == '1'
_captured = {}
_cache = {}


def _path(area):
    return os.path.join(EXPECTED_DIR, area + '.json')


def _versions():
    import django
    import wagtail
    return {
        'source': 'legacy-start',
        'python': '.'.join(str(n) for n in sys.version_info[:3]),
        'django': django.get_version(),
        'wagtail': wagtail.__version__,
    }


def normalize(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


def load(area, key):
    if area not in _cache:
        path = _path(area)
        if not os.path.exists(path):
            raise AssertionError('기대값 파일이 없다: %s (원본에서 CAPTURE_EXPECTED=1 로 한 번만 만든다)' % path)
        with open(path, encoding='utf-8') as f:
            _cache[area] = json.load(f)
    entries = _cache[area]['entries']
    if key not in entries:
        raise AssertionError('기대값에 %s 가 없다 (%s)' % (key, _path(area)))
    return entries[key]['value']


def record(area, key, value):
    path = _path(area)
    if area not in _captured:
        if os.path.exists(path):
            raise RuntimeError('기대값 파일이 이미 있다. 두 번째 생성은 금지다: %s' % path)
        _captured[area] = {}
    _captured[area][key] = normalize(value)


def _flush():
    for area, entries in _captured.items():
        os.makedirs(EXPECTED_DIR, exist_ok=True)
        meta = _versions()
        data = {'area': area, **{k: meta[k] for k in ('source', 'python', 'django', 'wagtail')}, 'entries': {
            key: {'id': key.split(':')[0], **meta, 'value': value} for key, value in entries.items()}}
        with open(_path(area), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=False)
            f.write('\n')


if CAPTURE:
    atexit.register(_flush)


def subset_diff(expected, actual, path='$'):
    """expected 가 actual 안에 모두 들어 있는지. 다르면 설명 문자열, 같으면 None.
    dict 는 expected 의 키가 모두 있고 값이 같으면 통과(actual 의 추가 키는 허용), list 는 길이와 순서가 같아야 한다."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return '%s: dict 여야 하는데 %r' % (path, type(actual).__name__)
        for k, v in expected.items():
            if k not in actual:
                return '%s: 키 %r 가 없다' % (path, k)
            d = subset_diff(v, actual[k], '%s.%s' % (path, k))
            if d:
                return d
        return None
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(expected) != len(actual):
            return '%s: 목록 길이 기대 %d → 실제 %s' % (path, len(expected), len(actual) if isinstance(actual, list) else type(actual).__name__)
        for i, (e, a) in enumerate(zip(expected, actual)):
            d = subset_diff(e, a, '%s[%d]' % (path, i))
            if d:
                return d
        return None
    return None if expected == actual else '%s: 기대 %r → 실제 %r' % (path, expected, actual)
