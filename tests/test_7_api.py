"""keep.md 7. 외부 연동 API (7줄 = 테스트 7개)"""
import json

from django.core.files.base import ContentFile

from tests.helpers import LegacyTestCase

PAGES = '/api/v2/pages/'


class Api(LegacyTestCase):

    def api(self, url):
        r = self.client.get(url)
        try:
            body = json.loads(r.content)
        except ValueError:
            body = r.content.decode('utf-8', 'replace')
        return {'상태': r.status_code, '형식': r['Content-Type'].split(';')[0], '응답': body}

    def all_items(self, path):
        """한 번에 20개까지만 주므로(기본 최대) offset 으로 이어서 전부 모은다."""
        items, offset = [], 0
        while True:
            body = self.api('%s?limit=20&offset=%s' % (path, offset))['응답']
            items += body['items']
            offset += 20
            if offset >= body['meta']['total_count']:
                return items

    def page_ids(self):
        return [p['id'] for p in self.all_items(PAGES)]

    def test_7_1_pages_list_keys_and_values(self):
        keep = '`/api/v2/pages/` 응답의 항목 이름(키)과 값이 같다. 키: `meta`(type, detail_url, html_url, slug, first_published_at 등), `id`, `title`.'
        out = {'기본(limit 없음)': self.api(PAGES), 'limit=20 · offset=20': self.api(PAGES + '?limit=20&offset=20')}
        self.expect(out, keep)

    def test_7_2_total_count_matches_items(self):
        keep = '`total_count`와 항목 수가 같다.'
        out = {}
        for q in ['', '?limit=20', '?limit=5', '?type=breads.BreadPage&limit=20', '?type=blog.BlogPage', '?type=locations.LocationPage&limit=20',
                  '?offset=20&limit=20', '?search=bread&limit=20']:
            body = self.api(PAGES + q)['응답']
            out[q or '(없음)'] = [body['meta']['total_count'], len(body['items'])]
        self.expect(out, keep)

    def test_7_3_page_detail(self):
        keep = '페이지 상세(`/api/v2/pages/<id>/`)가 같다.'
        out = {str(i): self.api('%s%s/' % (PAGES, i)) for i in self.page_ids()}
        out['없는 id'] = self.api(PAGES + '99999/')
        self.expect(out, keep)

    def test_7_4_filters_and_order(self):
        keep = '`?type=`, `?fields=`, `?limit=`, `?offset=`, `?order=`, `?search=`, `?slug=` 필터와 정렬이 같다.'
        queries = [
            '?type=blog.BlogPage', '?type=breads.BreadPage&limit=20', '?type=locations.LocationPage',
            '?type=base.FormPage', '?type=nope.Nope', '?type=blog.BlogPage&fields=*', '?type=blog.BlogPage&fields=title,slug',
            '?type=blog.BlogPage&fields=date_published,introduction', '?type=breads.BreadPage&fields=origin&limit=2',
            '?fields=title&limit=3', '?fields=bogus_field', '?limit=2', '?limit=0', '?limit=abc', '?limit=1000',
            '?offset=3&limit=3', '?offset=-1', '?offset=abc', '?order=title&limit=20', '?order=-title&limit=20',
            '?order=id&limit=20', '?order=-id&limit=20', '?order=first_published_at&limit=20', '?order=bogus',
            '?search=bread&limit=20', '?search=london', '?search=yeast&type=blog.BlogPage', '?search=zzzqqq',
            '?search=bread&order=title', '?slug=anpan', '?slug=nope', '?slug=blog', '?slug=bread-circuses&type=blog.BlogPage',
            '?child_of=3&limit=20', '?descendant_of=3&limit=20', '?locale=en&limit=20', '?show_in_menus=true&limit=20',
            '?show_in_menus=false&limit=3',
        ]
        out = {q: self.api(PAGES + q) for q in queries}
        self.expect(out, keep, quirks=['`order=random`은 매번 달라서 시험하지 않는다','한 번에 최대 20개까지만 준다(`limit=1000` → 400) — 원본 설정 그대로'])

    def test_7_5_images_and_documents(self):
        keep = '`/api/v2/images/`, `/api/v2/documents/` 응답이 같다.'
        Image = self.model('wagtailimages.Image')
        first = Image.objects.order_by('id').first().id
        out = {'이미지 목록': self.api('/api/v2/images/?limit=20'), '이미지 기본': self.api('/api/v2/images/'),
               '이미지 상세': self.api('/api/v2/images/%s/' % first), '없는 이미지': self.api('/api/v2/images/99999/'),
               '이미지 검색': self.api('/api/v2/images/?search=bread'), '이미지 순서': self.api('/api/v2/images/?order=-title&limit=5'),
               '문서 목록(예제 데이터에 문서 없음)': self.api('/api/v2/documents/')}
        Doc = self.model('wagtaildocs.Document')
        doc = Doc(title='Menu list')
        doc.file.save('menu-five.txt', ContentFile(b'hello'), save=False)
        doc.save()
        out['문서 1개 더한 뒤 목록'] = self.api('/api/v2/documents/')
        out['문서 상세'] = self.api('/api/v2/documents/%s/' % doc.id)
        self.expect(out, keep)

    def test_7_6_default_exposed_fields(self):
        keep = '이 프로젝트에는 `api_fields`를 쓴 모델이 없어 노출 필드는 Wagtail 기본값이다. 새 버전에서 기본값이 바뀌어 키가 늘거나 줄지 않는지 반드시 비교한다.'
        items = self.all_items(PAGES)
        out = {'목록 항목의 키': sorted({tuple(sorted(i.keys())) for i in items}), '목록 meta 의 키': sorted({tuple(sorted(i['meta'].keys())) for i in items})}
        by_type = {}
        for i in items:
            d = self.api('%s%s/' % (PAGES, i['id']))['응답']
            by_type.setdefault(i['meta']['type'], set()).add((tuple(sorted(d.keys())), tuple(sorted(d['meta'].keys()))))
        out['상세의 키(페이지 종류별)'] = {k: sorted(v) for k, v in sorted(by_type.items())}
        out['fields=* 로 요청한 키(종류별)'] = {}
        for t in ['blog.BlogPage', 'breads.BreadPage', 'locations.LocationPage', 'base.HomePage', 'base.FormPage', 'base.StandardPage', 'base.GalleryPage']:
            r = self.api(PAGES + '?type=%s&fields=*&limit=1' % t)
            body = r['응답']
            out['fields=* 로 요청한 키(종류별)'][t] = sorted(body['items'][0].keys()) if r['상태'] == 200 and body.get('items') else body
        for t in ['images', 'documents']:
            d = self.api('/api/v2/%s/?fields=*&limit=1' % t)
            out[t + ' fields=*'] = d['응답']['items'][0].keys() if d['응답'].get('items') else d['응답']
        out = json.loads(json.dumps(out, default=lambda o: sorted(o)))
        self.expect(out, keep)

    def test_7_7_download_and_detail_urls(self):
        keep = '이미지와 문서의 `download_url`, `detail_url` 형식이 같다.'
        out = {}
        imgs = self.all_items('/api/v2/images/')
        out['이미지'] = [[i['id'], i['meta']['detail_url'], i['meta']['download_url']] for i in imgs]
        Doc = self.model('wagtaildocs.Document')
        doc = Doc(title='Menu list')
        doc.file.save('menu-seven.txt', ContentFile(b'hello'), save=False)
        doc.save()
        d = self.api('/api/v2/documents/')['응답']['items'][0]
        out['문서'] = [d['id'], d['meta']['detail_url'], d['meta']['download_url']]
        out['문서 내려받기'] = [self.client.get(d['meta']['download_url'].replace('http://testserver', '')).status_code]
        out['페이지 목록의 주소'] = [[i['id'], i['meta']['detail_url'], i['meta']['html_url']] for i in self.all_items(PAGES)]
        self.expect(out, keep)
