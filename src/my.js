// 내가 켠 동네와 다녀온 동네. 이 기기 안에만 남는다.
const K = 'bul'; export const store = { get() { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch { return {}; } }, put(k, v) { const s = this.get(); if (v === null) delete s[k]; else s[k] = { ...s[k], ...v }; try { localStorage.setItem(K, JSON.stringify(s)); } catch { } return s; } };
export const base = document.documentElement.dataset.base;
export async function load() { const st = new URLSearchParams(location.search).get('state'); if (st === 'slow') await new Promise(r => setTimeout(r, 4000)); if (st === 'error') throw new Error('state'); const r = await fetch(base + 'map.json'); if (!r.ok) throw new Error(r.status); return r.json(); }
export const josa = (w, a, b) => w + ((w.charCodeAt(w.length - 1) - 44032) % 28 ? a : b);
export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
export async function send(title, text, url, say) { try { if (navigator.share) { await navigator.share({ title, text, url }); return; } await navigator.clipboard.writeText(text + ' ' + url); say('주소를 복사했어요. 친구에게 붙여 넣으세요.'); } catch (e) { if (e.name !== 'AbortError') say('보내지 못했어요. 주소창의 주소를 복사해 주세요.'); } }
