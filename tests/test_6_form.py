"""keep.md 6. 문의 양식 (6줄 = 테스트 6개)"""
import json

from django.core import mail
from django.test import Client

from tests.helpers import LegacyTestCase, parse

URL = '/contact-us/'


def form_of(root):
    return root.find('main').find('form')


def controls(form):
    out = []
    for n in form.walk():
        if n.tag in ('input', 'select', 'textarea'):
            out.append([n.tag, n.attrs.get('type'), n.attrs.get('name')])
    return out


class FormPage(LegacyTestCase):

    def valid_post(self):
        root = self.html(URL)
        sel = form_of(root).find('select')
        purpose = [o.attrs.get('value') for o in sel.find_all('option') if o.attrs.get('value')][0]
        return {'subject': 'Hello there', 'your_name': 'Test Person', 'your_email': 'test@example.com',
                'purpose': purpose, 'body': 'Some body text\nsecond line'}

    def submissions(self):
        return self.model('wagtailforms.FormSubmission').objects.count()

    def test_6_1_form_fields(self):
        keep = '문의 페이지(`FormPage`)에 정해진 입력 칸이 나온다.'
        root = self.html(URL)
        form = form_of(root)
        out = {
            '글': root.find('main').lines(),
            '입력 칸(태그·종류·이름)': [c for c in controls(form) if c[2] != 'csrfmiddlewaretoken'],
            '칸 이름표': [l.text() for l in form.find_all('label')],
            '필수 표시(*)': [[w.find('label').text() if w.find('label') is not None else None, '*' in w.text(), w.attrs.get('aria-required')]
                           for w in form.find_all('div', cls='fieldWrapper')],
            'Purpose 선택지': [[o.attrs.get('value'), o.text()] for o in form.find('select').find_all('option')],
            '보내기 단추': [[i.attrs.get('type'), i.attrs.get('value')] for i in form.find_all('input') if i.attrs.get('type') == 'submit'],
            '보내는 곳': [form.attrs.get('action'), form.attrs.get('method')],
        }
        self.expect(out, keep)

    def test_6_2_required_errors(self):
        keep = '필수 칸을 비우면 오류가 나온다.'
        out = {}
        base = self.valid_post()
        cases = {'모두 비움': {}, '제목만 비움': {k: v for k, v in base.items() if k != 'subject'},
                 '이름만 비움': {k: v for k, v in base.items() if k != 'your_name'},
                 '이메일 형식 틀림': dict(base, your_email='not-an-email'),
                 '본문만 비움': {k: v for k, v in base.items() if k != 'body'}}
        for label, payload in cases.items():
            n0 = self.submissions()
            r = self.client.post(URL, payload)
            root = parse(r.content)
            main = root.find('main')
            out[label] = {'상태': r.status_code, '감사 화면인가': any('thank' in l.lower() for l in main.lines()),
                          '오류 글(role=alert)': [a.text() for a in main.find_all(role='alert')],
                          '저장이 늘었나': self.submissions() - n0, '보낸 메일': len(mail.outbox)}
        self.expect(out, keep, quirks=['템플릿이 제목(`subject`) 칸의 오류만 그려서, 이름 · 이메일 · 본문이 틀려도 화면에는 오류 글이 안 나온다'])

    def test_6_3_thank_you_screen(self):
        keep = '문의를 보내면 감사 화면(`form_page_landing`)이 뜨고 `thank_you_text`가 보인다.'
        r = self.client.post(URL, self.valid_post())
        root = parse(r.content)
        out = {'상태': r.status_code, '이동': r.get('Location'), '탭 제목': root.find('title').text(),
               '글': root.find('main').lines(), '링크': root.find('main').links(),
               '양식이 남아 있나': root.find('main').find('form') is not None,
               '저장된 감사 글': self.page('contact-us').thank_you_text}
        self.expect(out, keep)

    def test_6_4_submission_saved(self):
        keep = '제출 내용이 저장된다 (관리자의 폼 제출 목록).'
        S = self.model('wagtailforms.FormSubmission')
        before = [[s.page_id, json.loads(s.form_data)] for s in S.objects.order_by('id')]
        self.client.post(URL, self.valid_post())
        after = [[s.page_id, json.loads(s.form_data)] for s in S.objects.order_by('id')]
        out = {'제출 전(예제 데이터)': before, '제출 후': after}
        self.expect(out, keep)

    def test_6_5_email_sent(self):
        keep = '이메일 발송 설정이 있으면 메일도 나간다.'
        page = self.page('contact-us')
        payload = self.valid_post()
        self.client.post(URL, payload)
        out = {'설정': {'받는 주소': page.to_address, '보내는 주소': page.from_address, '제목': page.subject},
               '나간 메일': [{'제목': m.subject, '보낸이': m.from_email, '받는이': m.to, '본문 줄': m.body.splitlines()} for m in mail.outbox]}
        # 받는 주소를 비우면 메일이 안 나간다
        mail.outbox.clear()
        page.to_address = ''
        page.save()
        self.client.post(URL, payload)
        out['받는 주소를 비운 뒤'] = len(mail.outbox)
        self.expect(out, keep)

    def test_6_6_csrf(self):
        keep = 'CSRF 토큰이 정상 동작한다.'
        c = Client(enforce_csrf_checks=True)
        payload = self.valid_post()
        r0 = c.post(URL, payload)
        root = c.get(URL)
        form = form_of(parse(root.content))
        token = [i.attrs.get('value') for i in form.find_all('input') if i.attrs.get('name') == 'csrfmiddlewaretoken']
        r1 = c.post(URL, dict(payload, csrfmiddlewaretoken=token[0]))
        n = self.submissions()
        out = {'토큰 없이 보냄': r0.status_code, '양식에 토큰 칸': len(token), '토큰 쿠키': 'csrftoken' in c.cookies,
               '토큰과 함께 보냄': [r1.status_code, parse(r1.content).find('main').lines()[:1]],
               '저장된 제출 수': n}
        self.expect(out, keep)
