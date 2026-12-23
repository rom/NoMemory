// Everything around the game: title, setup, map, lobby list, scores, help, settings.
import { useEffect, useMemo, useState } from '../vendor/preact-htm.js';
import { html, Flags, Icon, Btn, IconBtn, Sprite, Face, Choice, Toggle, Slider, Page, Backdrop, NameInput, Modal, framed, exitToLauncher, sillyName } from './ui.js';
import { t, text, pick, num, lang, LANGS } from './i18n.js';
import { settings, set, progress, clearProgress, DEFAULTS, DEFAULT_KEYS } from './store.js';
import { CAST, TIPS, LINES } from './lines.js';
import { HELP } from './help.js';
import { api } from './net.js';
import { sfx, music, speak } from './audio.js';
import { backURL, BACKS, ACCENT, accent, picURL, catalog } from './faces.js';
import { keyName } from './keys.js';

const rnd = (a) => a[Math.floor(Math.random() * a.length)];

// --- title --------------------------------------------------------------------------
function Logo({ cards }) {
  const letters = 'NoMemory'.split(''), [odd, setOdd] = useState({});
  useEffect(() => {
    const id = setInterval(() => { const i = Math.floor(Math.random() * 8); setOdd({ [i]: rnd(cards).id }); sfx('flip'); setTimeout(() => setOdd({}), 1500); }, 3200);
    return () => clearInterval(id);
  }, []);
  return html`<h1 class="logo" aria-label="NoMemory">${letters.map((l, i) => html`<span key=${i} class="tile ${odd[i] ? 'odd' : ''}" style=${`--i:${i}`} aria-hidden="true"><i class="l">${l}</i><i class="p" style=${odd[i] ? `background-image:url(${picURL(odd[i])})` : ''}></i></span>`)}</h1>`;
}

export function Title({ meta, go }) {
  const [scene, setScene] = useState(() => rnd(meta.scenes)), [tip, setTip] = useState(() => rnd(TIPS)), [star, setStar] = useState({ who: 'goldie', mood: 'idle', say: null });
  const cards = useMemo(() => meta.cards.filter((c) => meta.decks.find((d) => d.id === c.deck).series === 'kids'), []);
  useEffect(() => {
    music('title', 1);
    const a = setInterval(() => setScene((s) => rnd(meta.scenes.filter((x) => x !== s))), 14000), b = setInterval(() => setTip(rnd(TIPS)), 7000);
    return () => { clearInterval(a); clearInterval(b); };
  }, []);
  useEffect(() => {
    const id = setInterval(() => setStar((s) => { const who = rnd(Object.keys(CAST).filter((x) => x !== s.who)); return { who, mood: rnd(['idle', 'think', 'happy']), say: null }; }), 9000);
    return () => clearInterval(id);
  }, []);
  const poke = () => { const l = pick(rnd(LINES[star.who][rnd(['start', 'miss', 'match'])])); speak(star.who, l); setStar({ ...star, mood: 'talk', say: l }); };
  const main = [['solo', 'play'], ['bots', 'gear'], ['hotseat', 'smile'], ...(meta.online ? [['online', 'full']] : []), ['campaign', 'cup']];
  const pics = { solo: 'alarmclock', bots: null, hotseat: null, online: null, campaign: null };
  return html`<div class="title"><${Backdrop} scene=${scene}/>
    <div class="top">${framed && html`<${Btn} icon="exit" kind="ghost" onClick=${exitToLauncher}>${t('exit')}<//>`}<span class="sp"></span><${Flags}/></div>
    <div class="hero"><${Logo} cards=${cards}/><p class="tag">${t('tagline')}</p></div>
    <button class="star" onClick=${poke} aria-label=${pick(CAST[star.who].name)}>${star.say && html`<span class="bubble" key=${star.say}>${star.say}</span>`}<${Sprite} key=${star.who} who=${star.who} mood=${star.mood}/></button>
    <nav class="menu">${main.map(([id], i) => html`<button key=${id} class="entry e-${id}" style=${`--i:${i}`} onClick=${() => { sfx('click'); go(id === 'campaign' ? 'map' : id === 'online' ? 'online' : 'setup', { mode: id }); }}><${MenuPic} id=${id}/><span><b>${t(id)}</b><small>${t(id + '_d')}</small></span></button>`)}
      <div class="minor"><${Btn} icon="cup" kind="ghost" onClick=${() => go('scores')}>${t('scores')}<//><${Btn} icon="help" kind="ghost" onClick=${() => go('help')}>${t('help')}<//><${Btn} icon="gear" kind="ghost" onClick=${() => go('settings')}>${t('settings')}<//><${Btn} icon="film" kind="ghost" onClick=${() => go('film', { name: 'intro' })}>${t('film')}<//><${Btn} icon="play" kind="ghost" onClick=${() => go('demo')}>${t('demo')}<//></div></nav>
    <p class="tip" key=${tip[0]}>${pick(tip)}</p><small class="ver">${meta.version}</small></div>`;
}
const MenuPic = ({ id }) => html`<span class="mpic" aria-hidden="true">${{ solo: ['owl', 'cinnamonbun'], bots: ['robot', 'alien'], hotseat: ['teddy', 'sportscar'], online: ['smartphone', 'laptop'], campaign: ['lighthouse', 'rocket'] }[id].filter((c) => catalog.cards.has(c)).map((c) => html`<i key=${c} style=${`background-image:url(${picURL(c)})`}></i>`)}</span>`;

// --- setup ----------------------------------------------------------------------------
export function initial(meta, mode) {
  const d = meta.defaults, l = settings.last || {}, ok = (list, v, def) => (list.some((x) => (x.id || x) === v) ? v : def);
  const diff = ok(meta.difficulties, l.difficulty, d.difficulty);
  return { mode, difficulty: diff, preset: l.preset === 'custom' ? 'custom' : ok(meta.presets, l.preset, d.preset), rules: l.rules || meta.presets[0].rules, series: ok(meta.series, l.series, d.series), scene: l.scene === '' ? '' : ok(meta.scenes, l.scene, d.scene || ''), decks: (l.decks || []).filter((x) => meta.decks.some((k) => k.id === x)), bots: (l.bots || []).filter((x) => CAST[x]) };
}
export function remember(o) { set({ last: { difficulty: o.difficulty, preset: o.preset, rules: o.rules, series: o.series, scene: o.scene, decks: o.decks, bots: o.bots } }); }

const Section = ({ title, children, note }) => html`<section class="card-sec"><h2>${title}</h2>${note && html`<p class="note">${note}</p>`}${children}</section>`;
const SERIES_PICS = { kids: ['owl', 'semla', 'robot'], grownup: ['sportscar', 'espresso', 'laptop'], mix: ['owl', 'sportscar', 'semla'] };

/** The choices common to all kinds of games. */
export function GameOptions({ meta, o, up }) {
  const rules = o.preset === 'custom' ? o.rules : meta.presets.find((p) => p.id === o.preset)?.rules || o.rules, setRule = (k, v) => up({ preset: 'custom', rules: { ...rules, [k]: v } });
  const decks = meta.decks.filter((d) => o.series === 'mix' || d.series === o.series), pics = (s) => { const have = SERIES_PICS[s].filter((c) => catalog.cards.has(c)); const of = meta.cards.filter((c) => s === 'mix' || meta.decks.find((d) => d.id === c.deck).series === s); while (have.length < 3) have.push(of[(have.length * 41) % of.length].id); return have; };
  return html`
  <${Section} title=${t('series')}><${Choice} kind="tiles three" label=${t('series')} value=${o.series} onChange=${(v) => up({ series: v, decks: [] })} options=${meta.series.map((s) => ({ id: s, name: t('series_' + s), desc: t(`series_${s}_d`), pic: html`<span class="fan">${pics(s).map((c) => html`<i style=${`background-image:url(${picURL(c)})`}></i>`)}</span>` }))}/><//>
  <${Section} title=${t('difficulty')}><${Choice} kind="tiles diff" label=${t('difficulty')} value=${o.difficulty} onChange=${(v) => up({ difficulty: v })} options=${meta.difficulties.map((d) => ({ id: d.id, name: t(d.id), desc: `${t('cards_n', { n: d.pairs * 2 })} · ${d.peek ? t('peek_n', { n: settings.peek || d.peek }) : t('nopeek')}`, pic: html`<${Face} who=${d.bot}/>` }))}/><//>
  <${Section} title=${t('ruleset')}><${Choice} kind="tiles rules" label=${t('ruleset')} value=${o.preset} onChange=${(v) => up(v === 'custom' ? { preset: v, rules } : { preset: v })} options=${[...meta.presets.map((p) => p.id), 'custom'].map((p) => ({ id: p, name: t(p), desc: t(p + '_d') }))}/>
    ${o.preset === 'custom' && html`<div class="own"><label>${t('r_match')}<${Choice} label=${t('r_match')} value=${rules.match} onChange=${(v) => setRule('match', v)} options=${[['pairs', 'r_pairs'], ['triplets', 'triplets'], ['words', 'words'], ['twins', 'twins']].map(([id, n]) => ({ id, name: t(n) }))}/></label>
      <div class="toggles">${['extraTurn', 'peek', 'lives', 'sprint', 'chaos', 'penalty'].map((k) => html`<${Toggle} key=${k} label=${t('r_' + k)} value=${!!rules[k]} onChange=${(v) => setRule(k, v)}/>`)}<${Toggle} label=${t('r_restless')} value=${rules.restless > 0} onChange=${(v) => setRule('restless', v ? 2 : 0)}/></div></div>`}<//>
  <${Section} title=${t('scene')}><${Choice} kind="tiles scenes" label=${t('scene')} value=${o.scene} onChange=${(v) => { up({ scene: v }); }} options=${['', ...meta.scenes].map((s) => ({ id: s, name: s ? t(s) : t('surprise'), pic: html`<span class="thumb ${s ? '' : 'q'}" style=${s ? `background-image:url(assets/scenes/${s}-small.webp)` : ''}></span>` }))}/><//>
  <${Section} title=${t('decks')}><${Choice} label=${t('decks')} value=${o.decks.length ? 'own' : 'any'} onChange=${(v) => up({ decks: v === 'any' ? [] : decks.slice(0, 2).map((d) => d.id) })} options=${[{ id: 'any', name: t('decks_surprise') }, { id: 'own', name: t('decks_choose') }]}/>
    ${o.decks.length > 0 && html`<div class="decks">${decks.map((d) => { const on = o.decks.includes(d.id), c = meta.cards.find((x) => x.deck === d.id); return html`<button key=${d.id} type="button" aria-pressed=${on} class="deck ${on ? 'on' : ''}" style=${`--l:${d.light};--k:${d.dark}`} onClick=${() => { sfx('click'); const n = on ? o.decks.filter((x) => x !== d.id) : [...o.decks, d.id]; if (n.length) up({ decks: n }); }}><i style=${`background-image:url(${picURL(c.id)})`}></i><b>${text(d.name)}</b></button>`; })}</div>`}<//>`;
}

export const ViewChoice = () => html`<${Choice} label=${t('view')} value=${settings.view} onChange=${(v) => set({ view: v })} options=${[{ id: '2d', name: t('v2d') }, { id: '3d', name: t('v3d') }]}/>`;

export function Setup({ meta, mode, go, play }) {
  const [o, setO] = useState(() => initial(meta, mode)), up = (p) => setO((x) => ({ ...x, ...p }));
  const [names, setNames] = useState(() => { const p = [...(settings.players || [''])]; while (p.length < 2) p.push(''); return mode === 'hotseat' ? p : p.slice(0, 1); });
  const dflt = meta.difficulties.find((d) => d.id === o.difficulty).bot, bots = o.bots.length ? o.bots : [dflt], [busy, setBusy] = useState(false);
  const start = async () => {
    setBusy(true); remember(o);
    set({ players: mode === 'hotseat' ? names : [names[0], ...(settings.players || []).slice(1)] });
    const pl = names.map((n, i) => ({ name: n.trim() || (mode === 'hotseat' ? t('player', { n: i + 1 }) : sillyName()) }));
    if (mode === 'bots') pl.push(...bots.map((bot) => ({ name: '', bot })));
    if (!(await play({ mode, difficulty: o.difficulty, preset: o.preset, rules: o.rules, series: o.series, scene: o.scene, decks: o.decks, players: pl }))) setBusy(false);
  };
  return html`<${Page} title=${t(mode)} scene=${o.scene || 'kindergarten'} onBack=${() => go('title')} foot=${html`<${ViewChoice}/><${Btn} kind="big go" disabled=${busy} onClick=${start}>${t('start')}<//>`}>
    <${Section} title=${t('whoplays')}><div class="names">${names.map((n, i) => html`<div key=${i} class="who" style=${`--c:${SEAT[i]}`}><${NameInput} value=${n} label=${mode === 'hotseat' ? t('player', { n: i + 1 }) : t('yourname')} onChange=${(v) => setNames(names.map((x, k) => (k === i ? v : x)))}/>${mode === 'hotseat' && names.length > 2 && html`<${IconBtn} icon="close" label=${t('remove')} onClick=${() => setNames(names.filter((_, k) => k !== i))}/>`}</div>`)}${mode === 'hotseat' && names.length < meta.maxPlayers && html`<${Btn} icon="plus" kind="ghost" onClick=${() => setNames([...names, ''])}>${t('addplayer')}<//>`}</div><//>
    ${mode === 'bots' && html`<${Section} title=${t('opponents')} note=${t('opponents_d')}><div class="cast">${meta.bots.map(({ id }) => html`<button key=${id} type="button" class="actor ${bots.includes(id) ? 'on' : ''}" aria-pressed=${bots.includes(id)} style=${`--c:${CAST[id].color}`} onClick=${() => { sfx('click'); const n = bots.includes(id) ? bots.filter((x) => x !== id) : [...bots, id].slice(-3); if (n.length) { up({ bots: n }); if (n.includes(id)) speak(id, pick(CAST[id].about)); } }}><${Sprite} who=${id} mood=${bots.includes(id) ? 'happy' : 'idle'}/><b>${pick(CAST[id].name)}</b><small>${pick(CAST[id].about)}</small></button>`)}</div><//>`}
    <${GameOptions} meta=${meta} o=${o} up=${up}/><//>`;
}
export const SEAT = ['#ff4f81', '#2f9bff', '#17b890', '#ff9f1c', '#9b5de5', '#c8b900'];

// --- the campaign -------------------------------------------------------------------------
export function MapScreen({ meta, go, play }) {
  const [ask, setAsk] = useState(false), st = progress.stars, total = Object.values(st).reduce((a, b) => a + b, 0), next = meta.levels.find((l) => !st[l.n])?.n || 0, [o, setO] = useState(() => initial(meta, 'campaign'));
  const start = (l) => { remember(o); play({ mode: 'campaign', level: l.n, series: o.series, players: [{ name: (settings.players?.[0] || '').trim() || sillyName() }] }); };
  useEffect(() => { document.querySelector('.lv.next')?.scrollIntoView({ block: 'center' }); }, []);
  return html`<${Page} title=${t('campaign')} scene=${meta.levels[Math.max(0, (next || 35) - 1)].scene} onBack=${() => go('title')} kind="mapp" foot=${html`<span class="total"><${Stars} n=${1} of=${1}/> ${t('stars_n', { n: total, m: meta.levels.length * 3 })}</span><${Choice} label=${t('series')} value=${o.series} onChange=${(v) => setO({ ...o, series: v })} options=${meta.series.map((s) => ({ id: s, name: t('series_' + s) }))}/>${total > 0 && html`<${Btn} kind="ghost" onClick=${() => setAsk(true)}>${t('reset')}<//>`}`}>
    ${meta.scenes.map((s) => html`<section key=${s} class="stop" style=${`background-image:url(assets/scenes/${s}-small.webp)`}><h2>${t(s)}</h2><div class="lvs">${meta.levels.filter((l) => l.scene === s).map((l) => { const open = l.n === 1 || st[l.n - 1] || st[l.n]; return html`<button key=${l.n} class="lv ${l.bots ? 'boss' : ''} ${l.n === next ? 'next' : ''} ${open ? '' : 'locked'}" disabled=${!open} title=${open ? t(l.preset + '_d') : t('locked')} onClick=${() => { sfx('click'); start(l); }}>${l.bots ? html`<${Face} who=${l.bots[0]}/>` : html`<span class="no">${open ? l.n : html`<${Icon} n="lock"/>`}</span>`}<b>${l.bots ? t('boss') : t(l.preset)}</b><${Stars} n=${st[l.n] || 0}/></button>`; })}</div></section>`)}
    ${ask && html`<${Modal} title=${t('reset')} onClose=${() => setAsk(false)}><p>${t('resetq')}</p><div class="row"><${Btn} kind="big" onClick=${() => { clearProgress(); setAsk(false); }}>${t('yes')}<//><${Btn} kind="ghost" onClick=${() => setAsk(false)}>${t('cancel')}<//></div><//>`}<//>`;
}
export const Stars = ({ n, of = 3 }) => html`<span class="stars" aria-label=${n + '/' + of}>${[...Array(of)].map((_, i) => html`<svg key=${i} class=${i < n ? 'on' : ''} viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l3 6.700 7.200.7-5.500 4.800 1.700 7.100L12 17.500 5.600 21.300l1.700-7.100L1.800 9.400 9 8.700z"/></svg>`)}</span>`;

// --- online ---------------------------------------------------------------------------------
export function Online({ meta, go, create, join, code: given }) {
  const [name, setName] = useState(settings.players?.[0] || ''), [code, setCode] = useState(given || ''), [list, setList] = useState(null), [open, setOpen] = useState(true), [o, setO] = useState(() => initial(meta, 'online'));
  useEffect(() => { let live = true; const f = () => api('api/rooms').then((r) => live && setList(r.rooms)).catch(() => live && setList([])); f(); const id = setInterval(f, 4000); return () => { live = false; clearInterval(id); }; }, []);
  const who = () => { set({ players: [name, ...(settings.players || []).slice(1)] }); return name.trim() || sillyName(); };
  return html`<${Page} title=${t('online')} scene="cafe" onBack=${() => go('title')}>
    <${Section} title=${t('whoplays')}><div class="names"><div class="who" style=${`--c:${SEAT[0]}`}><${NameInput} value=${name} label=${t('yourname')} onChange=${setName}/></div></div><//>
    <div class="two"><${Section} title=${t('join')}><form class="row" onSubmit=${(e) => { e.preventDefault(); if (code.length === 4) join(code, who()); }}><input class="code" type="text" maxlength="4" autocapitalize="characters" autocomplete="off" spellcheck="false" placeholder="ABCD" aria-label=${t('code')} value=${code} onInput=${(e) => setCode(e.target.value.toUpperCase().replace(/[^A-Z]/g, ''))}/><button class="btn big" disabled=${code.length !== 4}><span>${t('joinbtn')}</span></button></form><//>
    <${Section} title=${t('create')}><${Toggle} label=${t('openlist')} value=${open} onChange=${setOpen}/><${Btn} kind="big go" onClick=${() => create({ mode: 'online', difficulty: o.difficulty, preset: o.preset, rules: o.rules, series: o.series, scene: o.scene, decks: o.decks }, who(), open)}>${t('create')}<//><//></div>
    <${Section} title=${t('opentables')}>${list && !list.length && html`<p class="note">${t('noopen')}</p>`}<div class="tables">${(list || []).map((r) => html`<button key=${r.room} class="tbl" onClick=${() => { sfx('click'); join(r.room, who()); }}><b>${r.host || '???'}</b><span>${r.players} / ${meta.maxPlayers}</span><small>${t(r.difficulty)} · ${t(r.preset)} · ${t('series_' + r.series)}</small></button>`)}</div><//><//>`;
}

export function Lobby({ meta, view, conn, leave }) {
  const [copied, setCopied] = useState(false), v = view, link = `${location.origin}${location.pathname}?join=${v.room}`, o = { ...v.options, decks: v.options.decks || [], bots: [] };
  const up = (p) => conn.act('options', { options: { ...v.options, ...p, decks: p.decks ?? v.options.decks ?? [], players: [] } });
  return html`<${Page} title=${t('online')} scene=${o.scene || 'cafe'} onBack=${leave} foot=${v.host ? html`${v.lobby.length < 2 && html`<span class="note">${t('needtwo')}</span>`}<${ViewChoice}/><${Btn} kind="big go" disabled=${v.lobby.length < 2} onClick=${() => conn.act('start')}>${t('start')}<//>` : html`<span class="note pulse">${t('waiting')}</span><${ViewChoice}/>`}>
    <${Section} title=${t('sharecode')}><div class="share"><output class="bigcode">${v.room}</output><${Btn} kind="ghost" onClick=${async () => { try { await navigator.clipboard.writeText(link); } catch { prompt('', link); } setCopied(true); setTimeout(() => setCopied(false), 1500); }}>${copied ? t('copied') : t('copylink')}<//></div>${v.host && html`<${Toggle} label=${t('openlist')} value=${v.open} onChange=${(x) => conn.act('open', { open: x })}/>`}<//>
    <${Section} title=${t('whoplays')}><ul class="seats">${v.lobby.map((p, i) => html`<li key=${i} class=${p.off ? 'off' : ''} style=${`--c:${p.bot ? CAST[p.bot].color : SEAT[i]}`}>${p.bot ? html`<${Face} who=${p.bot}/>` : html`<span class="ava">${(p.name || '?')[0]}</span>`}<b>${p.bot ? pick(CAST[p.bot].name) : p.name || '???'}</b>${p.host && html`<small>${t('host')}</small>`}${p.you && html`<small>${t('you')}</small>`}${p.bot && v.host && html`<${IconBtn} icon="close" label=${t('remove')} onClick=${() => conn.act('dropbot', { bot: p.bot })}/>`}</li>`)}</ul>
      ${v.host && v.lobby.length < meta.maxPlayers && html`<div class="addbot"><span class="note">${t('addbot')}</span>${meta.bots.filter((b) => !v.lobby.some((p) => p.bot === b.id)).map((b) => html`<button key=${b.id} title=${pick(CAST[b.id].name)} aria-label=${pick(CAST[b.id].name)} onClick=${() => { sfx('click'); conn.act('addbot', { bot: b.id }); }}><${Face} who=${b.id}/></button>`)}</div>`}<//>
    ${v.host ? html`<${GameOptions} meta=${meta} o=${o} up=${up}/>` : html`<${Section} title=${t('rules')}><p>${t(o.difficulty)} · ${t(o.preset)} · ${t('series_' + o.series)} · ${o.scene ? t(o.scene) : t('surprise')}</p><p class="note">${t(o.preset + '_d')}</p><//>`}<//>`;
}

// --- scores ----------------------------------------------------------------------------------
export function Scores({ meta, go }) {
  const [d, setD] = useState('all'), [e, setE] = useState(null);
  useEffect(() => { let live = true; setE(null); api('api/scores?difficulty=' + d).then((r) => live && setE(r.entries || [])).catch(() => live && setE([])); return () => { live = false; }; }, [d]);
  return html`<${Page} title=${t('scores')} scene="lounge" onBack=${() => go('title')}><${Choice} label=${t('difficulty')} value=${d} onChange=${setD} options=${['all', ...meta.difficulties.map((x) => x.id)].map((id) => ({ id, name: t(id) }))}/>
    <${ScoreTable} entries=${e} all=${d === 'all'}/><//>`;
}
export const ScoreTable = ({ entries, all, mark }) => html`<section class="card-sec">${entries && !entries.length && html`<div class="empty"><${Sprite} who="goldie" mood="sad"/><p>${t('noscores')}</p></div>`}<ol class="top">${(entries || []).map((s, i) => html`<li key=${i} class=${`p${i + 1} ${mark === i + 1 ? 'mark' : ''}`} style=${`--i:${i}`}><i>${i + 1}</i><b>${s.name}</b><small>${all ? t(s.difficulty) + ' · ' : ''}${t(s.preset || 'classic')} · ${new Date(s.date).toLocaleDateString(lang())}</small><strong>${num(s.score)}</strong></li>`)}</ol></section>`;

// --- help --------------------------------------------------------------------------------------
export function HelpText() {
  const [id, setId] = useState('game'), sec = HELP.find((h) => h[0] === id), body = pick(sec[2]);
  return html`<div class="help"><${Choice} label=${t('help')} value=${id} onChange=${setId} options=${HELP.map((h) => ({ id: h[0], name: pick(h[1]) }))}/><article class="card-sec" key=${id}><h2>${pick(sec[1])}</h2>
    ${id === 'cast' ? html`<div class="castlist">${Object.entries(CAST).map(([k, c]) => html`<div key=${k} style=${`--c:${c.color}`} onClick=${() => speak(k, pick(c.about))}><${Sprite} who=${k} mood="idle"/><h3>${pick(c.name)}</h3><p>${pick(c.about)}</p></div>`)}</div>`
      : id === 'controls' ? html`<table><tbody>${Object.keys(DEFAULT_KEYS).map((k) => html`<tr key=${k}><td>${t('k_' + k)}</td><td>${settings.keys[k].map((x) => html`<kbd>${keyName(x)}</kbd> `)}</td></tr>`)}</tbody></table><p>${pick(['Mouse and touch: tap a card. Gamepad: the stick or the arrows move, A turns, X gives a hint, Y changes the view, Start pauses. The keys can be changed in Settings.', 'Mus och pekskärm: tryck på ett kort. Handkontroll: spak eller pilar flyttar, A vänder, X ger ledtråd, Y byter vy, Start pausar. Tangenterna kan ändras i Inställningar.'])}</p>`
      : html`<div dangerouslySetInnerHTML=${{ __html: body }}></div>`}</article></div>`;
}
export const Help = ({ go }) => html`<${Page} title=${t('help')} scene="garden" onBack=${() => go('title')}><${HelpText}/><//>`;

// --- settings -------------------------------------------------------------------------------------
export function SettingsForm() {
  const [tab, setTab] = useState('general'), [wait, setWait] = useState(null), s = settings;
  useEffect(() => {
    if (!wait) return;
    const f = (e) => { e.preventDefault(); e.stopPropagation(); const keys = {}; for (const [k, v] of Object.entries(s.keys)) keys[k] = k === wait ? v : v.filter((c) => c !== e.code); keys[wait] = [e.code, ...s.keys[wait].filter((c) => c !== e.code)].slice(0, 2); for (const k of Object.keys(keys)) if (!keys[k].length) keys[k] = DEFAULT_KEYS[k].filter((c) => !Object.values(keys).flat().includes(c)); set({ keys }); setWait(null); };
    addEventListener('keydown', f, true); return () => removeEventListener('keydown', f, true);
  }, [wait]);
  const Row = ({ label, children }) => html`<div class="setrow"><span>${label}</span>${children}</div>`;
  const pills = (key, ids, name) => html`<${Choice} label=${t(key)} value=${s[key]} onChange=${(v) => set({ [key]: v })} options=${ids.map((id) => ({ id, name: name(id) }))}/>`;
  return html`<div class="settings"><${Choice} label=${t('settings')} value=${tab} onChange=${setTab} options=${['general', 'look', 'sound', 'keys'].map((id) => ({ id, name: t('s_' + id) }))}/><section class="card-sec">
    ${tab === 'general' && html`<${Row} label=${t('language')}><div class="row"><${Flags}/><${Choice} label=${t('language')} value=${lang()} onChange=${(v) => set({ lang: v })} options=${LANGS.map(([id, name]) => ({ id, name }))}/></div><//><${Row} label=${t('view')}><${ViewChoice}/><//><${Row} label=${t('textsize')}>${pills('text', [0.85, 1, 1.2, 1.45], (x) => Math.round(x * 100) + ' %')}<//><${Row} label=${t('motion')}>${pills('motion', ['auto', 'full', 'less'], (x) => t('m_' + x))}<//><${Row} label=${t('peek')}><div>${pills('peek', [0, 3, 5, 10, 15, 20, 30, 60], (x) => x ? x + ' s' : t('automatic'))}<p class="note">${t('peek_d')}</p></div><//><${Row} label=${t('quality')}>${pills('quality', ['auto', 'low', 'medium', 'high'], (x) => t(x === 'auto' ? 'automatic' : x))}<//>
      <div class="toggles"><${Toggle} label=${t('names')} value=${s.names} onChange=${(v) => set({ names: v })}/><${Toggle} label=${t('bubbles')} value=${s.bubbles} onChange=${(v) => set({ bubbles: v })}/><${Toggle} label=${t('films')} value=${s.films} onChange=${(v) => set({ films: v })}/></div><${Btn} kind="ghost" onClick=${() => set({ ...DEFAULTS, lang: s.lang, players: s.players, last: s.last, introSeen: true })}>${t('resetall')}<//>`}
    ${tab === 'look' && html`<${Row} label=${t('theme')}><${Choice} kind="pills themes" label=${t('theme')} value=${s.theme} onChange=${(v) => set({ theme: v, accent: '' })} options=${Object.keys(ACCENT).map((id) => ({ id, name: t(id), pic: html`<i class="sw t-${id}"></i>` }))}/><//><${Row} label=${t('accent')}><div class="row"><input type="color" value=${accent()} aria-label=${t('accent')} onInput=${(e) => set({ accent: e.target.value })}/><${Btn} kind="ghost" disabled=${!s.accent} onClick=${() => set({ accent: '' })}>${t('automatic')}<//></div><//>
      <${Row} label=${t('cardback')}><${Choice} kind="tiles backs" label=${t('cardback')} value=${s.back} onChange=${(v) => set({ back: v })} options=${BACKS.map((id) => ({ id, name: t('b_' + id), pic: html`<span class="thumb sq" style=${`background-image:url(${backURL(id, s.backColor || accent(), 192)})`}></span>` }))}/><//><${Row} label=${t('backcolor')}><div class="row"><input type="color" value=${s.backColor || accent()} aria-label=${t('backcolor')} onInput=${(e) => set({ backColor: e.target.value })}/><${Btn} kind="ghost" disabled=${!s.backColor} onClick=${() => set({ backColor: '' })}>${t('automatic')}<//></div><//>`}
    ${tab === 'sound' && html`${['music', 'sfx', 'voices'].map((k) => html`<${Slider} key=${k} label=${t(k)} value=${s[k]} onChange=${(v) => set({ [k]: v })}/>`)}<${Toggle} label=${t('mute')} value=${s.mute} onChange=${(v) => set({ mute: v })}/>`}
    ${tab === 'keys' && html`<table class="keys"><tbody>${Object.keys(DEFAULT_KEYS).map((k) => html`<tr key=${k}><td>${t('k_' + k)}</td><td><button class="keybtn ${wait === k ? 'wait' : ''}" onClick=${() => { sfx('click'); setWait(k); }}>${wait === k ? t('presskey') : s.keys[k].map((x) => html`<kbd>${keyName(x)}</kbd>`)}</button></td></tr>`)}</tbody></table><${Btn} kind="ghost" onClick=${() => set({ keys: DEFAULT_KEYS })}>${t('resetkeys')}<//>`}
  </section></div>`;
}
export const Settings = ({ go }) => html`<${Page} title=${t('settings')} scene="club" onBack=${() => go('title')}><${SettingsForm}/><//>`;
