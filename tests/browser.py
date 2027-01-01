# -*- coding: utf-8 -*-
"""화면 검사. scripts/serve.py 4803 을 켜고 python3 tests/browser.py. 소리 없이, 창 없이 돈다."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from playwright.sync_api import sync_playwright
U = 'http://127.0.0.1:4803/'; W = [(320, 568), (360, 740), (390, 844), (430, 932), (844, 390), (1440, 900)]; P = ['', 'town/영동/', 'town/부천/#lit', 'town/강릉/#lit', 'town/경기-광주/#lit', 'dark/', 'all/', 'how/', 'mine/', '404.html']
OUT = """()=>{const w=innerWidth,b=[];for(const e of document.querySelectorAll('main *, header *, footer *')){if(e.closest('#row')||e.closest('[hidden]')||e.closest('.vh')||e.closest('.skip'))continue;const r=e.getBoundingClientRect();if(r.width&&r.height&&(r.right>w+1||r.left<-1)&&getComputedStyle(e).display!=='none')b.push(e.tagName+'.'+e.className+Math.round(r.right))}
const t=[...document.querySelectorAll('button,main .btn,input,header a')].filter(e=>e.offsetParent&&!e.closest('.skip')).filter(e=>{const r=e.getBoundingClientRect();return r.height<43.5||r.width<30}).map(e=>e.textContent+e.getBoundingClientRect().height);return{b:b.slice(0,4),t:t.slice(0,4),o:document.documentElement.scrollWidth-w}}"""
bad = []
def ok(c, m):
    if not c: bad.append(m)
def sizes(s):
    w, h = s
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 900, has_touch=w < 900); c.add_init_script("localStorage.setItem('bul-seen',1)")
        for path in P:
            g = c.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: er.append(m.text) if m.type == 'error' else None); g.goto(U + quote(path, safe='/#')); g.wait_for_timeout(350); r = g.evaluate(OUT)
            ok(not er, f'{w} {path} 오류 {er[:2]}'); ok(r['o'] <= 0 and not r['b'], f'{w} {path} 넘침 {r}'); ok(not r['t'], f'{w} {path} 작은 단추 {r["t"]}')
            if path == '': ok(all(g.locator(q).bounding_box()['y'] + g.locator(q).bounding_box()['height'] <= h for q in ('h1', '#who', '#any')), f'{w} 첫 화면에 단추가 다 안 보임')
            if path == 'town/영동/': ok(w > h or g.locator('#on').bounding_box()['y'] + 56 <= h, f'{w} 불 켜기 단추가 첫 화면 밖')
            g.close()
        b.close()
def flow(_):
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, accept_downloads=True); g = c.new_page(); g.goto(U); g.wait_for_timeout(900); ok(re.search(r'\d+편', g.inner_text('#line')), '첫 화면이 답을 세지 않음'); g.wait_for_timeout(5600); ok('동그라미' in g.inner_text('#line'), '세기가 끝나지 않음')
        g.fill('#who', '부천'); ok('꺼짐' in g.inner_text('#hits'), '찾기 결과 없음'); g.keyboard.press('Enter'); g.wait_for_url('**/town/**'); ok(not g.locator('.tale').is_visible(), '불 켜기 전에 답이 보임'); g.click('#on'); g.wait_for_timeout(1700); ok('1316년' in g.inner_text('.tale h2'), '이웃이 안 나타남'); ok('1곳' in g.inner_text('#n'), '켠 동네 수')
        g.goto(U + 'town/' + quote('영동') + '/'); q = g.locator('#cord').bounding_box(); x, y = q['x'] + 24, q['y'] + 108; g.mouse.move(x, y); g.mouse.down(); g.mouse.move(x, y + 60, steps=5); g.mouse.up(); g.wait_for_timeout(900); ok(g.locator('.tale').is_visible(), '줄을 당겨도 안 켜짐')
        with g.expect_download() as d: g.click('#sat')
        t = open(d.value.path(), encoding='utf-8').read(); ok('BEGIN:VEVENT' in t and '영국사' in t, '일정 파일'); g.click('#been'); ok(g.get_attribute('#been', 'aria-pressed') == 'true', '다녀왔어요'); ok('map.kakao.com/link/to/' in g.get_attribute('#way', 'href'), '길 찾기')
        g.goto(U + 'mine/'); g.wait_for_timeout(700); ok('2곳' in g.inner_text('#sum') and '1곳은 다녀왔어요' in g.inner_text('#sum'), '내 지도 ' + g.inner_text('#sum')); g.goto('about:blank'); g.goto(U + 'mine/#3-9-20'); g.wait_for_timeout(700); ok('3곳' in g.inner_text('#sum') and '친구' in g.inner_text('h1'), '친구 지도')
        g.goto(U + '?state=error'); g.wait_for_timeout(500); ok('못했어요' in g.inner_text('#line'), '오류 안내'); g.click('#again'); g.wait_for_timeout(1500); ok('동그라미' in g.inner_text('#line') or '편' in g.inner_text('#line') or '내가' in g.inner_text('#line'), '다시 부르기'); g.goto(U + '?state=slow'); g.wait_for_timeout(1200); ok('그리고 있어요' in g.inner_text('#line'), '느림 안내'); g.goto(U + '?state=empty#done'); g.wait_for_timeout(900); ok('없어요' in g.inner_text('#hits'), '빈 결과')
        g.goto(U + '#done'); g.wait_for_timeout(700); m = g.locator('#map').bounding_box(); g.mouse.click(m['x'] + m['width'] * .42, m['y'] + m['height'] * .45); g.wait_for_timeout(200); ok(g.locator('#line a.go').count() == 1, '지도 누르기'); g.locator('#qs button').nth(6).scroll_into_view_if_needed(); g.wait_for_timeout(500); g.locator('#qs button').nth(6).click(); D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'towns.json'))); m = max(D['t'], key=lambda t: t['q'][6]); ok(f"{m['n']} {m['q'][6]}편" in g.inner_text('#qsay'), '질문 바꾸기 ' + g.inner_text('#qsay')); c.close()
        c = b.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844}); g = c.new_page(); g.goto(U + 'town/' + quote('영동') + '/'); ok('1,000살' in g.inner_text('.tale h2'), '스크립트 없이 글이 안 보임'); c.close()
        c = b.new_context(viewport={'width': 390, 'height': 844}, reduced_motion='reduce'); g = c.new_page(); g.goto(U); g.wait_for_timeout(700); ok('동그라미' in g.inner_text('#line'), '움직임 줄이기'); c.close(); b.close()
def speed(_):
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); g = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2); s = g.context.new_cdp_session(g); s.send('Emulation.setCPUThrottlingRate', {'rate': 4}); J = "()=>new Promise(r=>{let n=0,t0=performance.now(),l=t0,m=0;const f=t=>{n++;m=Math.max(m,t-l);l=t;t-t0<3000?requestAnimationFrame(f):r([Math.round(n/(t-t0)*1000),Math.round(m)])};requestAnimationFrame(f)})"
        g.goto(U); g.wait_for_timeout(500); a = g.evaluate(J); g.goto(U + 'town/' + quote('영동') + '/'); g.wait_for_timeout(300); g.click('#on'); c = g.evaluate(J); print('초당 장면(휴대폰 흉내, 4배 느리게): 지도', a, '나무', c); ok(a[0] >= 30 and c[0] >= 30, f'느림 {a} {c}'); b.close()
def links():
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'); n = 0; seen = {}
    for b, _, fs in os.walk(R):
        for f in fs:
            if not f.endswith('.html'): continue
            h = open(os.path.join(b, f), encoding='utf-8').read(); n += 1; t, d = re.search('<title>(.*?)</title>', h)[1], re.search('name="description" content="(.*?)"', h)[1]; ok(t not in seen, f'제목이 같음 {t}'); seen[t] = 1; ok('noindex' not in h, '검색 막힘 ' + f); ok('출처: GenRank.com' in h, '출처 없음 ' + b); ok('undefined' not in h and 'None' not in re.sub('<script.*?</script>', '', h, flags=re.S), '빈 값 ' + b)
            from urllib.parse import unquote
            for u in re.findall(r'(?:href|content)="(?:http://127\.0\.0\.1:4803)?/([^"#?]*)', h): q = os.path.join(R, unquote(u)); ok(os.path.exists(q) and (os.path.isfile(q) or os.path.exists(q + '/index.html')), '끊긴 주소 ' + u)
    print('쪽', n)
with ThreadPoolExecutor(4) as x: fs = [x.submit(sizes, s) for s in W] + [x.submit(flow, 0)]; [f.result() for f in fs]
speed(0); links(); bad = sorted(set(bad)); print('통과' if not bad else '고칠 것 %d\n' % len(bad) + '\n'.join(bad)); sys.exit(bool(bad))
