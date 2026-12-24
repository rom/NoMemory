// The game screen: takes the server's states and events and plays them on a board.
import { useEffect, useRef, useState } from '../vendor/preact-htm.js';
import { html, Icon, Btn, IconBtn, Sprite, Face, Backdrop, Modal, Film, framed, exitToLauncher, time, NameInput } from './ui.js';
import { t, pick, num, has, count } from './i18n.js';
import { settings, set, onSettings, setStars, calm } from './store.js';
import { CAST, LINES } from './lines.js';
import { api } from './net.js';
import { sfx, music, speak, duck } from './audio.js';
import { burst, confetti, cardName } from './faces.js';
import { Board2D, sleep } from './board2d.js';
import { onAction, fullscreen } from './keys.js';
import { SEAT, Stars, HelpText, SettingsForm } from './screens.js';

const EMOTE = { wave: '👋', laugh: '😂', wow: '😮', think: '🤔', cry: '😭', love: '❤️', sleep: '😴', chicken: '🐔' };
const HOST = { kindergarten: 'goldie', garden: 'gnorman', livingroom: 'gunvor', cafe: 'karin', beach: 'ella', club: 'dennis', lounge: 'ella' };
const rnd = (a) => a[Math.floor(Math.random() * a.length)];
const nameOf = (p, i) => (p.bot ? pick(CAST[p.bot].name) : p.name || t('player', { n: i + 1 }));

export function Game({ meta, conn, first, quit, menu, change, map, next, attract, toLobby }) {
  const [view, setView] = useState(first), [shown, setShown] = useState(null), [banner, setBanner] = useState(null), [dialog, setDialog] = useState(null), [result, setResult] = useState(null), [film, setFilm] = useState(null), [net, setNet] = useState('ok'), [bubble, setBubble] = useState(null), [moods, setMoods] = useState({}), [emotes, setEmotes] = useState({}), [mode3d, set3d] = useState(settings.view === '3d'), [ready, setReady] = useState(false);
  const G = useRef({ queue: [], latest: first, disp: [], focus: 0, round: 0, combo: 0, quiet: 0 }).current, host = useRef(), hud = useRef(), bubbles = useRef();
  const latest = () => G.latest;
  const v = shown || first, g = v.game, online = v.online, solo = g.players.length === 1, demo = v.options.mode === 'demo';
  const mine = (w) => (w.you === -1 ? !w.game.players[w.game.turn].bot && !demo : w.game.turn === w.you);
  const castOf = (g) => { const b = g.players.filter((p) => p.bot).map((p) => p.bot); return b.length ? b : g.players.length === 1 ? [HOST[g.scene]] : []; };
  const cast = castOf(g);

  // --- characters
  const mood = (who, m, sec = 1.6) => { G.board?.mood(who, m, sec); setMoods((o) => ({ ...o, [who]: m })); clearTimeout(G['m' + who]); G['m' + who] = setTimeout(() => setMoods((o) => ({ ...o, [who]: G.thinking === who ? 'think' : 'idle' })), sec * 1000); };
  const say = (who, kind, chance = 1) => {
    if (!settings.bubbles || !LINES[who] || Math.random() > chance || (performance.now() < G.quiet && kind !== 'win' && kind !== 'lose')) return;
    const l = pick(rnd(LINES[who][kind])); G.quiet = performance.now() + 5200; setBubble({ who, text: l, k: Math.random() });
    const m = { start: 'talk', match: 'happy', win: 'happy', good: 'happy', miss: 'sad', lose: 'sad', bad: 'gasp' }[kind]; mood(who, m, 2.4); speak(who, l);
    clearTimeout(G.bub); G.bub = setTimeout(() => setBubble(null), 2400 + l.length * 45);
  };
  const flash = (text, kind = '', ms = 1500) => { setBanner({ text, kind, k: Math.random() }); clearTimeout(G.ban); G.ban = setTimeout(() => setBanner(null), ms); };

  // --- the board
  const chip = (seat) => { const r = (hud.current?.querySelector(`[data-seat="${seat}"]`) || hud.current)?.getBoundingClientRect(); return r ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : { x: innerWidth / 2, y: 0 }; };
  const focus = (i, quiet) => { if (G.focus !== i && !quiet) sfx('move'); G.focus = i; G.board?.focus(i); };
  const place = (who, p) => { const el = bubbles.current?.querySelector(`[data-who="${who}"]`); if (el) { const w = el.offsetWidth / 2 + 12, b = host.current.getBoundingClientRect(); el.style.left = Math.min(innerWidth - w, Math.max(w, p.x)) + 'px'; el.style.top = Math.max(b.top + el.offsetHeight + 8, p.y) + 'px'; } };
  const build = async (three) => {
    G.board?.destroy(); G.board = null; const turn = G.build = (G.build || 0) + 1;
    let B = Board2D;
    if (three) { try { const m = await import('./board3d.js'); if (!m.can3D()) throw 0; B = m.Board3D; } catch (e) { console.warn('3D', e); flash(t('no3d'), '', 2600); set3d(false); set({ view: '2d' }); return; } }
    if (G.dead || G.build !== turn) return;
    const w = G.shownRaw || latest();
    try { G.board = new B(host.current, { onPick: pick_, onFocus: focus, chip, bubble: place }); } catch (e) { console.warn('3D', e); flash(t('no3d'), '', 2600); set3d(false); set({ view: '2d' }); return; }
    G.board.deal(w.game.cards.length, w.game.scene); G.board.cast?.(castOf(w.game));
    w.game.cards.forEach((c, i) => { if (c.s === 1 && c.f) G.board.show(i, c.f); else if (c.s === 2) G.board.gone(i); });
    G.disp = w.game.cards.map((c) => c.s); G.board.focus(G.focus); setReady(true); run();
  };
  const pick_ = async (i) => {
    const w = latest(); if (demo) { quit(); return; }
    if (w.game.paused || w.game.phase === 'peek' || w.game.phase === 'over' || !mine(w)) return;
    if (w.game.phase === 'show') { if (!(await conn.act('skipshow')) || !solo) return; }
    if (latest().game.cards[i]?.s !== 0) return;
    const at = performance.now(); if (G.sent?.i === i && at - G.sent.at < 500) return; G.sent = { i, at };
    if (!(await conn.act('flip', { card: i }))) sfx('back');
  };

  // --- playing events, one after the other
  const run = async () => {
    if (G.running || !G.board) return; G.running = true;
    while (G.queue.length && G.board && !G.dead) {
      const w = G.queue.shift(), fast = G.queue.length > 3, cast = castOf(w.game);
      if (w.round !== G.round) { G.round = w.round; G.combo = 0; setResult(null); G.after = null; setFilm(null); if (!latest().game?.paused) setDialog(null); sfx('deal'); if (G.dealt) G.board.deal(w.game.cards.length, w.game.scene); G.dealt = true; G.disp = w.game.cards.map(() => 0); music(w.game.scene, w.options.level || (w.round * 7 + w.game.cards.length) % 97); if (w.game.phase !== 'peek') setTimeout(() => cast.length && say(cast[0], 'start'), 900); await sleep(Math.min(900, 250 + w.game.cards.length * 14)); }
      else if (!G.dealt) G.dealt = true;
      for (const e of w.events || []) { if (G.dead || !G.board) break; try { await play(e, w, fast); } catch (x) { console.error(x); } }
      if (w.emote) { sfx('emote'); const k = Math.random(); setEmotes((o) => ({ ...o, [w.emote.p]: { e: EMOTE[w.emote.e], k } })); setTimeout(() => setEmotes((o) => (o[w.emote.p]?.k === k ? { ...o, [w.emote.p]: null } : o)), 2600); }
      G.shownRaw = w; setShown(w);
      if (!G.queue.length && G.board) w.game.cards.forEach((c, i) => { if (G.disp[i] !== c.s) { G.disp[i] = c.s; if (c.s === 1) G.board.show(i, c.f); else if (c.s === 0) G.board.hide(i); else G.board.gone(i); } });
      const p = w.game.players[w.game.turn]; G.thinking = w.game.phase === 'play' && p?.bot ? p.bot : null; for (const b of cast) { G.board?.rest?.(b, b === G.thinking ? 'think' : 'idle'); setMoods((o) => (o[b] === undefined || o[b] === 'idle' || o[b] === 'think' ? { ...o, [b]: b === G.thinking ? 'think' : 'idle' } : o)); }
      if (w.game.result && G.over !== w.round) { G.over = w.round; await sleep(fast ? 0 : 900); finish(w); }
    }
    G.running = false;
  };
  const play = async (e, w, fast) => {
    e.to ??= 0; e.n ??= 0; // zeros are not sent
    const b = G.board, p = w.game.players[e.p], who = p?.bot, name = p ? nameOf(p, e.p) : '', many = w.game.players.length > 1, cast = castOf(w.game), human = p && !p.bot;
    const talker = who || cast[0];
    switch (e.t) {
      case 'flip': sfx('flip'); e.c.forEach((i) => { G.disp[i] = 1; }); if (who) b.focus(e.c[0]); { const a = Promise.all(e.c.map((i, k) => b.show(i, e.f[k]))); if (!fast) await a; } break;
      case 'match': {
        G.combo = e.to; await sleep(fast ? 0 : 160); sfx('match', e.to); e.c.forEach((i) => { G.disp[i] = 2; });
        const m = b.match(e.c, e.pic, e.p); flash(`${cardName(e.pic)} +${num(e.n)}`, 'good', 1400);
        if (e.to > 2) setTimeout(() => flash(t('streak', { n: e.to }), 'hot', 1300), 700);
        if (who) say(who, 'match', 0.55); else if (talker) say(talker, 'good', solo ? 0.28 : 0.3);
        if (!fast) await Promise.race([m, sleep(b.cast ? 1100 : 650)]); break;
      }
      case 'miss': if (e.act) { sfx('forgot'); if (human) flash(t('forgot', { n: e.n ? num(e.n) : '' }), 'bad', 1500); } else sfx('miss'); b.shake(e.c); if (who) say(who, 'miss', 0.4); else if (talker) { if (e.act) say(talker, 'bad', 0.5); else mood(talker, 'gasp', 0.9); } break;
      case 'hide': if (!e.c && cast.length) say(cast[0], 'start'); (e.c || w.game.cards.map((_, i) => i)).forEach((i) => { if (G.disp[i] === 1) { G.disp[i] = 0; b.hide(i); } }); sfx('hide'); if (!fast) await sleep(e.c ? 180 : 380); break;
      case 'swap': sfx('swap'); if (!fast) await b.swap(e.swaps); break;
      case 'hint': sfx('hint'); b.hint(e.c); break;
      case 'pass': flash(t('passed'), 'bad'); break;
      case 'skipped': flash(t('skipped', { name }), ''); if (!fast) await sleep(700); break;
      case 'left': flash(t('leftgame', { name }), ''); break;
      case 'turn': if (many && !fast) { const me = w.you >= 0 ? e.p === w.you : human && w.game.players.filter((x) => !x.bot).length === 1; flash(me ? t('yourturn') : t('turnof', { name }), me ? 'me' : 'turn', 1100); if (me) sfx('turn'); } break;
      case 'action': {
        const other = w.game.players[e.to]; sfx('action'); await sleep(fast ? 0 : 350); const at = b.screen(e.c[0]); burst(at.x, at.y, { shape: 'star', colors: ['#fff', '#ffd23f', '#a66bff'] });
        flash(e.act === 'steal' && e.to < 0 ? t('a_steal0') : t('a_' + e.act, { n: num(e.n), name: other ? nameOf(other, e.to) : '' }), 'hot', 1900);
        G.disp[e.c[0]] = 2; b.gone(e.c[0]);
        if (e.act === 'peek') { const c = e.c.slice(1); await Promise.all(c.map((i, k) => b.show(i, e.f[k]))); await sleep(fast ? 200 : 1500); c.forEach((i) => b.hide(i)); sfx('hide'); }
        if (e.act === 'steal' && e.to >= 0) sfx('boing');
        if (!fast) await sleep(350); break;
      }
    }
  };

  const finish = async (w) => {
    const cast = castOf(w.game), old = () => G.dead || G.round !== w.round, r = w.game.result, ps = w.game.players, my = w.you, won = solo ? r.won : my >= 0 ? r.winners.includes(my) : r.winners.some((i) => !ps[i].bot);
    G.thinking = null; const level = w.options.level;
    if (level && r.stars) setStars(level, r.stars);
    if (demo) { sfx('win'); confetti(); r.winners.forEach((i) => ps[i].bot && say(ps[i].bot, 'win')); flash(t('wins', { name: nameOf(ps[r.winners[0]], r.winners[0]) }), 'hot', 3500); setTimeout(() => !G.dead && attract?.(), 5000); return; }
    music(null); sfx(won ? 'win' : 'lose'); if (won) confetti();
    for (const c of cast) { const i = ps.findIndex((p) => p.bot === c); const happy = i >= 0 ? r.winners.includes(i) : won; mood(c, happy ? 'happy' : 'sad', 9); if (c === cast[0]) { G.quiet = 0; say(c, solo ? (won ? 'good' : 'lose') : happy ? 'win' : 'lose'); } }
    // the top list: every human here
    const saves = {}; let list = null;
    for (const [i, p] of ps.entries()) if (!p.bot && !p.left && (my < 0 || my === i) && p.score > 0 && (solo ? r.won || p.pairs > 0 : true)) {
      try { const s = await api('api/scores', { room: conn.room, token: conn.token, round: w.round, seat: i, name: p.name, score: p.score }); saves[i] = s.place; list = s.entries; } catch { /* the score is lost, the game was fun */ }
    }
    if (old()) return;
    const show = () => { if (old()) return; setResult({ w, won, saves, list }); if (won) for (let i = 0; i < (r.stars || 0); i++) setTimeout(() => sfx('star', i), 500 + i * 350); };
    const fin = level === meta.levels.length && won;
    if (settings.films && !calm() && (fin || (level && meta.levels[level - 1].bots) || (!level && w.round % 3 === 1))) { await sleep(1100); if (!old()) { G.after = show; setFilm(fin ? 'finale' : won ? 'win' : 'lose'); } } else { await sleep(700); show(); }
  };

  useEffect(() => {
    conn.on = (w) => { w.at = performance.now(); G.latest = w; setView(w); if (w.game) { G.queue.push(w); run(); } else toLobby(w); };
    conn.onState = (s) => setNet(s);
    first.at ??= performance.now(); G.queue.push(first); if (conn.view && conn.view.seq > first.seq) conn.on(conn.view);
    const vis = () => { if (document.hidden && !online && !demo) conn.act('pause'); };
    document.addEventListener('visibilitychange', vis); addEventListener('blur', vis);
    return () => { G.dead = true; conn.on = conn.onState = null; G.board?.destroy(); G.board = null; document.removeEventListener('visibilitychange', vis); removeEventListener('blur', vis); for (const k of ['bub', 'ban']) clearTimeout(G[k]); };
  }, []);
  useEffect(() => { build(mode3d); }, [mode3d]);
  useEffect(() => onSettings((p) => { if ('back' in p || 'backColor' in p || 'theme' in p || 'accent' in p) G.board?.repaint(); if ('view' in p) set3d(p.view === '3d'); if ('quality' in p && settings.view === '3d') build(true); }), []);
  useEffect(() => { G.board?.cast?.(cast); }, [cast.join()]);

  const paused = !!view.game?.paused && view.game.phase !== 'over';
  useEffect(() => { duck(paused); if (paused) setDialog((d) => d || 'pause'); else setDialog((d) => (d === 'pause' && !online ? null : d)); }, [paused]);
  const pause = () => { if (demo) return quit(); if (result) return; if (online) setDialog((d) => (d ? null : 'pause')); else if (paused) { setDialog(null); conn.act('resume'); } else conn.act('pause'); };
  const resume = () => { setDialog(null); if (!online) conn.act('resume'); };
  const hint = async () => { if (online || !mine(latest())) return; if (!latest().game.hints) flash(t('nohints'), 'bad'); else conn.act('hint'); };

  useEffect(() => onAction((a, e) => {
    if (demo) { quit(); return true; }
    if (a === 'view') { set({ view: settings.view === '3d' ? '2d' : '3d' }); return true; }
    if (a === 'sound' || a === 'full') return false;
    if (film) return true;
    if (dialog || result) { if (a === 'pause') { if (result) return false; if (dialog !== 'pause') setDialog('pause'); else resume(); return true; } return false; }
    if (a === 'pause') { pause(); return true; } if (a === 'hint') { hint(); return true; }
    if (a === 'flip') { pick_(G.focus); return true; }
    const D = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }[a]; if (!D || !G.board) return false;
    const cards = latest().game.cards, c = G.board.pos(G.focus); let best = -1, bs = 1e9;
    for (let i = 0; i < cards.length; i++) { if (i === G.focus || G.disp[i] === 2) continue; const p = G.board.pos(i), dx = p.x - c.x, dy = p.y - c.y, f = dx * D[0] + dy * D[1], s = Math.abs(dx * D[1]) + Math.abs(dy * D[0]); if (f > 1e-3 && f + s * 2.5 < bs) { bs = f + s * 2.5; best = i; } }
    if (best < 0) for (let i = 0; i < cards.length; i++) { if (i === G.focus || G.disp[i] === 2) continue; const p = G.board.pos(i), f = -((p.x - c.x) * D[0] + (p.y - c.y) * D[1]), s = Math.abs((p.x - c.x) * D[1]) + Math.abs((p.y - c.y) * D[0]); if (s * 4 - f < bs) { bs = s * 4 - f; best = i; } }
    if (best >= 0) focus(best); return true;
  }));

  const lead = Math.max(...g.players.map((p) => p.pairs));
  return html`<div class="game ${mode3d ? 'is3d' : ''} ${demo ? 'demo' : ''}">${!mode3d && html`<${Backdrop} scene=${g.scene}/>`}
    <header class="hud" ref=${hud}><${IconBtn} icon="pause" label=${t('pause')} onClick=${pause}/>
      <div class="chips">${g.players.map((p, i) => html`<div key=${i} data-seat=${i} class="chip ${g.turn === i && g.phase !== 'over' && !solo ? 'turn' : ''} ${p.left ? 'left' : ''} ${p.off ? 'off' : ''}" style=${`--c:${p.bot ? CAST[p.bot].color : SEAT[i]}`}>${p.bot ? html`<${Face} who=${p.bot} mood=${moods[p.bot] || 'idle'}/>` : html`<span class="ava">${(nameOf(p, i) || '?')[0]}</span>`}<span class="cn"><b>${nameOf(p, i)}</b><small><i class="pairs ${p.pairs === lead && lead > 0 && !solo ? 'lead' : ''}">${p.pairs}</i> ${count(p.pairs, 'pairs')} · <${Count} n=${p.score}/></small></span>${emotes[i] && html`<span class="emo" key=${emotes[i].k}>${emotes[i].e}</span>`}</div>`)}</div>
      <div class="stats">${v.options.level && html`<span class="stat lvl">${t('level', { n: v.options.level })}</span>`}${g.lives >= 0 && v.options.rules.lives && html`<span class="stat ${g.lives < 4 ? 'low' : ''}"><${Icon} n="heart"/>${g.lives}</span>`}<${Clock} view=${view}/></div>
      <div class="tools">${!online && !demo && v.game.hints !== undefined && html`<button class="iconbtn" title=${t('hint')} aria-label=${t('hint')} onClick=${hint}><${Icon} n="hint"/><sup>${g.hints}</sup></button>`}<button class="iconbtn txt" title=${t('view')} aria-label=${t('view')} onClick=${() => { sfx('click'); set({ view: mode3d ? '2d' : '3d' }); }}>${mode3d ? '2D' : '3D'}</button><${Mute}/></div></header>
    <div class="table" ref=${host}></div>
    ${!ready && html`<p class="load">${t('loading')}</p>`}
    ${!mode3d && cast.length > 0 && html`<div class="side-cast n${cast.length}">${cast.map((c, i) => html`<div key=${c} class="stand"><${Sprite} who=${c} mood=${moods[c] || 'idle'} flip=${i % 2 === 1}/>${bubble?.who === c && html`<span class="bubble" key=${bubble.k}>${bubble.text}</span>`}</div>`)}</div>`}
    ${mode3d && html`<div class="bubbles" ref=${bubbles}>${bubble && cast.includes(bubble.who) && html`<span class="bubble" data-who=${bubble.who} key=${bubble.k}>${bubble.text}</span>`}</div>`}
    ${banner && html`<div class="banner ${banner.kind}" key=${banner.k} role="status">${banner.text}</div>`}
    ${view.game?.phase === 'peek' && html`<div class="peekbar"><b>${t('getready')}</b>${!online && !demo && html`<${Btn} kind="ghost" onClick=${() => conn.act('skippeek')}>${t('skiplook')}<//>`}</div>`}
    ${online && html`<${Emotes} list=${meta.emotes} send=${(e) => conn.act('emote', { emote: e })}/>`}
    ${net === 'lost' && html`<div class="netbar" role="alert">${t('offline')}</div>`}
    ${demo && html`<button class="demobar" onClick=${quit}>${t('demotext')}</button>`}
    ${net === 'gone' && !result && html`<${Modal} title=${t('oops')}><div class="center"><${Sprite} who="goldie" mood="sad"/><p>${t('gone')}</p><${Btn} kind="big" onClick=${menu}>${t('menu')}<//></div><//>`}
    ${dialog === 'pause' && html`<${Modal} title=${online ? t('menu') : t('paused')} onClose=${resume}><div class="center">${!online && html`<${Sprite} who=${cast[0] || 'dennis'} mood="think"/><p>${t('pausejokes')}</p>`}<div class="stack"><${Btn} kind="big" icon="play" onClick=${resume}>${t('resume')}<//><${Btn} icon="help" onClick=${() => setDialog('help')}>${t('help')}<//><${Btn} icon="gear" onClick=${() => setDialog('settings')}>${t('settings')}<//><${Btn} icon="full" onClick=${fullscreen}>${t('fullscreen')}<//><${Btn} icon="exit" kind="ghost" sound="back" onClick=${menu}>${t('quit')}<//>${framed && html`<${Btn} icon="exit" kind="ghost" onClick=${() => { conn.leave(); exitToLauncher(); }}>${t('exit')}<//>`}</div></div><//>`}
    ${dialog === 'help' && html`<${Modal} wide title=${t('help')} onClose=${() => setDialog('pause')}><${HelpText}/><//>`}
    ${dialog === 'settings' && html`<${Modal} wide title=${t('settings')} onClose=${() => setDialog('pause')}><${SettingsForm}/><//>`}
    ${film && html`<${Film} name=${film} onEnd=${() => { setFilm(null); G.after?.(); G.after = null; }}/>`}
    ${result && !film && html`<${Result} r=${result} meta=${meta} conn=${conn} menu=${menu} change=${change} map=${map} next=${next}/>`}</div>`;
}

function Mute() { return html`<${IconBtn} icon=${settings.mute ? 'mute' : 'sound'} label=${t('sound')} onClick=${() => set({ mute: !settings.mute })}/>`; }

/** Counts up instead of jumping. */
function Count({ n }) {
  const [x, setX] = useState(n), r = useRef(n);
  useEffect(() => { const from = r.current, t0 = performance.now(); if (from === n) return; const id = setInterval(() => { const k = Math.min(1, (performance.now() - t0) / 500); r.current = Math.round(from + (n - from) * k); setX(r.current); if (k === 1) clearInterval(id); }, 40); return () => clearInterval(id); }, [n]);
  return html`<span class="pts">${num(x)}</span>`;
}

function Clock({ view }) {
  const [, tick] = useState(0), g = view.game, live = !g.paused && g.phase !== 'over', d = live ? performance.now() - (view.at || performance.now()) : 0, last = useRef(0);
  useEffect(() => { const id = setInterval(() => tick((x) => x + 1), 200); return () => clearInterval(id); }, []);
  const down = g.turnFor ? g.turnFor - d : g.left ? g.left - d : 0, sec = Math.ceil(down / 1000), hurry = down > 0 && down < 10000;
  useEffect(() => { if (hurry && live && last.current !== sec) { last.current = sec; sfx('tick'); } }, [sec]);
  const run = g.phase === 'peek' ? 0 : g.elapsed + d;
  return html`<span class="stat ${hurry ? 'low' : ''}"><${Icon} n="clock"/>${g.turnFor || g.left ? time(down + 999) : time(run)}</span>`;
}

function Emotes({ list, send }) {
  const [open, setOpen] = useState(false);
  return html`<div class="emotes ${open ? 'open' : ''}">${open && list.map((e) => html`<button key=${e} aria-label=${e} onClick=${() => { send(e); setOpen(false); }}>${EMOTE[e]}</button>`)}<${IconBtn} icon="smile" label="☺" onClick=${() => setOpen(!open)}/></div>`;
}

function Result({ r, meta, conn, menu, change, map, next }) {
  const { w, won, saves, list } = r, g = w.game, ps = g.players, res = g.result, solo = ps.length === 1, level = w.options.level, online = w.online, win = res.winners;
  const title = solo ? (res.won ? t('won') : res.reason === 'time' ? t('losttime') : t('lostlives')) : res.reason === 'left' ? t('alone') : win.length > 1 ? t('draw') : w.you === win[0] || (w.you < 0 && !ps[win[0]].bot && ps.filter((p) => !p.bot).length === 1) ? t('youwon') : t('wins', { name: nameOf(ps[win[0]], win[0]) });
  const place = Math.min(...Object.values(saves).filter((x) => x > 0)), order = ps.map((p, i) => [p, i]).sort((a, b) => b[0].pairs - a[0].pairs || b[0].score - a[0].score), okLevel = level && (res.stars > 0);
  useEffect(() => onAction((a) => { if (a === 'pause') { menu(); return true; } return false; }), []);
  return html`<${Modal} kind="result ${won ? 'won' : 'lost'}"><div class="center"><h2>${title}</h2>${(solo || level) && html`<${Stars} n=${res.stars || 0}/>`}
    <ol class="final">${order.map(([p, i], k) => html`<li key=${i} class=${win.includes(i) ? 'win' : ''} style=${`--c:${p.bot ? CAST[p.bot].color : SEAT[i]}`}>${p.bot ? html`<${Face} who=${p.bot} mood=${win.includes(i) ? 'happy' : 'sad'}/>` : html`<span class="ava">${nameOf(p, i)[0]}</span>`}<b>${nameOf(p, i)}</b><small>${p.pairs} ${count(p.pairs, 'pairs')} · ${p.misses} ${count(p.misses, 'misses')}${p.best > 1 ? ` · ${t('beststreak').toLowerCase()} ${p.best}` : ''}</small><strong>${num(p.score)}</strong></li>`)}</ol>
    <p class="facts">${time(g.elapsed)}${res.bonus > 0 ? ` · ${t('bonus')} +${num(res.bonus)}` : ''}</p>
    ${Number.isFinite(place) ? html`<p class="placed">${t('place', { n: place })}</p>` : Object.keys(saves).length > 0 && html`<p class="note">${t('notop')}</p>`}
    <div class="stack">${level ? html`${okLevel && level < meta.levels.length && html`<${Btn} kind="big go" icon="play" onClick=${() => next(level + 1)}>${t('nextlevel')}<//>`}<${Btn} kind=${okLevel ? '' : 'big go'} onClick=${() => conn.act('again', { peek: settings.peek })}>${okLevel ? t('again') : t('retry')}<//><${Btn} kind="ghost" onClick=${map}>${t('tomap')}<//>`
      : online ? (w.host ? html`<${Btn} kind="big go" onClick=${() => conn.act('again', { peek: settings.peek })}>${t('again')}<//><${Btn} onClick=${() => conn.act('lobby')}>${t('tolobby')}<//>` : html`<p class="note pulse">${t('waiting')}</p>`)
      : html`<${Btn} kind="big go" icon="play" onClick=${() => conn.act('again', { peek: settings.peek })}>${t('again')}<//><${Btn} onClick=${change}>${t('change')}<//>`}<${Btn} kind="ghost" sound="back" onClick=${menu}>${t('menu')}<//>${framed && html`<${Btn} kind="ghost" icon="exit" onClick=${() => { conn.leave(); exitToLauncher(); }}>${t('exit')}<//>`}</div></div><//>`;
}
