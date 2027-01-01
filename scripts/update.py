#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""새 주의 AI 답을 받아 다시 센다. 쓰는 법: python3 scripts/update.py [--ok]
1. 아직 안 받은 일요일 주마다 질문 14개의 답을 받는다. 받은 주는 data/raw 에 두고 다시 부르지 않는다.
2. methodology_version 의 앞 숫자가 지금 쓰는 숫자(data/weeks.json 의 major)와 다르면 합치지 않고 data/new-method.json 에 적는다.
3. 꺼져 있던 동네가 새로 켜지면 그 글자가 정말 동네 이름인지 읽어야 한다. data/todo.json 에 앞뒤 글과 함께 적고 멈춘다.
   읽고 맞으면 --ok 를 붙여 다시 돌린다. 틀리면 scripts/towns.py 의 규칙을 고친다."""
import datetime as dt, json, re, subprocess, sys, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import count
from count import api, towns
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / 'data'

def later(last, today=None):
    t = today or dt.date.today(); d = dt.date.fromisoformat(last) + dt.timedelta(days=7); out = []
    while d <= t: out.append(d.isoformat()); d += dt.timedelta(days=7)
    return out

def major(v): return int(str(v).split('.')[0])

def fetch(w):
    """한 주의 답. 질문 하나라도 아직 재지 않았으면 None."""
    out = []
    for q in count.QS:
        try: b = api.get(f'/questions/{q}/results?language=ko&week={w}')
        except urllib.error.HTTPError as x:
            if x.code == 404: return None
            raise
        out.append((q, b))
    return out

def newly(old, new):
    """꺼져 있던 동네 가운데 새 답에서 이름이 나온 곳과 앞뒤 글."""
    out = {}
    for t in towns():
        r = re.compile(t['rule'])
        if t['metro'] or any(r.search(a[3]) for a in old): continue
        hit = [(a[0], a[2], a[3][max(0, m.start() - 50):m.end() + 50]) for a in new for m in [r.search(a[3])] if m]
        if hit: out[t['key']] = hit
    return out

def main(ok=False, today=None):
    W = json.loads((D / 'weeks.json').read_text()); add, other = [], []
    for w in later(W['weeks'][-1], today):
        got = fetch(w)
        if got is None: print(w, '주는 아직 다 재지 않았어요.'); break
        if any(major(b['methodology_version']) != W['major'] for _, b in got): other.append({'week': w, 'version': sorted({b['methodology_version'] for _, b in got})}); continue
        add.append((w, [(q, w, r['model_id'], count.URL.sub(' ', r.get('response_text') or '')) for q, b in got for r in b.get('responses', [])]))
    if other: (D / 'new-method.json').write_text(json.dumps(other, ensure_ascii=False, indent=1)); print(f'재는 방법이 바뀐 주 {len(other)}개는 합치지 않고 data/new-method.json 에 적었어요.')
    if not add: print('더할 새 주가 없어요.'); return 0
    todo = newly(list(count.answers()), [a for _, v in add for a in v]); (D / 'todo.json').write_text(json.dumps(todo, ensure_ascii=False, indent=1))
    if todo and not ok: print(f'새로 켜진 동네 {len(todo)}곳({", ".join(todo)})을 data/todo.json 에 적었어요. 읽고 맞으면 --ok 를 붙여 다시 돌려 주세요. 화면 숫자는 그대로예요.'); return 0
    W['weeks'] += [w for w, _ in add]; (D / 'weeks.json').write_text(json.dumps(W))
    for s in ('data.py', 'build.py'): subprocess.run([sys.executable, str(ROOT / 'scripts' / s)], check=True)
    print('더한 주', [w for w, _ in add], '공유 그림의 편 수도 바뀌니 python3 scripts/og.py 를 돌려 주세요.'); return len(add)

if __name__ == '__main__': main('--ok' in sys.argv)
