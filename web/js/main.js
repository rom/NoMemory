// Start: loads the server's facts, then switches between the screens.
import { render, useEffect, useRef, useState } from '../vendor/preact-htm.js';
import { html, Film, Flags, Modal, Btn, sillyName } from './ui.js';
import { t, lang } from './i18n.js';
import { settings, set, onSettings, serverDefaults, calm } from './store.js';
import { api, Connection } from './net.js';
import { setCatalog, accent } from './faces.js';
import { music, sfx } from './audio.js';
import { onAction, lastInput, fullscreen } from './keys.js';
import { Title, Setup, MapScreen, Online, Lobby, Scores, Help, Settings } from './screens.js';
import { Game } from './game.js';

function look() {
  const d = document.documentElement;
  d.lang = lang(); d.dataset.theme = settings.theme; d.classList.toggle('calm', calm());
  d.style.setProperty('--accent', accent()); d.style.setProperty('--text', settings.text);
}

function App({ meta }) {
  const [, redraw] = useState(0), [at, setAt] = useState({ name: 'title' }), [conn, setConn] = useState(null), [view, setView] = useState(null), [err, setErr] = useState(null), S = useRef({}).current;
  S.at = at; S.conn = conn; S.view = view;
  const go = (name, more = {}) => { if (name === 'demo') return demo(); setAt({ name, ...more }); };
  const problem = (e) => setErr(t({ 404: 'e_nogame', 409: e.message === 'full' ? 'e_full' : 'e_started', 503: 'e_busy' }[e.status] || 'e_net'));

  const attach = (id, back) => new Promise((ok) => {
    const c = new Connection(id); let first = true;
    c.onState = (s) => { if (s === 'gone' && first) { first = false; ok(false); } };
    c.on = (v) => { v.at = performance.now(); setView(v); if (first) { first = false; setConn(c); setAt({ name: 'play', back }); ok(true); } };
  });
  const play = async (options) => { try { return await attach(await api('api/rooms', { options: { peekTime: options.mode === 'demo' ? 0 : settings.peek, ...options } }), at); } catch (e) { problem(e); return false; } };
  const create = async (options, name, open) => { try { await attach(await api('api/rooms', { options: { peekTime: settings.peek, ...options }, name, open }), at); } catch (e) { problem(e); } };
  const join = async (code, name) => { try { await attach(await api(`api/rooms/${code}/join`, { name }), { name: 'online' }); history.replaceState(null, '', location.pathname); } catch (e) { problem(e); } };
  const leave = (to = { name: 'title' }) => { S.conn?.leave(); setConn(null); setView(null); setAt(to); };

  const demo = async () => {
    S.conn?.leave(); setConn(null);
    const pick = (a) => a[Math.floor(Math.random() * a.length)], ids = meta.bots.map((b) => b.id).sort(() => Math.random() - 0.5).slice(0, 2 + Math.floor(Math.random() * 2)); if (!ids.includes('ella')) ids[0] = 'ella';
       await play({ mode: 'demo', difficulty: pick(['easy', 'normal', 'normal', 'hard']), preset: pick(['classic', 'classic', 'restless', 'twins', 'chaos', 'words']), series: pick(meta.series), scene: '', players: ids.map((bot) => ({ name: '', bot })) });
  };

  useEffect(() => onSettings(() => { look(); redraw((x) => x + 1); }), []);
  useEffect(() => onAction((a) => {
    if (a === 'sound') { set({ mute: !settings.mute }); return true; } if (a === 'full') { fullscreen(); return true; }
    if (a === 'pause' && !['title', 'play', 'film'].includes(S.at.name)) { sfx('back'); setAt({ name: 'title' }); return true; }
    return false;
  }), []);
  useEffect(() => { // nobody there? The professionals show how it is done.
    const id = setInterval(() => { const s = (Date.now() - lastInput) / 1000; const showing = S.at.name === 'play' && S.view?.options.mode === 'demo'; if ((meta.demoAfter > 0 || meta.kiosk) && s > (meta.demoAfter || 90) && (S.at.name === 'title' || (meta.kiosk && !showing)) && !document.hidden) demo(); }, 2000);
    const code = new URLSearchParams(location.search).get('join'), old = Connection.resume();
    (async () => {
      if (old && !code && (await attach(old, { name: 'title' }))) return;
      if (code && meta.online) setAt({ name: 'online', code: code.toUpperCase().slice(0, 4) });
      else if (meta.kiosk) demo();
      else if (settings.films && !settings.introSeen && !calm()) { set({ introSeen: true }); setAt({ name: 'film', film: 'intro' }); }
    })();
    return () => clearInterval(id);
  }, []);

  const n = at.name; let page;
  if (n === 'play' && conn && view) {
    page = view.game ? html`<${Game} key=${conn.token + (view.online ? 'g' : '')} meta=${meta} conn=${conn} first=${view} toLobby=${setView} quit=${() => leave()} menu=${() => leave()} change=${() => leave(at.back)} map=${() => leave({ name: 'map' })} next=${(l) => { const o = view.options; leave({ name: 'map' }); play({ mode: 'campaign', level: l, series: o.series, players: [{ name: o.players[0].name }] }); }} attract=${meta.kiosk || Date.now() - lastInput > 60000 ? demo : () => leave()}/>` : html`<${LobbyScreen} meta=${meta} conn=${conn} view=${view} setView=${setView} leave=${() => leave({ name: 'online' })}/>`;
  } else if (n === 'setup') page = html`<${Setup} key=${at.mode} meta=${meta} mode=${at.mode} go=${go} play=${play}/>`;
  else if (n === 'map') page = html`<${MapScreen} meta=${meta} go=${go} play=${play}/>`;
  else if (n === 'online') page = html`<${Online} meta=${meta} go=${go} create=${create} join=${join} code=${at.code}/>`;
  else if (n === 'scores') page = html`<${Scores} meta=${meta} go=${go}/>`;
  else if (n === 'help') page = html`<${Help} go=${go}/>`;
  else if (n === 'settings') page = html`<${Settings} go=${go}/>`;
  else if (n === 'film') page = html`<${Film} name=${at.film || 'intro'} onEnd=${() => setAt({ name: 'title' })}/>`;
  else page = html`<${Title} meta=${meta} go=${go}/>`;
  return html`${page}<${Flags}/>${err && html`<${Modal} onClose=${() => setErr(null)}><div class="center"><p>${err}</p><${Btn} kind="big" onClick=${() => setErr(null)}>${t('ok')}<//></div><//>`}`;
}

/** Follows the table until the game starts, and again after a game. */
function LobbyScreen({ meta, conn, view, setView, leave }) {
  useEffect(() => { music('cafe', 3); conn.on = (v) => { v.at = performance.now(); setView(v); }; conn.onState = (s) => s === 'gone' && leave(); if (conn.view.seq > view.seq) conn.on(conn.view); }, [conn]);
  return html`<${Lobby} meta=${meta} view=${view} conn=${conn} leave=${leave}/>`;
}

(async () => {
  let meta;
  for (let k = 0; !meta; k++) { try { meta = await api('api/meta'); } catch { await new Promise((r) => setTimeout(r, Math.min(5000, 500 * 2 ** k))); } }
  serverDefaults(meta.defaults); setCatalog(meta); look();
  await Promise.all([document.fonts.load('600 20px Fredoka'), document.fonts.load('700 20px Fredoka'), document.fonts.load('600 16px Nunito')]).catch(() => {});
  document.getElementById('app').replaceChildren();
  render(html`<${App} meta=${meta}/>`, document.getElementById('app'));
})();
