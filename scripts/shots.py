#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""README 사진과 폭별 실측(docs/widths.json). scripts/serve.py 를 켠 뒤 돌린다."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; U = 'http://127.0.0.1:4803/'; Y = 'town/' + quote('영동') + '/'
SEEN = "localStorage.setItem('bul-seen',1)"
def phone(a):
    path, name, act, wait, size = a
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); g = b.new_page(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=2 if size[0] < 900 else 1); g.goto(U + path); g.wait_for_timeout(700)
        if act: g.evaluate(act)
        g.wait_for_timeout(wait); g.screenshot(path=str(R / f'docs/shots/{name}.jpg'), type='jpeg', quality=82); b.close()
def width(s):
    w, h = s
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 900, has_touch=w < 900); c.add_init_script(SEEN); g = c.new_page(); o = {'화면': f'{w}×{h}'}
        for k, u, q in (('첫 쪽 단추 아래 끝', '#done', '#find'), ('불 켜기 단추 아래 끝', Y, '#on')):
            g.goto(U + u); g.wait_for_timeout(500); x = g.locator(q).bounding_box(); o[k] = round(x['y'] + x['height']); o['넘침'] = max(o.get('넘침', 0), g.evaluate('document.documentElement.scrollWidth-innerWidth'))
        b.close(); return o
L = (390, 844); J = [('', 'phone-1-count', None, 2300, L), ('#done', 'phone-2-map', None, 700, L), ('#done', 'phone-8-near', "document.querySelector('.trip').scrollIntoView()", 1200, L), (Y, 'phone-3-dark', None, 300, L), (Y, 'phone-4-light', "document.querySelector('#on').click()", 4500, L), ('#done', 'phone-5-row', "document.querySelector('.folk').scrollIntoView()", 1500, L), ('#done', 'phone-6-ask', "(async()=>{const b=document.querySelectorAll('#qs button')[6];b.scrollIntoView();await new Promise(r=>setTimeout(r,400));b.click();document.querySelector('.ask').scrollIntoView()})()", 1500, L), ('mine/#3-9-20-44-71', 'phone-7-mine', None, 1200, L), ('#done', 'pc-1-map', None, 900, (1440, 900)), (Y + '#lit', 'pc-2-town', None, 900, (1440, 900))]
with ThreadPoolExecutor(4) as x:
    a = [x.submit(phone, j) for j in J]; w = list(x.map(width, [(320, 568), (360, 740), (390, 844), (430, 932), (844, 390), (1440, 900)])); [f.result() for f in a]
(R / 'docs/widths.json').write_text(json.dumps(w, ensure_ascii=False, indent=1)); [print(o) for o in w]
