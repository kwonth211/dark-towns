#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""site/ 를 만든다. 쓰는 법: python3 scripts/build.py   (주소를 바꾸려면 SITE_URL=https://… 를 앞에 붙인다)"""
import hashlib, html, json, math, os, re, shutil
from pathlib import Path
from urllib.parse import quote, urlparse
ROOT = Path(__file__).resolve().parent.parent; SITE = ROOT / 'site'; URL = os.environ.get('SITE_URL', 'http://127.0.0.1:4803').rstrip('/'); B = (urlparse(URL).path or '') + '/'
D = json.loads((ROOT / 'data/towns.json').read_text()); DOTS = json.loads((ROOT / 'data/dots.json').read_text()); T, Q, N = D['t'], D['q'], D['answers']; e = html.escape
SPEC = {'ginkgo': '은행나무', 'pine': '소나무', 'zelkova': '느티나무', 'juniper': '향나무', 'hackberry': '팽나무', 'fringe': '이팝나무', 'whitepine': '백송', 'yew': '비자나무', 'camellia': '동백나무 숲', 'cherry': '올벚나무', 'crape': '배롱나무', 'pear': '청실배나무', 'willow': '왕버들 숲'}
WORD = {'경기/파주': '', '경기/화성': '물푸레나무', '경남/남해': '왕후박나무', '경남/통영': '후박나무', '경북/경주': '조각자나무', '서울/서울': '굴참나무', '전북/정읍': '감나무', '충북/제천': '망개나무', '충북/청주': '음나무', '인천/인천': '회화나무', '경남/함안': '회화나무', '전남/영광': '회화나무', '충남/당진': '회화나무', '전북/전주': '곰솔', '전남/장흥': '푸조나무', '경북/의성': '바람막이 숲', '전남/무안': '팽나무 숲', '전남/함평': '줄나무 숲', '전남/해남': '비자나무 숲', '전남/순천': '향나무', '경남/사천': '비자나무', '경북/상주': '반송', '전북/무주': '반송'}
NOGO = {'경기/부천': '기록 보기', '경기/동두천': '기록 보기'}   # 찾아가서 볼 수 없는 책과 문서
same = {}
for t in T: same.setdefault(t['n'], []).append(t)
for i, t in enumerate(T):
    t['i'] = i; t['s'] = t['n'] if len(same[t['n']]) == 1 or t['m'] else f"{t['d']}-{t['n']}"; t['f2'] = t['f'] if len(same[t['n']]) == 1 or t['m'] else f"{t['d']} {t['f']}"
    el = t['el']; el['what'] = (WORD.get(t['k']) or SPEC.get(el['art'], '나무')) if el['tree'] else ''; el['say'] = f"{el['age']:,}살 {el['what']}" if el['tree'] and not el['label'] else el['label']
TREE = [t for t in T if t['el']['tree']]; SAID = [t for t in TREE if t['el']['said']]; BIG3 = ', '.join(t['n'] for t in sorted(T, key=lambda t: -t['c'])[:3])
OFF = [t for t in T if not t['m'] and not t['c']]; CITY = [t for t in T if not t['m']]; BYK = {t['k']: t for t in T}
def josa(w, a, b): c = ord(w[-1]); return w + (a if 0xAC00 <= c <= 0xD7A3 and (c - 0xAC00) % 28 else b)
def num(n): return {3: '세', 4: '네', 5: '다섯', 6: '여섯', 7: '일곱', 8: '여덟', 9: '아홉', 10: '열'}.get(n, str(n))
PER = sorted({q['answers'] for q in Q}); PER = f'{PER[0]}편' if len(PER) == 1 else f'{PER[0]}~{PER[-1]}편'; AI = num(len(D['models'])) + ' AI'
def day(s): return f"{int(s[5:7])}월 {int(s[8:])}일"
WEEK = f"{D['weeks'][0][:4]}년 {day(D['weeks'][0])}, " + ', '.join(f"{int(w[8:])}일" for w in D['weeks'][1:]) + ' 측정'
gq = lambda s: f'https://www.genrank.com/ko-kr/q/{s}'; tu = lambda t: f"{B}town/{quote(t['s'])}/"; qa = lambda q, s=None: f'<a href="{gq(q["slug"])}" target="_blank" rel="noopener">{e(s or q["text"])}</a>'
V = hashlib.md5(b''.join(p.read_bytes() for p in sorted((ROOT / 'src').glob('*')))).hexdigest()[:8]; TEXT = set()
def page(path, title, desc, og, body, cls='', js=None, extra=''):
    u = URL + '/' + quote(path)
    h = f'''<!doctype html>
<html lang="ko" data-base="{B}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{u}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="불 꺼진 동네"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{URL}/og/{quote(og)}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="{'#f2f5ec' if cls == 'light' else '#0f1f29'}"><link rel="icon" href="{B}icon.svg" type="image/svg+xml"><link rel="preload" href="{B}hahmlet.woff" as="font" type="font/woff" crossorigin><link rel="stylesheet" href="{B}style.css?{V}">{extra}</head>
<body class="{cls}"><a class="skip" href="#main">본문으로 가기</a>
{body}
{f'<script type="module" src="{B}{js}.js?{V}" onerror="document.querySelector(&quot;.broke&quot;)?.removeAttribute(&quot;hidden&quot;)"></script>' if js else ''}</body></html>'''
    TEXT.update(re.sub(r'<[^>]+>', '', h)); f = SITE / path / 'index.html' if not path.endswith('.html') else SITE / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(h, encoding='utf-8'); return path
def top(extra=''): return f'<header class="top"><a href="{B}">불 꺼진 동네</a><a href="{B}mine/" id="n">내 지도</a>{extra}</header>'
FOOT = f'''<footer class="foot light"><div class="wrap"><nav aria-label="다른 쪽"><a href="{B}dark/">꺼진 동네 {len(OFF)}곳</a><a href="{B}all/">동네 이름으로 찾기</a><a href="{B}how/">세는 법</a></nav><p>출처: GenRank.com. <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank</a>가 모은 AI 답 {N}편({WEEK})에서 동네 이름을 이 사이트가 직접 셌어요.</p><p>나무와 유산 기록: <a href="https://www.khs.go.kr" target="_blank" rel="noopener">국가유산청</a></p></div></footer>'''
def way(t):
    el = t['el']; la, lo, nm = el['la'], el['lo'], el['name']
    return el['u'] if t['k'] in NOGO else f"https://map.kakao.com/link/to/{quote(nm.replace(',', ' '))},{la},{lo}" if la > 30 else f"https://map.kakao.com/link/search/{quote(nm if nm.startswith(t['n']) else t['f'] + ' ' + nm)}"
def ask(i): return f"{B}ask/{Q[i]['slug']}/"
def art(t, s):
    el = t['el']; a = {k: el.get(k) for k in ('art', 'ht', 'gt')}; a['k'] = t['k']; a['b'] = int('전탑' in el['name'] and '모전' not in el['name']); a['s'] = s; a['t'] = int(el['tree']); return a
def near(t, n=3): return sorted((x for x in OFF if x['k'] not in NOGO and x is not t), key=lambda x: dist(t, x))[:n]
def trip(t, x):   # src/home.js 의 trip 과 같은 모양
    return f'''<li><canvas data-el='{json.dumps(art(x, round(fig(x['el'])['s'] * .46)), ensure_ascii=False)}' aria-hidden="true"></canvas><div><a class="to" href="{tu(x)}">{x['f2']}</a><p>{e(x['el']['say'])}, <span>약 {max(1, round(dist(t, x) * 111))}km</span></p></div><div class="acts"><a class="btn line" href="{way(x)}" target="_blank" rel="noopener">길 찾기</a><button class="btn line" data-sat="{x['i']}">토요일 달력에 넣기</button></div></li>'''
def row(t, w):
    el = t['el']; a = art(t, w['s'])
    return f'''<li style="width:{w['w']}px"><a href="{tu(t)}"><canvas data-el='{json.dumps(a, ensure_ascii=False)}' aria-hidden="true"></canvas><b>{t['n']}</b><span>{e(el['say'])}</span></a></li>'''
def fig(el):
    if el['tree']: s = 120 + 112 * min(1, max(0, ((el['ht'] or 15) - 4) / 27)); return {'s': round(s), 'w': round(max(150, s * {'ginkgo': 1.14, 'juniper': 1.12, 'pear': 1.2, 'broad': 1.25}.get(el['art'], 1.44)))}
    wide = {'fort': 2.4, 'hall': 2, 'house': 1.9, 'tomb': 2.7, 'hut': 2.5, 'beacon': 2.1, 'ice': 2.6, 'book': 1.9, 'dolmen': 1.85, 'dolmen8': 2.05, 'seat': 1, 'trio': 1.8, 'trio2': 1.8, 'cave': 2, 'twin': 1.7, 'dolmens': 2.5, 'line': 3, 'twomb': 2.5, 'cairn': 2, 'ruin': 2.2, 'earth': 2.7, 'dam': 2.6, 'ship': 2.7, 'fossil': 2, 'rough': 1, 'blank': 1, 'poles': 1.1,  'rock': 2.2}.get(el['art'], 1.2); s = min(150, 200 / wide); return {'s': round(s), 'w': round(max(168, s * wide + 14))}
def home():
    SND = '<nav><button class="snd" id="snd" type="button" hidden>소리 끄기</button>'
    W = D['weeks']; seoul = next(t for t in T if t['n'] == '서울'); by = {}; [by.setdefault(t['d'], []).append(t) for t in T]
    f = sorted(OFF, key=lambda t: (0, -t['el']['age']) if t['el']['tree'] else (1, t['i'])); new = [t for t in T if t['w'][-1] and not sum(t['w'][:-1])]
    body = f'''{top().replace(f'<a href="{B}mine/"', SND + f'<a href="{B}mine/"').replace('</header>', '</nav></header>')}<main id="main"><section class="first"><div class="say"><h1>AI가 말한 동네만 불이 켜졌어요</h1><p id="hi">주말에 어디 갈지 물었더니 또 {BIG3}인가요? <a href="#ask">AI 답 {N}편</a>에 시·군 {len(OFF)}곳은 한 번도 안 나왔어요.</p></div><div class="sky"><canvas id="map" role="img" aria-label="한국 밤 지도. AI가 자주 말한 동네일수록 밝고, 한 번도 안 나온 {len(OFF)}곳은 꺼져 있어요."></canvas></div><div class="do"><div id="line" aria-live="polite"><span>동그라미가 꺼진 동네예요.</span><a class="go" href="{B}dark/">이름 보기</a></div><a id="today" href="{tu(f[0])}" data-n="{N}"><canvas data-el='{json.dumps(art(f[0], 44), ensure_ascii=False)}' aria-hidden="true"></canvas><span><b>{f[0]['n']}</b><small>AI 답 {N}편에 0편</small><small>{e(f[0]['el']['say'])}</small></span><em class="btn">불 켜기</em></a><form id="find" action="{B}all/"><label class="vh" for="who">우리 동네 이름</label><input id="who" name="q" placeholder="우리 동네 이름" autocomplete="off" enterkeyhint="search"><button class="btn line">찾기</button><ul id="hits" hidden></ul></form></div></section>
<section class="trip"><div class="wrap"><h2>이번 주말에는 가까운 꺼진 동네로</h2><p class="lead"><label for="from">출발하는 곳</label> <select id="from">{''.join(f'<optgroup label="{d}">' + ''.join(f'<option value="{t["i"]}"{" selected" if t is seoul else ""}>{t["f"]}</option>' for t in v) + '</optgroup>' for d, v in by.items())}</select></p><ol id="near">{''.join(trip(seoul, x) for x in near(seoul))}</ol><p id="said" role="status"></p><p class="tiny">거리는 직선으로 잰 값이에요.</p></div></section>
<section class="folk"><div class="wrap"><h2>꺼진 동네에도 이런 이웃이 살아요</h2><p>AI가 부르지 않은 {len(OFF)}곳에 국가유산이 {sum(t['h'] for t in OFF):,}점 있어요. 그림을 누르면 그 동네에 불을 켤 수 있어요.</p><p>이 사이트에는 전국의 오래된 나무와 숲이 {len(TREE)}곳 들어 있어요. AI 답 {N}편에 이름이 나온 곳은 {f'{len(SAID)}곳뿐이에요' if SAID else '한 곳도 없어요'}. <a href="{B}how/#tree">어떻게 셌나</a></p></div><ul id="row" tabindex="0" aria-label="꺼진 동네 {len(OFF)}곳의 이웃">{''.join(row(t, fig(t['el'])) for t in f)}</ul></section>
<section class="ask" id="ask"><div class="wrap"><h2>질문을 바꾸면 다른 동네가 켜져요</h2><p class="lead">{WEEK.replace(' 측정', '에 잰 답')}이에요. ‘답 원문’을 누르면 GenRank.com에서 AI가 쓴 글을 그대로 읽을 수 있어요.</p><div class="duo"><div><canvas id="map2" role="img" aria-label="고른 질문의 답에 나온 동네만 켠 지도"></canvas><p id="qsay" aria-live="polite">질문을 누르면 그 답에 나온 동네만 불이 남아요.</p></div><ul id="qs">{''.join(f'<li id="q{i}"><button aria-pressed="false">{e(q["text"])}</button><a href="{gq(q["slug"])}" target="_blank" rel="noopener" aria-label="{e(q["text"])} 답 원문, GenRank.com">답 원문</a></li>' for i, q in enumerate(Q))}</ul></div></div></section>
<section class="new"><div class="wrap"><h2>{day(D['weeks'][-1])} 답에서 처음 켜진 동네</h2><p>{'새로 켜진 곳이 없어요' if not new else ''.join(f'<a href="{tu(t)}">{t["f2"]}</a>{josa(t["f2"], "은", "는")[len(t["f2"]):]} {" ".join("“" + qa(q) + "”" for i, q in enumerate(Q) if t["q"][i])} 답에 나왔어요. ' for t in new)}{f'모두 앞서 {num(len(W) - 1)} 번 쟀을 때는 꺼져 있던 곳이에요.' if new else ''} GenRank가 새로 잴 때마다 지도도 바뀌어요.</p></div></section></main>
{FOOT}<script>window.TOWNS={json.dumps([[t['n'], t['f'], t['d'], t['s'], t['c']] for t in T], ensure_ascii=False, separators=(',', ':'))}</script>'''
    page('', f'불 꺼진 동네: AI가 한 번도 말하지 않은 {len(OFF)}곳', f'여행지를 물은 AI 답 {N}편에 이름이 안 나온 시·군 {len(OFF)}곳. 우리 동네를 찾아 불을 켜면 그곳에 사는 오래된 나무와 탑을 만나요.', 'home', body, 'home', 'home', f'<link rel="modulepreload" href="{B}map.js?{V}"><link rel="preload" href="{B}map.json" as="fetch" crossorigin>')
def dist(a, b): return math.hypot(a['la'] - b['la'], (a['lo'] - b['lo']) * .806)
def town(t):
    el = t['el']; z = not t['c']; tree = el['tree']; nm = el['name']; near = sorted([x for x in T if x is not t], key=lambda x: dist(t, x)); lit = [x for x in near if x['c'] >= 5][:3]
    status = f'AI 답 {N}편에 한 번도 안 나왔어요.' if z else f'AI 답 {N}편 가운데 {t["c"]}편에 나왔어요.'
    size = ' '.join(x for x in [f"높이 {el['ht']:g}m" if el.get('ht') else '', f"둘레 {el['gt']:g}m" if el.get('gt') and el['gt'] > 2 else ''] if x).replace('m 둘', 'm, 둘')
    big = tree and el.get('ht') and '숲' not in el['what']; twist = f'{nm}{"," if size and not big else "."} {size + "." if size and not big else ""}' + (' 그림 속 사람과 나무 키 차이도 실제 그대로예요.' if tree and el.get('ht') else ''); head = f'{el["age"]:,}살 {josa(el["what"], "이", "가")} 살고 있어요' if tree and not el['label'] else el['label'] + ('이 살고 있어요' if tree else '')
    miss = '' if z else (f'AI는 {josa(t["n"], "을", "를")} {t["c"]}편에서 말했는데, 이 {el["what"]} 얘기는 한 번도 안 했어요.' if tree and not el['said'] else '')
    acts = f'<a class="btn" id="way" href="{way(t)}" target="_blank" rel="noopener">{NOGO.get(t["k"], "길 찾기")}</a>' + ('' if t['k'] in NOGO else '<button class="btn line" id="sat">달력에 넣기</button>') + '<button class="btn line" id="send">친구에게 보내기</button><button class="btn line" id="been" aria-pressed="false">다녀왔어요</button>'
    best = [max(T, key=lambda x: x['q'][i]) for i in range(len(Q))]
    rows = ''.join(f'<tr><td>{qa(q)}</td><td class="{"zero" if not t["q"][i] else ""}">{t["q"][i]}편</td><td>{best[i]["n"]} {best[i]["q"][i]}편</td></tr>' for i, q in enumerate(Q))
    others = f'''<section class="part"><h2>{t['n']}의 다른 유산</h2><ul class="plain">{''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(n)}</a> <span>{k}</span></li>' for n, k, u in t['o'])}</ul></section>''' if t['o'] else ''
    data = {'N': N, 'k': t['k'], 'n': t['n'], 'f': t['f2'], 's': t['s'], 'c': t['c'], 'm': t['m'], 'el': {k: el.get(k) for k in ('art', 'name', 'story', 'ht', 'gt', 'say')}}
    inst = f'AI는 이 근처에서 {", ".join(f"""<a href="{tu(x)}">{x["n"]}</a> {x["c"]}편""" for x in lit)}을 말했어요.' if z else f'{AI}가 {t["c"]}편에서 이 동네나 이곳 명소를 말했어요.'
    body = f'''<main id="main" class="light"><section class="stage"><canvas id="scene" role="img" aria-label="{e(t['f2'])}의 {e(nm)} 그림"></canvas>{top()}<div class="name"><h1>{t['n']}</h1><p>{status}</p></div><button id="cord" aria-label="줄을 당겨 불 켜기" aria-pressed="false"></button><p id="tip" aria-hidden="true">아래로 당기세요</p><button class="snd" id="snd" type="button" hidden>소리 끄기</button><p class="broke" hidden>그림을 불러오지 못했어요. 이야기는 아래에서 그대로 읽을 수 있어요. <button type="button" onclick="location.reload()">다시 부르기</button></p></section>
<div class="hush wrap"><p>밤 그림을 아래로 쓱 당기면 불이 켜지고 이 동네에 오래 산 이웃이 나와요.</p><button class="btn" id="on">불 켜기</button></div>
<div class="wrap story"><section class="tale" id="tale" tabindex="-1"><h2>{e(head)}</h2><p class="what">{e(el['story'])}</p><p class="fact">{e(' '.join(x for x in [twist, miss] if x))} <a href="{el['u']}" target="_blank" rel="noopener">{el['kind']} 기록</a></p><div class="acts">{acts}</div><p id="said" role="status"></p><button id="off" hidden>불 끄고 다시 보기</button></section>
{more(t)}
<div class="pair"><section class="part"><h2>{'AI는 대신 어디를 말했나' if z else '어떤 질문에서 나왔나'}</h2><p>{inst}</p><table><thead><tr><th scope="col">AI에게 물은 말</th><th scope="col">{t['n']}</th><th scope="col">제일 많이</th></tr></thead><tbody>{rows}</tbody></table><p>질문마다 답 {PER}, {WEEK}. GenRank.com</p></section><div>{others}<section class="part"><h2>옆 동네</h2><p class="names">{''.join(f'<a href="{tu(x)}">{x["f2"]}</a>' for x in near[:6])}</p></section></div></div></div></main>{FOOT}<script type="application/json" id="town">{json.dumps(data, ensure_ascii=False).replace('<', '')}</script>'''
    page(f"town/{t['s']}", f"{t['f2']}, AI 답 {N}편에 {'한 번도 안 나온 동네' if z else str(t['c']) + '편 나온 동네'}", f"{t['f2']}에 사는 {el['say']}. {el['story']}"[:150], f"town-{t['s']}", body, '', 'town', f'<link rel="modulepreload" href="{B}scene.js?{V}"><link rel="modulepreload" href="{B}art.js?{V}">')
DET = json.loads((ROOT / 'data/detail.json').read_text()); MORE = {r[0]: r for r in (l.split('|') for l in (ROOT / 'data/more.txt').read_text().splitlines() if l)}
EV = [(1019, '귀주에서 거란군을 물리쳤어요'), (1231, '몽골군이 쳐들어왔어요'), (1392, '조선이 세워졌어요'), (1446, '훈민정음을 반포했어요'), (1592, '임진왜란이 일어났어요'), (1776, '정조가 임금이 됐어요'), (1897, '대한제국이 됐어요'), (1945, '광복을 맞았어요'), (1988, '서울에서 올림픽이 열렸어요')]
def more(t):
    """불을 켠 뒤 아래에 나오는 설명. 긴 이야기, 찾아볼 것, 크기, 나이 연표, 기록, 국가유산청 글 전체."""
    el, d, m = t['el'], DET[t['k']], MORE.get(t['k']); o = ''; tree = el['tree']; it = '이 나무' if tree and '숲' not in el['what'] else '이 숲' if tree else '이곳'
    h1 = '어떤 기록일까요' if t['k'] in NOGO else it + '에 전하는 이야기' if tree else '어떤 곳일까요'; h2 = '이 기록에서 눈여겨볼 것' if t['k'] in NOGO else '가면 찾아볼 것'
    if m: o += f'<section class="long"><h2>{h1}</h2><p>{e(m[1])}</p></section><section class="look"><h2>{h2}</h2><ol>{"".join(f"<li>{e(x)}</li>" for x in m[2].split(";"))}</ol></section>'
    if tree and el.get('ht') and '숲' not in el['what']:
        big = [f'<li><b>{el["ht"]:g}m</b><span>키. 아파트 {max(1, round(el["ht"] / 2.8))}층 높이쯤이에요.</span></li>'] + ([f'<li><b>{el["gt"]:g}m</b><span>둘레. 어른 {math.ceil(el["gt"] / 1.6)}명이 팔을 벌려 이어야 안을 수 있어요.</span></li>'] if (el.get('gt') or 0) > 2 else [])
        o += f'<section class="size"><h2>얼마나 클까요</h2><ul>{"".join(big)}</ul></section>'
    if tree and (el['age'] or 0) >= 150 and '숲' not in el['what']:
        now = 2027; b = now - el['age']; ev = [x for x in EV if x[0] > b + 15]; ev = ev if len(ev) <= 5 else [ev[round(i * (len(ev) - 1) / 4)] for i in range(5)]
        o += f'<section class="age"><div class="wrap"><h2>{el["age"]:,}년을 살면서 본 것</h2><ol><li><b>{round(b, -1)}년쯤</b><span>싹이 텄어요</span></li>{"".join(f"<li><b>{y}년</b><span>{x}</span><em>{round(y - b, -1) or 10}살쯤</em></li>" for y, x in ev)}<li><b>지금</b><span>{t["f2"]}에 살아요</span><em>{el["age"]:,}살쯤</em></li></ol></div></section>'
    day8 = f"{int(d['date'][:4])}년 {int(d['date'][4:6])}월 {int(d['date'][6:])}일" if re.fullmatch(r'\d{8}', d['date']) else ''
    dl = ''.join(f'<div><dt>{a}</dt><dd>{e(v)}</dd></div>' for a, v in (('정식 이름', el['name']), ('종류', el['kind']), ('지정한 날', day8), ('시대', d['era'] if len(d['era']) < 30 else ''), ('있는 곳', d['addr'])) if v)
    o += f'<section class="rec"><h2>국가유산청 기록</h2><dl>{dl}</dl><details{"" if m else " open"}><summary>국가유산청 설명 전체 읽기</summary>{"".join(f"<p>{e(p)}</p>" for p in d["text"])}<p class="src">글 출처: <a href="{el["u"]}" target="_blank" rel="noopener">국가유산청</a></p></details></section>'
    return f'<div class="more">{o}</div>'
def lists():
    by = {}; [by.setdefault(t['d'], []).append(t) for t in OFF]
    body = f'''{top()}<main id="main" class="wrap page"><h1>AI가 한 번도 말하지 않은 {len(OFF)}곳</h1><p class="lead">전국 시·군 {len(CITY)}곳 가운데 {len(OFF)}곳이에요. 나라가 지정한 국가유산만 {sum(t['hn'] for t in OFF)}점 있는데, AI 답 {N}편에는 이름이 없어요. <a href="{B}how/">질문 {len(Q)}개와 답 원문</a></p>{''.join(f'<section class="prov"><h3>{d} {len(v)}곳</h3><ul class="plain">{"".join(f"""<li><a href="{tu(t)}">{t["f"]}</a> <span>{e(t["el"]["say"])}</span></li>""" for t in v)}</ul></section>' for d, v in by.items())}</main>{FOOT}'''
    page('dark', f'AI가 한 번도 말하지 않은 시·군 {len(OFF)}곳', f'여행지를 물은 AI 답 {N}편에 이름이 안 나온 시·군과 그곳의 오래된 나무, 탑, 성.', 'dark', body, 'light')
    by = {}; [by.setdefault(t['d'], []).append(t) for t in T]
    body = f'''{top()}<main id="main" class="wrap page"><h1>동네 이름으로 찾기</h1><p class="lead">숫자는 AI 답 {N}편 가운데 그 동네나 그곳 명소가 나온 편 수예요. <a href="{B}how/">질문 {len(Q)}개와 답 원문</a></p>{''.join(f'<section class="prov"><h3>{d}</h3><p class="names">{"".join(f"""<a href="{tu(t)}">{t["f"]} {t["c"]}</a>""" for t in v)}</p></section>' for d, v in by.items())}</main>{FOOT}'''
    page('all', f'동네 이름으로 찾기: 전국 {len(T)}곳과 AI 답', f'전국 시·군과 특별·광역시 {len(T)}곳이 AI 여행 답 {N}편에 몇 번 나왔는지 이름으로 찾아요.', 'home', body, 'light')
    top5 = sorted(T, key=lambda t: -t['c'])[:5]
    body = f'''{top()}<main id="main" class="wrap page"><h1>세는 법</h1><p class="lead">AI 답 {N}편에서 시·군 이름과 그곳 명소를 찾았어요. 한 답에 여러 번 나와도 1편으로 셌어요.</p>
<section><h2>어떤 답을 읽었나</h2><p>GenRank가 {AI}에게 한국어로 물은 여행 질문 {len(Q)}개의 답이에요. {WEEK}이고, 질문마다 {PER}이에요.</p><ul class="plain">{''.join(f'<li>{qa(q)} <span>{q["answers"]}편, <a href="{ask(i)}">나온 동네 {sum(1 for t in T if t["q"][i])}곳</a></span></li>' for i, q in enumerate(Q))}</ul></section>
<section><h2>이름이 같은 말은 뺐어요</h2><p>“국가유산청” 속 산청, “안성맞춤” 속 안성, “한강진역” 속 강진처럼 다른 말에 섞인 이름은 빼고 셌어요. 고성과 광주는 앞뒤 말을 보고 어느 곳인지 나눴어요. 꺼진 {len(OFF)}곳은 이름과 겹치는 글자를 모두 눈으로 읽고 확인했어요.</p></section>
<section id="tree"><h2>오래된 나무 이름도 찾아봤어요</h2><p>이 사이트에는 나라나 시·도가 기념물로 지정한 나무와 숲이 동네마다 한 곳씩, 모두 {len(TREE)}곳 있어요. 그 이름을 AI 답 {N}편에서 찾았더니 {f'{len(SAID)}곳이 나왔어요' if SAID else '한 곳도 안 나왔어요'}. 담양 관방제림이나 태백산 주목처럼 이 {len(TREE)}곳에 없는 나무와 숲은 답에 나온 적이 있어요.</p></section>
<section><h2>산과 섬은 이렇게 셌어요</h2><p>불국사는 경주, 피아골은 구례처럼 한 동네에만 있는 명소는 동네 이름이 없어도 그 동네로 셌어요. 지리산, 덕유산, 팔공산처럼 여러 동네에 걸친 산은 어느 동네로도 세지 않았어요. 그래서 꺼진 동네는 “이름도, 그곳에만 있는 명소도 AI 답에 안 나온 동네”라는 뜻이에요.</p></section>
<section><h2>가장 밝은 동네</h2><p>{', '.join(f'<a href="{tu(t)}">{t["n"]}</a> {t["c"]}편' for t in top5)}이에요. 특별시와 광역시는 밝기만 보여 주고 꺼진 {len(OFF)}곳에는 넣지 않았어요.</p></section>
<section><h2>나무와 유산</h2><p>국가유산청이 공개한 목록 {D['heritage']:,}건에서 동네마다 하나씩 골랐어요. 나이가 적힌 나무가 있으면 가장 나이 많은 나무, 없으면 가장 오래된 유산이에요. 나이와 크기는 국가유산청 글에 적힌 값이고, 이야기는 그 글을 짧게 고쳐 썼어요. 사유지나 문이 닫힌 곳도 있으니 가기 전에 기록을 확인하세요.</p></section>
<section><h2>이 사이트가 계산한 값이에요</h2><p>편 수와 밝기는 GenRank의 점수가 아니에요. GenRank가 모은 답을 이 사이트가 직접 센 값이에요.</p></section></main>{FOOT}'''
    page('how', f'세는 법: AI 답 {N}편에서 동네 이름을 센 규칙', f'AI 답 {N}편에서 시·군 이름을 어떻게 셌는지, 어떤 말을 뺐는지, 나무 기록은 어디서 왔는지.', 'home', body, 'light')
    body = f'''{top()}<main id="main" class="wrap page night"><h1>내가 켠 지도</h1><p class="lead" id="sum">불을 켠 동네는 여기 모이고, 이 기기에만 남아요.</p><div class="duo2"><canvas id="map" role="img" aria-label="내가 불을 켠 동네 지도"></canvas><div><ul class="plain" id="mine"></ul><div class="acts"><a class="btn" href="{B}">동네 더 찾기</a><button class="btn line" id="send" hidden>내 지도 보내기</button></div><p id="said" role="status"></p></div></div></main>{FOOT}'''
    page('mine', '내가 켠 지도 | 불 꺼진 동네', '내가 불을 켠 동네와 다녀온 동네가 모이는 지도. 친구에게 보낼 수 있어요.', 'home', body, 'home', 'mine')
    page('404.html', '없는 쪽이에요 | 불 꺼진 동네', '찾는 쪽이 없어요.', 'home', f'{top()}<main id="main" class="wrap page"><h1>여기는 지도에 없어요</h1><p class="lead">주소가 바뀌었거나 없는 쪽이에요.</p><div class="acts"><a class="btn" href="{B}">지도로 가기</a><a class="btn line" href="{B}all/">동네 이름으로 찾기</a></div></main>{FOOT}', 'light')
def asks():
    for i, q in enumerate(Q):
        on = sorted((t for t in T if t['q'][i]), key=lambda t: -t['q'][i]); off = sum(1 for t in CITY if not t['q'][i]); a, b = on[0], on[1]
        body = f'''{top()}<main id="main" class="wrap page"><h1>{e(q['text'])}</h1><p class="lead">이렇게 물은 AI 답 {q['answers']}편에 동네 {len(on)}곳이 나왔어요. 전국 시·군 {len(CITY)}곳 가운데 {off}곳은 안 나왔어요.</p><div class="acts"><a class="btn" href="{B}#q{i}">지도에서 보기</a><a class="btn line" href="{gq(q['slug'])}" target="_blank" rel="noopener">GenRank.com에서 답 원문 읽기</a></div>
<section><h2>답에 나온 동네</h2><p class="names">{''.join(f'<a href="{tu(t)}">{t["f2"]} {t["q"][i]}편</a>' for t in on)}</p><p>{WEEK}. 출처: GenRank.com</p></section>
<section><h2>다른 질문</h2><ul class="plain">{''.join(f'<li><a href="{ask(k)}">{e(x["text"])}</a></li>' for k, x in enumerate(Q) if k != i)}</ul></section></main>{FOOT}'''
        page(f"ask/{q['slug']}", f"{q['text']} AI 답에 나온 동네 {len(on)}곳", f"“{q['text']}” AI 답 {q['answers']}편에 {a['n']} {a['q'][i]}편, {b['n']} {b['q'][i]}편. 시·군 {off}곳은 안 나왔어요.", 'home', body, 'light')
def fonts():
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    for p in (ROOT / 'src').glob('*.js'): TEXT.update(p.read_text())
    TEXT.update(json.dumps([t['el'] for t in T], ensure_ascii=False)); text = ''.join(sorted(c for c in TEXT if ord(c) >= 32)); stamp = hashlib.md5(text.encode()).hexdigest(); cache = ROOT / '.cache'; cache.mkdir(exist_ok=True); mark = cache / 'stamp'
    if not (mark.exists() and mark.read_text() == stamp):
        for src, out, w in (('Hahmlet', 'hahmlet', 700), ('Pretendard', 'pretendard-500', 500), ('Pretendard', 'pretendard-700', 700)):
            f = instancer.instantiateVariableFont(TTFont(ROOT / 'fonts' / f'{src}.ttf'), {'wght': w}); o = subset.Options(); o.layout_features = ['kern', 'liga', 'tnum', 'ccmp']; o.notdef_outline = True; s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in text]); s.subset(f); f.flavor = 'woff'; f.save(cache / f'{out}.woff')
        mark.write_text(stamp)
    for p in cache.glob('*.woff'): shutil.copy(p, SITE / p.name)
    for n in ('HahmletOFL.txt', 'PretendardOFL.txt'): shutil.copy(ROOT / 'fonts' / n, SITE / n)
def main():
    shutil.rmtree(SITE, ignore_errors=True); SITE.mkdir(); home(); [town(t) for t in T]; asks(); lists()
    small = {'q': [{'x': q['text'], 's': q['slug']} for q in Q], 'a': D['a'], 'dots': DOTS, 't': [{'k': t['k'], 'n': t['n'], 'f': t['f2'], 's': t['s'], 'c': t['c'], 'm': t['m'], 'la': t['la'], 'lo': t['lo'], 'e': t['el']['say'], **({'g': [way(t), t['el']['name'], t['el']['story'], art(t, round(fig(t['el'])['s'] * .46))]} if t in OFF and t['k'] not in NOGO else {})} for t in T]}
    (SITE / 'map.json').write_text(json.dumps(small, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for p in (ROOT / 'src').glob('*'):
        s = p.read_text(); s = re.sub(r"from '\./(\w+)\.js'", rf"from './\1.js?{V}'", s) if p.suffix == '.js' else s; (SITE / p.name).write_text(s, encoding='utf-8')
    if (ROOT / 'og').exists(): shutil.copytree(ROOT / 'og', SITE / 'og')
    fonts(); ps = [''] + [f"town/{t['s']}/" for t in T] + [f"ask/{q['slug']}/" for q in Q] + ['dark/', 'all/', 'how/', 'mine/']
    (SITE / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{URL}/{quote(p)}</loc><lastmod>{D["weeks"][-1]}</lastmod></url>' for p in ps) + '</urlset>'); (SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n')
    print('쪽', len(ps), '꺼진 곳', len(OFF), '글꼴', sum(p.stat().st_size for p in SITE.glob('*.woff')) // 1024, 'KB', 'map.json', (SITE / 'map.json').stat().st_size // 1024, 'KB')
main()
