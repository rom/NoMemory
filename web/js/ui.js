// Small shared components.
import { html, useEffect, useRef, useState } from '../vendor/preact-htm.js';
import { t, lang, LANGS, pick } from './i18n.js';
import { set, settings, calm } from './store.js';
import { sfx, speak } from './audio.js';
import { CAST, FILMS } from './lines.js';

export { html };

/** The arcade launcher shows the game in a frame. */
export const framed = window.parent !== window;
export function exitToLauncher() { window.parent.postMessage({ source: 'arcade-bridge', type: 'exit', game: 'nomemory', reason: 'menu' }, '*'); }

const FLAGS = {
  en: html`<svg viewBox="0 0 60 36" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path fill="#012169" d="M0 0h60v36H0z"/><path stroke="#fff" stroke-width="7" d="m0 0 60 36M60 0 0 36"/><path stroke="#C8102E" stroke-width="3" d="m0 0 60 36M60 0 0 36"/><path stroke="#fff" stroke-width="12" d="M30 0v36M0 18h60"/><path stroke="#C8102E" stroke-width="7" d="M30 0v36M0 18h60"/></svg>`,
  sv: html`<svg viewBox="0 0 60 36" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path fill="#006AA7" d="M0 0h60v36H0z"/><path stroke="#FECC02" stroke-width="7.2" d="M21 0v36M0 18h60"/></svg>`,
};
/** The language switch in the top right corner (css/flags.css), there on every screen but play and films. */
export function Flags() {
  return html`<div id="lang-flags" role="radiogroup" aria-label="Language · Språk">${LANGS.map(([id, name]) => html`<button type="button" key=${id} role="radio" aria-checked=${lang() === id ? 'true' : 'false'} lang=${id} title=${name} aria-label=${name} onMouseDown=${(e) => e.preventDefault()} onClick=${() => { sfx('click'); set({ lang: id }); }}>${FLAGS[id]}</button>`)}</div>`;
}

const I = {
  back: 'M15 5l-7 7 7 7', close: 'M6 6l12 12M18 6L6 18', pause: 'M8 5v14M16 5v14', play: 'M7 4l13 8-13 8z', sound: 'M4 9v6h4l5 4V5L8 9zM16 9a4 4 0 010 6M18.5 6a8 8 0 010 12', mute: 'M4 9v6h4l5 4V5L8 9zM17 9l5 6M22 9l-5 6',
  hint: 'M9 18h6M10 21h4M12 3a6 6 0 00-4 10.5c1 1 1 1.500 1 2.500h6c0-1 0-1.500 1-2.500A6 6 0 0012 3z', gear: 'M12 8.500a3.500 3.500 0 100 7 3.500 3.500 0 000-7zM12 2v3M12 19v3M4.900 4.900l2.100 2.100M17 17l2.100 2.100M2 12h3M19 12h3M4.900 19.100L7 17M17 7l2.100-2.100',
  help: 'M9 9a3 3 0 115 2.300c-1.200.9-2 1.500-2 2.700M12 18v.1', full: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5', cup: 'M7 4h10v5a5 5 0 01-10 0zM7 5H3v2a4 4 0 004 4M17 5h4v2a4 4 0 01-4 4M12 14v4M8 21h8M9 18h6', film: 'M4 5h16v14H4zM8 5v14M16 5v14M4 9.700h4M4 14.300h4M16 9.700h4M16 14.300h4', dice: 'M5 4h14a1 1 0 011 1v14a1 1 0 01-1 1H5a1 1 0 01-1-1V5a1 1 0 011-1zM8.500 8.500v.01M15.500 8.500v.01M12 12v.01M8.500 15.500v.01M15.500 15.500v.01', plus: 'M12 5v14M5 12h14', exit: 'M14 4h5v16h-5M10 8l-4 4 4 4M6 12h9', lock: 'M6 11h12v9H6zM8.500 11V8a3.500 3.500 0 017 0v3', heart: 'M12 20S4 15 4 9a4 4 0 018-1 4 4 0 018 1c0 6-8 11-8 11z', clock: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 7v5l3.500 2', smile: 'M12 3a9 9 0 100 18 9 9 0 000-18zM8.500 9.500v.1M15.500 9.500v.1M8 14c2 3 6 3 8 0', check: 'M5 13l4 4L19 7',
};
export const Icon = ({ n }) => html`<svg class="icon i-${n}" viewBox="0 0 24 24" aria-hidden="true"><path d=${I[n]}/></svg>`;

export const Btn = ({ icon, children, kind = '', onClick, sound = 'click', ...p }) => html`<button type="button" class="btn ${kind}" ...${p} onClick=${(e) => { sfx(sound); onClick?.(e); }}>${icon && html`<${Icon} n=${icon}/>`}${children && html`<span>${children}</span>`}</button>`;
export const IconBtn = ({ icon, label, onClick, kind = '', ...p }) => html`<button type="button" class="iconbtn ${kind}" title=${label} aria-label=${label} ...${p} onClick=${(e) => { sfx('click'); onClick?.(e); }}><${Icon} n=${icon}/></button>`;

export const Sprite = ({ who, mood = 'idle', flip }) => html`<div class="sprite m-${mood} ${flip ? 'flip' : ''}" style=${`background-image:url(assets/actors/${who}-${mood}.webp)`}></div>`;
export const Face = ({ who, mood = 'idle' }) => html`<span class="face" style=${`--c:${CAST[who].color}`}><${Sprite} who=${who} mood=${mood}/></span>`;

/** One of several, as a row of buttons or cards. */
export function Choice({ label, value, options, onChange, kind = 'pills' }) {
  return html`<div class="choice ${kind}" role="radiogroup" aria-label=${label}>${options.map((o) => html`<button type="button" key=${o.id} role="radio" aria-checked=${o.id === value} class=${o.id === value ? 'on' : ''} style=${o.style} disabled=${o.off} onClick=${() => { sfx('click'); onChange(o.id); }}>${o.pic}<span class="txt"><b>${o.name}</b>${o.desc && html`<small>${o.desc}</small>`}</span></button>`)}</div>`;
}
export const Toggle = ({ label, value, onChange, disabled }) => html`<label class="toggle"><input type="checkbox" checked=${value} disabled=${disabled} onChange=${(e) => { sfx('click'); onChange(e.target.checked); }}/><i></i><span>${label}</span></label>`;
export const Slider = ({ label, value, min = 0, max = 1, step = 0.05, onChange }) => html`<label class="slider"><span>${label}</span><input type="range" min=${min} max=${max} step=${step} value=${value} onInput=${(e) => onChange(+e.target.value)} onChange=${() => sfx('match', 1)}/></label>`;

export function Modal({ title, onClose, children, kind = '', wide }) {
  const ref = useRef();
  useEffect(() => { const old = document.activeElement; ref.current.querySelector('button.big,input,button')?.focus({ preventScroll: true }); return () => old?.focus?.({ preventScroll: true }); }, []);
  return html`<div class="modal-bg" onClick=${(e) => e.target === e.currentTarget && onClose?.()}><div ref=${ref} class="modal ${kind} ${wide ? 'wide' : ''}" role="dialog" aria-modal="true" aria-label=${title}>${title && html`<header><h2>${title}</h2>${onClose && html`<${IconBtn} icon="close" label=${t('close')} onClick=${onClose}/>`}</header>`}<div class="body">${children}</div></div></div>`;
}

/** A full page over a scene, with a title and a way back. */
export const Page = ({ title, onBack, children, foot, scene = 'livingroom', kind = '' }) => html`<div class="page ${kind}"><${Backdrop} scene=${scene} dim/><header class="bar"><${IconBtn} icon="back" label=${t('back')} onClick=${onBack}/><h1>${title}</h1></header><main class="scroll"><div class="col">${children}</div></main>${foot && html`<footer class="foot">${foot}</footer>`}</div>`;

export function Backdrop({ scene, dim }) {
  const [list, setList] = useState([scene]);
  useEffect(() => { setList((l) => (l[l.length - 1] === scene ? l : [...l.slice(-1), scene])); }, [scene]);
  return html`<div class="backdrop ${dim ? 'dim' : ''}" aria-hidden="true">${list.map((s) => html`<div key=${s} class="shot" style=${`background-image:url(assets/scenes/${s}.webp)`}></div>`)}<${Motes} scene=${scene}/></div>`;
}

/** Things in the air: petals, bubbles, dust, disco lights. */
function Motes({ scene }) {
  if (calm()) return null;
  return html`<div class="motes ${scene}">${[...Array(14)].map((_, i) => html`<i key=${i} style=${`--x:${(i * 73) % 100}%;--y:${(i * 37) % 90}%;--d:${-(i * 1.7) % 14}s;--s:${0.5 + ((i * 29) % 10) / 8};--h:${(i * 67) % 360}`}></i>`)}</div>`;
}

export function Film({ name, onEnd }) {
  const v = useRef(), [line, setLine] = useState(null), said = useRef(null), end = useRef(onEnd);
  end.current = onEnd;
  useEffect(() => {
    const el = v.current; let done = false;
    const stop = () => { if (!done) { done = true; end.current(); } };
    const tick = setInterval(() => {
      const l = FILMS[name].find(([a, b]) => el.currentTime >= a && el.currentTime < b) || null;
      if (l !== said.current) { said.current = l; setLine(l); if (l) speak(l[2], pick(l.slice(3))); }
    }, 60);
    el.play().catch(() => {}); el.addEventListener('ended', stop);
    const lastSource = el.querySelector('source:last-of-type'); lastSource.addEventListener('error', stop);
    const key = (e) => { e.stopPropagation(); e.preventDefault(); stop(); };
    addEventListener('keydown', key, true);
    return () => { clearInterval(tick); removeEventListener('keydown', key, true); el.pause(); };
  }, []);
  return html`<div class="film" onClick=${() => end.current()}><video ref=${v} muted playsinline poster=${`assets/films/${name}.jpg`} preload="auto"><source src=${`assets/films/${name}.webm`} type="video/webm"/><source src=${`assets/films/${name}.mp4`} type="video/mp4"/></video><div class="bars"></div>${line && html`<p class="sub" key=${line[0]}>${line[2] !== 'all' && html`<b style=${`color:${CAST[line[2]].color}`}>${pick(CAST[line[2]].name)}</b>`}<span>${pick(line.slice(3))}</span></p>`}<${Btn} kind="ghost skip">${t('skip')}<//></div>`;
}

const FIRST = [['Forgetful', 'Glömske'], ['Absent-minded', 'Tankspridde'], ['Groovy', 'Svängige'], ['Turbo', 'Turbo'], ['Captain', 'Kapten'], ['Sleepy', 'Sömnige'], ['Professor', 'Professor'], ['Wobbly', 'Vinglige'], ['Secret', 'Hemlige']];
const LAST = [['Bun', 'Bulle'], ['Pickle', 'Gurka'], ['Sock', 'Strumpa'], ['Moose', 'Älg'], ['Waffle', 'Våffla'], ['Herring', 'Sill'], ['Spoon', 'Sked'], ['Otter', 'Utter'], ['Teapot', 'Tekanna'], ['Badger', 'Grävling']];
export function sillyName() {
  for (;;) { const s = `${pick(FIRST[Math.floor(Math.random() * FIRST.length)])} ${pick(LAST[Math.floor(Math.random() * LAST.length)])}`; if (s.length <= 16) return s; }
}
export const NameInput = ({ value, onChange, label }) => html`<span class="name"><input type="text" maxlength="16" autocomplete="off" spellcheck="false" enterkeyhint="done" placeholder=${label} aria-label=${label} value=${value} onInput=${(e) => onChange(e.target.value)} onKeyDown=${(e) => e.key === 'Enter' && e.target.blur()}/><${IconBtn} icon="dice" label="?" onClick=${() => onChange(sillyName())}/></span>`;
export const time = (ms) => { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
