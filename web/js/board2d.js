// The flat board: DOM cards turned with CSS. board3d.js has the same interface.
import { faceCanvas, backURL, gridFor, spot, burst, cardName, picURL, deckOf } from './faces.js';
import { calm } from './store.js';
import { t } from './i18n.js';

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export class Board2D {
  constructor(host, { onPick, onFocus, chip }) {
    this.host = host; this.onPick = onPick; this.chip = chip; this.cards = [];
    this.el = document.createElement('div'); this.el.className = 'board2d'; this.el.setAttribute('role', 'grid'); host.append(this.el);
    this.el.addEventListener('pointerdown', (e) => { const c = e.target.closest('.card'); if (c && e.button === 0) { onFocus(+c.dataset.i, true); this.onPick(+c.dataset.i); } });
    this.el.addEventListener('click', (e) => { if (e.detail === 0) { const c = e.target.closest('.card'); if (c) this.onPick(+c.dataset.i); } }); // screen readers
    this.ro = new ResizeObserver(() => this.layout()); this.ro.observe(host);
  }

  deal(n) {
    this.n = n; this.el.replaceChildren(); this.back = backURL();
    this.cards = [...Array(n)].map((_, i) => {
      const el = document.createElement('div'); el.className = 'card'; el.dataset.i = i; el.setAttribute('role', 'gridcell');
      el.innerHTML = '<div class="lift"><div class="inner"><div class="side back"></div><div class="side front"></div></div></div>';
      el.querySelector('.back').style.backgroundImage = `url(${this.back})`;
      el.style.setProperty('--d', `${calm() ? 0 : i * Math.min(35, 900 / n)}ms`); el.classList.add('dealt');
      this.el.append(el);
      const c = { el, front: el.querySelector('.front'), s: 0 }; this.label(c, i); return c;
    });
    this.layout();
  }

  label(c, i, f) { c.el.setAttribute('aria-label', `${t('card', { n: i + 1 })}: ${c.s === 2 ? t('taken') : c.s === 1 && f ? (f.action ? t('act_' + f.action) : cardName(f.pic)) : t('facedown')}`); }

  layout() {
    if (!this.n) return;
    const w = this.host.clientWidth, h = this.host.clientHeight;
    if (!w || !h) return;
    const gap = 0.09, g = (this.grid = gridFor(this.n, w, h, gap));
    g.s = Math.min(g.s, 260 + innerHeight * 0.04);
    const p = g.s * (1 + gap), ox = (w - (g.c * p - g.s * gap)) / 2, oy = (h - (g.r * p - g.s * gap)) / 2;
    this.cards.forEach((c, i) => { const q = spot(i, this.n, g); c.x = ox + q.x * p; c.y = oy + q.y * p; c.el.style.left = c.x + 'px'; c.el.style.top = c.y + 'px'; c.el.style.width = c.el.style.height = g.s + 'px'; });
  }

  pos(i) { const c = this.cards[i]; return { x: c.x, y: c.y }; }
  screen(i) { const r = this.cards[i].el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, s: r.width }; }

  async show(i, f) {
    const c = this.cards[i]; if (!c || c.s === 1) return;
    c.s = 1; c.f = f; this.label(c, i, f);
    const cv = await faceCanvas(f, this.grid.s * devicePixelRatio > 300 ? 512 : 320, this.grid.s > 96);
    if (c.s !== 1 || c.f !== f) return;
    c.front.replaceChildren(cv); c.el.classList.add('up'); c.el.classList.remove('dealt');
    await sleep(calm() ? 60 : 380);
  }
  hide(i) { const c = this.cards[i]; if (!c || c.s !== 1) return; c.s = 0; c.f = null; this.label(c, i); c.el.classList.remove('up', 'no', 'hint'); }
  gone(i) { const c = this.cards[i]; if (!c || c.s === 2) return; c.s = 2; this.label(c, i); c.el.classList.remove('hint'); c.el.classList.add('gone'); }
  shake(cards) { for (const i of cards) { const e = this.cards[i].el; e.classList.remove('no'); void e.offsetWidth; e.classList.add('no'); } }
  hint(cards) { for (const i of cards) { const e = this.cards[i].el; e.classList.add('hint'); setTimeout(() => e.classList.remove('hint'), 2600); } }

  /** A pair comes together in the middle, takes a bow and flies to its owner. */
  async match(cards, pic, seat) {
    const pts = cards.map((i) => this.screen(i));
    cards.forEach((i) => this.gone(i));
    const d = deckOf(pic), cx = pts.reduce((a, p) => a + p.x, 0) / pts.length, cy = pts.reduce((a, p) => a + p.y, 0) / pts.length, S = Math.min(innerWidth, innerHeight) * 0.34;
    for (const p of pts) burst(p.x, p.y, { n: 10, colors: [d.light, d.dark, '#fff', '#ffd23f'], speed: 260, size: 7 });
    const to = this.chip(seat);
    if (calm()) return sleep(200);
    const mx = Math.min(innerWidth - S * 0.75, Math.max(S * 0.75, cx)), my = Math.min(innerHeight - S * 0.7, Math.max(S * 0.7, cy));
    const fly = pts.map((p, k) => {
      const e = document.createElement('div'); e.className = 'fly'; e.style.cssText = `width:${S}px;height:${S}px;background-image:url(${picURL(pic)})`; document.body.append(e);
      const at = (x, y, s, r) => `translate(${x - S / 2}px,${y - S / 2}px) rotate(${r}deg) scale(${s})`, side = k - (pts.length - 1) / 2;
      const a = e.animate([{ transform: at(p.x, p.y, p.s / S, 0), easing: 'cubic-bezier(.2,1.4,.4,1)' }, { transform: at(mx + side * S * 0.42, my, 0.92, side * 14), offset: 0.38 }, { transform: at(mx + side * S * 0.36, my, 0.96, side * 9), offset: 0.66, easing: 'cubic-bezier(.6,-.2,.9,.6)' }, { transform: at(to.x, to.y, 0.1, side * 200), opacity: 0.6 }], { duration: 1250, delay: k * 40, fill: 'both' });
      return a.finished.catch(() => {}).then(() => e.remove());
    });
    setTimeout(() => burst(mx, my, { n: 22, colors: [d.dark, '#ffd23f', '#fff'], speed: 520 }), 420);
    await Promise.all(fly);
    burst(to.x, to.y, { n: 8, speed: 160, size: 6, shape: 'star', colors: ['#ffd23f', '#fff'] });
  }

  async swap(pairs) {
    if (calm()) { for (const [a, b] of pairs) for (const i of [a, b]) this.cards[i].el.animate([{ opacity: 0.2 }, { opacity: 1 }], 500); return sleep(500); }
    await Promise.all(pairs.flatMap(([a, b]) => [[a, b, 1], [b, a, -1]].map(([i, j, k]) => {
      const p = this.cards[i], q = this.cards[j], dx = q.x - p.x, dy = q.y - p.y, l = Math.hypot(dx, dy) || 1, o = Math.min(l * 0.35, 90) * k;
      p.el.style.zIndex = 5;
      return p.el.animate([{ transform: 'none' }, { transform: `translate(${dx / 2 + (dy / l) * o}px,${dy / 2 - (dx / l) * o}px) scale(1.14) rotate(${k * 8}deg)` }, { transform: `translate(${dx}px,${dy}px)` }], { duration: 850, easing: 'ease-in-out' }).finished.catch(() => {}).then(() => { p.el.style.zIndex = ''; });
    })));
  }

  focus(i) { this.cards.forEach((c, k) => c.el.classList.toggle('focus', k === i)); }
  repaint() { this.back = backURL(); this.cards.forEach((c) => { c.el.querySelector('.back').style.backgroundImage = `url(${this.back})`; }); }
  mood() {}
  destroy() { this.ro.disconnect(); this.el.remove(); }
}
