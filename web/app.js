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
const zahl = x => x.toFixed(1).replace('.', ',');
const mehrzahl = (n, eins, viele) => `${n} ${n === 1 ? eins : viele}`;
const alter = z => (Date.now() - new Date(z)) / 36e5;
const uhr = z => {
  const t = new Date(z), jetzt = new Date();
  if (t.toDateString() === jetzt.toDateString()) return 'heute ' + t.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
  const tag = { day: '2-digit', month: '2-digit' };
  return t.toLocaleString('de-DE', jetzt - t < 2e10 ? { ...tag, hour: '2-digit', minute: '2-digit' } : { ...tag, year: 'numeric' });
};
const seit = h => h < 1 ? `vor ${Math.max(0, Math.round(h * 60))} Min` : h < 48 ? `vor ${zahl(h)} Std` : `vor ${Math.round(h / 24)} Tagen`;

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
  for (let h = 0; h < ende(); h++) r.push(el('span', { class: h ? '' : 'null', style: { left: pos(h) } }, h ? `${h} Std` : 'Push'));
  if (t.median) r.push(el('span', { class: 'oben', style: { left: `calc((${pos(t.von)} + ${pos(t.bis)}) / 2)` } }, 'üblich'));
  r.push(el('span', { class: 'oben rot', style: { left: pos(t.grenze) } }, 'zu lange'));
  $('skala').replaceChildren(...r);
}

// ---------- rows ----------
function schalter(guid, name, feld, an, danach) {
  const ziel = feld === 'aus' ? !an : an;
  return el('button', { class: 'klein-schalter', role: 'switch', 'aria-checked': String(ziel), 'data-key': feld + guid, 'aria-label': feld === 'aus' ? `${name} überwachen` : `${name} pushen, bis es live ist`,
    onclick: e => { e.stopPropagation(); ruf('einstellen', guid, feld, !an).then(danach || holen); } }, el('i'));
}
function umschalten(guid) { auf.has(guid) ? auf.delete(guid) : auf.add(guid); lage(); }
const liveText = z => z.live ? `live ${z.live.version}${z.live.seit ? ', ' + uhr(z.live.seit) : ''}` : 'noch nie live';
const neuText = n => n.art === 'geaendert' ? `${mehrzahl(n.anzahl, 'Datei', 'Dateien')} anders als ${n.basis}` : n.art === 'vermutlich' ? `${mehrzahl(n.anzahl, 'Datei', 'Dateien')} neuer als der Push von ${n.basis}` : '';
const pushKnopf = (z, text = 'Update pushen') => el('button', { class: 'knopf', 'data-key': 'p' + z.guid, onclick: e => { e.stopPropagation(); pushFenster(z.guid); } }, text);

function mehr(z) {
  const d = el('div', { class: 'mehr' });
  if (z.uploads.length) {
    d.append(el('table', {}, el('tr', {}, ...['Version', 'Gepusht', 'Stand', 'Änderungstext'].map(x => el('th', {}, x))),
      ...z.uploads.slice(0, 8).map(u => el('tr', {},
        el('td', {}, u.da ? el('button', { title: 'Ordner dieses Pushs öffnen', onclick: () => ruf('ordner', z.guid, u.version) }, u.version) : u.version),
        el('td', {}, uhr(u.zeit)), el('td', {}, u.lage + (u.belegt ? '' : ', ohne Beleg im Log')), el('td', { class: 'notiz' }, u.notiz.length > 260 ? u.notiz.slice(0, 260) + ' …' : u.notiz)))));
  } else d.append(el('p', { class: 'leise' }, 'Auf diesem Rechner ist kein Push dieser Mod mehr gespeichert.'));
  if (z.neu.anzahl) {
    d.append(el('p', {}, neuText(z.neu) + (z.neu.art === 'vermutlich' ? '. Nur nach Dateidatum geschätzt, weil die Live-Version hier nicht zum Vergleich liegt.' : ':')));
    d.append(el('ul', { class: 'dateien' }, ...z.neu.dateien.slice(0, 60).map(([n, was]) => el('li', {}, el('b', {}, n), ` ${was}`)), z.neu.anzahl > 60 ? el('li', {}, `und ${z.neu.anzahl - 60} weitere`) : null));
  }
  d.append(el('div', { class: 'knoepfe' },
    el('button', { class: 'knopf', onclick: () => ruf('seite', z.guid) }, 'Workshop-Seite öffnen'),
    z.live && z.neu.anzahl ? pushKnopf(z) : null,
    z.auftrag ? el('button', { class: 'knopf', onclick: () => ruf('abbestellen', z.guid).then(holen) }, `Auftrag ${z.auftrag.version} zurücknehmen`) : null,
    z.neu.art === 'ohne' ? el('span', { class: 'leise' }, 'Kein Projekt auf diesem Rechner, deshalb nur Anzeige.') : null));
  return d;
}
function rahmen(z, art, kurz, ...spalten) {
  const offen = auf.has(z.guid);
  return el('article', { class: `mod zu-oeffnen art-${art}` }, el('div', { class: 'reihe' + (kurz ? ' kurz' : ''), onclick: () => umschalten(z.guid) }, ...spalten), offen ? mehr(z) : null);
}
const name = (z, ...zeilen) => el('button', { class: 'name', 'aria-expanded': String(auf.has(z.guid)), 'data-key': 'n' + z.guid }, el('b', {}, z.name), ...zeilen.filter(Boolean).map(t => el('span', {}, t)));

function offeneZeile(z) {
  const art = gruppe(z) === 'bestellt' ? 'bestellt' : z.art, h = z.zeit ? alter(z.zeit) : 0;
  const auftrag = S.an && z.nachschub || z.auftrag ? `Auftrag: pushen, bis ${z.auftrag ? z.auftrag.version : z.hoch} live ist. Bisher ${mehrzahl(z.pushes, 'Push', 'Pushes')}.` : z.pushes > 1 ? `${z.pushes} Pushes bisher.` : '';
  return rahmen(z, art, false,
    name(z, liveText(z), art === 'bestellt' ? `Auftrag ${z.auftrag.version}` : `gepusht ${z.hoch}, ${uhr(z.zeit)}`),
    el('div', { class: 'bahn', role: 'img', 'aria-label': z.zeit ? `gepusht ${seit(h)}` : 'noch nicht gepusht' }, ...raster(),
      art !== 'bestellt' && z.zeit ? el('div', { class: 'balken' + (h > ende() ? ' drueber' : ''), 'data-zeit': z.zeit, style: { width: pos(h) } }) : null),
    el('div', { class: 'stand' }, el('b', {}, WORT[art]),
      el('span', {}, z.grund || (art === 'bestellt' ? (S.an ? 'wird gleich gepusht' : 'startet, sobald der Wächter an ist') : z.text)),
      auftrag && el('span', {}, auftrag), z.neu.anzahl ? el('span', {}, `Außerdem ${neuText(z.neu)}.`) : null),
    el('div', { class: 'rechts' }, schalter(z.guid, z.name, 'nachschub', z.nachschub)));
}
function halbeZeile(z) {
  return rahmen(z, 'abgebrochen', true, name(z, liveText(z)),
    el('div', { class: 'stand' }, el('b', {}, `${z.abbruch.version} kam nicht in den Workshop`), el('span', {}, `${z.abbruch.warum}, ${uhr(z.abbruch.zeit)}`), z.neu.anzahl ? null : el('span', {}, `Nichts zu pushen, das Projekt ist gleich mit ${z.neu.basis}.`)),
    z.neu.anzahl ? pushKnopf(z, 'Noch einmal pushen') : el('span'));
}
function neueZeile(z) {
  return rahmen(z, 'laeuft', true, name(z, liveText(z)), el('div', {}, neuText(z.neu), z.neu.art === 'vermutlich' ? el('span', { class: 'leise' }, ' (geschätzt)') : null), pushKnopf(z));
}
function karte(z) {
  const offen = auf.has(z.guid);
  return el('article', { class: `mod zu-oeffnen art-ruhig${offen ? ' auf' : ''}` },
    el('button', { class: 'name', 'aria-expanded': String(offen), 'data-key': 'n' + z.guid, onclick: () => umschalten(z.guid) },
      el('b', {}, z.name), el('span', { class: 'version' }, z.live ? z.live.version : ''), el('span', { class: 'seit' }, z.live?.seit ? `live seit ${uhr(z.live.seit)}` : '')), offen ? mehr(z) : null);
}
// every mod stands in exactly one section
const gruppe = z => z.art in RANG ? 'offen' : z.auftrag ? 'bestellt' : z.art === 'abgebrochen' ? 'halb' : z.neu.anzahl ? 'neu' : 'ruhig';

// ---------- views ----------
function liste(id, zeilen, bau) { $(id).hidden = !zeilen.length; $(id + '-liste').replaceChildren(...zeilen.map(bau)); }
function lage() {
  const fokus = document.activeElement?.dataset?.key, t = S.tempo;
  $('fehler').hidden = !S.fehler; $('fehler').textContent = S.fehler;
  if (!t) return;
  const g = { offen: [], bestellt: [], halb: [], neu: [], ruhig: [] };
  for (const z of S.zeilen) g[gruppe(z)].push(z);
  const offen = [...g.offen, ...g.bestellt].sort((a, b) => RANG[a.art] - RANG[b.art] || (a.zeit || '').localeCompare(b.zeit || ''));
  const weg = g.offen.filter(z => z.art === 'verloren').length, rest = g.offen.length - weg;
  $('titel').textContent = [weg && `${weg} verloren`, rest && `${rest} unterwegs`, g.bestellt.length && mehrzahl(g.bestellt.length, 'Auftrag wartet', 'Aufträge warten'), g.halb.length && `${g.halb.length} abgebrochen`, g.neu.length && `${g.neu.length} nicht gepusht`].filter(Boolean).join(', ') || 'Alles live';
  $('tempo').textContent = (t.median ? `Bis ein Push live ist, dauert es gerade etwa ${zahl(t.median)} Stunden. Zuletzt ging bei anderen um ${t.letzte} etwas live.` : 'Das Tempo des Workshops ist gerade nicht lesbar, deshalb gilt nichts als verloren.') + ` Geprüft um ${S.geprueft}.`;
  if (offen.length) skala();
  liste('offen', offen, offeneZeile); liste('halb', g.halb, halbeZeile); liste('neu', g.neu, neueZeile);
  $('neu').hidden = !g.neu.length && !S.nie;
  $('nie').textContent = S.nie ? `Dazu ${mehrzahl(S.nie, 'Projekt', 'Projekte')} auf diesem Rechner, die noch nie im Workshop waren. Sie stehen unter „Mods“.` : '';
  $('ruhig').hidden = !g.ruhig.length;
  $('ruhig-ghillie').replaceChildren(...g.ruhig.filter(z => z.ghillie).map(karte));
  $('ruhig-rest').replaceChildren(...g.ruhig.filter(z => !z.ghillie).map(karte));
  if (fokus) document.querySelector(`main:not([hidden]) [data-key="${fokus}"]`)?.focus();
}
function kopf() {
  $('an').setAttribute('aria-checked', String(S.an));
  $('an-titel').textContent = S.an ? 'Wächter ist an' : 'Wächter ist aus';
  $('an-text').textContent = S.an ? 'Er pusht, bis alles live ist.' : 'Es wird nur angezeigt.';
  $('taetig').hidden = !S.taetig; $('taetig').lastElementChild.textContent = S.taetig;
  $('pruefen').disabled = !!S.taetig;
}
function protokoll() {
  $('log').replaceChildren(...(S.log.length ? [...S.log].reverse().map(x => el('li', {}, el('time', {}, x.zeit), el('span', { class: x.wichtig ? 'wichtig' : '' }, x.text))) : [el('li', { class: 'leer' }, 'Noch nichts passiert.')]));
}
let M = null;
async function mods() { M = await ruf('mods'); modsZeigen(); }
function modsZeigen() {
  const q = $('suche').value.trim().toLowerCase(), passt = m => `${m.name} ${m.guid} ${m.ordner}`.toLowerCase().includes(q);
  $('mods-titel').textContent = `${mehrzahl(M.da.length, 'Mod', 'Mods')} von ${S.autor}`;
  const leer = () => el('p', { class: 'leer' }, 'Nichts gefunden.');
  const da = M.da.filter(passt), lokal = M.lokal.filter(passt);
  $('mods-da').replaceChildren(...(da.length ? da.map(m => el('div', { class: 'eintrag' }, el('b', {}, m.name), el('span', {}, m.version || 'noch nie'), el('span', {}, m.ordner || 'keins, nur Anzeige'),
    schalter(m.guid, m.name, 'aus', m.aus, mods), m.aus || !m.ordner ? el('span') : schalter(m.guid, m.name, 'nachschub', m.nachschub, mods))) : [leer()]));
  $('mods-lokal').replaceChildren(...(lokal.length ? lokal.map(m => el('div', { class: 'eintrag zwei' }, el('b', {}, m.name), el('span', {}, m.ordner), el('span', {}, m.art === 'nie' ? 'noch nie im Workshop' : `gehört ${m.autor}, wird nie gepusht`))) : [leer()]));
}

// ---------- push window ----------
let P = null;
async function pushFenster(guid) {
  P = await ruf('push_daten', guid);
  if (!P) return;
  $('push-titel').textContent = `${P.name} pushen`;
  $('push-info').textContent = `Live ist ${P.live}. ` + (P.neu.anzahl ? neuText(P.neu) + '.' : `Dein Projekt ist gleich mit ${P.neu.basis}, es gibt nichts Neues.`);
  $('push-felder').hidden = $('push-ok').hidden = !!P.hindernis;
  fehler(P.hindernis && `Geht gerade nicht: ${P.hindernis}.`);
  $('push-version').value = P.version; $('push-notiz').value = '';
  $('push-hinweis').textContent = (P.bilder ? `Seitentexte und ${mehrzahl(P.bilder, 'Bild', 'Bilder')} bleiben wie beim letzten Push. ` : 'Die Seitentexte bleiben wie beim letzten Push. ') + (P.an ? 'Der Wächter ist an und pusht sofort, dann so oft, bis die Version live ist.' : 'Gepusht wird erst, wenn du den Wächter einschaltest, dann so oft, bis die Version live ist.');
  $('push').showModal();
  if (!P.hindernis) $('push-notiz').focus();
}
function fehler(t) { $('push-hindernis').hidden = !t; $('push-hindernis').textContent = t || ''; }

function wechseln(s) {
  for (const m of ['lage', 'mods', 'protokoll']) $(m).hidden = m !== s;
  for (const b of document.querySelectorAll('nav button')) b.dataset.sicht === s ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current');
  if (s === 'mods') mods();
}
async function holen() {
  const neu = await ruf('stand', seq);
  if (!neu) return;
  S = neu; seq = neu.seq;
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
  $('push-version').oninput = () => fehler('');
  $('push-ok').onclick = async () => {
    const r = await ruf('beauftragen', P.guid, $('push-version').value, $('push-notiz').value);
    fehler(r);
    if (!r) { $('push').close(); holen(); }
  };
  holen(); setInterval(holen, 700); setInterval(() => S?.tempo && weiterlaufen(), 20000);
});
