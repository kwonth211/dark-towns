# -*- coding: utf-8 -*-
"""화면 검사. scripts/serve.py 4803 을 켜고 python3 tests/browser.py. 소리 없이, 창 없이 돈다."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from playwright.sync_api import sync_playwright
U = 'http://127.0.0.1:4803/'; W = [(320, 568), (360, 740), (390, 844), (430, 932), (844, 390), (1440, 900)]; P = ['', 'town/영동/', 'town/부천/#lit', 'town/강릉/#lit', 'town/경기-광주/#lit', 'dark/', 'ask/travel-unesco-best-general/', 'all/', 'how/', 'mine/', '404.html']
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
            if path == '': ok(all(g.locator(q).bounding_box()['y'] + g.locator(q).bounding_box()['height'] <= h for q in ('h1', '#today', '#who')), f'{w} 첫 화면에 단추가 다 안 보임')
            if path == 'town/영동/': ok(w > h or g.locator('#on').bounding_box()['y'] + 56 <= h, f'{w} 불 켜기 단추가 첫 화면 밖')
            g.close()
        b.close()
def pull(_):
  with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
    """줄 위, 줄 옆, 그림 가운데, 왼쪽 아래를 마우스와 손가락으로 당긴다. 어디서 당겨도 켜져야 한다."""
    g = c.new_page(); u = U + 'town/' + quote('영동') + '/'; g.goto(u); g.wait_for_timeout(300); q = g.locator('#cord').bounding_box(); h = g.locator('.stage').bounding_box()['height']; s = c.new_cdp_session(g); dark = lambda: g.evaluate("document.body.classList.contains('dark')")
    for n, x, y in (('손잡이', q['x'] + 48, q['y'] + q['height'] - 44), ('줄 옆', q['x'] + 6, q['y'] + 90), ('가운데', 195, h * .5), ('왼쪽', 70, h * .66)):
        for dy in (20, 60):
            for how in ('마우스', '손가락'):
                g.evaluate("localStorage.removeItem('bul')"); g.goto('about:blank'); g.goto(u); g.wait_for_timeout(250); ok(dark(), '처음부터 켜져 있음')
                if how == '마우스': g.mouse.move(x, y); g.mouse.down(); g.mouse.move(x + 3, y + dy, steps=5); g.mouse.up()
                else:
                    s.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
                    for i in range(1, 7): s.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + dy * i / 6}]}); g.wait_for_timeout(12)
                    s.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
                g.wait_for_timeout(150); ok(not dark(), f'당겨도 안 켜짐: {n} {dy}px {how}')
    x, y = q['x'] + 48, q['y'] + q['height'] - 44; g.mouse.move(x, y); g.mouse.down(); g.mouse.move(x, y + 60, steps=5); g.mouse.up(); g.wait_for_timeout(300); ok(dark(), '줄을 다시 당겨도 안 꺼짐'); g.locator('#cord').press('Enter'); g.wait_for_timeout(200); ok(not dark(), '자판으로 안 켜짐'); b.close()
def sound(g):
    """스피커로 내지 않고 파형만 만들어 크기를 잰다. 너무 작거나 찢어지면 안 된다."""
    r = g.evaluate("""async()=>{const m=await import(document.querySelector('script[type=module]').src.replace('town.js','sound.js'));const o=[];for(const [n,a] of [['click'],['dawn','ginkgo'],['dawn','pagoda5'],['dawn','fort'],['night'],['spark',3]]){const b=await m.render(n,a,6);let p=0;for(let c=0;c<b.numberOfChannels;c++)for(const v of b.getChannelData(c))p=Math.max(p,Math.abs(v));o.push([n+(a||''),p])}return o}"""); ok(all(.04 < p < .98 for _, p in r), f'소리 크기 {r}')
def flow(_):
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, accept_downloads=True); g = c.new_page(); g.goto(U); g.wait_for_timeout(900); ok(re.search(r'\d+편', g.inner_text('#line')), '첫 화면이 답을 세지 않음'); g.wait_for_timeout(5600); ok('동그라미' in g.inner_text('#line'), '세기가 끝나지 않음')
        g.evaluate("(()=>{const i=document.querySelector('#who');for(const s of ['ㅂ','부','붗','부처']){i.value=s;i.dispatchEvent(new InputEvent('input',{bubbles:true,isComposing:true}));if(/없어요/.test(document.querySelector('#hits').innerText))window.__bad=s}})()"); ok(not g.evaluate('window.__bad'), '한글을 쓰는 중에 없다고 나옴'); g.fill('#who', '없는곳'); ok('없어요' in g.inner_text('#hits'), '없는 이름 안내'); g.fill('#who', '부천'); ok('꺼짐' in g.inner_text('#hits'), '찾기 결과 없음'); g.keyboard.press('Enter'); g.wait_for_url('**/town/**'); ok(not g.locator('.tale').is_visible(), '불 켜기 전에 답이 보임'); g.click('#on'); g.wait_for_timeout(1700); ok('1316년' in g.inner_text('.tale h2'), '이웃이 안 나타남'); ok('1곳' in g.inner_text('#n'), '켠 동네 수')
        g.goto(U + 'town/' + quote('영동') + '/#lit'); g.wait_for_timeout(300); ok('아파트 11층' in g.inner_text('.size') and '가면 찾아볼 것' in g.inner_text('.look') and '1970년 4월 27일' in g.inner_text('.rec'), '긴 설명'); g.click('#snd'); ok(g.inner_text('#snd') == '소리 켜기' and g.evaluate("localStorage.getItem('bul-mute')") == '1', '소리 끄기'); sound(g)
        with g.expect_download() as d: g.click('#sat')
        t = open(d.value.path(), encoding='utf-8').read(); ok('BEGIN:VEVENT' in t and '영국사' in t, '일정 파일'); g.click('#been'); ok(g.get_attribute('#been', 'aria-pressed') == 'true', '다녀왔어요'); ok('map.kakao.com/link/to/' in g.get_attribute('#way', 'href'), '길 찾기')
        g.goto(U + 'mine/'); g.wait_for_timeout(700); ok('2곳' in g.inner_text('#sum') and '1곳은 다녀왔어요' in g.inner_text('#sum'), '내 지도 ' + g.inner_text('#sum')); g.goto('about:blank'); g.goto(U + 'mine/#3-9-20'); g.wait_for_timeout(700); ok('3곳' in g.inner_text('#sum') and '친구' in g.inner_text('h1'), '친구 지도')
        g.goto(U); g.wait_for_timeout(900); x = g.inner_text('#hi'); ok('영동을 켰어요' in x and '아직 35곳' in x, '다시 온 사람에게 하는 말 ' + x); ok('영동' not in g.inner_text('#today') and '부천' not in g.inner_text('#today'), '켠 동네를 또 권함'); a = g.inner_text('#today b'); g.click('#any'); g.wait_for_timeout(200); ok(a != g.inner_text('#today b') and '0편' in g.inner_text('#today span'), '다른 동네'); u = g.get_attribute('#today', 'href'); ok(g.request.get(U.rstrip('/') + u).status == 200, '오늘 켤 동네 주소')
        g.evaluate("localStorage.setItem('bul-off', JSON.stringify([...JSON.parse(localStorage.getItem('bul-off')), '경기/여주']))"); g.reload(); g.wait_for_timeout(900); ok('지난번에 꺼져 있던 여주, 이제 AI 답에 나와요' in g.inner_text('#hi'), '새로 켜진 동네 알림 ' + g.inner_text('#hi')); g.reload(); g.wait_for_timeout(900); ok('여주' not in g.inner_text('#hi'), '같은 알림이 또 나옴')
        g.goto(U + '?state=error'); g.wait_for_timeout(500); ok('못했어요' in g.inner_text('#line'), '오류 안내'); g.click('#again'); g.wait_for_timeout(1500); ok('동그라미' in g.inner_text('#line') or '편' in g.inner_text('#line') or '내가' in g.inner_text('#line'), '다시 부르기'); g.goto(U + '?state=slow'); g.wait_for_timeout(1200); ok('그리고 있어요' in g.inner_text('#line'), '느림 안내'); g.goto(U + '?state=empty#done'); g.wait_for_timeout(900); ok('없어요' in g.inner_text('#hits'), '빈 결과')
        g.goto(U + '#done'); g.wait_for_timeout(700); m = g.locator('#map').bounding_box(); g.mouse.click(m['x'] + m['width'] * .42, m['y'] + m['height'] * .45); g.wait_for_timeout(200); ok(g.locator('#line a.go').count() == 1, '지도 누르기'); g.locator('#qs button').nth(6).scroll_into_view_if_needed(); g.wait_for_timeout(500); g.locator('#qs button').nth(6).click(); D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'towns.json'))); m = max(D['t'], key=lambda t: t['q'][6]); ok(f"{m['n']} {m['q'][6]}편" in g.inner_text('#qsay'), '질문 바꾸기 ' + g.inner_text('#qsay')); c.close()
        g = None; c = b.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True); g = c.new_page(); g.add_init_script("localStorage.setItem('bul-seen',1)"); g.goto(U); g.wait_for_timeout(900); N = lambda: [re.sub(r'\s+', ' ', x) for x in g.locator('#near li').all_inner_texts()]; a = N(); ok(len(a) == 3 and '의정부' in a[0], f'가까운 동네 {a}'); g.select_option('#from', label='부산'); ok(len(N()) == 3 and N() != a and not g.locator('#near >> text=부천').count(), '출발하는 곳 바꾸기'); g.select_option('#from', label='서울'); ok(N() == a, '처음 글과 다시 그린 글이 다름'); g.select_option('#from', label='강릉시'); k = N()
        with g.expect_download() as d: g.locator('[data-sat]').first.click()
        ok('BEGIN:VEVENT' in open(d.value.path(), encoding='utf-8').read() and '토요일' in g.inner_text('#said'), '첫 화면 달력'); ok(all('map.kakao.com/link/' in x.get_attribute('href') for x in g.locator('#near .acts a').all()), '첫 화면 길 찾기'); g.reload(); g.wait_for_timeout(900); ok(N() == k, '출발하는 곳이 안 남음'); g.goto('about:blank'); g.goto(U + '#q11'); g.wait_for_timeout(1500); ok(g.locator('#q11 button').get_attribute('aria-pressed') == 'true', '질문 주소로 열기'); c.close()
        c = b.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844}); g = c.new_page(); g.goto(U); ok('영동' in g.inner_text('#today') and '0편' in g.inner_text('#today') and g.get_attribute('#today', 'href').startswith('/town/'), '스크립트 없이 첫 답'); ok(g.locator('#ask a[href^="https://www.genrank.com/ko-kr/q/"]').count() == 14 and g.locator('#near li').count() == 3, '스크립트 없이 질문 링크와 가까운 동네'); g.goto(U + 'town/' + quote('영동') + '/'); ok('1,000살' in g.inner_text('.tale h2'), '스크립트 없이 글이 안 보임'); c.close()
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
with ThreadPoolExecutor(5) as x: fs = [x.submit(flow, 0), x.submit(pull, 0), x.submit(links)] + [x.submit(sizes, s) for s in W]; [f.result() for f in fs]
speed(0); bad = sorted(set(bad)); print('통과' if not bad else '고칠 것 %d\n' % len(bad) + '\n'.join(bad)); sys.exit(bool(bad))
