"""keep.md 5. 검색 (6줄 = 테스트 6개)"""
from django.apps import apps

from tests import data
from tests.helpers import LegacyTestCase, parse

QUERIES = ['london', 'circus', 'chocolate', 'bread', 'Icelandic', 'yeast', 'reykjavik', 'wagtail', 'no-such-word-zzz']


def result_view(root):
    m = root.find('main')
    return {'글': m.lines(), '링크': m.links(), '탭 제목': root.find('title').text()}


def query_model():
    """검색 기록 모델: 버전마다 앱이 다르므로 이름으로 찾는다."""
    found = [m for m in apps.get_models() if m.__name__ == 'Query' and hasattr(m, 'query_string')]
    assert len(found) == 1, found
    return found[0]


def history():
    Q = query_model()
    return sorted([q.query_string, getattr(q, 'hits', None)] for q in Q.objects.all())


class Search(LegacyTestCase):

    def test_5_1_header_search_box(self):
        keep = '헤더 검색창에서 `/search?q=…`로 간다.'
        root = self.html('/')
        form = root.find('form', cls='search')
        inp = form.find('input')
        out = {'검색창': {'action': form.attrs.get('action'), 'method': form.attrs.get('method'),
                         '입력 칸': {k: inp.attrs.get(k) for k in ('name', 'type', 'placeholder', 'aria-label')}}}
        r = self.get('/search?q=london', follow=True)
        out['/search?q=london 이동'] = [r.redirect_chain, r.status_code, parse(r.content).find('main').lines()[:3]]
        self.expect(out, keep)

    def test_5_2_results_blog_bread_location(self):
        keep = '검색어에 맞는 블로그 글 · 빵 · 매장이 결과에 나온다 (현재 DB 검색 백엔드, 세 모델을 따로 찾아 합침).'
        out = {}
        for q in QUERIES:
            out[q] = result_view(self.html('/search/?q=' + q))
        self.expect(out, keep, quirks=['종류 표시는 블로그 글 · 매장 말고는 전부 "Bread"로 나온다(원본 그대로)',
                                       '결과 순서는 점수가 아니라 페이지 트리 순서다(원본 그대로)'])

    def test_5_3_pagination_10_per_page(self):
        keep = '결과는 10개씩 페이지로 나뉘고 잘못된 `page` 값은 안전하게 처리된다.'
        data.add_breads(12, prefix='Pagination loaf')
        out = {}
        for q in ['', '&page=1', '&page=2', '&page=3', '&page=0', '&page=-1', '&page=abc', '&page=', '&page=99999999999999999999']:
            r = self.get('/search/?q=pagination' + q)
            out[q or '(page 없음)'] = [r.status_code, [l for l in parse(r.content).find('main').lines() if l.startswith('Bread')]]
        self.expect(out, keep, quirks=['결과 화면에 페이지 이동 링크가 없다. `?page=`를 직접 써야 한다(원본 그대로)'])

    def test_5_4_empty_query(self):
        keep = '검색어가 없으면 빈 결과가 나온다.'
        out = {}
        for url in ['/search/', '/search/?q=', '/search/?q=&page=2', '/search/?page=1']:
            out[url] = result_view(self.html(url))
        before = history()
        self.get('/search/?q=')
        out['기록이 늘었나'] = history() != before
        self.expect(out, keep)

    def test_5_5_query_recorded(self):
        keep = '검색어가 검색 기록(`Query`)에 쌓인다.'
        out = {'처음': history()}
        self.get('/search/?q=london')
        out['london 한 번'] = history()
        self.get('/search/?q=london')
        self.get('/search/?q=London')
        out['london · London 더 해서'] = history()
        self.get('/search/?q=Circus')
        self.get('/search/?q=no-such-word-zzz')
        out['Circus · 결과 없는 검색어'] = history()
        self.get('/search/?q=')
        out['빈 검색어 뒤'] = history()
        self.expect(out, keep)

    def test_5_6_unpublished_hidden(self):
        keep = '비공개(`live`가 아닌) 페이지는 결과에 나오지 않는다.'
        out = {'공개 상태': {q: [l for l in self.html('/search/?q=' + q).find('main').lines() if l.startswith(('Blog', 'Location', 'Bread'))]
                           for q in ['yeast', 'reykjavik', 'anpan']}}
        for slug in ['wild-yeast', 'reykjavik', 'anpan']:
            page = data.page_by_slug(slug)
            page.live = False
            page.save()
        out['블로그 글 · 매장 · 빵 하나씩 비공개로'] = {q: [l for l in self.html('/search/?q=' + q).find('main').lines() if l.startswith(('Blog', 'Location', 'Bread', 'No results'))]
                                              for q in ['yeast', 'reykjavik', 'anpan']}
        self.expect(out, keep)
