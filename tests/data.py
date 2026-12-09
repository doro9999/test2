"""예제 데이터(bakerydemo.json)에 없는 경우를 시험할 때 더하는 데이터.

`bakerydemo.*` 의 모델만 쓴다. 페이지는 `parent.add_child(instance=...)` 로 더한다.
"""
import datetime as dt
import json
import re

from django.apps import apps


def utc(y, m, d, h=12):
    return dt.datetime(y, m, d, h, 0, 0, tzinfo=dt.timezone.utc)


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def page_by_slug(slug):
    return apps.get_model('wagtailcore', 'Page').objects.get(slug=slug).specific


def add_child(parent, instance):
    """parent 아래에 instance 를 더한다(공개 상태)."""
    parent = parent.__class__.objects.get(pk=parent.pk)
    instance.live = True
    parent.add_child(instance=instance)
    return instance


def add_breads(n, prefix='Extra loaf', start=1, first_day=1):
    """빵 n개를 더한다. 게시 시각을 매번 다르게 줘서 순서가 정해지게 한다."""
    from bakerydemo.breads.models import BreadPage, BreadsIndexPage
    index = BreadsIndexPage.objects.get()
    Country = apps.get_model('breads', 'Country')
    BreadType = apps.get_model('breads', 'BreadType')
    country, kind = Country.objects.order_by('id').first(), BreadType.objects.order_by('id').first()
    out = []
    for i in range(start, start + n):
        title = '%s %02d' % (prefix, i)
        p = BreadPage(title=title, slug=slugify(title), introduction='Intro of ' + title,
                      origin=country, bread_type=kind, first_published_at=utc(2020, 1, first_day + i - start))
        out.append(add_child(index, p))
    return out


def add_blog_post(title, date, tags=(), body=None, author=None, intro=None):
    from bakerydemo.blog.models import BlogPage, BlogIndexPage, BlogPageTag, BlogPeopleRelationship
    Tag = apps.get_model('taggit', 'Tag')
    People = apps.get_model('base', 'People')
    index = BlogIndexPage.objects.get()
    kw = {}
    if body is not None:
        kw['body'] = json.dumps(body)
    p = BlogPage(title=title, slug=slugify(title), introduction=intro or ('Intro of ' + title),
                 subtitle='Sub of ' + title, date_published=date,
                 first_published_at=utc(date.year, date.month, date.day) if date else utc(2020, 1, 1), **kw)
    add_child(index, p)
    person = author or People.objects.order_by('id').first()
    BlogPeopleRelationship.objects.create(page=p, people=person)
    for name in tags:
        tag, _ = Tag.objects.get_or_create(slug=slugify(name), defaults={'name': name})
        BlogPageTag.objects.create(content_object=p, tag=tag)
    return page_by_slug(p.slug)


def all_block_body(image_id):
    """제목 · 문단 · 이미지 · 인용 · 임베드 블록을 모두 가진 본문."""
    return [
        {'type': 'heading_block', 'value': {'heading_text': 'Heading block text', 'size': 'h2'}},
        {'type': 'paragraph_block', 'value': '<p>Paragraph block text with <b>bold</b>.</p>'},
        {'type': 'image_block', 'value': {'image': image_id, 'caption': 'Image caption text', 'attribution': 'Image attribution text'}},
        {'type': 'block_quote', 'value': {'text': 'Quote block text', 'attribute_name': 'Quote author'}},
        {'type': 'embed_block', 'value': 'https://www.youtube.com/watch?v=lG6nmDhS0wM'},
    ]
