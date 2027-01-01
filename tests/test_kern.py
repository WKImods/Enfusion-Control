"""Made-up cases for the core, nothing is uploaded and no Workbench is started. python tests/test_kern.py"""
import datetime as D, json, os, pathlib, sys, tempfile
TMP = pathlib.Path(tempfile.mkdtemp())
os.environ['ENFUSION_CONTROL_DATEN'] = str(TMP / 'daten')
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
sys.stdout.reconfigure(encoding='utf-8')
import kern as W
W.ALTE_FASSUNG = TMP / 'alt'; W.ALTE_FASSUNG.mkdir()
T = D.datetime(2027, 1, 1, 12, tzinfo=D.timezone.utc); h = lambda x: D.timedelta(hours=x); ok = 0


def gleich(name, a, b):
    global ok
    assert a == b, (name, a, b)
    ok += 1
    print('ok  ', name)


def up(v, alter, pak='A', sicher=True, guid='G', braucht=()):
    return dict(guid=guid, name='Mod', version=v, ordner='x', notiz='', hash={'data.pak': pak}, bilder=0, braucht=list(braucht), zeit=(T - h(alter)).isoformat(), sicher=sicher)


welt = [(T - h(i * .25 + 2), T - h(i * .25)) for i in range(30)]; alt = [(a - h(6), b - h(6)) for a, b in welt]
s = lambda pub, ups, w=welt: W.stand(pub, ups, w, T)['art']

# the 27 cases of the old version
gleich('public version is enough', s('1.1', [up('1.1', 9)]), 'ruhig')
gleich('fresh upload waits', s('1.0', [up('1.1', 1)]), 'laeuft')
gleich('2.5 h still waits', s('1.0', [up('1.1', 2.5)]), 'laeuft')
gleich('overtaken after 5 h is lost', s('1.0', [up('1.1', 5)]), 'verloren')
gleich('whole workshop stuck is not lost', s('1.0', [up('1.1', 5)], alt), 'stau')
gleich('no comparison is never lost', s('1.0', [up('1.1', 6)], []), 'laeuft')
gleich('no comparison after 20 h still not lost', s('1.0', [up('1.1', 20)], []), 'stau')
gleich('second try resets the clock', s('1.0', [up('1.1', 9), up('1.1', 1)]), 'laeuft')
gleich('lower number, same content is public', s('2.23', [up('2.24', 9), up('2.23', 5)]), 'ruhig')
gleich('lower number, other content is lost', s('2.23', [up('2.24', 9, 'B'), up('2.23', 5)]), 'verloren')
gleich('unproven upload is only shown', s('1.0', [up('1.1', 9, sicher=False)]), 'unklar')
gleich('unproven 2.24 with proven twin 2.23', W.stand('2.22', [up('2.24', 9, sicher=False), up('2.23', 5)], welt, T)['ziel']['version'], '2.24')
gleich('1.10 is newer than 1.9', s('1.9', [up('1.10', 1)]), 'laeuft')
gleich('new mod without a page', s('', [up('1.0', 5)]), 'verloren')
d = TMP / 'logs_2026-12-31_23-50-00'; d.mkdir(); f = d / 'console.log'
f.write_text('\n'.join(['23:50:01.000 X : Bundle successfully saved into: C:/a/eins', '23:50:02.000 X : Publishing project to Workshop...', '23:59:59.000 X (E): Uploading failed!', '00:10:00.000 X : Bundle successfully saved into: C:/a/zwei', '00:10:01.000 X : Publishing project to Workshop...', '00:12:00.000 X : Project uploaded successfully']))
r = W.log_lesen(f)
gleich('log: failed and good upload', [(x[0].name, x[2], x[4]) for x in r], [('eins', False, 'Upload fehlgeschlagen'), ('zwei', True, '')])
gleich('log: past midnight', r[1][1].astimezone().strftime('%d.%m. %H:%M'), '01.01. 00:12')


# ---------- a made-up Workshop behind seite(): everything above it is the real code ----------
import urllib.error
from pathlib import Path
from pakschreiber import pak
A, FREMD = W.AUTOR, dict(id='ffff', name='BooNasty')
iso = lambda t: t.strftime('%Y-%m-%dT%H:%M:%S.000Z')
G = lambda i: '%016X' % (0xAAAA000000000000 + i)
GU, DEP, BOO, FALSCH, NEU, LAGER = (G(i) for i in range(1, 7))
shop, aufrufe, kaputt, seitenautor = {}, [], [False], {}


def mod(guid, name, autor=A, *versionen, tags=()):
    """versionen: (number, hours since push, hours since live)"""
    v = [dict(version=n, createdAt=iso(T - h(a)), updatedAt=iso(T - h(b)), published=True) for n, a, b in versionen]
    shop[guid] = dict(id=guid, name=name, summary='', tags=[dict(name=t) for t in tags], author=dict(id=autor['id'], username=autor['name']), currentVersionNumber=versionen[0][0], createdAt=v[-1]['createdAt'], updatedAt=v[0]['updatedAt'], versions=v)


def seite(pfad=''):
    aufrufe.append(pfad)
    if kaputt[0]:
        raise OSError('kein Netz')
    if 'sort=newest' in pfad:
        return dict(assets=dict(rows=[dict(id='n%d' % i, createdAt=iso(a), updatedAt=iso(b), currentVersionNumber='1.0.0') for i, (a, b) in enumerate(welt)]))
    if 'search=' in pfad:
        n, r = int(pfad.split('page=')[1]), list(shop.values())
        return dict(assets=dict(count=len(r), rows=[{k: v for k, v in x.items() if k != 'versions'} for x in r[n * 2 - 2:n * 2]]))
    g, frisch = pfad[1:17], '?t=' in pfad
    assert frisch, 'the plain address is a day old at times and must never be asked'
    if g not in shop:
        raise urllib.error.HTTPError(pfad, 404, 'nicht da', {}, None)
    return dict(asset={**shop[g], **(dict(author=dict(id=seitenautor[g]['id'], username=seitenautor[g]['name'])) if g in seitenautor else {})})


W.ADDONS, W.CACHE, W.PUBLISH, W.LOGS, W.INSTALLIERT = (TMP / n for n in ('addons', 'cache', 'publish', 'logs', 'installiert'))
for o in (W.ADDONS, W.CACHE, W.PUBLISH, W.LOGS, W.INSTALLIERT): o.mkdir()
INHALT = {'Assets/a.emat': b'aaaa', 'Assets/Tief/b.et': b'b' * 500, 'scripts/c.c': b'class C', '.claude/settings.local.json': b'{}'}


def projekt(guid, name, deps=()):
    q = W.ADDONS / name
    for n, b in INHALT.items(): (q / n).parent.mkdir(parents=True, exist_ok=True); (q / n).write_bytes(b)
    for n in ('Assets/a.emat.meta', 'Assets/quelle.fbx', 'LIESMICH.md', 'thumbnail.png'): (q / n).write_bytes(b'x')
    (q / 'addon.gproj').write_text('GameProject {\n ID "X"\n GUID "%s"\n TITLE "%s"\n Dependencies {\n  "%s"%s\n }\n}' % (guid, name, W.BASIS, ''.join(' "%s"' % d for d in deps)), newline='')
    for p in q.rglob('*'): os.utime(p, ((T - h(2000)).timestamp(),) * 2)
    return q


def push(guid, name, version, alter, sicher=True, abbruch='', texte=True):
    """An own push in the history, with a real folder."""
    o = W.PUBLISH / ('%s_%s_%s' % (name, version, alter)); o.mkdir(); q = W.ADDONS / name
    pak(o / 'data.pak', {n: (q / n).read_bytes() for n in INHALT}); (o / 'addon.gproj').write_bytes((q / 'addon.gproj').read_bytes()); (o / 'previewImage.png').write_bytes(b'x')
    (o / 'manifest.json').write_text(json.dumps(dict(asset=dict(id=guid, name=name, version=version, changelog='neu', dependencies=[dict(assetId=d) for d in W.braucht(q)]), files=[dict(name='data.pak', sha256=version)])))
    os.utime(o / 'manifest.json', (1, 1))
    if texte: (W.CACHE / guid).mkdir(exist_ok=True); (W.CACHE / guid / 'manifest.json').write_text('{}'); os.utime(W.CACHE / guid / 'manifest.json', (1, 1))
    a = W.laden('uploads.json', {}); a[o.name] = {**W.manifest(o), 'zeit': (T - h(alter)).isoformat(), 'sicher': sicher, 'abbruch': abbruch}; W.sichern('uploads.json', a)
    return o


uhr, offen, meldungen, los = [T], [False], [], []
W.jetzt, W.seite, W.workbench_offen = lambda: uhr[0], seite, lambda: offen[0]
echt_hochladen, erfolg = W.hochladen, [True]


def hochladen(u, melde):
    los.append((u['name'], u['version'], u['notiz']))
    if erfolg[0]: push(u['guid'], W.quelle(u['guid']).name, u['version'], (T - uhr[0]).total_seconds() / 3600 - len(los) / 1e4)
    return erfolg[0]


W.hochladen = hochladen
w = W.Waechter(lambda t, wichtig=False: meldungen.append(t))


def runde(an=True):
    """One full round like the window does it: {name: row}, and how many pushes happened."""
    w.an, n = an, len(los); z = w.runde(); w.nachschub(z); return {s['name']: s for s in z}, len(los) - n


mod(GU, 'Mein Ghillie', A, ('1.0.0', 99, 97)); mod(DEP, 'Basis', A, ('1.0.0', 99, 97)); mod(BOO, 'Nasty SKS', FREMD, ('0.0.3', 99, 97), tags=['GHILLIE']); mod(FALSCH, 'Falscher Ghillie', dict(id='eeee', name='WallBangZ'), ('1.0.0', 99, 97))
mod(LAGER, 'Ohne Projekt', A, ('1.0.0', 99, 97))
q, _, _, _ = projekt(GU, 'Mein Ghillie', [DEP]), projekt(DEP, 'Basis'), projekt(BOO, 'Nasty SKS'), projekt(FALSCH, 'Falscher Ghillie')
z, n = runde()
gleich('only mods of the real WallBangZ, ghillie first', list(z), ['Mein Ghillie', 'Basis', 'Ohne Projekt'])
gleich('first look: one message, no alarm', len(meldungen), 1)
gleich('push allowed for ghillie mods, off for others', [s['nachschub'] for s in z.values()], [True, False, False])
gleich('live version with both dates', z['Mein Ghillie']['live']['versionen'][0], dict(version='1.0.0', gepusht=iso(T - h(99)), live=iso(T - h(97))))
gleich('nothing unpushed by file dates', z['Mein Ghillie']['neu']['art'], 'gleich')
gleich('no project on this computer', z['Ohne Projekt']['neu']['art'], 'ohne')
m = W.laden('mods.json', []); W.sichern('mods.json', m + [dict(name='Nasty SKS', guid=BOO, nachschub=True)])
gleich('foreign mod in the list never becomes a row', 'Nasty SKS' in runde()[0], False); W.sichern('mods.json', m)

# not pushed yet
o = push(GU, 'Mein Ghillie', '1.1.0', 1); z, n = runde()
gleich('fresh push is processing', (z['Mein Ghillie']['art'], z['Mein Ghillie']['hoch'], n), ('laeuft', '1.1.0', 0))
gleich('same content, packed and plain files', z['Mein Ghillie']['neu'], dict(art='gleich', basis='1.1.0', dateien=[]))
(q / 'Assets/a.emat').write_bytes(b'AAAA'); (q / 'Assets/neu.et').write_bytes(b'n'); (q / 'scripts/c.c').unlink(); (q / 'notiz.txt').write_bytes(b'x'); (q / '.claude/settings.local.json').write_bytes(b'{1}')
z, _ = runde(); gleich('changed, new and deleted files, notes ignored', z['Mein Ghillie']['neu']['dateien'], [('Assets/a.emat', 'geändert'), ('Assets/neu.et', 'neu'), ('scripts/c.c', 'gelöscht')])

# lost, but changed since: no silent push of other content
uhr[0] = T + h(4); welt[:] = [(a + h(4), b + h(4)) for a, b in welt]; w.welt_zeit = 0; meldungen.clear(); z, n = runde()
gleich('lost but changed is not repeated', (z['Mein Ghillie']['art'], n, 'als neue Version' in z['Mein Ghillie']['grund']), ('verloren', 0, True)); gleich('lost and the reason are told', len(meldungen), 2)
runde(); gleich('and told only once', len(meldungen), 2)
for n_, b in INHALT.items(): (q / n_).write_bytes(b)
(q / 'Assets/neu.et').unlink()

gleich('switched off pushes nothing', runde(an=False)[1], 0)
erlaubt = lambda ja: W.sichern('mods.json', [{**x, 'nachschub': ja} if x['guid'] == GU else x for x in W.laden('mods.json', [])])
erlaubt(False); gleich('mod switched off pushes nothing', runde()[1], 0); erlaubt(True)
offen[0] = True; gleich('open Workbench waits', runde()[1], 0); offen[0] = False
(W.CACHE / GU / 'manifest.json').unlink(); z, n = runde(); gleich('page texts missing', (n, 'Texte fehlen' in z['Mein Ghillie']['grund']), (0, True)); (W.CACHE / GU / 'manifest.json').write_text('{}'); os.utime(W.CACHE / GU / 'manifest.json', (1, 1))
(q / 'data.pak').write_bytes(b'x'); gleich('leftovers in the mod folder', runde()[1], 0); (q / 'data.pak').unlink()
d = W.ADDONS / 'Zweiter'; d.mkdir(); (d / 'addon.gproj').write_text('GUID "%s"' % GU); gleich('two projects with one GUID', runde()[1], 0); (d / 'addon.gproj').unlink()
push(DEP, 'Basis', '1.1.0', -3.5); z, n = runde(); gleich('dependency still processing waits', (n, z['Mein Ghillie']['grund']), (0, 'wartet auf Basis'))
mod(DEP, 'Basis', A, ('1.1.0', -3.5, -4)); 
seitenautor[GU] = FREMD; z, n = runde(); gleich('search says mine, page says foreign: no push, no row', (n, 'Mein Ghillie' in z), (0, False)); seitenautor.clear()
u = [x for x in W.uploads() if x['guid'] == GU][-1]
mod(GU, 'Mein Ghillie', FREMD, ('1.0.0', 99, 97)); gleich('author is checked right before the push', W.fremd(u, [u]), 'gehört BooNasty, nicht WallBangZ')
mod(GU, 'Mein Ghillie', dict(id='eeee', name='WallBangZ'), ('1.0.0', 99, 97)); gleich('same name, other account', W.fremd(u, [u]), 'gehört WallBangZ, nicht WallBangZ')
mod(GU, 'Mein Ghillie', A, ('1.1.0', 1, 0)); gleich('already live is not pushed', W.fremd(u, [u]), 'ist schon live')
mod(GU, 'Mein Ghillie', A, ('1.0.0', 99, 97)); gleich('own mod may be pushed', W.fremd(u, [u]), '')
gleich('never public, own push proven', W.fremd({**u, 'guid': NEU}, [{**u, 'guid': NEU}]), ''); gleich('never public, nothing proven', 'belegt' in W.fremd({**u, 'guid': NEU}, [{**u, 'guid': NEU, 'sicher': False}]), True)

# until it is live
gleich('lost push is repeated', runde()[1], 1); gleich('then it waits', runde()[1], 0)
for i in range(3):
    uhr[0] += h(5); welt[:] = [(a + h(5), b + h(5)) for a, b in welt]; w.welt_zeit = 0
    gleich('still not live after 5 h: push %d' % (i + 2), runde()[1], 1)
erfolg[0] = False; uhr[0] += h(5); welt[:] = [(a + h(5), b + h(5)) for a, b in welt]; w.welt_zeit = 0
gleich('failed push', runde()[1], 1); z, n = runde(); gleich('no second try right away', (n, z['Mein Ghillie']['grund'][:16]), (0, 'nächster Versuch')); uhr[0] += D.timedelta(minutes=31); gleich('next try after the pause', runde()[1], 1); erfolg[0] = True
kaputt[0] = True
try: runde(); gleich('no network', 1, 0)
except OSError: gleich('no network, no round, no push', True, True)
kaputt[0] = False; meldungen.clear(); mod(GU, 'Mein Ghillie', A, ('1.1.0', -20, -21), ('1.0.0', 99, 97)); z, n = runde()
gleich('live ends the job', (z['Mein Ghillie']['art'], n, meldungen), ('ruhig', 0, ['Mein Ghillie 1.1.0 ist jetzt live, Auftrag erledigt nach 5 Pushes']))

# gallery: a push must never be able to empty it
def galerie(ordner, n): [(ordner / ('screenshot%d.jpg' % i)).write_bytes(b'%d' % i) for i in range(n)]
v = lambda: W.vorlage(GU, 'Mein Ghillie', '9.0.0', '', [x for x in W.uploads() if x['guid'] == GU])
karte = lambda n: W.sichern('karten.json', {**W.laden('karten.json', {}), GU: {**W.laden('karten.json', {})[GU], 'bilder': n}})
karte(3); gleich('page has more pictures than this computer', '3 Galerie-Bilder, hier liegen nur 0' in W.hindernis(v(), True), True)
galerie(o, 3); gleich('pictures come from the push that has them all', (v()['ordner'], v()['bilder'], W.hindernis(v(), True)), (str(o), 3, '')); karte(0)
gleich('ten pictures stay in order', [p.stem for p in (galerie(W.CACHE / GU, 11), W.bilder(W.CACHE / GU))[1]][-2:], ['screenshot9', 'screenshot10'])
x = [x for x in W.uploads() if x['guid'] == GU][-1]; gleich('repeat misses a picture of the original push', 'Galerie-Bilder' in W.hindernis({**x, 'bilder': 2}), True)
b = Path(x['ordner']); (b / 'previewImage.png').unlink(); gleich('preview picture: project thumbnail as a stand-in', W.vorschaubild(x), q / 'thumbnail.png'); (q / 'thumbnail.png').unlink(); gleich('no preview picture at all', 'Vorschaubild' in W.hindernis(x), True)
(b / 'previewImage.png').write_bytes(b'x'); (q / 'thumbnail.png').write_bytes(b'x')

# orders for a new version
gleich('nothing new, no order', w.beauftragen(GU, '1.2.0', 'x'), 'Es gibt nichts Neues zu pushen, das Projekt ist gleich mit 1.1.0.')
gleich('foreign mod cannot be ordered', w.beauftragen(BOO, '9.9.9', ''), 'Diese Mod gehört nicht WallBangZ.')
gleich('copied author name cannot be ordered', w.beauftragen(FALSCH, '9.9.9', ''), 'Diese Mod gehört nicht WallBangZ.')
gleich('unknown mod cannot be ordered', 'Publish-Fenster' in w.beauftragen(NEU, '1.0.0', ''), True)
gleich('version must be higher', w.beauftragen(GU, '1.1.0', ''), 'Die Version muss höher sein als 1.1.0.'); gleich('version must be clean', 'Form 1.2.3' in w.beauftragen(GU, '1.2 & calc', ''), True)
ups = [x for x in W.uploads() if x['guid'] == GU]; gleich('suggested version', W.naechste(dict(version='1.1.0'), ups), '1.1.1'); gleich('aborted version is suggested again', W.naechste(dict(version='1.1.0'), ups + [up('1.2.0', 1) | dict(abbruch='x')]), '1.2.0')
(q / 'Assets/a.emat').write_bytes(b'neuer Inhalt')
w.beauftragen(GU, '1.2.0', 'x'); (q / 'Assets/a.emat').write_bytes(INHALT['Assets/a.emat']); meldungen.clear()
gleich('change taken back: order ends without a push', (runde()[1], W.laden('auftraege.json', 1), meldungen), (0, {}, ['Mein Ghillie: nichts Neues mehr zu pushen, Auftrag 1.2.0 beendet'])); (q / 'Assets/a.emat').write_bytes(b'neuer Inhalt')
gleich('order stands', w.beauftragen(GU, '1.2.0', 'Neue Farbe\n'), ''); z, n = runde(an=False); gleich('order waits for the switch', (n, z['Mein Ghillie']['auftrag']['version']), (0, '1.2.0'))
gleich('order is pushed', (runde()[1], los[-1]), (1, ('Mein Ghillie', '1.2.0', 'Neue Farbe'))); gleich('once', runde()[1], 0)
mod(GU, 'Mein Ghillie', A, ('1.2.0', -25, -26)); z, _ = runde(); gleich('order ends when live', (z['Mein Ghillie']['auftrag'], W.laden('auftraege.json', 1)), (None, {}))
n = len(los)
for i in range(6): uhr[0] += h(5); welt[:] = [(a + h(5), b + h(5)) for a, b in welt]; w.welt_zeit = 0; runde()
gleich('live and nothing new: no push for the next 30 hours', len(los) - n, 0)
(q / 'Assets/a.emat').write_bytes(b'weitergebaut'); z, n = runde(); gleich('built on, but no order: shown, not pushed', (z['Mein Ghillie']['neu']['art'], n), ('geaendert', 0)); (q / 'Assets/a.emat').write_bytes(b'neuer Inhalt'); uhr[0] -= h(30)

# aborted
push(GU, 'Mein Ghillie', '1.3.0', -26, sicher=False, abbruch='von Hand abgebrochen'); z, n = runde()
gleich('aborted is shown, not pushed on its own', (z['Mein Ghillie']['art'], z['Mein Ghillie']['hoch'], z['Mein Ghillie']['text'], n), ('abgebrochen', '1.3.0', 'von Hand abgebrochen', 0))
push(GU, 'Mein Ghillie', '1.3.0', -26.1); gleich('a later good push replaces it', runde()[0]['Mein Ghillie']['abbruch'], None)
o = push(GU, 'Mein Ghillie', '1.4.0', -26.3, sicher=False); shop[GU]['updatedAt'] = iso(T + h(26.3)); runde()
gleich('the page proves a push without a log', [x['sicher'] for x in W.uploads() if x['version'] == '1.4.0'], [True])

# the log of the Workbench, read by uploads()
lo = push(DEP, 'Basis', '2.0.0', -26); a = W.laden('uploads.json', {}); del a[lo.name]; W.sichern('uploads.json', a)
def log(name, *zeilen, alter=3600):
    t = D.datetime.now() - D.timedelta(seconds=alter); f = W.LOGS / t.strftime('logs_%Y-%m-%d_' + name) / 'console.log'; f.parent.mkdir()
    f.write_text('\n'.join(t.strftime('%H:%M:%S.000 X : ') + x for x in zeilen)); os.utime(f, (t.timestamp(),) * 2); os.utime(lo / 'manifest.json', (t.timestamp(),) * 2); return f
W.jetzt = lambda: D.datetime.now(D.timezone.utc); stand2 = lambda: [(x['sicher'], x['abbruch']) for x in W.uploads() if x['version'] == '2.0.0']
f = log('a', 'Bundle successfully saved into: %s' % lo, 'Publishing project to Workshop...', alter=60); gleich('running push is not aborted', stand2(), []); f.unlink()
f = log('b', 'Bundle successfully saved into: %s' % lo, 'Publishing project to Workshop...'); gleich('Workbench was closed in the middle', stand2(), [(False, 'Workbench vorher beendet')]); f.unlink(); a = W.laden('uploads.json', {}); W.sichern('uploads.json', {k: v for k, v in a.items() if v['version'] != '2.0.0'})
f = log('c', 'Bundle successfully saved into: %s' % lo, 'Publishing project to Workshop...', 'Project uploaded successfully', 'Publishing canceled by user!'); gleich('canceled after the upload still counts', stand2(), [(True, '')])
print(ok, 'cases ok')
