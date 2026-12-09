"""keep.md 3. 빵 (3줄 = 테스트 3개)"""
from tests import data
from tests.helpers import LegacyTestCase, parse


def bread_links(root):
    return [[t, h] for t, h in root.find('main').links()]


class Breads(LegacyTestCase):

    def test_3_1_list_pages_of_12(self):
        keep = '빵 목록이 12개씩 페이지로 나뉘고 `?page=` 이동이 된다. 숫자가 아니거나 범위를 벗어난 값은 첫/마지막 페이지로 처리된다.'
        out = {'예제 데이터(빵 11개)': bread_links(self.html('/breads/'))}
        data.add_breads(3)  # 14개
        for q in ['', '?page=1', '?page=2', '?page=3', '?page=0', '?page=-1', '?page=abc', '?page=', '?page=1.5', '?page=99999999999999999999']:
            r = self.get('/breads/' + q)
            if r.status_code != 200:
                out['/breads/' + q] = r.status_code
                continue
            main = parse(r.content).find('main')
            out['/breads/' + q] = {'빵 수': len([h for _, h in main.links() if h.startswith('/breads/') and h != '/breads/']),
                                   '글 링크': [h for _, h in main.links()], '글': main.lines()}
        self.expect(out, keep)

    def test_3_2_origin_and_type(self):
        keep = '빵 목록과 빵 상세 모두 빵마다 원산지(Origin)와 종류(Type)가 보인다.'
        BreadPage = self.model('breads.BreadPage')
        out = {'목록(첫 화면)': [l for l in self.html('/breads/').find('main').lines() if l.startswith(('Origin', 'Type'))]}
        for p in BreadPage.objects.live().order_by('slug'):
            main = self.html(p.url).find('main')
            out[p.url] = [l for l in main.lines() if l.startswith(('Origin', 'Type'))] or main.lines()[:6]
        self.expect(out, keep)

    def test_3_3_detail_ingredients_and_image(self):
        keep = '빵 상세에 재료와 이미지가 보인다.'
        BreadPage = self.model('breads.BreadPage')
        out = {}
        for p in BreadPage.objects.live().order_by('slug'):
            root = self.html(p.url)
            main = root.find('main')
            out[p.url] = {'글': main.lines(), '이미지 설명': main.images(),
                          '재료(저장된 값)': sorted(i.name for i in p.ingredients.all()),
                          '이미지 파일이 있나': all(self._img_exists(i) for i in main.find_all('img'))}
        self.expect(out, keep)

    def _img_exists(self, img):
        from django.core.files.storage import default_storage
        from django.conf import settings
        src = img.attrs.get('src', '')
        return bool(src.startswith(settings.MEDIA_URL) and default_storage.exists(src[len(settings.MEDIA_URL):]))
