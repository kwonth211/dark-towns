# -*- coding: utf-8 -*-
"""국가유산청 공개 API(열쇠 없음). 목록은 data/khs/<종목>.json, 자세한 글은 data/khs/dt/<번호>.json"""
import os, sys, re, json, time, urllib.request, collections, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(HERE, '..', 'data', 'khs'); sys.path.insert(0, HERE)
from towns import towns
KINDS = ['11', '12', '13', '15', '16', '18', '21', '23', '31']
TREE = re.compile(r'나무|백송|반송|구송|곰솔|처진소나무|적송|와송|송$|황목근|노거수|느티|은행|이팝|팽나|왕버들|매화|선암매|고불매|율곡매|올벚|비자|향나|회화|모과|탱자|배롱|상림$|성밖숲|가로숲|어부림|방조.*림|송림|상록수림|줄나무')
NOT = re.compile(r'자생지|자생북한지|군락|화석|목조|불상|번식지|도래지|산지|고분|묘$|유적|정사|고택|종택$|가옥|판전|판목|목판')
# 찾아가서 볼 수 있는 것. 책, 그림, 박물관에 든 것은 대표로 세우지 않는다.
STAY = re.compile(r'탑(?! 사리)|지석묘|고인돌|유적|산성|읍성|성$|고분|왕릉|릉$|비$|마애|석등|당간|사지|석굴|교$|다리$|봉수|요지|향교|서원|고택|가옥|누$|루$|정$|전$|각$|사당|관아|객사|동헌|제방|승탑|석불|미륵|장승|석빙고|우물|암각화|화석|발자국|폭포|계곡|숲|석조여래|석조보살|진$|돈대|행궁|종택|성당|역사$|등대')
MOVE = re.compile(r'사리장엄|금동|목조|목판|도첩|초상|영정|문서|전적|경 ?권|권\d|지도|일기|교지|동종|관식|불화|탱|벽화|석각|책판|묘지|백자|청자|사리구|출토|유물|언해|화상|완문|필 |일괄')
def town_of(h, T):
    si = re.sub(r'\s', '', h['si']); do = h['do'][:2]
    do = {'전라': '전남', '경상': '경남'}.get(do, do)
    b = re.sub(r'[시군]$', '', si)
    if h['do'].startswith('전남'): do = '광주' if si.endswith('구') else '전남'
    k = f'{do}/{b}'
    if k in T: return k
    if do == '제주': return '제주/제주'
    return f'{do}/{do}' if f'{do}/{do}' in T else None
def load():
    T = {t['key'] for t in towns()}; L = []
    for k in KINDS:
        for h in json.load(open(os.path.join(K, k + '.json'))):
            h['town'] = town_of(h, T); h['tree'] = bool(TREE.search(h['n']) and not NOT.search(h['n'])); L.append(h)
    return L
def detail(h):
    fn = os.path.join(K, 'dt', h['id'] + '.json')
    if os.path.exists(fn): return json.load(open(fn))
    u = f"https://www.khs.go.kr/cha/SearchKindOpenapiDt.do?ccbaKdcd={h['k']}&ccbaAsno={h['no']}&ccbaCtcd={h['ct']}"
    for t in range(3):
        try:
            x = urllib.request.urlopen(u, timeout=20).read().decode('utf8', 'replace'); break
        except Exception: time.sleep(1.5)
    else: return None
    f = lambda a: (re.search(rf'<{a}>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</{a}>', x, flags=re.S) or [0, ''])[1].strip()
    d = dict(id=h['id'], name=f('ccbaMnm1'), b=f('bcodeName'), m=f('mcodeName'), q=f('ccbaQuan'), date=f('ccbaAsdt'), addr=f('ccbaLcad'), era=f('ccceName'), text=f('content'), la=f('latitude'), lo=f('longitude'))
    json.dump(d, open(fn, 'w'), ensure_ascii=False); return d
def picks(L, n=4):
    by = collections.defaultdict(list)
    for h in L:
        if h['town']: by[h['town']].append(h)
    order = ['11', '13', '12', '23', '18', '15', '21', '31', '16']; out = []
    for k, v in by.items():
        out += [h for h in v if h['tree']]
        stay = [h for h in v if not h['tree'] and STAY.search(h['n']) and not MOVE.search(h['n'])]
        out += sorted(stay, key=lambda h: (order.index(h['k']), h['la'] < 30))[:n] or sorted([h for h in v if not h['tree']], key=lambda h: order.index(h['k']))[:n]
    return out
if __name__ == '__main__':
    L = load(); P = picks(L); part = int(sys.argv[1]); N = int(sys.argv[2]); t0 = time.time(); c = 0
    for h in P[part::N]:
        if os.path.exists(os.path.join(K, 'dt', h['id'] + '.json')): continue
        if time.time() - t0 > 50: break
        detail(h); c += 1; time.sleep(.12)
    print(part, '받음', c, '/', len(P), '남음', sum(not os.path.exists(os.path.join(K, 'dt', h['id'] + '.json')) for h in P))
