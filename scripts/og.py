#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""공유 그림(1200×630)을 만든다 → og/*.jpg. scripts/serve.py 를 켠 뒤 돌린다. 브라우저는 화면 없이 연다."""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import TimeoutError, sync_playwright
ROOT = Path(__file__).resolve().parent.parent; U = 'http://127.0.0.1:4803/'; M = json.loads((ROOT / 'site/map.json').read_text()); (ROOT / 'og').mkdir(exist_ok=True)
CSS = ".hush,.story,.foot,#cord,#tip,.snd,.stage .top,.skip{display:none!important}.stage{height:630px!important;max-height:none!important}.stage .name{top:56px;left:64px;right:auto;width:470px}.stage h1{font-size:150px!important}.stage .name p{font-size:36px!important;line-height:1.35;margin-top:14px;max-width:none}.stage .name p+p{font:700 46px/1.25 var(--display);color:#15282f;margin-top:26px}"
HOME = ".first{display:block;height:630px;max-height:none;max-width:none;margin:0}.first .say{position:absolute;left:64px;top:150px;width:640px;padding:0}.first h1{font-size:84px!important}.first .say p{font-size:33px!important;margin-top:24px;max-width:none}.first .do,.folk,.ask,.new,.foot,.skip,.top{display:none!important}.first .sky{position:absolute;left:640px;top:0;width:560px;height:630px}"
READY = "()=>document.fonts.status==='loaded'&&[...document.querySelectorAll('.stage canvas')].some(c=>c.width>600&&c.getContext('2d').getImageData(c.width>>1,9,1,1).data[3]===255)"
OFF = len(json.loads((ROOT / 'data/count.json').read_text())['zero'])
def run(part):
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True, args=['--mute-audio']); g = b.new_page(viewport={'width': 1200, 'height': 630}, reduced_motion='reduce'); g.add_init_script('window.NOSUN=1')
        for s, say in part:
            if s is None:
                g.goto(U + '#done'); g.add_style_tag(content=HOME); g.wait_for_timeout(900)
                for n, h, d in (('home', None, None), ('dark', f'AI가 한 번도<br>말하지 않은 {OFF}곳', '우리 동네도 꺼져 있을까요?')):
                    if h: g.evaluate("([h,d])=>{document.querySelector('.say h1').innerHTML=h;document.querySelector('.say p').textContent=d}", [h, d])
                    g.screenshot(path=str(ROOT / f'og/{n}.jpg'), type='jpeg', quality=84)
                continue
            for turn in range(3):  # 요청이 끊긴 쪽은 다시 연다
                try:
                    g.goto(U + 'town/' + quote(s) + '/#lit'); g.add_style_tag(content=CSS); g.evaluate("s=>{const p=document.createElement('p');p.textContent=s;document.querySelector('.name').append(p)}", say); g.wait_for_function(READY, timeout=6000); break
                except TimeoutError:
                    if turn == 2: raise
            g.wait_for_timeout(200); g.screenshot(path=str(ROOT / f'og/town-{s}.jpg'), type='jpeg', quality=80)
        b.close()
if __name__ == '__main__':
    only = sys.argv[1:]; L = [(None, None)] + [(t['s'], t['e']) for t in M['t']]; L = [x for x in L if not only or (x[0] or 'home') in only]
    with ThreadPoolExecutor(4) as x: list(x.map(run, [L[i::4] for i in range(4)]))
    from PIL import Image
    blank = [f.name for f in (ROOT / 'og').glob('town-*.jpg') if len(set(Image.open(f).convert('RGB').resize((60, 32)).crop((30, 0, 60, 32)).getdata())) < 40]
    assert not blank, ('빈 그림', blank)
    print('공유 그림', len(list((ROOT / 'og').glob('*.jpg'))), '장')
