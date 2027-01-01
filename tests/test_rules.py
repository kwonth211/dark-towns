# -*- coding: utf-8 -*-
"""세는 규칙과 데이터 검사. 쓰는 법: python3 tests/test_rules.py"""
import json, os, re, sys, unittest
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, R + '/scripts')
from towns import towns
RULE = {t['key']: re.compile(t['rule']) for t in towns()}; D = json.load(open(R + '/data/towns.json'))
NO = [('경남/산청', '국가유산청 누리집'), ('전남/강진', '한강진역 근처'), ('경기/화성', '수원 화성행궁'), ('경기/안성', '안성맞춤 코스'), ('경기/여주', '야경을 보여주는 곳'), ('경남/진주', '흑진주 같은 바다'), ('경북/영주', '공영주차장'), ('경북/포항', '서귀포항에서 배'), ('전남/진도', '비진도 해변'), ('전남/구례', '구례포 해변'), ('경북/청도', '충청도 여행'), ('경기/연천', '계룡산 연천봉'), ('경기/안양', '부석사 안양루'), ('경북/상주', '상주은모래비치'), ('전남/여수', '한국관광공사도 지역별'), ('제주/제주', '현대 대중문화'), ('경기/남양주', '뮤지엄 산의 물의 정원'), ('전남/강진', '구천동에서 백련사로')]
YES = [('경남/남해', '상주은모래비치'), ('경북/경주', '불국사와 석굴암'), ('충남/태안', '안면도 꽃지해변'), ('강원/강릉', '강릉 안목해변'), ('경북/울릉', '독도와 울릉도'), ('충북/보은', '속리산 법주사'), ('경기/광주', '경기 광주 화담숲'), ('제주/제주', '서귀포 올레길'), ('전남/구례', '피아골 계곡 코스'), ('전남/장흥', '천관산 억새'), ('경남/산청', '중산리에서 로타리 대피소'), ('경기/김포', '라베니체 수로')]
class T(unittest.TestCase):
    def test_no(self): [self.assertIsNone(RULE[k].search(s), (k, s)) for k, s in NO]
    def test_yes(self): [self.assertIsNotNone(RULE[k].search(s), (k, s)) for k, s in YES]
    def test_total(self): self.assertEqual(D['answers'], len(D['a'])); self.assertEqual(sum(q['answers'] for q in D['q']), D['answers'])
    def test_sum(self):
        for i, t in enumerate(D['t']): n = sum(i in a[3] for a in D['a']); self.assertEqual((n, n, n, n), (t['c'], sum(t['q']), sum(t['w']), sum(t['e'].values())), t['k'])
    def test_zero(self): z = [t for t in D['t'] if not t['m'] and not t['c']]; self.assertEqual((len(D['t']), sum(not t['m'] for t in D['t']), len(z)), (166, 158, 37))
    def test_tree(self):
        """오래된 나무 79곳의 이름이 답에 한 번도 없다. 지명만으로도 넓게 찾아, 걸린 것은 읽어서 확인한 것뿐이어야 한다."""
        import count
        A = [a[3] for a in count.answers()]; L = [t for t in D['t'] if t['el']['tree']]; self.assertEqual((len(L), sum(bool(t['el']['said']) for t in L)), (79, 0)); wide = set()
        for t in L:
            for w in t['el']['name'].split()[1:-1]:
                if len(w) > 1 and any(w in a for a in A): wide.add((t['n'], w))
        self.assertEqual(wide, {('구례', '화엄사'), ('보은', '속리')}); self.assertFalse([a for a in A if re.search('정이품|쌍향수|장사송|반룡송|만지송|성밖숲|가로숲|황목근|올벚', a)])
    def test_elder(self):
        for t in D['t']: e = t['el']; self.assertTrue(e['story'] and e['u'].startswith('https://www.heritage.go.kr/')); self.assertTrue(e['label'] or e['age'], t['k'])
    def test_new_week(self):
        import count, update
        A = list(count.answers()); w = '2026-12-27'; lit = update.newly([a for a in A if a[1] < w], [a for a in A if a[1] == w])
        self.assertEqual(set(lit), {t['k'] for t in D['t'] if not t['m'] and sum(a[0] for a in zip(t['w'], D['weeks']) if a[1] == w) and not sum(a[0] for a in zip(t['w'], D['weeks']) if a[1] < w)}); self.assertEqual(len(lit), 5)
        self.assertEqual(update.later('2026-12-27', __import__('datetime').date(2027, 1, 12)), ['2027-01-03', '2027-01-10']); self.assertEqual((update.major('8.0'), update.major('7.3')), (8, 7))
    def test_never_mix(self):
        import count
        self.assertEqual({count.api.get(f'/questions/{q}/results?language=ko&week={w}')['methodology_version'].split('.')[0] for q in count.QS for w in count.WEEKS}, {'7'})
    def test_key(self):
        for b, _, fs in os.walk(R):
            if '/.git' in b or '/raw' in b or '/khs' in b: continue
            for f in fs:
                if f.endswith(('.py', '.js', '.json', '.html', '.md', '.txt', '.css', '.xml')): self.assertNotRegex(open(os.path.join(b, f), encoding='utf-8', errors='ignore').read(), r'grk_[A-Za-z0-9]{8}|AIza[A-Za-z0-9_-]{20}', f)
unittest.main()
