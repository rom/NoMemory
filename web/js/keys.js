// Keyboard and gamepad as named actions, plus arrow key movement in menus.
import { settings } from './store.js';
import { framed } from './ui.js';

const NAMES = { ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Space: '␣', Escape: 'Esc', Enter: '⏎', Backspace: '⌫', Tab: '⇥' };
export const keyName = (c) => NAMES[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, 'Num ');

const handlers = [];
/** The newest handler gets the action first; returning true ends it there. */
export function onAction(fn) { handlers.push(fn); return () => { const i = handlers.indexOf(fn); if (i >= 0) handlers.splice(i, 1); }; }
export let lastInput = Date.now();
const touch = () => { lastInput = Date.now(); };
for (const e of ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart']) addEventListener(e, touch, { passive: true, capture: true });

function fire(a, e) {
  for (let i = handlers.length - 1; i >= 0; i--) if (handlers[i](a, e)) return true;
  return menu(a);
}

/** Arrow keys walk between buttons: needed for TVs and gamepads. */
function menu(a) {
  const D = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }[a];
  const root = [...document.querySelectorAll('.modal')].pop() || document.getElementById('app');
  if (!D) { if (a === 'flip' && document.activeElement?.matches?.('button,input[type=checkbox]') && gamepadPress) { document.activeElement.click(); return true; } return false; }
  const list = [...root.querySelectorAll('button:not(:disabled),input:not(:disabled),a[href]')].filter((x) => x.offsetParent !== null || x.closest('.toggle')), cur = document.activeElement;
  if (cur?.type === 'range' && D[0]) return false;
  if (!list.includes(cur)) { (root.querySelector('.go,.big,.entry') || list[0])?.focus(); return true; }
  const box = (x) => (x.closest('.toggle') || x).getBoundingClientRect(), c = box(cur), cx = c.left + c.width / 2, cy = c.top + c.height / 2;
  let best = null, bs = 1e9;
  for (const x of list) {
    if (x === cur) continue; const r = box(x), nx = D[0] ? r.left + r.width / 2 : Math.max(r.left, Math.min(cx, r.right)), ny = D[1] ? r.top + r.height / 2 : Math.max(r.top, Math.min(cy, r.bottom)), dx = nx - cx, dy = ny - cy, f = dx * D[0] + dy * D[1], s = Math.abs(dx * D[1]) + Math.abs(dy * D[0]);
    if (f > 4 && f + s * 3 < bs) { bs = f + s * 3; best = x; }
  }
  if (best) { best.focus({ preventScroll: true }); best.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
  return true;
}

addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const el = e.target, typing = el.matches?.('input[type=text]');
  if (typing && !['Escape', 'ArrowUp', 'ArrowDown'].includes(e.code)) return;
  const a = Object.keys(settings.keys).find((k) => settings.keys[k].includes(e.code)) || (e.code === 'Escape' ? 'pause' : null);
  if (!a || (e.repeat && !['up', 'down', 'left', 'right'].includes(a))) return;
  if (a === 'flip' && el.matches?.('button,input,select') && !el.closest('.game .table')) return; // the browser presses it
  if (fire(a, e)) e.preventDefault();
});

// After a click in the top bar the space bar belongs to the cards again.
addEventListener('click', (e) => { if (e.detail) e.target.closest?.('.hud button')?.blur(); });

// The launcher turns the gamepad into keys itself; alone we have to.
let gamepadPress = false; const held = {};
function poll() {
  const now = performance.now();
  for (const p of navigator.getGamepads?.() || []) {
    if (!p) continue;
    const b = (i) => p.buttons[i]?.pressed, ax = p.axes, st = { up: b(12) || ax[1] < -0.55, down: b(13) || ax[1] > 0.55, left: b(14) || ax[0] < -0.55, right: b(15) || ax[0] > 0.55, flip: b(0), pause: b(9) || b(1), hint: b(2), view: b(3) };
    for (const [k, on] of Object.entries(st)) {
      const id = p.index + k; if (!on) { held[id] = 0; continue; }
      if (!held[id] || (['up', 'down', 'left', 'right'].includes(k) && now > held[id])) { held[id] = now + (held[id] ? 140 : 380); touch(); gamepadPress = true; fire(k); gamepadPress = false; }
    }
  }
  requestAnimationFrame(poll);
}
if (!framed) addEventListener('gamepadconnected', () => requestAnimationFrame(poll), { once: true });

export function fullscreen() {
  const d = document, el = d.documentElement;
  if (d.fullscreenElement || d.webkitFullscreenElement) (d.exitFullscreen || d.webkitExitFullscreen).call(d); else (el.requestFullscreen || el.webkitRequestFullscreen)?.call(el)?.catch?.(() => {});
}
