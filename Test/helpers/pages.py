"""화면 읽기 부품 — 응답 HTML 에서 유저가 보는 글자 · 링크 · 순서만 뽑는다.

클래스 이름이나 태그 구조에 의존하지 않는다(Test/agents.md §8). 의존하는 것은
기능 자체가 그 이름에 걸린 것(id="main-navigation", data-toggle 등)과 <main> · <footer> · <a> · <title> 뿐이다.
"""

import re
from html import unescape

_BLOCKS = re.compile(r'(?is)<(script|style|svg)\b[^>]*>.*?</\1>|<!--.*?-->')
_TAG = re.compile(r'<[^>]+>')
_ATTR = re.compile(r'''([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')''')


def body_text(response):
    return response.content.decode('utf-8')


def attrs_of(attr_text):
    return {m.group(1): unescape(m.group(2) if m.group(2) is not None else m.group(3)) for m in _ATTR.finditer(attr_text)}


def to_lines(fragment):
    """조각의 보이는 글자를 줄 목록으로. 태그가 바뀌는 곳이 줄 경계이고 공백은 하나로 모은다."""
    s = _BLOCKS.sub('', fragment)
    s = _TAG.sub('\n', s)
    s = unescape(s)
    return [' '.join(line.split()) for line in s.split('\n') if line.strip()]


def main_html(html):
    m = re.search(r'(?is)<main\b[^>]*>(.*?)</main>', html)
    return m.group(1) if m else html


def footer_html(html):
    m = re.search(r'(?is)<footer\b[^>]*>(.*?)</footer>', html)
    return m.group(1) if m else ''


def main_lines(html):
    return to_lines(main_html(html))


def footer_lines(html):
    return to_lines(footer_html(html))


def page_title(html):
    m = re.search(r'(?is)<title\b[^>]*>(.*?)</title>', html)
    return ' '.join(unescape(m.group(1)).split()) if m else None


def anchors(fragment):
    return [
        {'href': attrs_of(m.group(1)).get('href'), 'lines': to_lines(m.group(2)), 'attrs': attrs_of(m.group(1))}
        for m in re.finditer(r'(?is)<a\b([^>]*)>(.*?)</a>', fragment)
    ]


def joined(lines):
    return ' '.join(lines)


# ---- 메뉴 · 머리 ------------------------------------------------------------

def menu_items(html):
    """위 메뉴(id="main-navigation")의 [글자, 주소] 목록."""
    m = re.search(r'(?is)<nav\b[^>]*id="main-navigation"[^>]*>(.*?)</nav>', html)
    if not m:
        return []
    return [[joined(a['lines']), a['href']] for a in anchors(m.group(1))]


def menu_toggle_info(html):
    """☰ 단추 마크업. data-toggle(부트스트랩 3)과 data-bs-toggle(5)을 같은 것으로 본다."""
    buttons = []
    for m in re.finditer(r'(?is)<button\b([^>]*)>', html):
        a = attrs_of(m.group(1))
        toggle = a.get('data-toggle') or a.get('data-bs-toggle')
        if toggle:
            buttons.append({
                'toggle': toggle,
                'target': a.get('data-target') or a.get('data-bs-target'),
                'aria_label': a.get('aria-label'),
            })
    return {
        'buttons': buttons,
        'main_navigation_count': len(re.findall(r'(?i)\bid="main-navigation"', html)),
    }


def search_form_info(html):
    forms = []
    for m in re.finditer(r'(?is)<form\b([^>]*)>(.*?)</form>', html):
        a = attrs_of(m.group(1))
        if 'search' in (a.get('action') or ''):
            names = [attrs_of(i.group(1)).get('name') for i in re.finditer(r'(?is)<input\b([^>]*)>', m.group(2))]
            forms.append({'action': a.get('action'), 'method': (a.get('method') or '').lower(), 'inputs': names})
    return forms


def logo_links(html):
    return [a['href'] for a in anchors(html) if joined(a['lines']) == 'The Wagtail Bakery']


# ---- 목록 · 카드 -------------------------------------------------------------

def _single_segment(href, prefix):
    return bool(href) and re.fullmatch(re.escape(prefix) + r'[^/]+/', href) is not None


def blog_cards(html):
    out = []
    for a in anchors(main_html(html)):
        if _single_segment(a['href'], '/blog/') and a['href'] != '/blog/tags/' and len(a['lines']) >= 2:
            out.append({
                'href': a['href'],
                'title': a['lines'][0],
                'intro': a['lines'][1],
                'footer': joined(a['lines'][2:]),
            })
    return out


def blog_tag_links(html):
    return [[joined(a['lines']), a['href']] for a in anchors(main_html(html)) if (a['href'] or '').startswith('/blog/tags/')
            and a['href'] != '/blog/tags/']


def bread_cards(html):
    out = []
    for a in anchors(main_html(html)):
        if not _single_segment(a['href'], '/breads/'):
            continue
        lines = a['lines']
        name = lines[0]
        origin, kind = [], []
        target = None
        for line in lines[1:]:
            if line == 'Origin':
                target = origin
            elif line == 'Type':
                target = kind
            elif target is not None:
                target.append(line)
        out.append({'href': a['href'], 'name': name, 'origin': joined(origin), 'type': joined(kind)})
    return out


def pagination_lines(html):
    """쪽 번호 영역의 글자. 목록 화면의 `previous / 1 (current) / next` 줄."""
    m = re.search(r'(?is)<ul\b[^>]*class="[^"]*pagination[^"]*"[^>]*>(.*?)</ul>', main_html(html))
    return to_lines(m.group(1)) if m else []


def location_cards(html):
    main = main_html(html)
    titles = [a for a in anchors(main) if _single_segment(a['href'], '/locations/')]
    addresses = [to_lines(m.group(1)) for m in re.finditer(r'(?is)<address\b[^>]*>(.*?)</address>', main)]
    maps = [a for a in anchors(main) if 'maps' in (a['href'] or '')]
    cards = []
    for i, t in enumerate(titles):
        cards.append({
            'href': t['href'],
            'title': joined(t['lines']),
            'address': addresses[i] if i < len(addresses) else None,
            'map_link': maps[i]['href'] if i < len(maps) else None,
        })
    return cards


def location_detail(html):
    lines = main_lines(html)
    status = [l for l in lines if l.startswith('This location is currently open') or l.startswith('Sorry, this location')]
    hours = []
    if 'Opening hours' in lines and 'Address' in lines:
        hours = lines[lines.index('Opening hours') + 1: lines.index('Address')]
    address = []
    if 'Address' in lines:
        # 주소는 'Address' 다음 줄부터 'Iceland' 까지
        rest = lines[lines.index('Address') + 1:]
        for line in rest:
            address.append(line)
            if line == 'Iceland':
                break
    return {'title': lines[0], 'status': status, 'hours': joined(hours), 'address': address}


def search_results(html):
    """검색 결과 [앞말, 이름, 주소] 목록. 앞말은 결과 이름 바로 앞의 글자(Bread / Blog post: / Location:)."""
    main = main_html(html)
    out = []
    pos = 0
    for m in re.finditer(r'(?is)<a\b([^>]*)>(.*?)</a>', main):
        a = attrs_of(m.group(1))
        href = a.get('href') or ''
        before = to_lines(main[pos:m.start()])
        pos = m.end()
        if re.match(r'/(breads|blog|locations)/[^/]+/$', href) and before:
            out.append([before[-1], joined(to_lines(m.group(2))), href])
    return out


def form_fields(html):
    """문의 폼의 칸 목록(숨은 칸 제외)."""
    main = main_html(html)
    fields = []
    for m in re.finditer(r'(?is)<(input|select|textarea)\b([^>]*)>', main):
        a = attrs_of(m.group(2))
        if a.get('type') in ('hidden', 'submit') or not a.get('name'):
            continue
        entry = {'tag': m.group(1).lower(), 'name': a['name'], 'type': a.get('type'), 'value': a.get('value'),
                 'required': bool(re.search(r'(?i)\brequired\b', m.group(2)))}
        if m.group(1).lower() == 'select':
            sel = re.search(r'(?is)<select\b[^>]*>(.*?)</select>', main[m.start():])
            entry['options'] = to_lines(sel.group(1)) if sel else []
        fields.append(entry)
    return fields


def sitemap_paths(xml):
    return [re.sub(r'^https?://[^/]+', '', loc) for loc in re.findall(r'<loc>(.*?)</loc>', xml)]


def strip_hosts(value):
    """JSON 안의 'http://호스트' 를 떼어 경로만 남긴다(호스트는 비교하지 않는다)."""
    if isinstance(value, dict):
        return {k: strip_hosts(v) for k, v in value.items()}
    if isinstance(value, list):
        return [strip_hosts(v) for v in value]
    if isinstance(value, str) and re.match(r'https?://[^/]+/', value):
        return re.sub(r'^https?://[^/]+', '', value)
    return value
