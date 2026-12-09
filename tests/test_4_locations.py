"""keep.md 4. 매장 (5줄 = 테스트 5개). 시각에 따라 바뀌는 값(영업 중 · 영업 종료)은 시각을 고정한다."""
import re

from django.conf import settings

from tests import data
from tests.helpers import LegacyTestCase, frozen_now, parse

# 2026-12-07 은 월요일. (이름, 날짜, 시, 분)
WEEK = [('월', 7), ('화', 8), ('수', 9), ('목', 10), ('금', 11), ('토', 12), ('일', 13)]
POINTS = [('월 07:59', 7, 7, 59), ('월 08:00', 7, 8, 0), ('월 12:00', 7, 12, 0), ('월 18:00', 7, 18, 0), ('월 18:01', 7, 18, 1),
          ('월 22:30', 7, 22, 30), ('화 12:00', 8, 12, 0), ('수 06:00', 9, 6, 0), ('수 12:00', 9, 12, 0), ('목 12:00', 10, 12, 0),
          ('금 12:00', 11, 12, 0), ('토 10:00', 12, 10, 0), ('일 12:00', 13, 12, 0)]


def location_urls(test):
    LocationPage = test.model('locations.LocationPage')
    return [(p.title, p.url) for p in LocationPage.objects.live().order_by('slug')]


class Locations(LegacyTestCase):

    def test_4_1_list_and_detail_open(self):
        keep = '매장 목록과 상세가 열린다.'
        root = self.html('/locations/')
        out = {'목록': {'글': root.find('main').lines(), '링크': root.find('main').links()}}
        for title, url in location_urls(self):
            r = self.get(url)
            m = parse(r.content)
            out[url] = [r.status_code, m.find('title').text(), m.find('main').lines()[:3]]
        self.expect(out, keep)

    def test_4_2_hours_table(self):
        keep = '영업시간(요일별 시작·종료 시각)이 표로 나온다.'
        out = {}
        for title, url in location_urls(self):
            root = self.html(url)
            out[url] = {'제목': [l for l in root.find('main').lines() if l.startswith('Opening')],
                        '요일별 줄': [t.text() for t in root.find_all('time')]}
        # 영업시간이 하나도 없는 매장은 표 자체가 안 나온다
        from bakerydemo.locations.models import LocationPage, LocationsIndexPage
        data.add_child(LocationsIndexPage.objects.get(), LocationPage(title='No hours place', slug='no-hours-place', address='A street 1', lat_long='1.5, 2.5'))
        root = self.html('/locations/no-hours-place/')
        out['/locations/no-hours-place/'] = {'제목': [l for l in root.find('main').lines() if l.startswith('Opening')], '요일별 줄': [t.text() for t in root.find_all('time')]}
        self.expect(out, keep)

    def test_4_3_status_text(self):
        keep = '영업 상태 문구가 맞게 나온다. 영업 중이면 "This location is currently open", 아니면 "Sorry, this location is currently closed".'
        out = {}
        for label, day, h, m in [('월 10:00', 7, 10, 0), ('월 22:30', 7, 22, 30), ('화 12:00', 8, 12, 0), ('수 06:00', 9, 6, 0), ('수 12:00', 9, 12, 0), ('토 10:00', 12, 10, 0), ('일 12:00', 13, 12, 0)]:
            with frozen_now(2026, 12, day, h, m):
                row = {}
                for title, url in location_urls(self):
                    lines = self.html(url).find('main').lines()
                    row[url] = [l for l in lines if 'currently' in l]
                out[label] = row
        self.expect(out, keep)

    def test_4_4_is_open_fixed_times(self):
        keep = '주의: `is_open`은 `datetime.now()`(시간대 없는 시각)와 요일 약어 `strftime(\'%a\').upper()`에 의존한다. Django 6의 시간대 처리와 로케일이 바뀌어도 판정이 같아야 한다. 정해진 시각 몇 개로 영업 중 · 영업 종료를 모두 확인한다.'
        LocationPage = self.model('locations.LocationPage')
        out = {}
        for p in LocationPage.objects.live().order_by('slug'):
            row = {}
            for label, day, h, m in POINTS:
                with frozen_now(2026, 12, day, h, m):
                    row[label] = p.is_open()
            out[p.title + ' ' + p.url] = row
        out['저장된 요일 값'] = sorted({d for d in self.model('locations.LocationOperatingHours').objects.values_list('day', flat=True)})
        self.expect(out, keep, quirks=[
            '[원본 버그] 요일을 strftime("%a").upper()로 만들어 화요일 "TUE" · 목요일 "THU" 가 되는데, 저장된 값은 "TUES" · "THUR" 이라 화 · 목에는 언제나 영업 종료다',
            '[원본 버그] 「Closed?」 체크는 판정에 쓰이지 않고 시각만 본다',
        ])

    def test_4_5_address_and_map(self):
        keep = '주소와 지도(위도·경도) 영역이 나온다.'
        out = {'목록의 지도 링크': [[t, h] for t, h in self.html('/locations/').find('main').links() if 'maps' in h]}
        for title, url in location_urls(self):
            root = self.html(url)
            script = ' '.join(c for s in root.find_all('script') for c in s.children if isinstance(c, str))
            srcs = [s.attrs.get('src') for s in root.find_all('script') if s.attrs.get('src')]
            out[url] = {
                '글': root.find('main').lines(),
                '지도 칸': root.find(id='map') is not None,
                '위도·경도': [re.findall(r'lat:\s*([-\d.]+)', script), re.findall(r'lng:\s*([-\d.]+)', script)],
                '지도 스크립트': [s.replace(settings.GOOGLE_MAP_API_KEY, '<설정의 지도 키>') for s in srcs if 'maps' in s],
            }
        self.expect(out, keep)
