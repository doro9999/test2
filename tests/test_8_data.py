"""keep.md 8. 데이터 보존 (5줄 = 테스트 5개)

테스트 DB 는 매번 새로 만든다. 그래서 「이미 있는 DB 를 올렸을 때 데이터가 그대로인가」는 이 테스트로 못 본다.
여기서는 「새 판에서 같은 예제 데이터를 넣었을 때 같은 값이 나오는가」를 본다.
기존 DB 복사본의 전후 비교는 harness/CONTRACT.md 의 V5(복사본 DB 읽기 전용 조회)로 따로 한다.
"""
import io

from django.conf import settings
from django.core.files.storage import default_storage
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from tests import data
from tests.helpers import LegacyTestCase, parse


class Data(LegacyTestCase):

    def test_8_1_page_count_and_tree(self):
        keep = '업그레이드 후에도 DB의 페이지 수와 트리 구조(부모·자식, 경로, slug)가 같다.'
        Page = self.model('wagtailcore.Page')
        rows = []
        for p in Page.objects.order_by('path'):
            parent = p.get_parent()
            rows.append([p.id, p.path, p.depth, p.numchild, p.slug, p.url_path, p.title, p.live, p.show_in_menus,
                         p.content_type.model, parent.id if parent else None])
        out = {'페이지 수': Page.objects.count(), '종류별 수': {m: Page.objects.filter(content_type__model=m).count() for m in
                                                    sorted(set(Page.objects.values_list('content_type__model', flat=True)))},
               '트리': rows,
               '사이트': list(self.model('wagtailcore.Site').objects.values_list('hostname', 'port', 'root_page_id', 'is_default_site'))}
        self.expect(out, keep)

    def test_8_2_images_and_files(self):
        keep = '이미지 레코드와 `media/` 안의 원본 파일이 그대로고, 화면에서 이미지가 보인다. 렌디션(썸네일)이 다시 만들어져도 문제없다.'
        Image = self.model('wagtailimages.Image')
        imgs = list(Image.objects.order_by('id'))
        out = {'이미지 수': len(imgs),
               '이미지': [[i.id, i.title, i.file.name, i.width, i.height, i.collection.name] for i in imgs],
               '원본 파일이 있는 이미지 수': sum(1 for i in imgs if default_storage.exists(i.file.name))}
        # 렌디션: 다시 만들어져도 크기가 같다
        out['렌디션 크기(fill-300x200)'] = [[i.id, (lambda r: [r.width, r.height, default_storage.exists(r.file.name)])(i.get_rendition('fill-300x200'))] for i in imgs[:6]]
        # 화면에서 이미지가 보인다
        shown = {}
        for url in ['/', '/breads/', '/blog/', '/locations/', '/gallery/', '/breads/anpan/', '/blog/wild-yeast/', '/about/']:
            main = self.html(url).find('main')
            imgs_ = main.find_all('img')
            shown[url] = {'이미지 설명': main.images(), '파일이 있는 이미지 수': sum(
                1 for i in imgs_ if i.attrs.get('src', '').startswith(settings.MEDIA_URL) and default_storage.exists(i.attrs['src'][len(settings.MEDIA_URL):]))}
        out['화면의 이미지'] = shown
        self.expect(out, keep)

    def test_8_3_content_data(self):
        keep = '블로그 태그, 저자(People), 빵 원산지 · 종류 · 재료, 매장 영업시간, 푸터 문구가 그대로다.'
        m = self.model
        out = {
            '태그': sorted(m('taggit.Tag').objects.values_list('name', 'slug')),
            '글-태그': sorted([t.content_object.slug, t.tag.name] for t in m('blog.BlogPageTag').objects.all()),
            '저자': sorted(m('base.People').objects.values_list('first_name', 'last_name', 'job_title')),
            '글-저자': sorted([r.page.slug, str(r.people)] for r in m('blog.BlogPeopleRelationship').objects.all()),
            '원산지': sorted(m('breads.Country').objects.values_list('title', flat=True)),
            '종류': sorted(m('breads.BreadType').objects.values_list('title', flat=True)),
            '재료': sorted(m('breads.BreadIngredient').objects.values_list('name', flat=True)),
            '빵-원산지·종류·재료': sorted([b.slug, b.origin.title if b.origin else None, b.bread_type.title if b.bread_type else None,
                                    sorted(i.name for i in b.ingredients.all())] for b in m('breads.BreadPage').objects.all()),
            '영업시간': sorted([h.location.slug, h.sort_order, h.day, str(h.opening_time), str(h.closing_time), h.closed]
                           for h in m('locations.LocationOperatingHours').objects.all()),
            '푸터 문구': list(m('base.FooterText').objects.values_list('body', flat=True)),
            '문의 칸': sorted([f.label, f.field_type, f.required, f.choices, f.sort_order] for f in m('base.FormField').objects.all()),
            '문의 제출': [[s.page_id, s.form_data] for s in m('wagtailforms.FormSubmission').objects.all()],
            '홈 구성': list(m('base.HomePage').objects.values_list('hero_text', 'hero_cta', 'promo_title', 'featured_section_1_title',
                                                               'featured_section_2_title', 'featured_section_3_title')),
        }
        self.expect(out, keep)

    def test_8_4_migrations(self):
        keep = '마이그레이션이 오류 없이 끝나고 기존 데이터를 지우거나 바꾸지 않는다.'
        executor = MigrationExecutor(connection)
        pending = executor.migration_plan(executor.loader.graph.leaf_nodes())
        buf = io.StringIO()
        try:
            call_command('makemigrations', '--check', '--dry-run', stdout=buf, stderr=buf)
            status = 0
        except SystemExit as e:
            status = e.code
        out = {'안 적용된 마이그레이션': [str(m[0]) for m in pending],
               '새 마이그레이션이 필요한가(종료 코드)': status,
               '출력 줄': [l.strip().replace(chr(92), '/') for l in buf.getvalue().splitlines() if l.strip()]}
        self.expect(out, keep, quirks=['[원본 사실] 원본에서도 `makemigrations --check`가 blog 앱의 변경 1건(`blog/0004_alter_blogpagetag_tag`)을 감지한다. 올린 뒤 줄이 바뀌는지로 비교한다',
                                       '테스트 DB는 매번 빈 DB에서 마이그레이션을 돌려 만든다. 기존 데이터가 마이그레이션에서 그대로인지는 복사본 DB 비교(V5)로 본다'])

    def test_8_5_urls_and_redirects(self):
        keep = '같은 페이지 주소(URL)가 그대로 열린다. 기존 링크와 리다이렉트가 깨지지 않는다.'
        Page = self.model('wagtailcore.Page')
        out = {'페이지 주소와 상태': [[p.url, self.get(p.url).status_code] for p in Page.objects.live().order_by('path').specific() if p.url]}
        Redirect = self.model('wagtailredirects.Redirect')
        anpan = data.page_by_slug('anpan')
        Redirect.objects.create(old_path='/old-anpan', redirect_page=anpan, is_permanent=True)
        Redirect.objects.create(old_path='/old-temp', redirect_link='/blog/', is_permanent=False)
        Redirect.objects.create(old_path='/old-out', redirect_link='https://example.com/x', is_permanent=True)
        for old in ['/old-anpan', '/old-anpan/', '/old-temp', '/old-out', '/old-none']:
            r = self.get(old)
            out[old] = [r.status_code, r.get('Location')]
        self.expect(out, keep)
