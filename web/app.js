'use strict';
// Draws what app.py reports. Names and notes come from the Workshop, so text only ever goes in through textContent.
const $ = id => document.getElementById(id);
const WORT = { laeuft: 'In Verarbeitung', verloren: 'Verloren', stau: 'Workshop steht', unklar: 'Unklar', abgebrochen: 'Abgebrochen', bestellt: 'Auftrag wartet' };
const RANG = { verloren: 0, stau: 1, laeuft: 2, bestellt: 3, unklar: 4 };
let S = null, seq = 0;
const auf = new Set();

function el(tag, attr = {}, ...kinder) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attr)) {
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'style') Object.assign(e.style, v);
    else if (v !== false && v != null) e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kinder.filter(k => k != null && k !== false && k !== ''));
  return e;
}
const ruf = (name, ...a) => window.pywebview.api[name](...a);
const zahl = x => SPRACHE === 'en' ? x.toFixed(1) : x.toFixed(1).replace('.', ',');
const mehrzahl = (n, eins, viele) => n === 1 ? T(eins) : T(viele, n);
const alter = z => (Date.now() - new Date(z)) / 36e5;
const uhr = z => {
  const t = new Date(z), jetzt = new Date(), ort = SPRACHE === 'en' ? 'en-GB' : 'de-DE';
  if (t.toDateString() === jetzt.toDateString()) return T('heute {0}', t.toLocaleTimeString(ort, { hour: '2-digit', minute: '2-digit' }));
  const tag = { day: '2-digit', month: '2-digit' };
  return t.toLocaleString(ort, jetzt - t < 2e10 ? { ...tag, hour: '2-digit', minute: '2-digit' } : { ...tag, year: 'numeric' });
};
const seit = h => h < 1 ? T('vor {0} Min', Math.max(0, Math.round(h * 60))) : h < 48 ? T('vor {0} Std', zahl(h)) : T('vor {0} Tagen', Math.round(h / 24));

// ---------- time scale, the same for every open push ----------
const ende = () => Math.max(4.5, Math.ceil(S.tempo.grenze + 1));
const pos = h => Math.min(100, h / ende() * 100) + '%';
function raster() {
  const t = S.tempo, r = [];
  if (t.median) r.push(el('div', { class: 'ueblich', style: { left: pos(t.von), width: `calc(${pos(t.bis)} - ${pos(t.von)})` } }));
  for (let h = 0; h < ende(); h++) r.push(el('div', { class: 'stunde', style: { left: pos(h) } }));
  r.push(el('div', { class: 'grenze', style: { left: pos(t.grenze) } }));
  return r;
}
function skala() {
  const t = S.tempo, r = [];
  for (let h = 0; h < ende(); h++) r.push(el('span', { class: h ? '' : 'null', style: { left: pos(h) } }, h ? T('{0} Std', h) : T('Push')));
  if (t.median) r.push(el('span', { class: 'oben', style: { left: `calc((${pos(t.von)} + ${pos(t.bis)}) / 2)` } }, T('üblich')));
  r.push(el('span', { class: 'oben rot', style: { left: pos(t.grenze) } }, T('zu lange')));
  $('skala').replaceChildren(...r);
}

// ---------- rows ----------
function schalter(guid, name, feld, an, danach) {
  const ziel = feld === 'aus' ? !an : an;
  return el('button', { class: 'klein-schalter', role: 'switch', 'aria-checked': String(ziel), 'data-key': feld + guid, 'aria-label': feld === 'aus' ? T('{0} überwachen', name) : T('{0} pushen, bis es live ist', name),
    onclick: e => { e.stopPropagation(); ruf('einstellen', guid, feld, !an).then(danach || holen); } }, el('i'));
}
function umschalten(guid) { auf.has(guid) ? auf.delete(guid) : auf.add(guid); lage(); }
const liveText = z => z.live ? T('live {0}', z.live.version) + (z.live.seit ? ', ' + uhr(z.live.seit) : '') : T('noch nie live');
const neuText = n => n.art === 'geaendert' ? T('{0} anders als {1}', mehrzahl(n.anzahl, '1 Datei', '{0} Dateien'), n.basis) : n.art === 'vermutlich' ? T('{0} neuer als der Push von {1}', mehrzahl(n.anzahl, '1 Datei', '{0} Dateien'), n.basis) : '';
const pushKnopf = (z, text = T('Update pushen')) => el('button', { class: 'knopf', 'data-key': 'p' + z.guid, onclick: e => { e.stopPropagation(); pushFenster(z.guid); } }, text);

function mehr(z) {
  const d = el('div', { class: 'mehr' });
  if (z.uploads.length) {
    d.append(el('table', {}, el('tr', {}, ...[T('Version'), T('Gepusht'), T('Stand'), T('Änderungstext')].map(x => el('th', {}, x))),
      ...z.uploads.slice(0, 8).map(u => el('tr', {},
        el('td', {}, u.da ? el('button', { title: T('Ordner dieses Pushs öffnen'), onclick: () => ruf('ordner', z.guid, u.version) }, u.version) : u.version),
        el('td', {}, uhr(u.zeit)), el('td', {}, u.belegt ? P(u.lage) : T('{0}, ohne Beleg im Log', P(u.lage))), el('td', { class: 'notiz' }, u.notiz.length > 260 ? u.notiz.slice(0, 260) + ' …' : u.notiz)))));
  } else d.append(el('p', { class: 'leise' }, T('Auf diesem Rechner ist kein Push dieser Mod mehr gespeichert.')));
  if (z.neu.anzahl) {
    d.append(el('p', {}, z.neu.art === 'vermutlich' ? T('{0}. Nur nach Dateidatum geschätzt, weil die Live-Version hier nicht zum Vergleich liegt.', neuText(z.neu)) : neuText(z.neu) + ':'));
    d.append(el('ul', { class: 'dateien' }, ...z.neu.dateien.slice(0, 60).map(([n, was]) => el('li', {}, el('b', {}, n), ' ' + P(was))), z.neu.anzahl > 60 ? el('li', {}, T('und {0} weitere', z.neu.anzahl - 60)) : null));
  }
  d.append(el('div', { class: 'knoepfe' },
    el('button', { class: 'knopf', onclick: () => ruf('seite', z.guid) }, T('Workshop-Seite öffnen')),
    z.live && z.neu.anzahl ? pushKnopf(z) : null,
    z.auftrag ? el('button', { class: 'knopf', onclick: () => ruf('abbestellen', z.guid).then(holen) }, T('Auftrag {0} zurücknehmen', z.auftrag.version)) : null,
    z.neu.art === 'ohne' ? el('span', { class: 'leise' }, T('Kein Projekt auf diesem Rechner, deshalb nur Anzeige.')) : null));
  return d;
}
function rahmen(z, art, kurz, ...spalten) {
  const offen = auf.has(z.guid);
  return el('article', { class: `mod zu-oeffnen art-${art}` }, el('div', { class: 'reihe' + (kurz ? ' kurz' : ''), onclick: () => umschalten(z.guid) }, ...spalten), offen ? mehr(z) : null);
}
const name = (z, ...zeilen) => el('button', { class: 'name', 'aria-expanded': String(auf.has(z.guid)), 'data-key': 'n' + z.guid }, el('b', {}, z.name), ...zeilen.filter(Boolean).map(t => el('span', {}, t)));

function offeneZeile(z) {
  const art = gruppe(z) === 'bestellt' ? 'bestellt' : z.art, h = z.zeit ? alter(z.zeit) : 0;
  const auftrag = (S.an && z.nachschub && z.pushes) || z.auftrag ? T('Auftrag: pushen, bis {0} live ist. Bisher {1}.', z.auftrag ? z.auftrag.version : z.hoch, mehrzahl(z.pushes, '1 Push', '{0} Pushes')) : z.pushes > 1 ? T('{0} bisher.', T('{0} Pushes', z.pushes)) : '';
  return rahmen(z, art, false,
    name(z, liveText(z), art === 'bestellt' ? T('Auftrag {0}', z.auftrag.version) : z.zeit && T('gepusht {0}, {1}', z.hoch, uhr(z.zeit))),
    el('div', { class: 'bahn', role: 'img', 'aria-label': z.zeit ? T('gepusht {0}', seit(h)) : T('noch nicht gepusht') }, ...raster(),
      art !== 'bestellt' && z.zeit ? el('div', { class: 'balken' + (h > ende() ? ' drueber' : ''), 'data-zeit': z.zeit, style: { width: pos(h) } }) : null),
    el('div', { class: 'stand' }, el('b', {}, T(WORT[art])),
      el('span', {}, P(z.grund) || (art === 'bestellt' ? (S.an ? T('wird gleich gepusht') : T('startet, sobald der Wächter an ist')) : P(z.text))),
      auftrag && el('span', {}, auftrag), z.neu.anzahl ? el('span', {}, T('Außerdem {0}.', neuText(z.neu))) : null),
    el('div', { class: 'rechts' }, schalter(z.guid, z.name, 'nachschub', z.nachschub)));
}
function halbeZeile(z) {
  return rahmen(z, 'abgebrochen', true, name(z, liveText(z)),
    el('div', { class: 'stand' }, el('b', {}, T('{0} kam nicht in den Workshop', z.abbruch.version)), el('span', {}, `${P(z.abbruch.warum)}, ${uhr(z.abbruch.zeit)}`), z.neu.anzahl ? null : el('span', {}, T('Nichts zu pushen, das Projekt ist gleich mit {0}.', z.neu.basis))),
    z.neu.anzahl ? pushKnopf(z, T('Noch einmal pushen')) : el('span'));
}
function neueZeile(z) {
  return rahmen(z, 'laeuft', true, name(z, liveText(z)), el('div', {}, neuText(z.neu), z.neu.art === 'vermutlich' ? el('span', { class: 'leise' }, ' ' + T('(geschätzt)')) : null), pushKnopf(z));
}
function karte(z) {
  const offen = auf.has(z.guid);
  return el('article', { class: `mod zu-oeffnen art-ruhig${offen ? ' auf' : ''}` },
    el('button', { class: 'name', 'aria-expanded': String(offen), 'data-key': 'n' + z.guid, onclick: () => umschalten(z.guid) },
      el('b', {}, z.name), el('span', { class: 'version' }, z.live ? z.live.version : ''), el('span', { class: 'seit' }, z.live?.seit ? T('live seit {0}', uhr(z.live.seit)) : '')), offen ? mehr(z) : null);
}
// every mod stands in exactly one section
const gruppe = z => z.art in RANG ? 'offen' : z.auftrag ? 'bestellt' : z.art === 'abgebrochen' ? 'halb' : z.neu.anzahl ? 'neu' : 'ruhig';

// ---------- views ----------
function liste(id, zeilen, bau) { $(id).hidden = !zeilen.length; $(id + '-liste').replaceChildren(...zeilen.map(bau)); }
function lage() {
  const fokus = document.activeElement?.dataset?.key, t = S.tempo;
  $('fehler').hidden = !S.fehler; $('fehler').textContent = P(S.fehler);
  if (!t) return;
  const g = { offen: [], bestellt: [], halb: [], neu: [], ruhig: [] };
  for (const z of S.zeilen) g[gruppe(z)].push(z);
  const offen = [...g.offen, ...g.bestellt].sort((a, b) => RANG[a.art] - RANG[b.art] || (a.zeit || '').localeCompare(b.zeit || ''));
  const weg = g.offen.filter(z => z.art === 'verloren').length, rest = g.offen.length - weg;
  $('titel').textContent = [weg && T('{0} verloren', weg), rest && T('{0} unterwegs', rest), g.bestellt.length && mehrzahl(g.bestellt.length, '1 Auftrag wartet', '{0} Aufträge warten'), g.halb.length && T('{0} abgebrochen', g.halb.length), g.neu.length && T('{0} nicht gepusht', g.neu.length)].filter(Boolean).join(', ') || T('Alles live');
  $('tempo').textContent = (t.median ? T('Bis ein Push live ist, dauert es gerade etwa {0} Stunden. Zuletzt ging bei anderen um {1} etwas live.', zahl(t.median), t.letzte) : T('Das Tempo des Workshops ist gerade nicht lesbar, deshalb gilt nichts als verloren.')) + ' ' + T('Geprüft um {0}.', S.geprueft);
  if (offen.length) skala();
  liste('offen', offen, offeneZeile); liste('halb', g.halb, halbeZeile); liste('neu', g.neu, neueZeile);
  $('neu').hidden = !g.neu.length && !S.nie;
  $('nie').textContent = S.nie ? T('Dazu {0} auf diesem Rechner, die noch nie im Workshop waren. Zu finden unter „Mods“.', mehrzahl(S.nie, '1 Projekt', '{0} Projekte')) : '';
  $('ruhig').hidden = !g.ruhig.length;
  $('ruhig-ghillie').replaceChildren(...g.ruhig.filter(z => z.ghillie).map(karte));
  $('ruhig-rest').replaceChildren(...g.ruhig.filter(z => !z.ghillie).map(karte));
  if (fokus) document.querySelector(`main:not([hidden]) [data-key="${fokus}"]`)?.focus();
}
function kopf() {
  $('an').setAttribute('aria-checked', String(S.an));
  $('an-titel').textContent = S.an ? T('Wächter ist an') : T('Wächter ist aus');
  $('an-text').textContent = S.an ? T('Er pusht, bis alles live ist.') : T('Es wird nur angezeigt.');
  $('taetig').hidden = !S.taetig; $('taetig').lastElementChild.textContent = P(S.taetig);
  $('pruefen').disabled = !!S.taetig;
}
function protokoll() {
  $('log').replaceChildren(...(S.log.length ? [...S.log].reverse().map(x => el('li', {}, el('time', {}, x.zeit), el('span', { class: x.wichtig ? 'wichtig' : '' }, P(x.text)))) : [el('li', { class: 'leer' }, T('Noch nichts passiert.'))]));
}
let M = null;
async function mods() { M = await ruf('mods'); modsZeigen(); }
function modsZeigen() {
  const q = $('suche').value.trim().toLowerCase(), passt = m => `${m.name} ${m.guid} ${m.ordner}`.toLowerCase().includes(q);
  $('mods-titel').textContent = T('{0} von {1}', mehrzahl(M.da.length, '1 Mod', '{0} Mods'), S.autor);
  const leer = () => el('p', { class: 'leer' }, T('Nichts gefunden.'));
  const da = M.da.filter(passt), lokal = M.lokal.filter(passt);
  $('mods-da').replaceChildren(...(da.length ? da.map(m => el('div', { class: 'eintrag' }, el('b', {}, m.name), el('span', {}, m.version || T('noch nie')), el('span', {}, m.ordner || T('keins, nur Anzeige')),
    schalter(m.guid, m.name, 'aus', m.aus, mods), m.aus || !m.ordner ? el('span') : schalter(m.guid, m.name, 'nachschub', m.nachschub, mods))) : [leer()]));
  $('mods-lokal').replaceChildren(...(lokal.length ? lokal.map(m => el('div', { class: 'eintrag zwei' }, el('b', {}, m.name), el('span', {}, m.ordner), el('span', {}, m.art === 'nie' ? T('noch nie im Workshop') : T('gehört {0}, wird nie gepusht', m.autor)))) : [leer()]));
}

// ---------- push window ----------
let D = null;
async function pushFenster(guid) {
  D = await ruf('push_daten', guid);
  if (!D) return;
  $('push-titel').textContent = T('{0} pushen', D.name);
  $('push-info').textContent = T('Live ist {0}.', D.live) + ' ' + (D.neu.anzahl ? neuText(D.neu) + '.' : T('Dein Projekt ist gleich mit {0}, es gibt nichts Neues.', D.neu.basis));
  $('push-felder').hidden = $('push-ok').hidden = !!D.hindernis;
  fehler(D.hindernis && T('Geht gerade nicht: {0}.', P(D.hindernis)));
  $('push-version').value = D.version; $('push-notiz').value = '';
  $('push-hinweis').textContent = (D.bilder ? T('Seitentexte und {0} bleiben wie beim letzten Push.', mehrzahl(D.bilder, '1 Bild', '{0} Bilder')) : T('Die Seitentexte bleiben wie beim letzten Push.')) + ' ' + (D.an ? T('Der Wächter ist an und pusht sofort, dann so oft, bis die Version live ist.') : T('Gepusht wird erst, wenn du den Wächter einschaltest, dann so oft, bis die Version live ist.'));
  $('push').showModal();
  if (!D.hindernis) $('push-notiz').focus();
}
function fehler(t) { $('push-hindernis').hidden = !t; $('push-hindernis').textContent = t || ''; }

function wechseln(s) {
  for (const m of ['lage', 'mods', 'protokoll']) $(m).hidden = m !== s;
  for (const b of document.querySelectorAll('nav button')) b.dataset.sicht === s ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current');
  if (s === 'mods') mods();
}
// texts that stand in index.html: remembered in German once, then written in the chosen language
const fest = [];
function festeTexte() {
  if (!fest.length) {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, n => n.data.trim() && !n.parentElement.closest('script, code, [data-sprache]') ? 1 : 2);
    while (w.nextNode()) { const n = w.currentNode, de = n.data.trim().replace(/\s+/g, ' '); fest.push(() => { n.data = n.data.replace(n.data.trim(), T(de)); }); }
    for (const a of ['placeholder', 'aria-label']) for (const e of document.querySelectorAll(`[${a}]`)) { const de = e.getAttribute(a); fest.push(() => e.setAttribute(a, T(de))); }
  }
  for (const f of fest) f();
}
function sprachWechsel(s) {
  SPRACHE = s;
  document.documentElement.lang = s;
  $('sprache').textContent = s === 'en' ? 'Deutsch' : 'English';
  $('sprache').lang = s === 'en' ? 'de' : 'en';
  festeTexte();
  if (M) modsZeigen();
}
async function holen() {
  const neu = await ruf('stand', seq);
  if (!neu) return;
  S = neu; seq = neu.seq;
  if (S.sprache !== SPRACHE) sprachWechsel(S.sprache);
  kopf(); lage(); protokoll();
}
function weiterlaufen() {
  for (const b of document.querySelectorAll('.balken')) b.style.width = pos(alter(b.dataset.zeit));
}

window.addEventListener('pywebviewready', () => {
  for (const b of document.querySelectorAll('nav button')) b.onclick = () => wechseln(b.dataset.sicht);
  $('an').onclick = () => ruf('schalten', !S?.an).then(holen);
  $('pruefen').onclick = () => ruf('pruefen').then(holen);
  $('suche').oninput = modsZeigen;
  $('sprache').onclick = () => ruf('sprache', SPRACHE === 'en' ? 'de' : 'en').then(holen);
  $('push-version').oninput = () => fehler('');
  $('push-ok').onclick = async () => {
    const r = await ruf('beauftragen', D.guid, $('push-version').value, $('push-notiz').value);
    fehler(P(r));
    if (!r) { $('push').close(); holen(); }
  };
  sprachWechsel('de');
  holen(); setInterval(holen, 700); setInterval(() => S?.tempo && weiterlaufen(), 20000);
});
