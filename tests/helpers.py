"""기능 보존 테스트의 공용 도구.

원칙
- 지키는 것은 「옳은 동작」이 아니라 「지금(원본) 동작」이다. 기대값은 원본(태그 legacy-start + 원본 .venv)이
  실제로 낸 출력이고 `tests/expected/<테스트 번호>.json` 에 있다. 이 파일들은 고치지 않는다.
- 확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML 태그 구조 · class · 이미지 파일 이름 · 화면 뒤 부품은 보지 않는다.
- 앱 코드는 `bakerydemo.*` 의 공개 모델과 URL 로만 부른다. `wagtail.core` · `wagtail.search.models.Query` 같은
  버전마다 위치가 바뀌는 import 는 쓰지 않는다(모델은 `apps.get_model` · 이름으로 찾는다).

캡처 방법(원본에서 한 번)
    LEGACY_CAPTURE_DIR=<폴더> python manage.py test tests   → 그 폴더에 <번호>.json 을 쓴다(검사하지 않음)
비교(평소)
    python manage.py test tests                              → tests/expected 와 비교한다
    LEGACY_EXPECTED_DIR=<폴더> 로 비교 대상 폴더를 바꿀 수 있다(기대값을 옮기기 전의 확인용).
"""
import atexit
import datetime as _dt
import json
import os
import re
import shutil
import tempfile
from html.parser import HTMLParser
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED_DIR = os.environ.get('LEGACY_EXPECTED_DIR') or os.path.join(HERE, 'expected')
CAPTURE_DIR = os.environ.get('LEGACY_CAPTURE_DIR')

# ---------------------------------------------------------------------------
# HTML → 유저가 보는 것
# ---------------------------------------------------------------------------
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
BLOCK = {
    'address', 'article', 'aside', 'blockquote', 'body', 'br', 'dd', 'details', 'div', 'dl', 'dt', 'fieldset',
    'figcaption', 'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'li', 'main',
    'nav', 'ol', 'option', 'p', 'pre', 'section', 'select', 'table', 'tbody', 'td', 'th', 'thead', 'tr', 'ul',
    'label', 'button', 'textarea', 'time',
}
HIDDEN = {'script', 'style', 'head', 'noscript', 'template'}


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.children = []  # Node 또는 str

    def classes(self):
        return set((self.attrs.get('class') or '').split())

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def find_all(self, tag=None, cls=None, id=None, **attrs):
        out = []
        for n in self.walk():
            if tag and n.tag != tag:
                continue
            if cls and cls not in n.classes():
                continue
            if id and n.attrs.get('id') != id:
                continue
            if any(n.attrs.get(k.replace('_', '-')) != v for k, v in attrs.items()):
                continue
            out.append(n)
        return out

    def find(self, *a, **k):
        r = self.find_all(*a, **k)
        return r[0] if r else None

    def text(self):
        """보이는 글자(공백 정리)."""
        if self.tag in HIDDEN:
            return ''
        parts = []
        for c in self.children:
            parts.append(c if isinstance(c, str) else c.text())
        return re.sub(r'\s+', ' ', ' '.join(parts)).strip()

    def lines(self):
        """보이는 글자를 블록(문단 · 목록 항목 · 제목 …) 단위의 줄로 읽는다. 인라인 태그는 줄을 가르지 않는다."""
        out, buf = [], []

        def flush():
            s = re.sub(r'\s+', ' ', ''.join(buf)).strip()
            if s:
                out.append(s)
            buf.clear()

        def visit(n):
            if n.tag in HIDDEN:
                return
            blk = n.tag in BLOCK
            if blk:
                flush()
            for c in n.children:
                if isinstance(c, str):
                    buf.append(c)
                else:
                    visit(c)
            if blk:
                flush()

        visit(self)
        flush()
        return out

    def links(self):
        """[[글자, href], …] — 문서 순서."""
        return [[a.text() or _img_alt(a), a.attrs.get('href')] for a in self.find_all('a') if 'href' in a.attrs]

    def images(self):
        """보이는 이미지의 대체 글(alt). 파일 이름은 보지 않는다."""
        return [i.attrs.get('alt', '') for i in self.find_all('img')]


def _img_alt(a):
    alts = [i.attrs.get('alt', '') for i in a.find_all('img')]
    return ' '.join(x for x in alts if x)


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root')
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, [(k, v if v is not None else '') for k, v in attrs], self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        n = Node(tag, [(k, v if v is not None else '') for k, v in attrs], self.cur)
        self.cur.children.append(n)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(html):
    if isinstance(html, bytes):
        html = html.decode('utf-8')
    b = _Builder()
    b.feed(html)
    b.close()
    return b.root


def main_of(html):
    """본문 영역(<main>)."""
    return parse(html).find('main')


# ---------------------------------------------------------------------------
# 시각 고정 · 데이터 · 기대값
# ---------------------------------------------------------------------------
def frozen_now(year, month, day, hour, minute=0):
    """`is_open()` 이 쓰는 지금 시각을 고정한다. (locations/models.py 가 `from datetime import datetime` 으로 쓴다)"""
    fixed = _dt.datetime(year, month, day, hour, minute)

    class _Fake(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch('bakerydemo.locations.models.datetime', _Fake)


_MEDIA = {}


def _media_root():
    """실제 media 의 원본 이미지를 임시 폴더로 복사해 쓴다(렌디션이 실제 media 를 건드리지 않게)."""
    if 'root' not in _MEDIA:
        tmp = tempfile.mkdtemp(prefix='legacy-media-')
        src = os.path.join(settings.MEDIA_ROOT, 'original_images')
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(tmp, 'original_images'))
        _MEDIA['root'] = tmp
        atexit.register(shutil.rmtree, tmp, True)
    return _MEDIA['root']


class FakeEmbedFinder:
    """임베드 블록을 네트워크 없이 그리기 위한 가짜 찾기(공개 설정 WAGTAILEMBEDS_FINDERS)."""

    def accept(self, url):
        return True

    def find_embed(self, url, max_width=None):
        return {
            'title': 'Fake embed ' + url,
            'author_name': 'Fake',
            'provider_name': 'Fake',
            'type': 'video',
            'thumbnail_url': '',
            'width': 480,
            'height': 270,
            'html': '<iframe title="embedded-video" src="%s"></iframe>' % url,
        }


def _slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


class LegacyTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(bakerydemo.json)를 넣은 테스트 DB."""

    maxDiff = None
    FIXTURE = 'bakerydemo.json'

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(
            MEDIA_ROOT=_media_root(),
            WAGTAILEMBEDS_FINDERS=[{'class': 'tests.helpers.FakeEmbedFinder'}],
        )
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        # load_initial_data 와 같은 순서: 설치가 만드는 기본 사이트 · 환영 페이지를 지우고 예제를 불러온다.
        Site = apps.get_model('wagtailcore', 'Site')
        Page = apps.get_model('wagtailcore', 'Page')
        Site.objects.filter(hostname='localhost').delete()
        Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', cls.FIXTURE), verbosity=0)
        call_command('update_index', verbosity=0)

    # -- 데이터 이름으로 찾기 -------------------------------------------------
    @staticmethod
    def model(label):
        return apps.get_model(label)

    def page(self, slug_or_title):
        P = self.model('wagtailcore.Page')
        qs = P.objects.filter(slug=slug_or_title) or P.objects.filter(title=slug_or_title)
        return qs.get().specific

    def get(self, url, **kw):
        return self.client.get(url, **kw)

    def html(self, url, status=200, **kw):
        r = self.client.get(url, **kw)
        self.assertEqual(r.status_code, status, '%s → %s' % (url, r.status_code))
        return parse(r.content)

    def main_lines(self, url, **kw):
        return self.html(url, **kw).find('main').lines()

    # -- 기대값 ---------------------------------------------------------------
    def expect(self, value, keep, quirks=()):
        """value 를 tests/expected/<번호>.json 과 견준다(캡처 모드에서는 쓴다).

        번호 = 테스트 메서드 이름의 앞 `test_<절>_<줄>` 부분.
        quirks = 원본의 버그 · 이상한 동작을 짧게 적은 표시. 기대값 파일에 같이 적혀 읽는 사람이 알아본다.
        """
        tid = re.match(r'test_(\d+_\d+)', self._testMethodName).group(1)
        value = json.loads(json.dumps(value, ensure_ascii=False))
        doc = {'id': tid, 'keep': keep, 'quirks': list(quirks), 'value': value}
        if CAPTURE_DIR:
            os.makedirs(CAPTURE_DIR, exist_ok=True)
            with open(os.path.join(CAPTURE_DIR, tid + '.json'), 'w', encoding='utf-8', newline='\n') as f:
                json.dump(doc, f, ensure_ascii=False, indent=1, sort_keys=False)
                f.write('\n')
            return
        path = os.path.join(EXPECTED_DIR, tid + '.json')
        if not os.path.exists(path):
            self.fail('기대값 파일이 없다: %s (원본에서 캡처해 tests/expected 에 둔다)' % path)
        with open(path, encoding='utf-8') as f:
            want = json.load(f)
        self.assertEqual(value, want['value'], 'keep.md %s 줄이 원본과 다르다: %s' % (tid, keep))
