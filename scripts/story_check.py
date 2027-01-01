# -*- coding: utf-8 -*-
"""이야기 속 숫자와 낱말이 국가유산청 원문에 있는지 본다."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khs import load, K
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(R + '/data/elders.json')); L = load()
def rows():
    for l in open(R + '/data/stories.txt', encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        yield l.rstrip('\n').split('|')
def find(k, name):
    if not name: return E[k][0]
    for e in E[k]:
        if e['name'].replace(' ', '') == name.replace(' ', ''): return e
    for h in L:
        if h['town'] == k and h['n'].replace(' ', '') == name.replace(' ', ''):
            p = os.path.join(K, 'dt', h['id'] + '.json')
            return {'name': h['n'], 'id': h['id'], 'text': json.dumps(json.load(open(p)), ensure_ascii=False) if os.path.exists(p) else '', 'era': '', 'age': None}
if __name__ == '__main__':
    for k, name, art, label, story in rows():
        e = find(k, name)
        if not e: print('없음', k, name); continue
        t = re.sub(r'\s|,', '', e['text'] + str(e.get('era')) + e['name'] + str(e.get('age')))
        s = (label + ' ' + story).replace(',', '')
        bad = [n for n in re.findall(r'\d+(?:\.\d+)?', s) if n not in t]
        words = [w for w in re.findall(r'[가-힣]{2,}', label + ' ' + story)]
        miss = [w for w in words if w[:2] not in t]
        print(f"{'숫자!' if bad else ''}[{k}] {e['name']} {bad or ''} 없는말 {len(miss)}/{len(words)}: {' '.join(miss)}")
