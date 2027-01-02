'use strict';
// Draws what app.py reports. Names and notes come from the Workshop, so text only ever goes in through textContent.
const $ = id => document.getElementById(id);
const WORT = { laeuft: 'In Verarbeitung', verloren: 'Verloren', stau: 'Workshop steht', unklar: 'Unklar', abgebrochen: 'Abgebrochen', bestellt: 'Auftrag wartet' };
const RANG = { verloren: 0, stau: 1, laeuft: 2, bestellt: 3, unklar: 4 };
let S = null, seq = 0;
const auf = new Set();
const SORT = { ghillie: 'Ghillie zuerst', name: 'Name', live: 'Live seit', erstellt: 'Erste Version', downloads: 'Downloads', bewertung: 'Bewertung', spieler: 'Spieler', server: 'Server', groesse: 'Größe' };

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

// ---------- order ----------
const stat = x => S.statistik[x.guid] || {};
const WERT = { name: x => x.name.toLowerCase(), live: x => x.live ? x.live.seit : x.seit, erstellt: x => x.info?.erstellt, downloads: x => x.info?.downloads, groesse: x => x.info?.groesse,
  bewertung: x => x.info?.stimmen ? x.info.bewertung + x.info.stimmen / 1e7 : null, spieler: x => stat(x).spieler, server: x => stat(x).server };
function sortiert(zeilen, sonst) {
  const [feld, ab] = S.sortierung, w = WERT[feld];
  if (!w) return sonst ? [...zeilen].sort(sonst) : zeilen;
  return zeilen.map(x => [w(x), x]).sort(([a, x], [b, y]) => (a == null || a === '') - (b == null || b === '')      // no value: always at the end
    || (a < b ? -1 : a > b ? 1 : 0) * (ab ? -1 : 1) || x.name.localeCompare(y.name)).map(x => x[1]);
}
function ordnen() {
  const [feld, ab] = S.sortierung;
  for (const s of document.querySelectorAll('[data-sortierung]')) {
    if (document.activeElement !== s || s.value !== feld) s.replaceChildren(...Object.entries(SORT).filter(([k]) => k !== 'ghillie' || S.vorrang).map(([k, t]) => el('option', { value: k }, T(t))));
    s.value = feld;
  }
  for (const b of document.querySelectorAll('[data-richtung]')) { b.hidden = feld === 'ghillie'; b.textContent = ab ? T('absteigend') : T('aufsteigend'); }
}

// ---------- what Workshop and reforgermods.com tell about a mod ----------
const ganz = n => n.toLocaleString(SPRACHE === 'en' ? 'en-GB' : 'de-DE');
const da = x => x != null && x !== '';
function zahlen(x) {
  const i = x.info || {}, s = stat(x);
  return [da(i.downloads) && mehrzahlGross(i.downloads, '1 Download', '{0} Downloads'), s.server && T('{0} auf {1}', mehrzahlGross(s.spieler, '1 Spieler', '{0} Spieler'), mehrzahlGross(s.server, '1 Server', '{0} Servern'))].filter(Boolean).join(', ');
}
const mehrzahlGross = (n, eins, viele) => n === 1 ? T(eins) : T(viele, ganz(n));
function fakten(x, kurz) {
  const i = x.info || {}, s = stat(x), r = [];
  const rein = (name, wert, art = '') => { if (da(wert)) r.push(el('div', { class: art }, el('dt', {}, name), el('dd', {}, String(wert)))); };
  const gross = kurz ? '' : 'gross';
  rein(T('Downloads'), da(i.downloads) ? ganz(i.downloads) : null, gross);
  rein(T('Spieler'), s.server ? ganz(s.spieler) : null, gross); rein(T('Server'), s.server ? ganz(s.server) : null, gross);
  rein(T('Bewertung'), i.stimmen ? T('{0} % aus {1}', Math.round(i.bewertung * 100), mehrzahlGross(i.stimmen, '1 Stimme', '{0} Stimmen')) : null, gross);
  if (kurz) { rein(T('Live seit'), WERT.live(x) ? uhr(WERT.live(x)) : null); rein(T('Version'), x.live ? x.live.version : x.version); }
  rein(T('Größe'), i.groesse ? zahl(i.groesse / 1048576) + ' MB' : null); rein(T('Spielversion'), i.spielversion);
  if (kurz) return el('dl', { class: 'fakten' }, ...r);
  rein(T('Rang'), s.rang ? '#' + ganz(s.rang) : null); rein(T('Erste Version'), i.erstellt ? uhr(i.erstellt) : null);
  rein(T('Szenarien'), i.szenarien || null); rein(T('Lizenz'), i.lizenz);
  rein(T('Braucht'), (i.braucht || []).join(', '), 'breit'); rein(T('Oft zusammen mit'), (s.mit || []).join(', '), 'breit'); rein(T('Tags'), (i.tags || []).join(', ').toLowerCase(), 'breit');
  return el('dl', { class: 'fakten' }, ...r);
}
function infofeld(z) {
  if (!z.info) return null;
  const s = stat(z), bild = z.info.bild && el('img', { src: z.info.bild, alt: '', loading: 'lazy' });
  return el('div', { class: 'info' }, bild || el('span'), el('div', {}, z.info.text && el('p', {}, z.info.text), fakten(z),
    s.liste?.length ? el('dl', { class: 'fakten' }, el('div', { class: 'breit' }, el('dt', {}, T('Vollste Server')), el('dd', {}, el('ul', { class: 'wo' }, ...s.liste.map(x => el('li', {}, el('span', {}, `${x.spieler}/${x.plaetze}`), el('div', {}, x.name))))))) : null,
    el('p', { class: 'quelle' }, T('Workshop, Stand {0}.', uhr(z.gelesen)) + ' ' + (s.server ? T('Spieler und Server von reforgermods.com, Stand {0}.', uhr(s.gelesen)) : s.gelesen ? T('reforgermods.com führt diese Mod gerade nicht.') : ''))));
}
// short look while the mouse rests on a mod. Rows are redrawn at any time, so the whole page is watched instead of every row.
let blickGuid = null, blickUhr = 0, maus = [0, 0];
function blickWeg() { clearTimeout(blickUhr); blickGuid = null; $('blick').hidden = true; }
function blickZeigen() {
  const x = S?.zeilen.find(z => z.guid === blickGuid) || M?.da.find(m => m.guid === blickGuid), b = $('blick');
  if (!x || !x.info || $('push').open) return;
  const z = { ...x };
  b.replaceChildren(...[x.info.bild && el('img', { src: x.info.bild, alt: '' }), el('b', {}, x.name), x.info.text && el('p', {}, x.info.text), fakten(z, true)].filter(Boolean));
  b.hidden = false;
  const r = b.getBoundingClientRect(), links = maus[0] + 20 + r.width > innerWidth - 8 ? maus[0] - r.width - 20 : maus[0] + 20;
  b.style.left = Math.max(8, links) + 'px'; b.style.top = Math.max(8, Math.min(maus[1] + 16, innerHeight - r.height - 8)) + 'px';
}
document.addEventListener('mousemove', e => {
  maus = [e.clientX, e.clientY];
  const g = e.target.closest?.('.klein-schalter, .knopf, .mehr') ? null : e.target.closest?.('[data-guid]')?.dataset.guid;
  if ((g || null) === blickGuid) return;
  blickWeg();
  if (g && !auf.has(g)) { blickGuid = g; blickUhr = setTimeout(blickZeigen, 450); }
});
for (const n of ['mousedown', 'wheel', 'keydown']) document.addEventListener(n, blickWeg, { passive: true });
document.addEventListener('mouseleave', blickWeg);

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
  const d = el('div', { class: 'mehr' }, infofeld(z));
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
    z.live ? el('button', { class: 'knopf', onclick: () => ruf('statistik', z.guid) }, T('Auf reforgermods.com ansehen')) : null,
    z.neu.art === 'ohne' ? null : pushKnopf(z, !z.live ? T('Erste Version pushen') : z.neu.anzahl || z.art in RANG ? T('Update pushen') : T('Workshop-Seite ändern')),
    z.auftrag ? el('button', { class: 'knopf', onclick: () => ruf('abbestellen', z.guid).then(holen) }, T('Auftrag {0} zurücknehmen', z.auftrag.version)) : null,
    z.neu.art === 'ohne' ? el('span', { class: 'leise' }, T('Kein Projekt auf diesem Rechner, deshalb nur Anzeige.')) : null));
  return d;
}
function rahmen(z, art, kurz, ...spalten) {
  const offen = auf.has(z.guid);
  return el('article', { class: `mod zu-oeffnen art-${art}`, 'data-guid': z.guid }, el('div', { class: 'reihe' + (kurz ? ' kurz' : ''), onclick: () => umschalten(z.guid) }, ...spalten), offen ? mehr(z) : null);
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
  return el('article', { class: `mod zu-oeffnen art-ruhig${offen ? ' auf' : ''}`, 'data-guid': z.guid },
    el('button', { class: 'name', 'aria-expanded': String(offen), 'data-key': 'n' + z.guid, onclick: () => umschalten(z.guid) },
      el('b', {}, z.name), el('span', { class: 'version' }, z.live ? z.live.version : ''), el('span', { class: 'seit' }, z.live?.seit ? T('live seit {0}', uhr(z.live.seit)) : ''), zahlen(z) && el('span', { class: 'zahlen' }, zahlen(z))), offen ? mehr(z) : null);
}
// every mod stands in exactly one section
const gruppe = z => z.art in RANG ? 'offen' : z.auftrag ? 'bestellt' : z.art === 'abgebrochen' ? 'halb' : z.neu.anzahl ? 'neu' : 'ruhig';

// ---------- views ----------
function liste(id, zeilen, bau) { $(id).hidden = !zeilen.length; $(id + '-liste').replaceChildren(...zeilen.map(bau)); }
function lage() {
  const fokus = document.activeElement?.dataset?.key, t = S.tempo;
  $('fehler').hidden = !S.fehler; $('fehler').textContent = P(S.fehler);
  if (!t) {                                          // nothing read yet, or another author was chosen
    for (const id of ['offen', 'halb', 'neu', 'ruhig']) $(id).hidden = true;
    $('titel').textContent = S.fehler ? T('Der Workshop antwortet nicht') : T('Lese den Workshop'); $('tempo').textContent = '';
    return;
  }
  const g = { offen: [], bestellt: [], halb: [], neu: [], ruhig: [] };
  for (const z of S.zeilen) g[gruppe(z)].push(z);
  const offen = sortiert([...g.offen, ...g.bestellt], (a, b) => RANG[a.art] - RANG[b.art] || (a.zeit || '').localeCompare(b.zeit || ''));
  const weg = g.offen.filter(z => z.art === 'verloren').length, rest = g.offen.length - weg;
  $('titel').textContent = [weg && T('{0} verloren', weg), rest && T('{0} unterwegs', rest), g.bestellt.length && mehrzahl(g.bestellt.length, '1 Auftrag wartet', '{0} Aufträge warten'), g.halb.length && T('{0} abgebrochen', g.halb.length), g.neu.length && T('{0} nicht gepusht', g.neu.length)].filter(Boolean).join(', ') || T('Alles live');
  $('tempo').textContent = (t.median ? T('Bis ein Push live ist, dauert es gerade etwa {0} Stunden. Zuletzt ging bei anderen um {1} etwas live.', zahl(t.median), t.letzte) : T('Das Tempo des Workshops ist gerade nicht lesbar, deshalb gilt nichts als verloren.')) + ' ' + T('Geprüft um {0}.', S.geprueft);
  if (offen.length) skala();
  liste('offen', offen, offeneZeile); liste('halb', sortiert(g.halb), halbeZeile); liste('neu', sortiert(g.neu), neueZeile);
  $('neu').hidden = !g.neu.length && !S.nie;
  $('nie').textContent = S.nie ? T('Dazu {0} auf diesem Rechner, die noch nie im Workshop waren. Zu finden unter „Mods“.', mehrzahl(S.nie, '1 Projekt', '{0} Projekte')) : '';
  $('ruhig').hidden = !g.ruhig.length;
  const getrennt = S.sortierung[0] === 'ghillie', ruhig = sortiert(g.ruhig);
  $('ruhig-ghillie').replaceChildren(...ruhig.filter(z => z.ghillie || !getrennt).map(karte));
  $('ruhig-rest').replaceChildren(...ruhig.filter(z => !z.ghillie && getrennt).map(karte));
  if (fokus) document.querySelector(`main:not([hidden]) [data-key="${fokus}"]`)?.focus();
}
function kopf() {
  $('an').setAttribute('aria-checked', String(S.an));
  $('an-titel').textContent = S.an ? T('Wächter ist an') : T('Wächter ist aus');
  $('an-text').textContent = S.an ? T('Er pusht, bis alles live ist.') : T('Es wird nur angezeigt.');
  $('formular').hidden = !S.formular; $('formular').textContent = S.formular ? P(S.formular) + '.' : '';
  $('taetig').hidden = !S.taetig; $('taetig').lastElementChild.textContent = P(S.taetig);
  $('pruefen').disabled = $('konto-pruefen').disabled = !!S.taetig;
  $('nummer').textContent = `Enfusion Control ${S.nummer}.`;
  const ohne = sicht === 'start';                     // the first page stands alone until a name is chosen
  $('bereiche').hidden = $('waechter').hidden = ohne; $('konto').hidden = ohne || !S.konto;
  $('konto-grund').textContent = S.konto ? P(S.konto).replace(/^./, x => x.toUpperCase()) + '.' : '';
  $('an').disabled = !!S.konto && !S.an; $('start-zurueck').hidden = !S.autor;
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
  const meine = sortiert(M.da.filter(passt)), lokal = M.lokal.filter(passt);
  $('mods-da').replaceChildren(...(meine.length ? meine.map(m => el('div', { class: 'eintrag', 'data-guid': m.guid }, el('b', {}, m.name), el('span', {}, m.version || T('noch nie')), el('span', {}, m.seit ? uhr(m.seit) : ''), el('span', {}, da(m.info?.downloads) ? ganz(m.info.downloads) : ''), el('span', {}, m.ordner || T('keins, nur Anzeige')),
    schalter(m.guid, m.name, 'aus', m.aus, mods), m.aus || !m.ordner ? el('span') : schalter(m.guid, m.name, 'nachschub', m.nachschub, mods))) : [leer()]));
  $('mods-lokal').replaceChildren(...(lokal.length ? lokal.map(m => el('div', { class: 'eintrag zwei' }, el('b', {}, m.name), el('span', {}, m.ordner), el('span', {}, m.art === 'nie' ? T('noch nie im Workshop') : T('gehört {0}, wird nie gepusht', m.autor)), m.art === 'nie' ? pushKnopf(m, T('Erste Version pushen')) : el('span'))) : [leer()]));
}

// ---------- push window ----------
let D = null, B = {};
const SEITE = { name: 'Name', kategorien: 'Kategorien', tags: 'Tags', lizenz: 'Lizenz', sichtbar: 'Sichtbarkeit', kurz: 'Kurztext', lang: 'Beschreibung' };
async function pushFenster(guid) {
  blickWeg();
  if (document.body.classList.contains('warten')) return;
  document.body.classList.add('warten');           // the page of the mod is read first, that takes a moment
  try { D = await ruf('push_daten', guid); } finally { document.body.classList.remove('warten'); }
  if (!D) return;
  const v = D.vorschlag || D, t = v.texte;
  B = t ? { vorschau: v.bild, galerie: [...v.galerie], zeigen: { ...D.zeigen }, kategorien: new Set(t.kategorien) } : {};
  $('push-titel').textContent = T('{0} pushen', D.name);
  $('push-info').textContent = D.nie ? T('Diese Mod war noch nie im Workshop, dort fehlen also noch Bilder, Beschreibung und Lizenz.') + (D.hindernis ? '' : ' ' + T('Mit diesen Angaben wird sie veröffentlicht.'))
    : T('Live ist {0}.', D.live) + ' ' + (!D.neu ? '' : D.neu.anzahl ? neuText(D.neu) + '.' : T('Dein Projekt ist gleich mit {0}, es gibt nichts Neues.', D.neu.basis));
  $('push-felder').hidden = $('push-ok').hidden = $('push-weg').hidden = !!D.hindernis;
  fehler(D.hindernis && T('Geht gerade nicht: {0}.', P(D.hindernis)));
  if (!D.hindernis) {
    for (const [id, werte] of [['push-lizenz', D.auswahl.lizenz], ['push-sichtbar', D.auswahl.sichtbar]]) $(id).replaceChildren(...werte.map(x => el('option', { value: x }, x)));
    for (const k of ['name', 'tags', 'lizenz', 'sichtbar', 'kurz', 'lang']) $('push-' + k).value = t[k];
    $('push-version').value = D.version; $('push-notiz').value = '';
    $('push-notiz-feld').hidden = D.nie; $('push-seite').open = D.nie;
    $('push-kategorien').replaceChildren(...D.auswahl.kategorien.map(k => el('button', { type: 'button', 'aria-pressed': String(B.kategorien.has(k)), onclick: e => { B.kategorien.delete(k) || B.kategorien.add(k); e.target.setAttribute('aria-pressed', String(B.kategorien.has(k))); pushWeg(); } }, k)));
    bilderZeigen(); pushWeg();
  }
  $('push').showModal();
  $('push').scrollTop = 0;
  if (!D.hindernis) $(D.nie ? 'push-name' : 'push-notiz').focus();
}
function bilderZeigen() {
  const bild = (q, weg) => el('figure', { title: q.startsWith('http') ? '' : q }, B.zeigen[q] ? el('img', { src: B.zeigen[q], alt: '' }) : el('span', {}, q.split(/[\\/]/).pop()), weg && el('button', { type: 'button', 'aria-label': T('Bild entfernen'), onclick: weg }, '×'));
  const neu = (text, mehrere) => el('button', { type: 'button', class: 'knopf', onclick: async () => {
    for (const [q, zeigen] of await ruf('bild_waehlen', mehrere)) { B.zeigen[q] = zeigen; if (!mehrere) B.vorschau = q; else if (!B.galerie.includes(q)) B.galerie.push(q); }
    bilderZeigen(); pushWeg();
  } }, text);
  $('push-vorschau').replaceChildren(...(B.vorschau ? [bild(B.vorschau)] : []), neu(B.vorschau ? T('Anderes Bild wählen') : T('Bild wählen'), false));
  $('push-galerie').replaceChildren(...B.galerie.map((q, i) => bild(q, () => { B.galerie.splice(i, 1); bilderZeigen(); pushWeg(); })), neu(T('Bilder hinzufügen'), true));
}
const pushWerte = () => ({ ...Object.fromEntries(['version', 'notiz', 'name', 'tags', 'lizenz', 'sichtbar', 'kurz', 'lang'].map(k => [k, $('push-' + k).value])), kategorien: [...B.kategorien], vorschau: B.vorschau || '', galerie: B.galerie });
// says which way the push takes: kern.py decides the same once more
function pushWeg() {
  const w = pushWerte(), glatt = x => String(x).trim().split(/\s+/).join(' '), menge = x => glatt(x).toUpperCase().split(' ').sort().join(' ');
  for (const z of document.querySelectorAll('[data-zaehler]')) { const k = z.dataset.zaehler, n = w[k].length + w[k].split('\n').length - 1; z.textContent = `${ganz(n)} / ${ganz(D.grenzen[k])}`; z.classList.toggle('fehler', n > D.grenzen[k]); }
  const neu = Object.keys(SEITE).filter(k => k === 'kategorien' ? [...w[k]].sort().join() !== [...D.texte[k]].sort().join() : k === 'tags' ? menge(w[k]) !== menge(D.texte[k]) : glatt(w[k]) !== glatt(D.texte[k])).map(k => T(SEITE[k]));
  const fenster = D.nie || D.fenster || neu.length || D.galerie.length && !w.galerie.length;
  $('push-ok').textContent = fenster ? T('Publish-Fenster ausfüllen') : T('Auftrag anlegen');
  $('push-weg').textContent = fenster
    ? (D.nie ? T('Die erste Version nimmt die Workbench nur in ihrem Publish-Fenster an.') : neu.length ? T('Diese Änderungen nimmt die Workbench nur in ihrem Publish-Fenster an: {0}.', neu.join(', ')) : T('Diese Mod geht gerade nur über das Publish-Fenster der Workbench.')) + ' ' + T('Enfusion Control öffnet es und füllt alles aus, das dauert etwa eine Minute. Dort prüfst du es und drückst selbst auf Publish.')
    : T('Texte und Lizenz bleiben, wie sie im Workshop stehen.') + ' ' + (D.an ? T('Der Wächter ist an und pusht sofort, dann so oft, bis die Version live ist.') : T('Gepusht wird erst, wenn du den Wächter einschaltest, dann so oft, bis die Version live ist.'));
  fehler('');
}
async function pushAbsenden() {
  if ($('push-ok').disabled) return;
  $('push-ok').disabled = true;
  try {
    const r = await ruf('beauftragen', D.guid, pushWerte());
    fehler(P(r.fehler));
    if (!r.fehler) { $('push').close(); holen(); }
  } finally { $('push-ok').disabled = false; }
}
function fehler(t) { $('push-hindernis').hidden = !t; $('push-hindernis').textContent = t || ''; if (t) $('push-hindernis').scrollIntoView({ block: 'nearest' }); }

// ---------- first page: whose mods ----------
async function suchen() {
  if ($('start-suchen').disabled) return;
  const sagen = t => { $('start-fehler').hidden = !t; $('start-fehler').textContent = P(t || ''); };
  $('start-suchen').disabled = true; $('start-treffer').replaceChildren(); sagen('');
  try {
    const r = await ruf('autor_suchen', $('start-name').value);
    sagen(r.fehler);
    $('start-treffer').replaceChildren(...(r.treffer || []).map(x => el('div', { class: 'treffer' },
      el('div', {}, el('b', {}, x.name), x.ich && el('span', { class: 'ich' }, T('In deiner Workbench angemeldet')),
        el('p', {}, x.anzahl ? mehrzahl(x.anzahl, '1 Mod', '{0} Mods') + ': ' + x.mods.join(', ') + (x.anzahl > x.mods.length ? ' …' : '') : T('Unter diesem Namen gibt es noch keine Mod im Workshop. Stimmt die Schreibweise?'))),
      el('button', { class: 'knopf haupt', onclick: async () => { const a = await ruf('autor_waehlen', x.id); if (a.fehler) return sagen(a.fehler); M = null; auf.clear(); await holen(); wechseln('lage'); } }, x.anzahl ? T('Das bin ich') : T('Trotzdem nehmen')))));
  } finally { $('start-suchen').disabled = false; }
}

let sicht = 'lage';
function wechseln(s) {
  blickWeg();
  sicht = s;
  for (const m of ['start', 'lage', 'mods', 'protokoll']) $(m).hidden = m !== s;
  if (s === 'start') { $('start-name').value = S.autor; $('start-treffer').replaceChildren(); $('start-fehler').hidden = true; $('start-name').focus(); }
  if (S) kopf();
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
  if (S) ordnen();
  if (M) modsZeigen();
}
async function holen() {
  const neu = await ruf('stand', seq);
  if (!neu) return;
  S = neu; seq = neu.seq;
  if (S.sprache !== SPRACHE) sprachWechsel(S.sprache);
  if (!S.autor && sicht !== 'start') wechseln('start');
  else if ($(sicht).hidden) wechseln(sicht);
  ordnen(); kopf(); lage(); protokoll();
  if (M && !$('mods').hidden) modsZeigen();
}
function weiterlaufen() {
  for (const b of document.querySelectorAll('.balken')) b.style.width = pos(alter(b.dataset.zeit));
}

window.addEventListener('pywebviewready', () => {
  for (const b of document.querySelectorAll('nav button')) b.onclick = () => wechseln(b.dataset.sicht);
  $('an').onclick = () => ruf('schalten', !S?.an).then(holen);
  $('pruefen').onclick = $('konto-pruefen').onclick = () => ruf('pruefen').then(holen);
  $('start-form').onsubmit = e => { e.preventDefault(); suchen(); };
  $('start-zurueck').onclick = () => wechseln('lage');
  for (const b of document.querySelectorAll('[data-start]')) b.onclick = () => wechseln('start');
  $('suche').oninput = modsZeigen;
  $('sprache').onclick = () => ruf('sprache', SPRACHE === 'en' ? 'de' : 'en').then(holen);
  for (const s of document.querySelectorAll('[data-sortierung]')) s.onchange = () => ruf('sortieren', s.value, s.value !== 'name').then(holen);
  for (const b of document.querySelectorAll('[data-richtung]')) b.onclick = () => ruf('sortieren', S.sortierung[0], !S.sortierung[1]).then(holen);
  $('push-felder').oninput = pushWeg;
  $('push-ok').onclick = pushAbsenden;
  $('push-felder').onkeydown = e => { if (e.key === 'Enter' && e.target.matches('input')) { e.preventDefault(); pushAbsenden(); } };      // otherwise Enter closes the window
  sprachWechsel('de');
  holen(); setInterval(holen, 700); setInterval(() => S?.tempo && weiterlaufen(), 20000);
});
