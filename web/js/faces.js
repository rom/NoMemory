// What is painted on the cards: backs, words, action cards and particles.
import { settings } from './store.js';
import { text, t } from './i18n.js';

export const catalog = { cards: new Map(), decks: new Map() };
export function setCatalog(meta) {
  meta.cards.forEach((c) => catalog.cards.set(c.id, c));
  meta.decks.forEach((d) => catalog.decks.set(d.id, d));
}
export const picURL = (id) => `assets/cards/${id}.webp`;
export const cardName = (id) => text(catalog.cards.get(id)?.name);
export const deckOf = (id) => catalog.decks.get(catalog.cards.get(id)?.deck) || { light: '#fff', dark: '#888' };

const images = new Map();
export function image(url) {
  if (!images.has(url)) {
    const im = new Image();
    im.decoding = 'async'; im.src = url;
    images.set(url, im.decode().then(() => im, () => im));
  }
  return images.get(url);
}

export const ACCENT = { candy: '#ff4f81', night: '#8b6cff', forest: '#3f9b5c', mono: '#5b7083', contrast: '#ffd400' };
export const accent = () => settings.accent || ACCENT[settings.theme] || ACCENT.candy;
export const BACKS = ['swirl', 'question', 'stripes', 'dots', 'star', 'dala'];

const shade = (hex, k) => {
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map((v) => Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k)));
  return `rgb(${c.join()})`;
};

function star(g, x, y, r, n = 5, inner = 0.45, rot = -Math.PI / 2) {
  g.beginPath();
  for (let i = 0; i < n * 2; i++) { const a = rot + (i * Math.PI) / n, q = i % 2 ? r * inner : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
  g.closePath();
}

const backs = new Map();
export function backCanvas(style = settings.back, color = settings.backColor || accent(), S = 384) {
  const key = style + color + S;
  if (backs.has(key)) return backs.get(key);
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'), m = S / 2, light = shade(color, 0.32), dark = shade(color, -0.28);
  const bg = g.createRadialGradient(m, m * 0.8, 0, m, m, S * 0.75);
  bg.addColorStop(0, shade(color, 0.16)); bg.addColorStop(1, dark);
  g.fillStyle = bg; g.fillRect(0, 0, S, S);
  g.save();
  if (style === 'swirl') {
    g.translate(m, m); g.fillStyle = light; g.globalAlpha = 0.75;
    for (let k = 0; k < 9; k++) { g.rotate((Math.PI * 2) / 9); g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(S * 0.2, -S * 0.12, S * 0.45, -S * 0.02, S * 0.78, S * 0.42); g.bezierCurveTo(S * 0.5, S * 0.12, S * 0.24, 0.02 * S, 0, 0); g.fill(); }
  } else if (style === 'question') {
    g.font = `700 ${S * 0.24}px Fredoka, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) { g.save(); g.translate((x + (y % 2) / 2) * S * 0.25, (y + 0.2) * S * 0.235); g.rotate(((x * 7 + y * 5) % 5 - 2) * 0.22); g.fillStyle = (x + y) % 3 ? shade(color, 0.12) : light; g.fillText('?', 0, 0); g.restore(); }
  } else if (style === 'stripes') {
    g.translate(m, m); g.rotate(Math.PI / 4); g.fillStyle = light; g.globalAlpha = 0.7;
    for (let k = -8; k < 8; k++) g.fillRect(k * S * 0.13, -S, S * 0.055, S * 2);
  } else if (style === 'dots') {
    g.fillStyle = light; g.globalAlpha = 0.85;
    for (let y = 0; y < 9; y++) for (let x = 0; x < 9; x++) { g.beginPath(); g.arc((x + (y % 2) / 2) * S * 0.125, y * S * 0.125, S * 0.03, 0, 7); g.fill(); }
  } else if (style === 'star') {
    for (let k = 6; k > 0; k--) { g.fillStyle = k % 2 ? color : light; g.globalAlpha = 0.9; star(g, m, m, S * 0.13 * k); g.fill(); }
  } else { // folk art
    g.translate(m, m);
    for (let k = 0; k < 8; k++) {
      g.save(); g.rotate((k * Math.PI) / 4);
      for (const [w, h, d, col] of [[0.1, 0.17, 0.27, '#fff3dc'], [0.06, 0.11, 0.27, '#ffc43d'], [0.045, 0.08, 0.13, '#8fd3c4']]) { g.fillStyle = col; g.beginPath(); g.moveTo(0, -S * (d - h)); g.quadraticCurveTo(S * w, -S * d, 0, -S * (d + h)); g.quadraticCurveTo(-S * w, -S * d, 0, -S * (d - h)); g.fill(); }
      g.rotate(Math.PI / 8); g.strokeStyle = '#8fd3c4'; g.lineWidth = S * 0.014; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, -S * 0.2); g.quadraticCurveTo(S * 0.07, -S * 0.36, 0, -S * 0.44); g.stroke();
      g.fillStyle = '#ffc43d'; g.beginPath(); g.arc(0, -S * 0.46, S * 0.024, 0, 7); g.fill(); g.restore();
    }
    g.fillStyle = '#fff3dc'; g.beginPath(); g.arc(0, 0, S * 0.055, 0, 7); g.fill();
  }
  g.restore();
  if (style !== 'question' && style !== 'dala') {
    g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = S * 0.05; g.fillStyle = '#fff'; g.beginPath(); g.arc(m, m, S * 0.17, 0, 7); g.fill(); g.shadowColor = 'transparent';
    g.fillStyle = dark; g.font = `700 ${S * 0.26}px Fredoka, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('?', m, m + S * 0.015);
  }
  g.strokeStyle = '#fff'; g.lineWidth = S * 0.05; g.strokeRect(0, 0, S, S);
  backs.set(key, c);
  return c;
}
const urls = new Map();
export function backURL(...a) { const c = backCanvas(...a); if (!urls.has(c)) urls.set(c, c.toDataURL('image/webp', 0.9)); return urls.get(c); }

const ACT = { bonus: ['#ffb400', '#ff7a00'], peek: ['#36c5f0', '#1261c4'], swap: ['#a66bff', '#5b21c9'], steal: ['#4d5a78', '#1d2338'], skip: ['#7d95ff', '#3445a8'], again: ['#4fd67a', '#0f8a43'] };
const DRAW = {
  bonus(g) { g.fillStyle = '#fff6c8'; star(g, 0, 0, 100); g.fill(); g.fillStyle = '#ffcf33'; star(g, 0, 0, 72); g.fill(); },
  peek(g) { g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-105, 0); g.quadraticCurveTo(0, -105, 105, 0); g.quadraticCurveTo(0, 105, -105, 0); g.fill(); g.fillStyle = '#1b76d1'; g.beginPath(); g.arc(8, 0, 44, 0, 7); g.fill(); g.fillStyle = '#0b1a33'; g.beginPath(); g.arc(8, 0, 22, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(-5, -15, 12, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 9; g.lineCap = 'round'; for (const a of [-0.7, -0.35, 0, 0.35, 0.7]) { g.beginPath(); g.moveTo(Math.sin(a) * 82, -Math.cos(a) * 74); g.lineTo(Math.sin(a) * 108, -Math.cos(a) * 100); g.stroke(); } },
  swap(g) { g.strokeStyle = g.fillStyle = '#fff'; g.lineWidth = 22; g.lineCap = 'round'; for (const s of [1, -1]) { g.save(); g.scale(s, s); g.beginPath(); g.arc(0, 0, 72, Math.PI * 1.08, Math.PI * 1.78); g.stroke(); g.rotate(-0.55); g.beginPath(); g.moveTo(112, 6); g.lineTo(38, 2); g.lineTo(78, 62); g.fill(); g.restore(); } },
  steal(g) { g.fillStyle = '#ffd9b8'; g.beginPath(); g.arc(0, 12, 82, 0, 7); g.fill(); g.fillStyle = '#12141f'; g.beginPath(); g.ellipse(0, 0, 88, 32, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(0, -52, 70, 44, 0, Math.PI, 0); g.fill(); g.fillRect(-92, -58, 184, 14); g.fillStyle = '#fff'; for (const x of [-32, 32]) { g.beginPath(); g.arc(x, 0, 19, 0, 7); g.fill(); } g.fillStyle = '#12141f'; for (const x of [-24, 40]) { g.beginPath(); g.arc(x, 2, 9, 0, 7); g.fill(); } g.strokeStyle = '#7a2f1c'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.arc(10, 38, 26, 0.3, 2.2); g.stroke(); },
  skip(g) { g.fillStyle = '#ffeaa0'; g.beginPath(); g.arc(-18, 14, 74, 0, 7); g.fill(); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#5a6fdc'; g.beginPath(); g.arc(18, -12, 62, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '700 62px Fredoka, sans-serif'; g.fillText('z', 16, 22); g.font = '700 82px Fredoka, sans-serif'; g.fillText('Z', 58, -34); },
  again(g) { for (let k = 0; k < 4; k++) { g.save(); g.rotate((k * Math.PI) / 2 + Math.PI / 4); g.fillStyle = '#eafff0'; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-78, -38, -52, -112, 0, -78); g.bezierCurveTo(52, -112, 78, -38, 0, 0); g.fill(); g.strokeStyle = '#58c67d'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, -12); g.lineTo(0, -62); g.stroke(); g.restore(); } g.strokeStyle = '#eafff0'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 8); g.quadraticCurveTo(10, 70, 44, 104); g.stroke(); },
};

function lines(g, s, max) {
  const out = []; let cur = '';
  for (const w of s.split(' ')) { const n = cur ? cur + ' ' + w : w; if (cur && g.measureText(n).width > max) { out.push(cur); cur = w; } else cur = n; }
  out.push(cur); return out;
}

/** Paints a face; pictures are loaded first. Resolves to a canvas. */
export async function faceCanvas(f, S = 512, names = settings.names) {
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'); g.scale(S / 512, S / 512); g.textAlign = 'center'; g.textBaseline = 'middle';
  if (f.action) {
    const [a, b] = ACT[f.action], bg = g.createRadialGradient(256, 200, 20, 256, 256, 380);
    bg.addColorStop(0, a); bg.addColorStop(1, b); g.fillStyle = bg; g.fillRect(0, 0, 512, 512);
    g.save(); g.translate(256, 226); g.globalAlpha = 0.13; g.fillStyle = '#fff'; for (let k = 0; k < 12; k++) { g.rotate(Math.PI / 6); g.beginPath(); g.moveTo(0, 0); g.lineTo(-52, -520); g.lineTo(52, -520); g.fill(); } g.restore();
    g.save(); g.translate(256, 214); g.scale(1.35, 1.35); g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 22; g.shadowOffsetY = 8; DRAW[f.action](g); g.restore();
    g.fillStyle = '#fff'; g.font = '700 66px Fredoka, sans-serif'; g.shadowColor = 'rgba(0,0,0,.4)'; g.shadowBlur = 10; g.fillText(t('act_' + f.action), 256, 436, 470); g.shadowColor = 'transparent';
  } else if (f.word) {
    const d = deckOf(f.pic); g.fillStyle = '#fffdf6'; g.fillRect(0, 0, 512, 512); g.strokeStyle = d.dark; g.lineWidth = 34; g.strokeRect(0, 0, 512, 512); g.fillStyle = d.dark; g.globalAlpha = 0.25; for (const [x, y] of [[62, 62], [450, 62], [62, 450], [450, 450]]) { star(g, x, y, 22, 4, 0.35); g.fill(); } g.globalAlpha = 1;
    const s = cardName(f.pic); let size = 92, ls;
    do { size -= 4; g.font = `600 ${size}px Fredoka, sans-serif`; ls = lines(g, s, 420); } while (size > 34 && (ls.length * size * 1.12 > 380 || ls.some((l) => g.measureText(l).width > 430)));
    g.fillStyle = '#2b2440'; ls.forEach((l, i) => g.fillText(l, 256, 262 + (i - (ls.length - 1) / 2) * size * 1.12));
  } else {
    const im = await image(picURL(f.pic));
    if (im.naturalWidth) { if (f.tint) { g.save(); g.translate(512, 0); g.scale(-1, 1); g.drawImage(im, 0, 0, 512, 512); g.restore(); hue(g, S, 150); } else g.drawImage(im, 0, 0, 512, 512); }
    if (names) {
      const s = cardName(f.pic); let size = 50; do { size -= 2; g.font = `600 ${size}px Fredoka, sans-serif`; } while (size > 20 && g.measureText(s).width > 470);
      const gr = g.createLinearGradient(0, 385, 0, 512); gr.addColorStop(0, 'rgba(20,12,40,0)'); gr.addColorStop(1, 'rgba(20,12,40,.62)'); g.fillStyle = gr; g.fillRect(0, 385, 512, 127);
      g.fillStyle = '#fff'; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 6; g.fillText(s, 256, 468, 490); g.shadowColor = 'transparent';
    }
  }
  return c;
}

/** Turns all hues, for the evil twins (canvas filters are not everywhere). */
function hue(g, S, deg) {
  const d = g.getImageData(0, 0, S, S), p = d.data, a = (deg * Math.PI) / 180, co = Math.cos(a), si = Math.sin(a);
  const m = [0.213 + co * 0.787 - si * 0.213, 0.715 - co * 0.715 - si * 0.715, 0.072 - co * 0.072 + si * 0.928, 0.213 - co * 0.213 + si * 0.143, 0.715 + co * 0.285 + si * 0.14, 0.072 - co * 0.072 - si * 0.283, 0.213 - co * 0.213 - si * 0.787, 0.715 - co * 0.715 + si * 0.715, 0.072 + co * 0.928 + si * 0.072];
  for (let i = 0; i < p.length; i += 4) { const r = p[i], q = p[i + 1], b = p[i + 2]; p[i] = m[0] * r + m[1] * q + m[2] * b; p[i + 1] = m[3] * r + m[4] * q + m[5] * b; p[i + 2] = m[6] * r + m[7] * q + m[8] * b; }
  g.putImageData(d, 0, 0);
}

/** Columns and rows for n cards that make the cards as large as possible in w × h. */
export function gridFor(n, w, h, gap = 0.1) {
  let best = null;
  for (let c = 1; c <= n; c++) {
    const r = Math.ceil(n / c), s = Math.min(w / (c + (c - 1) * gap), h / (r + (r - 1) * gap)), hole = r * c - n;
    const v = s * (1 - 0.02 * hole);
    if (!best || v > best.v) best = { c, r, s, v };
  }
  return best;
}
/** The place of card i in a grid: column (centred last row) and row. */
export function spot(i, n, g) {
  const row = Math.floor(i / g.c), inRow = row === g.r - 1 ? n - row * g.c : g.c;
  return { x: (i % g.c) + (g.c - inRow) / 2, y: row };
}

// --- particles over the page ---------------------------------------------------
let canvas, ctx, bits = [], raf = 0, last = 0;
export function burst(x, y, { n = 26, colors = ['#ff4f81', '#ffd23f', '#3bceac', '#4ea8ff', '#fff'], speed = 420, shape = 'mix', up = 0.35, life = 1.1, size = 9 } = {}) {
  if (settings.motion === 'less') n = Math.min(n, 6);
  if (!canvas) { canvas = document.createElement('canvas'); canvas.className = 'fx'; document.body.append(canvas); ctx = canvas.getContext('2d'); }
  const k = innerHeight / 900 + 0.35;
  for (let i = 0; i < n; i++) {
    const a = Math.random() * Math.PI * 2, v = speed * k * (0.3 + Math.random() * 0.9);
    bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - speed * up * k, r: Math.random() * 7, vr: (Math.random() - 0.5) * 12, s: size * k * (0.5 + Math.random()), c: colors[i % colors.length], t: 0, l: life * (0.6 + Math.random() * 0.7), k: shape === 'mix' ? i % 3 : shape === 'star' ? 2 : 0 });
  }
  if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); }
}
export function confetti() { for (let i = 0; i < 6; i++) setTimeout(() => burst(innerWidth * (0.1 + 0.16 * i), innerHeight * (0.25 + 0.2 * Math.random()), { n: 40, life: 2.4, speed: 520 }), i * 130); }
function tick(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  if (canvas.width !== innerWidth || canvas.height !== innerHeight) { canvas.width = innerWidth; canvas.height = innerHeight; } else ctx.clearRect(0, 0, canvas.width, canvas.height);
  bits = bits.filter((b) => (b.t += dt) < b.l);
  for (const b of bits) {
    b.vy += 900 * dt; b.vx *= 1 - 1.2 * dt; b.vy *= 1 - 1.2 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.r += b.vr * dt;
    ctx.save(); ctx.translate(b.x, b.y); ctx.rotate(b.r); ctx.globalAlpha = Math.min(1, (b.l - b.t) * 3); ctx.fillStyle = b.c;
    if (b.k === 0) ctx.fillRect(-b.s / 2, -b.s / 4, b.s, b.s / 2 * (0.4 + Math.abs(Math.cos(b.r * 2)))); else if (b.k === 1) { ctx.beginPath(); ctx.arc(0, 0, b.s / 2.4, 0, 7); ctx.fill(); } else { star(ctx, 0, 0, b.s * 0.8); ctx.fill(); }
    ctx.restore();
  }
  if (bits.length) raf = requestAnimationFrame(tick); else { raf = 0; ctx.clearRect(0, 0, canvas.width, canvas.height); }
}
