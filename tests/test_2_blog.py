"""keep.md 2. 블로그 (7줄 = 테스트 7개)"""
import datetime as dt

from tests import data
from tests.helpers import LegacyTestCase, parse

TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']
POSTS = ['wild-yeast', 'bread-circuses', 'icelandic-baking', 'joy-baking-soda', 'sliced-bread', 'desserts-benefits']


def post_titles(root):
    """목록 화면의 글 제목을 화면 순서대로(글 링크의 제목)."""
    return [a.find('h2').text() for a in root.find('main').find_all('a') if a.find('h2') is not None]


class Blog(LegacyTestCase):

    def test_2_1_list_newest_first(self):
        keep = '블로그 목록은 `-date_published`(최신순)로 정렬된다. 업그레이드 전후 글 순서가 같아야 한다.'
        root = self.html('/blog/')
        out = {'예제 데이터': {'글 순서': post_titles(root), '글': root.find('main').lines(), '링크': root.find('main').links()}}
        # 만든 순서나 제목 순서가 아니라 게시일 순서로 나오는지: 아주 옛날 글과 아주 새 글을 나중에 더한다
        data.add_blog_post('Zzz oldest', dt.date(2001, 1, 1))
        data.add_blog_post('Aaa newest', dt.date(2030, 12, 31))
        out['옛 글 · 새 글을 더한 뒤 순서'] = post_titles(self.html('/blog/'))
        # 게시일이 없는 글
        data.add_blog_post('No date post', None)
        out['게시일 없는 글을 더한 뒤 순서'] = post_titles(self.html('/blog/'))
        self.expect(out, keep, quirks=['목록과 태그 화면의 게시일 표기가 다르다(목록 "March 21, 2019" · 태그 화면 "Jan. 12, 2019") — 원본 그대로'])

    def test_2_2_tag_list_above(self):
        keep = '목록 위에 태그 목록(`get_child_tags`)이 나온다.'
        root = self.html('/blog/')
        out = {'예제 데이터': [a for a in root.find('ul', cls='blog-tags').links()]}
        # 글에 안 붙은 태그는 안 나오고, 이름순으로 나온다
        self.model('taggit.Tag').objects.create(name='Unused tag', slug='unused-tag')
        data.add_blog_post('Apple post', dt.date(2020, 1, 1), tags=['Apple', 'yeast'])
        out['안 붙은 태그 · 새 태그를 더한 뒤'] = self.html('/blog/').find('ul', cls='blog-tags').links()
        self.expect(out, keep)

    def test_2_3_tag_click_filters(self):
        keep = '태그를 누르면 `<블로그주소>/tags/<slug>/`로 가서 그 태그가 달린 글만 남고 "Viewing all blog posts by …" 문구가 나온다.'
        out = {}
        for slug in TAGS:
            root = self.html('/blog/tags/%s/' % slug)
            main = root.find('main')
            out[slug] = {'제목 문구': [l for l in main.lines() if l.startswith('Viewing')],
                         '글(정렬해서)': sorted(post_titles(root)),
                         '글 링크': sorted(h for _, h in [[t, h] for t, h in main.links()] if h.startswith('/blog/')),
                         '태그 목록이 보이나': root.find('ul', cls='blog-tags') is not None}
        # 목록에 걸린 태그 링크를 그대로 누르면
        link = self.html('/blog/').find('ul', cls='blog-tags').links()[0][1]
        r = self.get(link, follow=True)
        out['목록의 첫 태그 링크 ' + link] = [r.redirect_chain, r.status_code, parse(r.content).find('main').lines()[:1]]
        self.expect(out, keep, quirks=['태그 화면에는 태그 목록이 안 나온다(템플릿에 `page`가 안 넘어간다) — 원본 그대로'])

    def test_2_4_unknown_tag_redirects(self):
        keep = '없는 태그 주소는 안내 메시지("There are no blog posts tagged with …")와 함께 블로그 목록으로 리다이렉트된다.'
        out = {}
        for url in ['/blog/tags/nope/', '/blog/tags/Yeast/', '/blog/tags/%EA%B0%80/']:
            r = self.get(url, follow=True)
            root = parse(r.content)
            out[url] = {'이동': r.redirect_chain, '최종 상태': r.status_code,
                        '안내 글': [l for l in root.lines() if 'no blog posts' in l],
                        '목록으로 왔나': root.find('main').lines()[:1]}
        self.expect(out, keep)

    def test_2_5_tags_root_goes_to_list(self):
        keep = '`/tags/` 주소도 목록으로 돌아간다.'
        out = {}
        for url in ['/blog/tags/', '/blog/tags']:
            r = self.get(url, follow=True)
            root = parse(r.content)
            out[url] = {'이동': r.redirect_chain, '최종 상태': r.status_code, '안내 글': [l for l in root.lines() if 'no blog posts' in l],
                        '첫 글': root.find('main').lines()[:1]}
        self.expect(out, keep)

    def test_2_6_post_detail(self):
        keep = '글 상세에 본문(StreamField: 제목·문단·이미지·인용·임베드), 저자, 태그, 게시일이 보인다.'
        out = {}
        for slug in POSTS:
            root = self.html('/blog/%s/' % slug)
            main = root.find('main')
            out[slug] = {'탭 제목': root.find('title').text(), '글': main.lines(), '링크': main.links(), '이미지 설명': main.images()}
        # 제목·문단·이미지·인용·임베드 블록을 모두 가진 글
        image_id = self.model('wagtailimages.Image').objects.order_by('id').first().id
        data.add_blog_post('All blocks post', dt.date(2020, 2, 2), tags=['yeast', 'fire'], body=data.all_block_body(image_id))
        root = self.html('/blog/all-blocks-post/')
        main = root.find('main')
        out['all-blocks-post'] = {'글': main.lines(), '링크': main.links(), '이미지 설명': main.images(),
                                  '임베드 보임': [i.attrs.get('title') for i in main.find_all('iframe')]}
        self.expect(out, keep)

    def test_2_7_tag_view_order(self):
        keep = '주의: 태그 필터 화면(`get_posts`)에는 정렬 지정이 없다. 현재 순서를 먼저 기록해 두고 같게 유지한다. 임의로 바꾸지 않는다.'
        out = {}
        for slug in TAGS:
            out[slug] = post_titles(self.html('/blog/tags/%s/' % slug))
        # 글을 만든 순서 · 게시일이 서로 다른 글을 같은 태그에 더해도 같은 규칙으로 나온다
        data.add_blog_post('Late dated first made', dt.date(2030, 1, 1), tags=['yeast'])
        data.add_blog_post('Early dated second made', dt.date(2000, 1, 1), tags=['yeast'])
        out['yeast + 글 2개 더함'] = post_titles(self.html('/blog/tags/yeast/'))
        self.expect(out, keep, quirks=['정렬 지정이 없어 DB가 내는 순서가 기준이다(원본 그대로 기록) — 올린 뒤 순서가 달라지면 여기서 드러난다'])
