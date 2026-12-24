// Settings, progress and names, kept in the browser. Settings may have been
// written in part by somebody else (the arcade launcher sets "lang"), so
// they are always merged over the defaults.
const KEY = 'nomemory.settings.v1', PROGRESS = 'nomemory.progress.v1';

export const DEFAULT_KEYS = {
  up: ['ArrowUp', 'KeyW'], down: ['ArrowDown'], left: ['ArrowLeft', 'KeyA'], right: ['ArrowRight', 'KeyD'],
  flip: ['Space', 'Enter'], hint: ['KeyH'], view: ['KeyV'], sound: ['KeyS'], pause: ['Escape', 'KeyP'], full: ['KeyF'],
};

export const DEFAULTS = {
  lang: '', view: '2d', theme: 'candy', accent: '', back: 'swirl', backColor: '', names: true, bubbles: true,
  music: 0.5, sfx: 0.8, voices: 0.7, mute: false, motion: 'auto', text: 1, quality: 'auto', films: true, peek: 0, // seconds, 0 = by difficulty
  cardSize: 1, keys: DEFAULT_KEYS, players: [''], last: {}, introSeen: false,
};

function read(key) {
  try { return JSON.parse(localStorage.getItem(key)) || {}; } catch { return {}; }
}
function write(key, v) {
  try { localStorage.setItem(key, JSON.stringify(v)); } catch { /* private mode: fine */ }
}

const saved = read(KEY);
export const settings = { ...DEFAULTS, ...saved, keys: { ...DEFAULT_KEYS, ...(saved.keys || {}) } };
export const wasSaved = (k) => k in saved;
const listeners = new Set();
export function onSettings(fn) { listeners.add(fn); return () => listeners.delete(fn); }
export function set(patch) {
  Object.assign(settings, patch);
  write(KEY, settings);
  listeners.forEach((f) => f(patch));
}
/** Values from the server's configuration, used until the player chooses. */
export let serverLang = '';
export function serverDefaults(d) {
  serverLang = d.lang; // only when the browser wants no language of ours: see firstLanguage
  for (const [k, v] of Object.entries({ view: d.view, theme: d.theme })) if (v && !(k in saved)) settings[k] = v;
}

export const progress = { stars: {}, ...read(PROGRESS) };
export function setStars(level, stars) {
  if ((progress.stars[level] || 0) < stars) { progress.stars[level] = stars; write(PROGRESS, progress); }
}
export function clearProgress() { progress.stars = {}; write(PROGRESS, progress); }

export function calm() {
  return settings.motion === 'less' || (settings.motion === 'auto' && matchMedia('(prefers-reduced-motion: reduce)').matches);
}
