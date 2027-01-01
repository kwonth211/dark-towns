# -*- coding: utf-8 -*-
"""동네마다 대표 어르신을 고른다. 1) 나이가 적힌 나무 중 가장 나이 많은 나무 2) 없으면 시대가 가장 오래된 유산. → data/elders.json"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khs import load, picks, K, TREE, STAY, MOVE
AGE = [re.compile(r'(?:나이|수령)(?:는|가|은|이)?[^.\n]{0,12}?([\d,]{2,5})\s*(?:여)?\s*(?:년|살)'), re.compile(r'(?:약|대략)?\s*([\d,]{2,5})\s*(?:여)?\s*(?:년|살)\s*(?:정도|이상|쯤|가량|가까이)?\s*(?:된|으로 (?:추정|보)|로 추정|의 나이)')]
ERA = [(r'구석기', -50000), (r'신석기', -5000), (r'백악기|쥐라기|중생대|고생대|선캄브리아', -10**8), (r'청동기|고인돌|지석묘|선사', -800), (r'철기|초기국가|원삼국|삼한', -100), (r'가야', 400), (r'고구려', 450), (r'백제', 500), (r'통일신라|남북국|발해', 780), (r'신라(?!말)|삼국', 550), (r'후삼국|나말|신라말', 900), (r'고려 ?초|고려전기', 1000), (r'고려', 1150), (r'여말|고려 ?말', 1370), (r'조선 ?초|조선 ?전기|조선전기', 1450), (r'조선', 1600), (r'대한제국|개화기', 1900), (r'일제|근대', 1925)]
def age(t):
    for p in AGE:
        m = p.search(t)
        if m:
            n = int(m[1].replace(',', ''))
            if 60 <= n <= 2500: return n
def year(d):
    for s in (d['era'],):
        m = re.search(r'(?<!\d)(\d{3,4})(?!\d)\s*년?\)?', s)
        if m: return int(m[1])
        c = re.search(r'(\d{1,2})\s*세기', s)
        if c: return (int(c[1]) - 1) * 100 + 50
    for p, y in ERA:
        if re.search(p, d['era'] + ' ' + (d['name'] if not d['era'] else '')): return y
def real_tree(h, d): return h['k'] in ('16', '23', '31') and not re.search(r'은행 ?(?:본|지|부|본점|본관|본부|창립)|본점|문서|불구|사찰집|부도|화첩|병풍|까래|서원 ?$|댁$', h['n']) and (h['k'] == '16' or re.search(r'천연|생물|자연|식물|동물|노거수', d['b'] + d['m'] + d['text'][:400]))
if __name__ == '__main__':
    L = load(); out = {}
    for h in picks(L):
        fn = os.path.join(K, 'dt', h['id'] + '.json')
        if not os.path.exists(fn): continue
        d = json.load(open(fn)); t = h['tree'] and real_tree(h, d)
        out.setdefault(h['town'], []).append(dict(id=h['id'], k=h['k'], no=h['no'], ct=h['ct'], kind=h['kind'], name=d['name'] or h['n'], tree=bool(t), age=age(d['text']) if t else None, era=d['era'], year=None if t else year(d), addr=d['addr'], date=d['date'], q=d['q'], la=float(d['la'] or h['la'] or 0), lo=float(d['lo'] or h['lo'] or 0), text=d['text']))
    for k, v in out.items():
        v.sort(key=lambda e: (0, -e['age']) if e['age'] else (1, 0) if e['tree'] else (2, e['year'] if e['year'] is not None else 3000))
        ok = [e for e in v if not e['tree'] and STAY.search(e['name']) and not MOVE.search(e['name'])]
        m = [e for e in v if e['age']] or sorted(ok or [e for e in v if not e['tree']], key=lambda e: e['year'] if e['year'] is not None else 3000) or v
        v.remove(m[0]); v.insert(0, m[0])
    json.dump(out, open(os.path.join(K, '..', 'elders.json'), 'w'), ensure_ascii=False, indent=0)
    print('동네', len(out), '대표가 나이 아는 나무', sum(bool(v[0]['age']) for v in out.values()), '나무', sum(e['tree'] for v in out.values() for e in v), '나이 앎', sum(bool(e['age']) for v in out.values() for e in v))
