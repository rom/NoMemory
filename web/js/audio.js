// All sound is synthesized: music for every scene and level, effects, and the
// characters' babble. Nothing plays before the first tap (browsers insist).
import { settings, onSettings } from './store.js';

let ctx, master, musicBus, sfxBus, voiceBus, echo, noiseBuf;
let want = null, playing = null, timer = null;

export function unlock() {
  if (!ctx) {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC({ latencyHint: 'interactive' });
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -14; comp.ratio.value = 5; comp.connect(ctx.destination);
    master = ctx.createGain(); master.connect(comp);
    musicBus = ctx.createGain(); sfxBus = ctx.createGain(); voiceBus = ctx.createGain();
    for (const b of [musicBus, sfxBus, voiceBus]) b.connect(master);
    const d = ctx.createDelay(1), f = ctx.createGain(), lp = ctx.createBiquadFilter();
    d.delayTime.value = 0.27; f.gain.value = 0.32; lp.type = 'lowpass'; lp.frequency.value = 2600;
    echo = ctx.createGain(); echo.connect(d); d.connect(lp); lp.connect(f); f.connect(d); lp.connect(master);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const n = noiseBuf.getChannelData(0);
    for (let i = 0; i < n.length; i++) n[i] = Math.random() * 2 - 1;
    levels();
  }
  if (ctx.state === 'suspended' && !document.hidden) ctx.resume();
  if (want && !playing) music(want.scene, want.seed);
}

function levels() {
  if (!ctx) return;
  const t = ctx.currentTime;
  master.gain.setTargetAtTime(settings.mute ? 0 : 1, t, 0.03);
  musicBus.gain.setTargetAtTime(settings.music * 0.5, t, 0.05);
  sfxBus.gain.setTargetAtTime(settings.sfx * 0.9, t, 0.03);
  voiceBus.gain.setTargetAtTime(settings.voices * 0.5, t, 0.03);
}
onSettings(levels);
document.addEventListener('visibilitychange', () => { if (ctx) document.hidden ? ctx.suspend() : ctx.resume(); });
for (const e of ['pointerdown', 'keydown', 'touchend']) window.addEventListener(e, unlock, { passive: true, capture: true });

const hz = (m) => 440 * 2 ** ((m - 69) / 12);

function env(g, t, a, peak, d, s = 0.0001, r = 0.05) {
  g.gain.setValueAtTime(0.0001, t);
  g.gain.linearRampToValueAtTime(peak, t + a);
  g.gain.exponentialRampToValueAtTime(Math.max(0.0001, peak * s), t + a + d);
  g.gain.linearRampToValueAtTime(0, t + a + d + r);
  return t + a + d + r;
}

function osc(type, f, t, end, out, detune = 0) {
  const o = ctx.createOscillator();
  o.type = type; o.frequency.setValueAtTime(f, t); o.detune.value = detune;
  o.connect(out); o.start(t); o.stop(end + 0.02);
  return o;
}

function noise(t, dur, type, freq, q, peak, bus, sweep) {
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = noiseBuf; s.loop = true;
  f.type = type; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
  if (sweep) f.frequency.exponentialRampToValueAtTime(sweep, t + dur);
  s.connect(f); f.connect(g); g.connect(bus);
  const e = env(g, t, 0.003, peak, dur);
  s.start(t, Math.random() * 0.5); s.stop(e + 0.02);
}

// --- instruments ---------------------------------------------------------------
const INSTR = {
  musicbox(m, t, d, v, bus) { for (const [k, a, dd] of [[1, 1, 1.1], [3.01, 0.35, 0.4], [6.2, 0.12, 0.15]]) { const g = ctx.createGain(); g.connect(bus); g.connect(echo); osc('sine', hz(m) * k, t, env(g, t, 0.002, v * a * 0.5, dd), g); } },
  marimba(m, t, d, v, bus) { for (const [k, a, dd] of [[1, 1, 0.35], [3.9, 0.3, 0.08]]) { const g = ctx.createGain(); g.connect(bus); osc('sine', hz(m) * k, t, env(g, t, 0.002, v * a * 0.8, dd), g); } },
  pluck(m, t, d, v, bus) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.setValueAtTime(3200, t); f.frequency.exponentialRampToValueAtTime(500, t + 0.3); f.connect(g); g.connect(bus); g.connect(echo); const e = env(g, t, 0.004, v * 0.45, 0.45); osc('triangle', hz(m), t, e, f); osc('sawtooth', hz(m), t, e, f, 6); },
  whistle(m, t, d, v, bus) { const g = ctx.createGain(); g.connect(bus); g.connect(echo); const e = env(g, t, 0.05, v * 0.4, d * 0.9, 0.6, 0.08); const o = osc('sine', hz(m), t, e, g); const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = 5.6; lg.gain.value = hz(m) * 0.012; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(e); },
  accordion(m, t, d, v, bus) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 2400; f.connect(g); g.connect(bus); const e = env(g, t, 0.03, v * 0.22, d, 0.7, 0.06); osc('sawtooth', hz(m), t, e, f, -7); osc('sawtooth', hz(m), t, e, f, 8); osc('square', hz(m + 12), t, e, f); },
  steel(m, t, d, v, bus) { for (const [k, a, dd] of [[1, 1, 0.5], [2.01, 0.6, 0.35], [4.1, 0.15, 0.12]]) { const g = ctx.createGain(); g.connect(bus); g.connect(echo); osc('sine', hz(m) * k, t, env(g, t, 0.004, v * a * 0.42, dd), g); } },
  epiano(m, t, d, v, bus) { const g = ctx.createGain(); g.connect(bus); g.connect(echo); const e = env(g, t, 0.006, v * 0.42, Math.max(0.5, d * 1.2), 0.15, 0.1); const o = osc('sine', hz(m), t, e, g); const mo = ctx.createOscillator(), mg = ctx.createGain(); mo.frequency.value = hz(m) * 2; mg.gain.setValueAtTime(hz(m) * 1.3, t); mg.gain.exponentialRampToValueAtTime(1, t + 0.5); mo.connect(mg); mg.connect(o.frequency); mo.start(t); mo.stop(e); },
  saw(m, t, d, v, bus) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = 5; f.frequency.setValueAtTime(4200, t); f.frequency.exponentialRampToValueAtTime(900, t + d); f.connect(g); g.connect(bus); g.connect(echo); const e = env(g, t, 0.005, v * 0.22, d, 0.3, 0.05); osc('sawtooth', hz(m), t, e, f, -9); osc('sawtooth', hz(m), t, e, f, 9); },
  strings(m, t, d, v, bus) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 1500; f.connect(g); g.connect(bus); const e = env(g, t, 0.18, v * 0.13, d, 0.8, 0.3); osc('sawtooth', hz(m), t, e, f, -11); osc('sawtooth', hz(m), t, e, f, 11); },
  bass(m, t, d, v, bus) { const g = ctx.createGain(); g.connect(bus); const e = env(g, t, 0.006, v * 0.55, d * 0.9, 0.3, 0.04); osc('triangle', hz(m), t, e, g); osc('sine', hz(m), t, e, g); },
  synthbass(m, t, d, v, bus) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = 7; f.frequency.setValueAtTime(1300, t); f.frequency.exponentialRampToValueAtTime(220, t + 0.18); f.connect(g); g.connect(bus); osc('sawtooth', hz(m), t, env(g, t, 0.004, v * 0.45, d * 0.8, 0.3, 0.03), f); },
  tuba(m, t, d, v, bus) { const g = ctx.createGain(), f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 520; f.connect(g); g.connect(bus); const e = env(g, t, 0.025, v * 0.6, d * 0.7, 0.4, 0.05); osc('sawtooth', hz(m), t, e, f); osc('triangle', hz(m), t, e, f); },
};
const DRUM = {
  k(t, v, b) { const g = ctx.createGain(); g.connect(b); const o = osc('sine', 130, t, env(g, t, 0.002, v * 0.9, 0.2), g); o.frequency.exponentialRampToValueAtTime(42, t + 0.12); },
  s(t, v, b) { noise(t, 0.13, 'bandpass', 1900, 0.7, v * 0.5, b); const g = ctx.createGain(); g.connect(b); osc('triangle', 190, t, env(g, t, 0.002, v * 0.3, 0.07), g); },
  h(t, v, b) { noise(t, 0.035, 'highpass', 8000, 0.7, v * 0.22, b); },
  o(t, v, b) { noise(t, 0.2, 'highpass', 7000, 0.7, v * 0.2, b); },
  c(t, v, b) { for (const d of [0, 0.012, 0.026]) noise(t + d, 0.07, 'bandpass', 1300, 1.2, v * 0.3, b); },
  w(t, v, b) { const g = ctx.createGain(); g.connect(b); osc('sine', 900, t, env(g, t, 0.001, v * 0.35, 0.04), g); },
  b(t, v, b) { noise(t, 0.16, 'bandpass', 5200, 0.6, v * 0.13, b); },
};

// --- music ------------------------------------------------------------------------
// A style is a recipe; the seed (the level) picks key, chords and melody, so
// every level has its own tune while a scene keeps its character.
const MAJ = [0, 2, 4, 5, 7, 9, 11], DOR = [0, 2, 3, 5, 7, 9, 10], MIN = [0, 2, 3, 5, 7, 8, 10];
const STYLES = {
  title: { bpm: 116, scale: MAJ, lead: 'marimba', chord: 'pluck', bass: 'tuba', prog: [[0, 3, 4, 0], [0, 5, 3, 4]], drums: ['k...h...s...h...', 'k..kh...s...h.h.'], oct: 72, swing: 0.12, dens: 0.62 },
  kindergarten: { bpm: 108, scale: MAJ, lead: 'musicbox', chord: 'marimba', bass: 'tuba', prog: [[0, 3, 4, 0], [0, 4, 0, 4], [0, 5, 3, 4]], drums: ['k.......w.......', 'k...w...k...w.w.'], oct: 79, swing: 0.1, dens: 0.55 },
  garden: { bpm: 96, scale: MAJ, lead: 'whistle', chord: 'pluck', bass: 'bass', prog: [[0, 5, 3, 4], [0, 2, 3, 4], [3, 0, 4, 0]], drums: ['k...h...w...h...', '....h.......h.h.'], oct: 74, swing: 0.16, dens: 0.42 },
  livingroom: { bpm: 84, scale: DOR, lead: 'epiano', chord: 'epiano', bass: 'bass', prog: [[0, 3, 0, 4], [1, 4, 0, 0], [0, 5, 1, 4]], drums: ['k..b..b.s..b..b.', 'b..b..b.b..b..bb'], oct: 72, swing: 0.24, dens: 0.4, sev: true },
  cafe: { bpm: 126, scale: MIN, lead: 'accordion', chord: 'pluck', bass: 'bass', prog: [[0, 3, 4, 0], [0, 5, 3, 4], [0, 4, 0, 4]], drums: ['k...b...b...', 'k...b...b.b.'], oct: 72, swing: 0, dens: 0.5, three: true },
  beach: { bpm: 104, scale: MAJ, lead: 'steel', chord: 'pluck', bass: 'bass', prog: [[0, 3, 4, 3], [0, 4, 3, 4], [0, 5, 3, 4]], drums: ['k..ch.k.c..kh...', 'k..kh.w.k.w.h.w.'], oct: 74, swing: 0.06, dens: 0.55, off: true },
  club: { bpm: 122, scale: MIN, lead: 'saw', chord: 'strings', bass: 'synthbass', prog: [[0, 5, 2, 6], [0, 3, 5, 4], [0, 0, 5, 6]], drums: ['k.o.k.o.k.o.k.o.', 'k.o.c.o.k.oks.oh'], oct: 72, swing: 0, dens: 0.6, four: true },
  lounge: { bpm: 76, scale: DOR, lead: 'epiano', chord: 'strings', bass: 'bass', prog: [[1, 4, 0, 5], [0, 3, 1, 4], [0, 5, 1, 4]], drums: ['b..b..b.b..b..b.', 'k..b..b.w..b..bk'], oct: 70, swing: 0.26, dens: 0.34, sev: true },
};

function rng(seed) { let a = (seed * 2654435761) >>> 0 || 1; return () => { a ^= a << 13; a ^= a >>> 17; a ^= a << 5; a >>>= 0; return a / 4294967296; }; }

function compose(style, seed) {
  const s = STYLES[style] || STYLES.title, r = rng(seed + 7 * style.length + style.charCodeAt(0) * 131);
  const steps = s.three ? 12 : 16, key = [0, 2, 3, 5, 7, -2, -3][Math.floor(r() * 7)];
  const deg = (d, base) => base + key + s.scale[((d % 7) + 7) % 7] + 12 * Math.floor(d / 7);
  const parts = [0, 1].map(() => {
    const prog = s.prog[Math.floor(r() * s.prog.length)];
    // a two bar motif, repeated with small changes: that is what makes a tune
    const rhythm = [...Array(steps * 2)].map((_, i) => r() < s.dens * (i % 4 === 0 ? 1.4 : i % 2 === 0 ? 0.85 : 0.22));
    rhythm[0] = true;
    const shape = []; let p = Math.floor(r() * 3) * 2;
    for (let i = 0; i < steps * 2; i++) { p += [-2, -1, -1, 0, 1, 1, 2, 4, -4][Math.floor(r() * 9)]; if (p > 8) p -= 5; if (p < -3) p += 5; shape.push(p); }
    const melody = [];
    for (let bar = 0; bar < 4; bar++) for (let i = 0; i < steps; i++) {
      const k = (bar % 2) * steps + i;
      if (!rhythm[k] || (bar === 3 && i > steps * 0.6)) continue;
      let d = shape[k];
      if (i % 4 === 0) { const c = prog[bar], opts = [c, c + 2, c + 4, c + 7, c - 3]; d = opts.reduce((a, b) => (Math.abs(b - d) < Math.abs(a - d) ? b : a)); }
      let len = 1; while (len < 6 && !rhythm[(k + len) % (steps * 2)]) len++;
      melody.push([bar * steps + i, deg(d, s.oct), len]);
    }
    return { prog, melody };
  });
  return { s, steps, parts, deg, len: (60 / s.bpm / 4) * (1 + (r() - 0.5) * 0.08), form: [0, 0, 1, 0] };
}

function step(song, n, t) {
  const { s, steps, parts, deg } = song, bus = song.out;
  const total = steps * 4, form = Math.floor(n / total), part = parts[song.form[form % 4]], pos = n % total;
  const bar = Math.floor(pos / steps), i = pos % steps, c = part.prog[bar], d = song.len;
  if (i % 2 === 1) t += d * s.swing;
  const drums = s.drums[form % 2 && bar === 3 ? 1 : bar % 2 === 1 && s.drums.length > 1 && form % 4 > 1 ? 1 : 0], hit = drums[i % drums.length];
  if (form > 0 && DRUM[hit]) DRUM[hit](t, 0.55, bus);
  const beat = i % 4 === 0;
  if (s.four) { if (i % 2 === 0) INSTR[s.bass](deg(c, 36) + (i % 4 === 2 ? 12 : 0), t, d * 1.7, 0.6, bus); }
  else if (s.three ? i === 0 : i === 0 || i === 8 || (i === 14 && form % 2)) INSTR[s.bass](deg(i === 8 ? c + 4 : c, 38), t, d * 5, 0.75, bus);
  if (s.chord === 'strings' ? i === 0 : s.three ? i === 4 || i === 8 : s.off ? i % 8 === 6 || i % 8 === 2 : beat && i % 8 === 4) {
    const v = s.chord === 'strings' ? 0.8 : 0.3, len = s.chord === 'strings' ? d * steps * 0.95 : d * 2;
    for (const k of s.sev ? [0, 2, 4, 6] : [0, 2, 4]) INSTR[s.chord](deg(c + k, 55), t, len, v, bus);
  }
  if (form % 4 !== 3 || bar % 2 === 0) for (const [at, m, len] of part.melody) if (at === pos) INSTR[s.lead](m, t + Math.random() * 0.006, len * d, 0.42, bus);
}

export function music(scene, seed = 1) {
  want = scene ? { scene, seed } : null;
  if (!ctx || (playing && scene && playing.scene === scene && playing.seed === seed)) return;
  if (playing) { const g = playing.out; g.gain.setTargetAtTime(0, ctx.currentTime, 0.25); setTimeout(() => g.disconnect(), 1800); clearInterval(timer); playing = null; }
  if (!scene) return;
  const song = compose(scene, seed);
  song.out = ctx.createGain(); song.out.gain.value = 0.0001; song.out.gain.setTargetAtTime(0.8, ctx.currentTime, 0.4); song.out.connect(musicBus);
  playing = { ...song, scene, seed };
  let n = 0, next = ctx.currentTime + 0.15;
  timer = setInterval(() => {
    if (ctx.state !== 'running') return;
    if (next < ctx.currentTime - 0.3) next = ctx.currentTime + 0.05;
    while (next < ctx.currentTime + 0.35) { step(playing, n++, next); next += playing.len; }
  }, 90);
}
export function duck(on) { if (playing) playing.out.gain.setTargetAtTime(on ? 0.25 : 0.8, ctx.currentTime, 0.2); }

// --- effects -----------------------------------------------------------------------
const tone = (type, a, b, d, v, t = ctx.currentTime, bus = sfxBus) => { const g = ctx.createGain(); g.connect(bus); const o = osc(type, a, t, env(g, t, 0.004, v, d), g); if (b) o.frequency.exponentialRampToValueAtTime(b, t + d); };
const FX = {
  move: () => tone('sine', 520, 600, 0.04, 0.12),
  click: () => { tone('triangle', 700, 1100, 0.06, 0.3); },
  back: () => { tone('triangle', 800, 420, 0.09, 0.3); },
  flip: () => { const t = ctx.currentTime; noise(t, 0.09, 'bandpass', 900, 0.8, 0.5, sfxBus, 3800); tone('sine', 330 + Math.random() * 60, 640, 0.09, 0.2, t + 0.03); },
  hide: () => { const t = ctx.currentTime; noise(t, 0.09, 'bandpass', 3000, 0.8, 0.35, sfxBus, 700); },
  deal: () => { const t = ctx.currentTime; for (let i = 0; i < 9; i++) noise(t + i * 0.055, 0.045, 'bandpass', 1500 + i * 150, 1, 0.3, sfxBus, 2600); },
  match: (n = 1) => { const t = ctx.currentTime, b = 72 + Math.min(n - 1, 7) * 2; [0, 4, 7, 12].forEach((k, i) => INSTR.musicbox(b + k, t + i * 0.07, 0.3, 0.7, sfxBus)); },
  miss: () => { const t = ctx.currentTime; [[62, 0], [61, 0.17]].forEach(([m, d]) => INSTR.tuba(m - 12, t + d, 0.3, 0.7, sfxBus)); },
  forgot: () => { const t = ctx.currentTime; [66, 65, 64].forEach((m, i) => INSTR.tuba(m - 12, t + i * 0.19, 0.2, 0.7, sfxBus)); const g = ctx.createGain(); g.connect(sfxBus); const o = osc('sawtooth', hz(51), t + 0.57, env(g, t + 0.57, 0.02, 0.14, 0.6, 0.4), g); o.frequency.linearRampToValueAtTime(hz(48), t + 1.2); },
  swap: () => { const t = ctx.currentTime; tone('sine', 300, 900, 0.18, 0.28, t); tone('sine', 900, 300, 0.18, 0.28, t + 0.16); },
  hint: () => { const t = ctx.currentTime; [84, 88, 91].forEach((m, i) => INSTR.musicbox(m, t + i * 0.09, 0.3, 0.45, sfxBus)); },
  action: () => { const t = ctx.currentTime; for (let i = 0; i < 6; i++) tone('square', 300 + i * 110, 340 + i * 130, 0.05, 0.1, t + i * 0.045); },
  boing: () => { const t = ctx.currentTime, g = ctx.createGain(); g.connect(sfxBus); const o = osc('triangle', 190, t, env(g, t, 0.005, 0.45, 0.45), g); for (let i = 0; i < 8; i++) o.frequency.linearRampToValueAtTime(190 + (i % 2 ? 150 : -40) * (1 - i / 8), t + 0.05 * (i + 1)); },
  turn: () => { const t = ctx.currentTime; INSTR.marimba(76, t, 0.2, 0.4, sfxBus); INSTR.marimba(81, t + 0.09, 0.2, 0.4, sfxBus); },
  tick: () => tone('square', 1150, 0, 0.02, 0.08),
  star: (n = 1) => { const t = ctx.currentTime; [0, 4, 7].forEach((k, i) => INSTR.steel(74 + n * 2 + k, t + i * 0.05, 0.4, 0.6, sfxBus)); },
  win: () => { const t = ctx.currentTime; [[72, 0], [72, 0.14], [72, 0.28], [76, 0.42], [74, 0.62], [76, 0.76], [79, 0.96]].forEach(([m, d]) => { INSTR.saw(m, t + d, 0.28, 0.75, sfxBus); INSTR.saw(m - 5, t + d, 0.28, 0.5, sfxBus); }); noise(t + 0.96, 0.9, 'highpass', 6000, 0.6, 0.2, sfxBus); },
  lose: () => { const t = ctx.currentTime; [67, 65, 63, 60].forEach((m, i) => INSTR.tuba(m - 12, t + i * 0.28, 0.4, 0.8, sfxBus)); },
  emote: () => { tone('sine', 500, 1300, 0.12, 0.3); },
  confetti: () => { const t = ctx.currentTime; noise(t, 0.12, 'bandpass', 700, 0.6, 0.9, sfxBus, 200); noise(t + 0.05, 0.7, 'highpass', 5000, 0.5, 0.2, sfxBus); },
};
export function sfx(name, arg) { if (ctx && ctx.state === 'running' && settings.sfx > 0) try { FX[name]?.(arg); } catch { /* never let a sound stop the game */ } }

// --- voices: a syllable per few letters, in each character's own register -----------
const VOICE = { goldie: [420, 'sine', 9, 1.5], gnorman: [130, 'sawtooth', 7, 1], karin: [330, 'triangle', 9, 1.25], gunvor: [250, 'square', 8, 1.15], dennis: [95, 'sawtooth', 4, 0.8], ella: [190, 'sawtooth', 8, 0.9], all: [300, 'triangle', 9, 1.2] };
export function speak(who, text) {
  if (!ctx || ctx.state !== 'running' || settings.voices <= 0 || !VOICE[who]) return 0;
  const [f0, type, rate, form] = VOICE[who], n = Math.min(14, Math.max(3, Math.round(text.length / 4))), d = 1 / rate;
  let t = ctx.currentTime + 0.03;
  for (let i = 0; i < n; i++) {
    const c = text.charCodeAt((i * 4) % text.length) || 0, g = ctx.createGain(), f1 = ctx.createBiquadFilter(), f2 = ctx.createBiquadFilter();
    const up = i === n - 1 && text.includes('?') ? 1.4 : i === n - 1 ? 0.82 : 1, f = f0 * (0.9 + ((c * 7) % 11) / 45) * up;
    f1.type = f2.type = 'bandpass'; f1.Q.value = 5; f2.Q.value = 7;
    f1.frequency.setValueAtTime([700, 420, 330, 550, 820][c % 5] * form, t); f1.frequency.linearRampToValueAtTime([500, 640, 380, 760, 450][(c >> 2) % 5] * form, t + d * 0.7);
    f2.frequency.value = [1200, 2100, 900, 1700, 2400][(c >> 1) % 5] * form;
    const e = env(g, t, 0.015, type === 'sine' ? 0.5 : 0.75, d * 0.62, 0.3, 0.03);
    const o = osc(type, f, t, e, f1); o.connect(f2); if (type === 'sine') o.connect(g); f1.connect(g); f2.connect(g); g.connect(voiceBus);
    if (who === 'goldie' && i % 3 === 0) tone('sine', 500, 1500, 0.06, 0.18, t, voiceBus);
    t += d * (0.85 + ((c * 3) % 5) / 14);
  }
  return n * d;
}
