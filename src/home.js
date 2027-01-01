import { NightMap } from './map.js'; import { load, store, base, calm } from './my.js'; import { still } from './art.js';
const $ = s => document.querySelector(s), line = $('#line'), cv = $('#map'), inp = $('#who'), list = $('#hits'); let M, D;
const say = h => { line.innerHTML = h; };
const url = t => `${base}town/${encodeURIComponent(t.s)}/`;
function picked(i) { const t = D.t[i]; M.skip(); say(`<b>${t.f}</b><span>${t.c ? `AI 답 ${t.c}편에 나왔어요` : 'AI 답에 한 번도 안 나왔어요'}</span><a class="go" href="${url(t)}">${t.c ? '가 보기' : '불 켜러 가기'}</a>`); }
async function start() {
  const slow = setTimeout(() => say('<span>지도를 그리고 있어요. 먼저 동네 이름을 찾아도 돼요.</span>'), 500);
  try { D = await load(); } catch { clearTimeout(slow); say('<span>지도를 불러오지 못했어요.</span><button class="go" id="again">다시 부르기</button>'); $('#again').onclick = () => { history.replaceState(null, '', location.pathname); say('<span>다시 부르고 있어요.</span>'); start(); }; return; }
  clearTimeout(slow); await document.fonts.load('500 12px Pret', '부천').catch(() => { });
  M = new NightMap(cv, D, { mine: store.get(), onPick: picked, still: calm });
  const end = () => { try { localStorage.setItem('bul-seen', 1); } catch { } const n = Object.keys(store.get()).length; say(n ? `<span>내가 불을 켠 동네가 ${n}곳이에요.</span><a class="go" href="${base}mine/">내 지도</a>` : '<span>동그라미가 꺼진 동네예요. 눌러 보세요.</span><button class="go quiet" id="re">다시 보기</button>'); $('#re') && ($('#re').onclick = run); };
  const run = () => { M.sel = -1; M.play(5600, (n, q) => say(`<b class="num">${n}편</b><span>“${D.q[q].x}”</span>`), end); };
  if (calm || (() => { try { return localStorage.getItem('bul-seen'); } catch { } })() || location.hash === '#done') { M.set(M.count(), true); end(); } else run();
  second(); if (new URLSearchParams(location.search).get('state') === 'empty') { inp.value = '없는동네'; find(); }
}
function second() { const c = $('#map2'); if (!c) return; let m; const out = $('#qsay'), pick = (b, i) => { document.querySelectorAll('#qs button').forEach(x => x.setAttribute('aria-pressed', x === b)); const n = m.count(a => a[0] === i), top = [...n].map((v, k) => [v, k]).sort((a, b) => b[0] - a[0]).slice(0, 3), off = D.t.filter((t, k) => !t.m && !n[k]).length; m.sel = -1; m.set(n); out.innerHTML = `<b>${off}곳이 꺼져 있어요.</b> 가장 밝은 곳은 ${top.map(([v, k]) => `<a href="${url(D.t[k])}">${D.t[k].n}</a> ${v}편`).join(', ')}이에요.`; };
  new IntersectionObserver((e, o) => { if (!e[0].isIntersecting) return; o.disconnect(); m = new NightMap(c, D, { mine: {}, names: false, rings: false, still: calm, onPick: i => location.href = url(D.t[i]) }); const B = [...document.querySelectorAll('#qs button')]; B.forEach((b, i) => b.onclick = () => pick(b, i)); pick(B[3], 3); }, { rootMargin: '200px' }).observe(c); }
let sel = -1; const ALIAS = { 서귀포: '제주', 해운대: '부산', 강남: '서울', 일산: '고양', 분당: '성남', 안면도: '태안', 송도: '인천', 동탄: '화성', 울릉도: '울릉', 강화도: '강화', 독도: '울릉', 마산: '창원', 진해: '창원' };
function find() { const v = inp.value.replace(/\s/g, ''), T = window.TOWNS; sel = -1; if (!v) { list.hidden = true; return []; } const q = ALIAS[v] || v; const r = T.filter(t => t[0].startsWith(q) || t[1].startsWith(q) || (q.length > 1 && (t[2] + t[0]).startsWith(q))).slice(0, 6); list.hidden = false; list.innerHTML = r.length ? r.map(t => `<li><a href="${base}town/${encodeURIComponent(t[3])}/">${t[1]}<small>${t[2] === t[0] ? '' : t[2]}</small><em>${t[4] ? t[4] + '편' : '꺼짐'}</em></a></li>`).join('') : `<li class="none">“${v.replace(/[<>&"]/g, '')}”라는 시·군이 없어요. 구나 동 대신 시·군 이름을 넣어 보세요.</li>`; return r; }
inp.addEventListener('input', find); inp.addEventListener('focus', find); document.addEventListener('pointerdown', e => { if (!e.target.closest('#find')) list.hidden = true; });
inp.addEventListener('keydown', e => { const a = [...list.querySelectorAll('a')]; if (e.key === 'Escape') list.hidden = true; if (!a.length || !/Arrow(Up|Down)/.test(e.key)) return; e.preventDefault(); a[e.key === 'ArrowDown' ? 0 : a.length - 1].focus(); });
list.addEventListener('keydown', e => { const a = [...list.querySelectorAll('a')], i = a.indexOf(document.activeElement); if (e.key === 'ArrowDown') { e.preventDefault(); a[(i + 1) % a.length].focus(); } if (e.key === 'ArrowUp') { e.preventDefault(); i ? a[i - 1].focus() : inp.focus(); } });
$('#find').addEventListener('submit', e => { e.preventDefault(); const r = find(); if (r.length) location.href = `${base}town/${encodeURIComponent(r[0][3])}/`; else inp.focus(); });
$('#any').addEventListener('click', () => { const s = store.get(), Z = window.TOWNS.filter(t => !t[4]), n = Z.filter(t => !s[t[2] + '/' + t[0]]), p = n.length ? n : Z; location.href = `${base}town/${encodeURIComponent(p[Math.floor(Math.random() * p.length)][3])}/`; });
// 꺼진 동네 주민 줄 세우기: 보일 때 그린다
const see = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; see.unobserve(e.target); const c = e.target, a = JSON.parse(c.dataset.el), d = Math.min(2, devicePixelRatio || 1), w = c.clientWidth, h = c.clientHeight; c.width = w * d; c.height = h * d; const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); still(g, a, a.k, w / 2, h - 10, a.s, d, w, h); c.classList.add('up'); }), { rootMargin: '0px 240px' }); document.querySelectorAll('#row canvas').forEach(c => see.observe(c));
start();
