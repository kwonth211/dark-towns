// 내 지도. 주소 뒤에 붙은 번호로 친구 지도도 열린다.
import { NightMap } from './map.js'; import { load, store, base, calm, send } from './my.js';
const $ = s => document.querySelector(s), say = m => { $('#said').textContent = m; };
async function start() { let D; try { D = await load(); } catch { $('#sum').innerHTML = '지도를 불러오지 못했어요. <button class="go" id="again">다시 부르기</button>'; $('#again').onclick = () => { history.replaceState(null, '', location.pathname + location.hash); start(); }; return; }
  const ids = location.hash.slice(1).split('-').filter(x => /^\d+$/.test(x) && D.t[x]), me = store.get(), friend = ids.length > 0, mine = friend ? Object.fromEntries(ids.map(i => [D.t[i].k, {}])) : me, L = D.t.map((t, i) => [t, i]).filter(([t]) => mine[t.k]);
  await document.fonts.load('500 12px Pret', '부천').catch(() => { }); const M = new NightMap($('#map'), D, { mine, still: calm, names: true, onPick: i => { location.href = `${base}town/${encodeURIComponent(D.t[i].s)}/`; } }); M.only = true; M.set(new Int16Array(D.t.length), true);
  const n = L.length, gone = L.filter(([t]) => me[t.k]?.gone).length; $('h1').textContent = friend ? '친구가 켠 지도' : '내가 켠 지도'; $('#sum').textContent = n ? (friend ? `친구가 ${n}곳에 불을 켰어요.` : `${n}곳에 불을 켰어요.${gone ? ` ${gone}곳은 다녀왔어요.` : ''}`) : '아직 켠 동네가 없어요. 꺼진 동네 하나에 불을 켜 보세요.';
  $('#mine').innerHTML = L.map(([t]) => `<li><a href="${base}town/${encodeURIComponent(t.s)}/">${t.f}</a> <span>${t.e}</span>${!friend && me[t.k]?.gone ? ' <b>다녀옴</b>' : ''}</li>`).join(''); $('#send').hidden = !n || friend; $('#send').onclick = () => send('내가 켠 지도', `AI가 안 말한 동네까지 ${n}곳에 불을 켰어요.`, `${location.origin}${base}mine/#${L.map(([, i]) => i).join('-')}`, say); }
addEventListener('hashchange', start); start();
