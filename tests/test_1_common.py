"""keep.md 1. 메뉴 · 공통 화면 (9줄 = 테스트 9개)"""
import hashlib
import xml.etree.ElementTree as ET

from django.contrib.staticfiles import finders
from django.test import Client

from tests import data
from tests.helpers import LegacyTestCase, parse

SCREENS = ['/', '/blog/', '/breads/', '/locations/', '/contact-us/', '/about/', '/gallery/']


def menu_items(root):
    """위 메뉴를 유저가 보는 모습으로: [글자, 링크, 표시(active · has-submenu), 드롭다운 링크]."""
    nav = root.find(id='main-navigation')
    items = []
    for li in nav.find_all('li', cls='presentation'):
        a = li.find('a')
        flags = sorted(li.classes() & {'active', 'has-submenu'})
        drop = li.find('ul', cls='dropdown-menu')
        items.append([a.text(), a.attrs.get('href'), flags, drop.links() if drop is not None else []])
    return items


class Common(LegacyTestCase):

    def test_1_1_logo_goes_home(self):
        keep = '로고(`/`)를 누르면 홈으로 간다.'
        out = {}
        for url in SCREENS:
            root = self.html(url)
            out[url] = [[a.text(), a.attrs['href']] for a in root.find_all('a', cls='logo')]
        home = self.html('/')
        out['홈 탭 제목'] = home.find('title').text()
        out['홈 첫 글'] = home.find('main').lines()[:2]
        self.expect(out, keep)

    def test_1_2_top_menu_and_active(self):
        keep = '위 메뉴(`top_menu`)가 사이트 루트 바로 아래 페이지 중 메뉴 표시로 설정된 것을 보여 준다. 현재 페이지는 `active`로 표시된다.'
        out = {}
        for url in ['/', '/breads/', '/breads/anpan/', '/blog/', '/blog/wild-yeast/', '/locations/london/',
                    '/contact-us/', '/about/', '/gallery/', '/search/?q=bread']:
            out[url] = menu_items(self.html(url))
        # 메뉴 표시를 끄면 메뉴에서 빠지고, 켜면 생긴다
        self.model('wagtailcore.Page').objects.filter(slug='gallery').update(show_in_menus=False)
        self.model('wagtailcore.Page').objects.filter(slug='anpan').update(show_in_menus=True)
        out['갤러리 메뉴 끔 · 아직 하위 없음 → /'] = menu_items(self.html('/'))
        self.expect(out, keep)

    def test_1_3_dropdown_submenu(self):
        keep = '하위 페이지가 있는 메뉴 항목은 드롭다운(`has-submenu`)으로 열리고, 항목마다 올바른 링크가 걸려 있다.'
        out = {'예제 데이터 그대로': menu_items(self.html('/'))}
        P = self.model('wagtailcore.Page')
        P.objects.filter(slug__in=['anpan', 'bagel', 'wild-yeast']).update(show_in_menus=True)
        out['빵 2개 · 블로그 글 1개를 메뉴 표시로'] = menu_items(self.html('/'))
        out['드롭다운 안에서 /breads/ 열었을 때'] = menu_items(self.html('/breads/'))
        out['하위 항목을 누르면'] = [[u, self.get(u).status_code] for u in ['/breads/anpan/', '/breads/bagel/', '/blog/wild-yeast/']]
        self.expect(out, keep)

    def test_1_4_hamburger_button(self):
        keep = '좁은 화면에서 ☰ 단추(`navbar-toggle`)를 누르면 `#main-navigation`이 열리고 닫힌다. (Bootstrap 3 + jQuery 1.12 기반, 정적 JS를 건드리지 않았는지 확인)'
        root = self.html('/')
        btn = root.find('button', cls='navbar-toggle')
        nav = root.find(id='main-navigation')
        static_refs = [s.attrs['src'] for s in root.find_all('script') if s.attrs.get('src', '').startswith('/static/')]
        static_refs += [l.attrs['href'] for l in root.find_all('link') if l.attrs.get('href', '').startswith('/static/')]
        hashes = {}
        for ref in static_refs:
            f = finders.find(ref[len('/static/'):])
            hashes[ref] = hashlib.sha256(open(f, 'rb').read()).hexdigest() if f else None
        out = {
            '단추': {k: btn.attrs.get(k) for k in ('type', 'data-toggle', 'data-target', 'aria-label')},
            '단추 글자(화면 읽기용)': btn.text(),
            '메뉴 영역': {'id': nav.attrs.get('id'), 'collapse': 'collapse' in nav.classes(), 'role': nav.attrs.get('role')},
            '불러오는 정적 파일과 내용 해시': hashes,
        }
        self.expect(out, keep)

    def test_1_5_menu_reaches_all_screens(self):
        keep = '메뉴로 모든 화면에 갈 수 있다: 홈, 블로그, 빵, 매장, 문의, 일반 페이지, 갤러리.'
        root = self.html('/')
        out = {'메뉴 링크': [[i[0], i[1]] for i in menu_items(root)]}
        reach = {}
        for _, href, _, _ in menu_items(root) + [['홈', '/', [], []]]:
            r = self.get(href)
            m = parse(r.content)
            reach[href] = [r.status_code, m.find('title').text(), (m.find('main').lines() or [''])[0]]
        out['눌러서 간 화면'] = reach
        out['메뉴로 못 가는 화면'] = sorted(set(SCREENS) - set(reach))
        self.expect(out, keep)

    def test_1_6_breadcrumbs_and_footer(self):
        keep = '브레드크럼과 푸터 문구가 나온다 (`breadcrumbs`, `get_footer_text`).'
        out = {}
        for url in ['/', '/breads/', '/breads/anpan/', '/blog/wild-yeast/', '/locations/london/', '/contact-us/', '/about/']:
            root = self.html(url)
            bc = root.find('nav', cls='breadcrumb-container')
            foot = root.find('footer')
            out[url] = {'브레드크럼 글': bc.lines(), '브레드크럼 링크': bc.links(),
                       '푸터 글': foot.lines(), '푸터 링크': foot.links()}
        self.expect(out, keep)

    def test_1_7_404_and_500_screens(self):
        keep = '존재하지 않는 주소는 404 화면, 서버 오류는 500 화면이 뜬다.'
        out = {}
        for url in ['/no-such-page/', '/breads/no-such/', '/blog/tags/x/y/z/']:
            r = self.get(url)
            root = parse(r.content)
            out[url] = [r.status_code, root.find('title').text(), root.find('main').lines()]
        # 오류를 만들기: 지도 좌표 칸이 쉼표 없는 글자인 매장(화면을 그리다 IndexError)
        from bakerydemo.locations.models import LocationPage, LocationsIndexPage
        broken = data.add_child(LocationsIndexPage.objects.get(), LocationPage(title='Broken place', slug='broken-place', address='x', lat_long='1.5, 2.5'))
        LocationPage.objects.filter(pk=broken.pk).update(lat_long='nocomma')  # 양식 검사를 거치지 않고 저장된 값
        c = Client(raise_request_exception=False)
        r = c.get('/locations/broken-place/')
        root = parse(r.content)
        out['서버 오류 화면'] = [r.status_code, root.find('title').text(), root.find('main').lines() if root.find('main') else root.lines()]
        self.expect(out, keep)

    def test_1_8_sitemap(self):
        keep = '`/sitemap.xml`이 열린다.'
        r = self.get('/sitemap.xml')
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [[u.find('s:loc', ns).text, (u.find('s:lastmod', ns).text if u.find('s:lastmod', ns) is not None else None)]
                for u in ET.fromstring(r.content).findall('s:url', ns)]
        self.expect({'상태': r.status_code, '형식': r['Content-Type'].split(';')[0], '주소 수': len(urls), '주소': urls}, keep)

    def test_1_9_home_featured_sections(self):
        keep = '홈에 추천 빵 · 매장 · 블로그 글이 보인다 (홈 템플릿의 `children()`).'
        out = {}
        home = self.html('/')
        out['예제 데이터 그대로'] = {'글': home.find('main').lines(), '링크': home.find('main').links()}
        # 구역 3은 6개까지만 보인다: 블로그 글을 하나 더 해서 7개로
        data.add_blog_post('Seventh post', __import__('datetime').date(2020, 5, 5), tags=['yeast'])
        home = self.html('/')
        out['블로그 7개일 때'] = {'글': home.find('main').lines(), '링크': home.find('main').links()}
        self.expect(out, keep)
