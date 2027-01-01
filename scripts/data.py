# -*- coding: utf-8 -*-
"""화면이 쓰는 데이터를 한 파일로 묶는다. → data/towns.json"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
from count import QS, WEEKS, hits
import api
from khs import load, K
from story_check import rows, find
NAT = ('11', '12', '13', '15', '16', '18')
LINK = 'https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaKdcd={k}&ccbaAsno={no}&ccbaCtcd={ct}'
MODEL = {'gpt': 'ChatGPT', 'chatgpt': 'ChatGPT', 'gemini': 'Gemini', 'claude': 'Claude', 'grok': 'Grok', 'perplexity': 'Perplexity', 'sonar': 'Perplexity', 'naver': '네이버 AI', 'ai-overview': 'AI 개요', 'ai_overview': 'AI 개요'}
SPECIES = {'ginkgo': '은행나무', 'pine': '소나무', 'zelkova': '느티나무', 'juniper': '향나무', 'hackberry': '팽나무', 'fringe': '이팝나무', 'whitepine': '백송', 'yew': '비자나무', 'camellia': '동백나무', 'cherry': '올벚나무', 'crape': '배롱나무', 'pear': '청실배나무', 'willow': '왕버들'}
AGEFIX = {'서울/서울': 250, '강원/영월': 1000}   # 원문에 범위나 "실제 나이"가 따로 적힌 곳
HFIX = {'전남/보성': None}   # 원줄기가 불타기 전 높이라 쓰지 않는다
def size(k, text):
    h = re.search(r'높이\s*(?:는|가)?\s*(?:약\s*)?([\d.]+)\s*(?:[∼~～]\s*[\d.]+)?\s*(?:m|ｍ|미터)', text); g = re.search(r'둘레\s*(?:는|가)?\s*(?:약\s*)?([\d.]+)\s*(?:m|ｍ)', text)
    return (None if k in HFIX or not h else float(h[1])), (None if k in HFIX or not g else float(g[1]))
def short(n): return re.sub(r'\s+', ' ', re.sub(r'\(.*?\)', '', n)).strip()
def main():
    A, T, H = hits(); L = load(); S = {r[0]: r for r in rows()}
    models = sorted({a[2] for a in A}); byt = collections.defaultdict(list)
    for h in L: byt[h['town']].append(h)
    Q = []
    for q in QS:
        idx = [i for i, a in enumerate(A) if a[0] == q]
        raw = api.get(f'/questions/{q}/results?language=ko&week={WEEKS[-1]}')
        Q.append({'slug': q, 'text': (raw.get('question') or {}).get('text') or raw.get('question_text') or raw.get('question') or q, 'answers': len(idx)})
    out = []; det = {}
    for t in T:
        k = t['key']; hs = [i for i, _ in H[k]]; r = S[k]; e = find(k, r[1]); h0 = next(h for h in byt[k] if h['id'] == e['id'])
        tree = bool(e.get('age')); age = AGEFIX.get(k, e.get('age')); name = short(e['name'])
        rest = sorted([h for h in byt[k] if h['id'] != e['id'] and h['k'] in NAT], key=lambda h: NAT.index(h['k'])) + [h for h in byt[k] if h['id'] != e['id'] and h['k'] not in NAT and h['tree']]
        det[k] = {'addr': re.sub(r'\s+', ' ', (e.get('addr') or '').split('/')[0]).strip(), 'era': e.get('era') or '', 'date': e.get('date') or '', 'text': [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'[\r\n]+', re.sub(r'<[^>]+>', ' ', e['text'])) if p.strip() and not re.match(r'\s*※', p) and 'http' not in p]}
        la = [h['la'] for h in byt[k] if h['la'] > 30]; lo = [h['lo'] for h in byt[k] if h['lo'] > 120]
        out.append({'k': k, 'n': t['name'], 'f': t['full'], 'd': t['do'], 'm': t['metro'], 'c': len(hs), 'q': [sum(A[i][0] == q for i in hs) for q in QS], 'w': [sum(A[i][1] == w for i in hs) for w in WEEKS], 'e': {m: sum(A[i][2] == m for i in hs) for m in models},
            'la': round(sorted(la)[len(la) // 2], 4) if la else 0, 'lo': round(sorted(lo)[len(lo) // 2], 4) if lo else 0,
            'h': len(byt[k]), 'hn': sum(h['k'] in NAT for h in byt[k]),
            'el': {'name': name, 'label': r[3], 'art': r[2], 'age': age, 'story': r[4], 'kind': h0['kind'], 'la': round(h0['la'], 5), 'lo': round(h0['lo'], 5), 'u': LINK.format(k=h0['k'], no=h0['no'], ct=h0['ct']), 'tree': tree, **(dict(zip(('ht', 'gt'), size(k, e['text']))) if tree else {})},
            'o': [[short(h['n']), h['kind'], LINK.format(k=h['k'], no=h['no'], ct=h['ct'])] for h in rest[:5]]})
    ix = {t['k']: i for i, t in enumerate(out)}; per = [[] for _ in A]
    for k, v in H.items():
        for i, _ in v: per[i].append(ix[k])
    for t in out:   # AI가 대표 나무 이름을 말한 편 수. 0일 때만 '한 번도 말하지 않았다'고 쓴다
        if t['el']['tree']: core = re.sub(r'^[가-힣]+\s', '', t['el']['name']).replace(' ', r'\s*'); t['el']['said'] = sum(bool(re.search(core, a[3])) for a in A)
    ans = [[QS.index(a[0]), WEEKS.index(a[1]), models.index(a[2]), sorted(per[i])] for i, a in enumerate(A)]
    pts = sorted({(round(h['la'], 2), round(h['lo'], 2)) for h in L if 33 < h['la'] < 38.7 and 124.5 < h['lo'] < 131.9})
    D = {'weeks': WEEKS, 'answers': len(A), 'models': models, 'q': Q, 't': out, 'a': ans, 'heritage': len(L)}
    json.dump(D, open(ROOT + '/data/towns.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump([[a, b] for a, b in pts], open(ROOT + '/data/dots.json', 'w'), separators=(',', ':'))
    json.dump(det, open(ROOT + '/data/detail.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    z = [t for t in out if not t['m'] and not t['c']]
    json.dump({'answers': len(A), 'zero': [t['k'] for t in z], 'count': {t['k']: t['c'] for t in out}}, open(ROOT + '/data/count.json', 'w'), ensure_ascii=False, indent=0)
    print('답', len(A), '모델', models, '점', len(pts)); print('꺼진 곳', len(z), '유산', sum(t['h'] for t in z), '나라 지정', sum(t['hn'] for t in z), '나무 대표', sum(t['el']['tree'] for t in z))
    print('좌표 없음', [t['k'] for t in out if not t['la']], '대표 좌표 없음', [t['k'] for t in out if t['el']['la'] < 30])
    print('이번 주 새로', [t['k'] for t in out if t['w'][-1] and not sum(t['w'][:-1])], '이번 주 빠짐', [t['k'] for t in out if not t['w'][-1] and sum(t['w'][:-1])])
    for q in Q: print(q)
    bad = []
    for t in out:
        if t['el']['tree']:
            core = re.sub(r'^[가-힣]+\s', '', t['el']['name']).replace(' ', r'\s*'); n = [i for i, a in enumerate(A) if re.search(core, a[3])]
            if n: bad.append((t['k'], t['el']['name'], len(n), re.search('.{20}' + core + '.{10}', A[n[0]][3])))
    print('AI가 말한 대표 나무', bad); print('나무 낱말', {w: sum(w in a[3] for a in A) for w in ('은행나무', '보호수', '느티나무', '정이품송', '소나무', '천연기념물')})
main()
