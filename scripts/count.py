# -*- coding: utf-8 -*-
"""젠랭크 답에서 동네마다 몇 편에 나왔는지 센다. → data/count.json"""
import os, sys, json, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
os.environ.setdefault('GENRANK_RAW', os.path.join(ROOT, 'data', 'raw')); sys.path.insert(0, HERE)
import api
from towns import towns
QS = ['travel-attractions-best-general', 'travel-attractions-best-general-2', 'travel-attractions-best-general-3', 'travel-attractions-best-general-4', 'attractions-families-ko', 'cultural-landmarks-must-see-destinations-ko', 'travel-beaches-best-general', 'travel-beaches-best-general-2', 'travel-islands-best-general', 'travel-mountains-best-general', 'travel-mountains-best-general-2', 'travel-unesco-best-general', 'travel-best-general', 'cultural-best-general-8']
WEEKS = json.load(open(os.path.join(ROOT, 'data', 'weeks.json')))['weeks']   # scripts/update.py 가 새 주를 더한다
URL = re.compile(r'\]\([^)]*\)|https?://\S+')
def answers():
    for q in QS:
        for w in WEEKS:
            for r in api.get(f'/questions/{q}/results?language=ko&week={w}').get('responses', []):
                yield q, w, r['model_id'], URL.sub(' ', r.get('response_text') or '')
def hits():
    A = list(answers()); T = list(towns()); R = {t['key']: re.compile(t['rule']) for t in T}
    return A, T, {k: [(i, m) for i, a in enumerate(A) for m in [p.search(a[3])] if m] for k, p in R.items()}
if __name__ == '__main__':
    A, T, H = hits()
    z = [t for t in T if not t['metro'] and not H[t['key']]]
    print('답', len(A), '동네', len(T), '시·군', sum(not t['metro'] for t in T), '0편', len(z)); print(' '.join(t['key'] for t in z))
    print(sorted(((len(H[t['key']]), t['key']) for t in T), reverse=True)[:16])
