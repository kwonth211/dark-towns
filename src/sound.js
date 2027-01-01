// 소리. 파일 없이 브라우저가 그 자리에서 만든다. 가야금처럼 뜯는 줄, 풀벌레, 새, 바람, 종.
const KEY = 'bul-mute', rnd = (a, b) => a + Math.random() * (b - a);
let C, out, wet, amb, birds = 0, muted = (() => { try { return localStorage.getItem(KEY) === '1'; } catch { return false; } })(), strings = {}, hiss;
export const SCALE = [146.83, 174.61, 196, 220, 261.63, 293.66, 349.23, 392, 440, 523.25, 587.33, 698.46];
// 뜯는 줄 소리(카플러스 스트롱)
function pluck(f, sec = 2.6) { const sr = C.sampleRate, N = Math.round(sr / f), n = Math.floor(sr * sec), b = C.createBuffer(1, n, sr), d = b.getChannelData(0), q = new Float32Array(N); let lp = 0; for (let i = 0; i < N; i++) { lp += ((Math.random() * 2 - 1) - lp) * .55; q[i] = lp; } const keep = Math.pow(.001, 1 / (f * sec * .9)); for (let i = 0, k = 0; i < n; i++) { const v = q[k], w = q[(k + 1) % N]; d[i] = v; q[k] = (v * .52 + w * .48) * keep; k = (k + 1) % N; } let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); for (let i = 0; i < n; i++) d[i] *= .9 / m * Math.min(1, (n - i) / (sr * .2)); return b; }
function build(ctx) {
  C = ctx; const sr = C.sampleRate; out = C.createGain(); out.gain.value = 1.35; const lim = C.createDynamicsCompressor(); lim.threshold.value = -12; lim.ratio.value = 6; out.connect(lim); lim.connect(C.destination);
  const ir = C.createBuffer(2, sr * 2.4, sr); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let l = 0; for (let i = 0; i < d.length; i++) { l += ((Math.random() * 2 - 1) - l) * mix(.5, .08, i / d.length); d[i] = l * Math.pow(1 - i / d.length, 2.8); } } const rv = C.createConvolver(); rv.buffer = ir; wet = C.createGain(); wet.gain.value = .5; wet.connect(rv); rv.connect(out);
  hiss = C.createBuffer(1, sr * 4, sr); const h = hiss.getChannelData(0); let a = 0; for (let i = 0; i < h.length; i++) { a = a * .96 + (Math.random() * 2 - 1) * .2; h[i] = a; } const f = sr * .3 | 0; for (let i = 0; i < f; i++) h[i] = h[i] * (i / f) + h[h.length - f + i] * (1 - i / f);
  strings = {}; amb = null;
}
const mix = (a, b, t) => a + (b - a) * t;
const send = (n, v = .5) => { n.connect(out); const w = C.createGain(); w.gain.value = v; n.connect(w); w.connect(wet); };
function env(t, a, d, v) { const g = C.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); return g; }
function note(f, t, v = .3, pan = 0) { const s = C.createBufferSource(), g = C.createGain(), p = C.createStereoPanner(); s.buffer = strings[f] ||= pluck(f); g.gain.value = v; p.pan.value = pan; s.connect(g); g.connect(p); send(p, .55); s.start(t); }
function noise(t, d, v, type, f0, f1, q = 1) { const s = C.createBufferSource(), b = C.createBiquadFilter(), g = C.createGain(); s.buffer = hiss; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + d * .35); g.gain.linearRampToValueAtTime(0, t + d); s.connect(b); b.connect(g); send(g, .2); s.start(t, rnd(0, 2)); s.stop(t + d + .05); }
function tone(type, f0, f1, t, a, d, v, w = .4) { const o = C.createOscillator(), g = env(t, a, d, v); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + a + d); o.connect(g); send(g, w); o.start(t); o.stop(t + a + d + .05); }
function bird(t, v = .05) { const b = rnd(2300, 3600), n = 2 + Math.floor(Math.random() * 4), p = C.createStereoPanner(); p.pan.value = rnd(-.8, .8); send(p, .8); for (let i = 0; i < n; i++) { const s = t + i * rnd(.1, .17), o = C.createOscillator(), g = env(s, .012, .09, v * rnd(.6, 1)); o.frequency.setValueAtTime(b * rnd(.9, 1.1), s); o.frequency.exponentialRampToValueAtTime(b * rnd(1.15, 1.5), s + .05); o.frequency.exponentialRampToValueAtTime(b * rnd(.8, 1), s + .1); o.connect(g); g.connect(p); o.start(s); o.stop(s + .15); } }
function bell(t, f = 98, v = .19) { [[1, 1, 6], [2.02, .5, 4.6], [2.76, .34, 3.4], [4.1, .2, 2.2], [5.43, .12, 1.4]].forEach(([m, k, d]) => { tone('sine', f * m, f * m * .999, t, .006, d, v * k, .5); tone('sine', f * m * 1.006, f * m * 1.005, t, .006, d * .9, v * k * .5, .4); }); noise(t, .12, .2, 'lowpass', 900, 200); }
const WET = new Set(['ship', 'dam', 'well', 'ice', 'rock']), TEMPLE = new Set(['pagoda3', 'pagoda5', 'pagoda9', 'buddha', 'seat', 'trio', 'trio2', 'cave', 'twin', 'stupa', 'lantern', 'poles', 'hall', 'ruin', 'book']), DRUM = new Set(['fort', 'earth', 'beacon']);
// 어떤 소리를 언제 낼지. 시험에서는 OfflineAudioContext 로 같은 코드를 돌려 크기를 잰다.
export const score = {
  click(t) { noise(t, .035, .9, 'highpass', 2600, 1800); tone('square', 210, 90, t, .002, .045, .16, .1); noise(t + .07, .03, .55, 'highpass', 3400, 2400); tone('triangle', 130, 70, t + .07, .002, .07, .2, .1); },
  dawn(t, art) {
    [73.42, 110, 146.83, 220].forEach((f, i) => { const g = C.createGain(), o = C.createOscillator(), b = C.createBiquadFilter(); o.type = i > 1 ? 'triangle' : 'sawtooth'; o.frequency.value = f; o.detune.value = (i - 1.5) * 5; b.type = 'lowpass'; b.frequency.setValueAtTime(160, t); b.frequency.linearRampToValueAtTime(1100, t + 2.8); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.05, t + 2.6); g.gain.linearRampToValueAtTime(0, t + 7.5); o.connect(b); b.connect(g); send(g, .6); o.start(t); o.stop(t + 7.6); });
    [0, 2, 3, 4, 5, 7, 8, 9, 10].forEach((k, i) => note(SCALE[k], t + .35 + i * .3 + (i % 2) * .05, .2 + i * .014, (i % 2 ? .3 : -.3))); [0, 3, 5, 8].forEach((k, i) => note(SCALE[k], t + 3.35 + i * .045, .32)); [7, 8, 5].forEach((k, i) => note(SCALE[k], t + 4.9 + i * .42, .2, .15));
    noise(t + .3, 3, .22, 'bandpass', 700, 2600, .6); for (const d of [2.3, 2.9, 3.8, 4.6]) bird(t + d, .06);
    if (TEMPLE.has(art)) bell(t + 1.7); else if (DRUM.has(art)) [1.5, 1.95, 2.4, 2.62, 2.85].forEach((d, i) => { tone('sine', 120, 52, t + d, .004, .5, .38, .3); noise(t + d, .06, .2, 'lowpass', 700, 200); }); else if (WET.has(art)) [1.2, 2.9, 4.6].forEach(d => noise(t + d, 2.3, .3, 'bandpass', 300, 1100, .5));
  },
  night(t) { [293.66, 220, 174.61, 146.83].forEach((f, i) => note(f, t + .08 + i * .13, .22)); },
  spark(t, i) { note(SCALE[3 + i % 9], t, .1, rnd(-.6, .6)); },
};
// 계속 깔리는 소리. 밤에는 풀벌레, 아침에는 바람
function bed(day) { const t = C.currentTime; if (amb) { amb.g.gain.cancelScheduledValues(t); amb.g.gain.setTargetAtTime(0, t, .6); const o = amb; setTimeout(() => o.s.forEach(x => { try { x.stop(); } catch { } }), 3500); amb = null; } if (day === null) return; const g = C.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(1, t, 1.2); g.connect(out); const s = [], w = C.createBufferSource(), f = C.createBiquadFilter(), wg = C.createGain(); w.buffer = hiss; w.loop = true; f.type = 'lowpass'; f.frequency.value = day ? 520 : 260; wg.gain.value = day ? .09 : .07; w.connect(f); f.connect(wg); wg.connect(g); w.start(); s.push(w);
  if (!day) for (const [fr, am, ph, p] of [[4180, 17, 1.1, -.5], [4620, 21, .7, .6]]) { const o = C.createOscillator(), a = C.createGain(), l = C.createOscillator(), lg = C.createGain(), z = C.createOscillator(), zg = C.createGain(), pn = C.createStereoPanner(), v = C.createGain(); o.frequency.value = fr; a.gain.value = .5; l.frequency.value = am; l.type = 'sine'; lg.gain.value = .5; l.connect(lg); lg.connect(a.gain); v.gain.value = .006; z.type = 'square'; z.frequency.value = ph; zg.gain.value = .006; z.connect(zg); zg.connect(v.gain); pn.pan.value = p; o.connect(a); a.connect(v); v.connect(pn); pn.connect(g); [o, l, z].forEach(x => { x.start(); s.push(x); }); }
  amb = { g, s }; clearInterval(birds); if (day) birds = setInterval(() => { if (!muted && C.state === 'running' && Math.random() < .6) bird(C.currentTime + .05, .035); }, 3200); }
export const snd = {
  get muted() { return muted; },
  // 손을 댄 뒤에만 불러야 브라우저가 소리를 내 준다
  wake() { if (muted) return false; try { if (!C) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return false; build(new A()); } C.resume(); return true; } catch { return false; } },
  play(name, arg) { if (!muted && C) score[name](C.currentTime + .01, arg); },
  bed(day) { if (!muted && C) bed(day); else clearInterval(birds); },
  toggle() { muted = !muted; try { localStorage.setItem(KEY, muted ? '1' : '0'); } catch { } if (muted) { clearInterval(birds); C?.suspend(); } else this.wake(); return muted; },
  button(b, onOn) { const draw = () => { b.textContent = muted ? '소리 켜기' : '소리 끄기'; b.setAttribute('aria-pressed', String(!muted)); }; b.hidden = false; draw(); b.addEventListener('click', e => { e.stopPropagation(); this.toggle(); draw(); if (!muted) onOn?.(); }); },
};
document.addEventListener('visibilitychange', () => { if (C && !muted) document.hidden ? C.suspend() : C.resume(); });
// 시험용: 소리를 내지 않고 파형만 만든다
export async function render(name, arg, sec = 8) { const o = new OfflineAudioContext(2, 44100 * sec, 44100), keep = C; build(o); score[name](.05, arg); const b = await o.startRendering(); C = keep; return b; }
