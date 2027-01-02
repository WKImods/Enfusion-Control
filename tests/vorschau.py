"""The real window with invented uploads in every state. Nothing is read from or sent to the Workshop, the Workbench is tests/falsche_workbench.py.

python tests/vorschau.py            look at it and press everything, even the switch is harmless here
python tests/vorschau.py --schliessen  closes the window in the middle of a push, with the real question
python tests/vorschau.py --bilder de|en  pictures for the two guides, see tests/bilder.py
python tests/vorschau.py --start    first start of somebody new: name, account, proof
python tests/vorschau.py --pruefen  clicks through it by itself, checks the results and saves pictures to build/bilder
"""
import ctypes, datetime as D, json, os, pathlib, subprocess, sys, tempfile, time, urllib.error
from ctypes import wintypes
HIER = pathlib.Path(__file__).parent
TMP = pathlib.Path(tempfile.mkdtemp(prefix='enfusion_vorschau_'))
os.environ['ENFUSION_CONTROL_DATEN'] = str(TMP / 'daten')
sys.path.insert(0, str(HIER.parent)); sys.stdout.reconfigure(encoding='utf-8')
import kern as K, app as A, leiste as L
from pakschreiber import pak

h = lambda x: D.timedelta(hours=x)
NUN = K.jetzt()
iso = lambda t: t.strftime('%Y-%m-%dT%H:%M:%S.000Z')
GUID = lambda i: '%016X' % (0xA000000000000000 + i)
K.ALTE_FASSUNG = TMP / 'alt'
K.ADDONS, K.LOGS, K.PUBLISH, K.CACHE, K.INSTALLIERT = (TMP / n for n in ('addons', 'logs', 'publish', 'cache', 'installiert'))
for o in (K.LOGS, K.INSTALLIERT): o.mkdir()
K.WB = K.SPIEL = pathlib.Path('Z:/gibt/es/nicht.exe')
K.AUTOR.update(id='c0c0', name='WallBangZ', vorrang='ghillie')
K.TAKT, K.NACHLAUF = .2, .05
K.start = lambda args: subprocess.Popen('"%s" "%s" %s' % (sys.executable, HIER / 'falsche_workbench.py', args), creationflags=0x08000000)
K.workbench_offen = lambda: False
geoeffnet, laut, gefuellt = [], [], []
L.LAUF, L.FREIGABE = r'Software\EnfusionControlVorschau\Run', r'Software\EnfusionControlVorschau\Approved'      # never the real start of Windows
# pictures of the Workshop come from a server of our own
import http.server, io, threading
from PIL import Image
def farbe(c):
    b = io.BytesIO(); Image.new('RGB', (640, 360), c).save(b, 'JPEG'); return b.getvalue()
class Bilder(http.server.BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.send_header('Content-Type', 'image/jpeg'); self.end_headers(); self.wfile.write(farbe({'a': '#5b7a3a', 'b': '#8a6d3b', 'c': '#3d5f73'}.get(self.path[1:2], '#555')))
    def log_message(self, *a): pass
cdn = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Bilder); threading.Thread(target=cdn.serve_forever, daemon=True).start(); K.BILDER = 'http://127.0.0.1:%d/' % cdn.server_port
K.statistik_seite = lambda g: '<li>Rank: <strong>#%d</strong></li><li>Players online: <strong>%d</strong></li><li>Servers: <strong>%d</strong></li><a href="https://reforgermods.com/server/1">%s</a>' % (900, 40, 7, g) if int(g, 16) % 3 == 0 else ''
# the publish window: a process that does nothing stands for the Workbench
publish = []
def fenster_start(args): publish.append((args, subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'], creationflags=0x08000000))); return publish[-1][1]
K.fenster_start = fenster_start; K.formular.oeffne = lambda pid, lebt: time.sleep(1.5) or 1; K.formular.nach_vorn = lambda h: None; K.formular.fuelle = lambda pid, h, v: gefuellt.append(v) or []
A.webbrowser = type('W', (), dict(open=staticmethod(geoeffnet.append)))
A.NAME, A.SPERRE = 'Enfusion Control (Vorschau)', 'EnfusionControlVorschau'
A.aufmerksam = lambda: laut.append(1)
os.environ.update(ENFUSION_TEST_LOGS=str(K.LOGS), ENFUSION_TEST_LAGE='gut', ENFUSION_TEST_PAUSE='1.2', ENFUSION_TEST_MANIFEST='1')

# name, live [(version, hours since live)], pushes [(version, hours ago, proven, aborted why)], files changed since
MODS = [('Wookie Modular Ghillie', [('1.4.2', 29)], [('1.4.2', 31, 1, ''), ('1.4.3', 4.9, 1, ''), ('1.4.4', 1.1, 1, '')], 0),
        ('Wookie Adaptive Camosuit', [('2.0.0', 50)], [('2.1.0', 7.2, 1, ''), ('2.1.0', 4.1, 1, '')], 0),
        ('WOOKIE_GHILLIE_CHAOS', [('2.0.22', 90)], [('2.0.24', 2.15, 1, '')], 3),
        ('Wookie Ghillie - Backpacks', [('1.0.13', 3000)], [('1.0.14', 26, 1, '')], 2),
        ('Wookie Ghillie  Hood & Helmet', [], [('1.0.0', 5.4, 0, '')], 0),
        ('Wookie Ghillie - Waving Leaves', [('1.0.1', 200)], [('1.0.1', 202, 1, ''), ('1.0.2', 20, 0, 'von Hand abgebrochen')], 0),
        ('Wookie_Ghilliesuit', [('1.3.27', 3300)], [], 125), ('Wookie_Ghilliegloves', [('1.0.18', 3300)], [], 0),
        ('Wookie_Ghillieboots', [('1.4.16', 58)], [('1.4.16', 60, 1, '')], 4), ('WKI Kill Confirmed', [('1.0.1', 3600)], [], 0), ('Wookie_core', [('1.0.2', 4000)], [], 0), ('Simple_Ricehat', [('1.1.19', 8000)], [], None)]
LOKAL, FREMD, NOTIZ, KURZ, LANG = ('Wookie Silencer', 'Wookie_Billboard'), ('Nasty SKS', 'BooNasty'), '- Erfundener Änderungstext\n- <b>kein HTML</b>', 'Erfundener Kurztext zu %s.', 'Erfundene Beschreibung\nmit zwei Zeilen'
if '--bilder' in sys.argv:
    import bilder as B
    MODS, LOKAL, FREMD, NOTIZ, KURZ, LANG, farbe, K.statistik_seite = B.MODS, B.LOKAL, B.FREMD, B.NOTIZ, B.KURZ, B.LANG, B.tarn, B.statistik
    K.AUTOR.update(name=B.AUTOR, vorrang='')
shop, hist = {}, {}
inhalt = lambda i: b'Inhalt %d' % i


def projekt(ordner, guid, name, anders=0):
    o = K.ADDONS / ordner; o.mkdir(parents=True); (o / 'addon.gproj').write_text('GUID "%s"\n TITLE "%s"' % (guid, name))
    for i in range(130):
        (o / ('%d.emat' % i)).write_bytes(inhalt(i) + (b' neu' if i < anders else b''))
        if i >= anders: os.utime(o / ('%d.emat' % i), (1e9, 1e9))


def im_workshop(guid, name, versionen, autor=K.AUTOR['id'], wer=K.AUTOR['name']):
    v = [dict(version=n, createdAt=iso(NUN - h(a + 2)), updatedAt=iso(NUN - h(a)), published=True) for n, a in versionen]
    shop[guid] = dict(id=guid, name=name, summary=KURZ.replace('%s', name), description=LANG, license='Arma Public License (APL)', downloads=1000 + len(name) * 37, averageRating=.8, ratingCount=12, currentVersionSize=5e6, gameVersion='1.6.0', previews=[dict(url=K.BILDER + 'a.jpg', thumbnails={'image/jpeg': [dict(url=K.BILDER + 'a.jpg', width=640)]})], screenshots=[dict(url=K.BILDER + 'b.jpg')] if name == 'Wookie_Ghilliesuit' else [], tags=[dict(name='CHARACTERS')] + ([dict(name='GHILLIE')] if 'Adaptive' in name else []), author=dict(id=autor, username=wer), currentVersionNumber=versionen[0][0], createdAt=v[0]['createdAt'], updatedAt=v[0]['updatedAt'], versions=v)


for i, (name, live, pushes, anders) in enumerate(MODS):
    g = GUID(i)
    if live: im_workshop(g, name, live)
    if anders is not None: projekt(name, g, name, anders)
    (K.CACHE / g).mkdir(parents=True)
    for v, vor, belegt, warum in pushes:
        z = K.PUBLISH / ('%s_%s_%s' % (name, v, vor)); z.mkdir(parents=True); (z / 'previewImage.png').write_text('bild'); pak(z / 'data.pak', {'%d.emat' % i: inhalt(i) for i in range(130)}); (z / 'addon.gproj').write_bytes((K.ADDONS / name / 'addon.gproj').read_bytes())
        (z / 'manifest.json').write_text(json.dumps(dict(asset=dict(id=g, name=name, version=v, changelog=NOTIZ), files=[dict(name='data.pak', sha256=v)])), encoding='utf-8')
        hist[z.name] = {**K.manifest(z), 'zeit': (NUN - h(vor)).isoformat(), 'sicher': bool(belegt), 'abbruch': warum}
    if name != 'Wookie_Ghilliesuit':
        (K.CACHE / g / 'manifest.json').write_text(json.dumps(dict(asset=dict(id=g, name=name, version='0'), files=[]))); (K.CACHE / g / 'previewImage.png').write_text('bild')
        os.utime(K.CACHE / g / 'manifest.json', (1, 1))
for i, n in enumerate(LOKAL): projekt(n, GUID(50 + i), n)
(K.ADDONS / LOKAL[1] / 'Scripts/WorkbenchGame/EnfusionMCP').mkdir(parents=True); (K.ADDONS / LOKAL[0] / 'thumbnail.png').write_bytes(farbe('#9a5b2f'))
projekt(FREMD[0].replace(' ', ''), GUID(60), FREMD[0]); im_workshop(GUID(60), FREMD[0], [('0.0.3', 5000)], 'fremd', FREMD[1])
im_workshop(GUID(61), 'Ghillie vom falschen WallBangZ', [('1.0.0', 50)], 'faelschung', 'WallBangZ')


def seite(pfad=''):
    if 'sort=newest' in pfad:
        return dict(assets=dict(rows=[dict(id='n%d' % i, currentVersionNumber='1.0.0', createdAt=iso(NUN - h(i * .25 + 2 + (i % 5) * .08)), updatedAt=iso(NUN - h(i * .25))) for i in range(30)]))
    if 'search=' in pfad:
        return dict(assets=dict(count=len(shop), rows=list(shop.values())))
    if pfad[1:17] not in shop:
        raise urllib.error.HTTPError(pfad, 404, 'nicht da', {}, None)
    return dict(asset=shop[pfad[1:17]], getAssetDownloadTotal=dict(total=1000 + int(pfad[1:17], 16) % 97 * 37))


K.seite = seite
K.sichern('uploads.json', {} if '--start' in sys.argv else hist)
K.sichern('einstellungen.json', dict(sprache='de'))
if '--start' not in sys.argv: K.sichern('autor.json', K.AUTOR)
K.sichern('mods.json', [])


def bild(name):
    """Picture of the own window only, also when something lies on top of it."""
    from PIL import Image
    u, g = ctypes.windll.user32, ctypes.windll.gdi32
    for f in (u.FindWindowW, u.GetWindowDC, g.CreateCompatibleDC, g.CreateCompatibleBitmap): f.restype = ctypes.c_void_p
    w = ctypes.c_void_p(u.FindWindowW(None, A.NAME)); r = wintypes.RECT(); u.GetWindowRect(w, ctypes.byref(r)); b, t = r.right - r.left, r.bottom - r.top
    dc = ctypes.c_void_p(u.GetWindowDC(w)); m = ctypes.c_void_p(g.CreateCompatibleDC(dc)); bm = ctypes.c_void_p(g.CreateCompatibleBitmap(dc, b, t)); g.SelectObject(m, bm)
    u.PrintWindow(w, m, 2); puffer = ctypes.create_string_buffer(b * t * 4); kopf = (ctypes.c_uint32 * 10)(40, b, (1 << 32) - t, 1 | 32 << 16)
    g.GetDIBits(m, bm, 0, t, puffer, kopf, 0); ziel = HIER.parent / 'build/bilder'; ziel.mkdir(parents=True, exist_ok=True)
    Image.frombuffer('RGB', (b, t), puffer, 'raw', 'BGRX', 0, 1).save(ziel / (name + '.png'))


def pruefen(f, api):
    ok, js = [0], f.evaluate_js

    def warte(name, ausdruck, sek=15):
        t = time.time()
        while time.time() - t < sek:
            if js('!!(%s)' % ausdruck):
                ok[0] += 1; print('ok  ', name); return
            time.sleep(.15)
        raise AssertionError('%s | %s | %s' % (name, ausdruck, js('document.body.innerText')))
    SEITLICH = "(m=>m.scrollWidth<=m.clientWidth)(document.querySelector('main:not([hidden])'))"
    try:
        zeile = lambda n: "[...document.querySelectorAll('#lage .mod')].find(m=>m.querySelector('b').textContent.startsWith('%s'))" % n
        text = lambda n, was: zeile(n) + ".textContent.includes('%s')" % was
        drin = lambda ort: "[...document.querySelectorAll('#%s .mod b:first-child')].map(b=>b.textContent).join('|')" % ort
        pushes = lambda: len(list(K.LOGS.iterdir()))
        time.sleep(.6)
        warte('heading counts the four states', "document.getElementById('titel').textContent=='2 verloren, 3 unterwegs, 1 abgebrochen, 2 nicht gepusht'")
        warte('pushed, not live: lost ones first', "document.querySelectorAll('#offen-liste .mod').length==5&&document.querySelector('#offen-liste .mod').classList.contains('art-verloren')")
        warte('aborted', "document.querySelectorAll('#halb-liste .mod').length==1&&%s" % text('Wookie Ghillie - Waving', '1.0.2 kam nicht in den Workshop') + '&&' + text('Wookie Ghillie - Waving', 'Nichts zu pushen') + "&&!document.querySelector('#halb-liste .knopf')")
        warte('not pushed, exact and estimated', text('Wookie_Ghillieboots', '4 Dateien anders als 1.4.16') + '&&' + text('Wookie_Ghilliesuit', '125 Dateien neuer'))
        warte('never pushed projects are counted', "document.getElementById('nie').textContent.startsWith('Dazu 2 Projekte')"); warte('live with date', text('Wookie_Ghilliegloves', 'live seit')); warte('ghillie mods stand first', "document.querySelectorAll('#ruhig-ghillie .mod').length==1&&document.querySelectorAll('#ruhig-rest .mod').length==3")
        warte('no foreign mod, not even with the same author name', "!document.getElementById('lage').textContent.match(/Nasty|falschen/)")
        warte('switch starts off', "document.getElementById('an').getAttribute('aria-checked')=='false'"); time.sleep(.5); bild('1_uebersicht')
        js("document.getElementById('lage').scrollTop=9999"); time.sleep(.4); bild('1b_unten'); js("document.getElementById('lage').scrollTop=0")
        js(zeile('Wookie Modular') + ".querySelector('.name').click()"); warte('details open', "document.querySelectorAll('.mehr table tr').length==4")
        warte('notes are text, not HTML', "document.querySelector('.notiz').textContent.includes('<b>kein HTML</b>')"); time.sleep(.3); bild('2_details')
        js(zeile('Wookie Modular') + ".querySelector('.name').click()"); warte('details close', "!document.querySelector('.mehr')")
        js(zeile('WOOKIE_GHILLIE_CHAOS') + ".querySelector('.klein-schalter').click()"); warte('pushing forbidden for one mod', zeile('WOOKIE_GHILLIE_CHAOS') + ".querySelector('.klein-schalter').getAttribute('aria-checked')=='false'")
        assert [m['nachschub'] for m in K.laden('mods.json', []) if m['name'] == 'WOOKIE_GHILLIE_CHAOS'] == [False]
        js(zeile('Wookie_Ghilliesuit') + ".querySelector('.knopf').click()"); warte('push window holds the page', "document.getElementById('push').open&&document.getElementById('push-kurz').value.startsWith('Erfundener Kurztext')&&document.querySelectorAll('#push-galerie img').length==1&&document.querySelector('#push-kategorien [aria-pressed=true]').textContent=='CHARACTERS'")
        warte('it says that only the publish window works for this one', "document.getElementById('push-weg').textContent.startsWith('Diese Mod geht gerade nur über das Publish-Fenster')&&document.getElementById('push-ok').textContent=='Publish-Fenster ausfüllen'"); time.sleep(.3); bild('3_push')
        js("document.getElementById('push-seite').open=true"); f.create_file_dialog = lambda *a, **b: [str(TMP / 'neu.png')]; (TMP / 'neu.png').write_bytes(farbe('#aa3344'))
        js("document.querySelector('#push-galerie .knopf').click()"); warte('picture added', "document.querySelectorAll('#push-galerie img').length==2"); js("document.querySelector('#push-galerie figure button').click()"); warte('picture removed', "document.querySelectorAll('#push-galerie img').length==1&&document.querySelector('#push-galerie img').src.startsWith('data:image/png')")
        js("(()=>{const k=document.getElementById('push-kurz');k.value='x'.repeat(1025);k.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('push-ok').click()})()"); warte('too long a text is refused', "document.getElementById('push-hindernis').textContent.includes('1025 von höchstens 1024')&&document.querySelector('[data-zaehler=kurz]').classList.contains('fehler')")
        js("(()=>{const k=document.getElementById('push-kurz');k.value='Besserer Kurztext';k.dispatchEvent(new Event('input',{bubbles:true}))})()"); warte('changed text is named', "document.getElementById('push-weg').textContent.includes('Publish-Fenster an: Kurztext.')"); js("document.getElementById('push').scrollTop=250"); time.sleep(.3); bild('3b_push_seite')
        js("document.getElementById('push-ok').click()"); warte('publish window is being prepared', "!document.getElementById('push').open&&document.getElementById('formular').textContent.includes('Wookie_Ghilliesuit 1.3.28')"); warte('ready, Publish stays with the person', "document.getElementById('formular').textContent.includes('drück auf Publish')", 20); time.sleep(.2); bild('3c_fenster_bereit')
        v = gefuellt[0]; assert (v['kurz'], v['version'], 'lang' in v, v['bilder'].count('\n'), pathlib.Path(v['bilder']).read_bytes()) == ('Besserer Kurztext', '1.3.28', False, 0, farbe('#aa3344')), v
        d = K.LOGS / 'logs_fenster'; d.mkdir(); (d / 'console.log').write_text('CLI Params: -wbModule ResourceManager -run -gproj %s\nProject uploaded successfully' % (K.ADDONS / 'Wookie_Ghilliesuit/addon.gproj')); warte('upload out of the publish window is noticed', "document.getElementById('formular').textContent.includes('ist oben')")
        publish[0][1].kill(); warte('closed again', "document.getElementById('formular').hidden"); (d / 'console.log').unlink(); d.rmdir()
        js(zeile('Wookie_Ghillieboots') + ".querySelector('.knopf').click()"); warte('push window suggests the next version', "document.getElementById('push').open&&document.getElementById('push-version').value=='1.4.17'&&document.getElementById('push-ok').textContent=='Auftrag anlegen'")
        js("document.getElementById('push-version').value='1.4.16';document.getElementById('push-version').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}))"); warte('too low a version is refused, Enter sends instead of closing', "document.getElementById('push-hindernis').textContent.includes('höher sein als 1.4.16')")
        js("document.getElementById('push-version').value='1.5.0';document.getElementById('push-notiz').value='Neue Farbe'"); time.sleep(.3); bild('4_push')
        js("document.getElementById('push-ok').click()"); warte('order waits', text('Wookie_Ghillieboots', 'startet, sobald der Wächter an ist'))
        assert not pushes(), 'pushed while switched off'
        js("document.getElementById('an').click()"); warte('switched on', "document.getElementById('an-titel').textContent=='Wächter ist an'")
        warte('a push is running', "document.getElementById('taetig').textContent.includes('hochgeladen')"); time.sleep(.3); bild('5_laeuft')
        warte('repeated push is processing again', zeile('Wookie Adaptive') + ".classList.contains('art-laeuft')", 30); warte('three pushes counted, job goes on', text('Wookie Adaptive', 'bis 2.1.0 live ist. Bisher 3 Pushes'))
        warte('then the order is pushed', zeile('Wookie_Ghillieboots') + ".classList.contains('art-laeuft')&&" + text('Wookie_Ghillieboots', 'bis 1.5.0 live ist. Bisher 1 Push.'), 30)
        warte('changed mod is not repeated, with the reason', text('Wookie Ghillie - Backpacks', 'die Mod wurde seitdem geändert'), 30)
        assert pushes() == 2, 'exactly two pushes'
        im_workshop(GUID(1), 'Wookie Adaptive Camosuit', [('2.1.0', 0), ('2.0.0', 50)]); warte('idle', "document.getElementById('taetig').hidden", 30)
        js("document.getElementById('pruefen').click()"); warte('live ends the job', "%s.includes('Wookie Adaptive')" % drin('ruhig-ghillie'), 30); warte('and is told', "document.getElementById('log').textContent.includes('2.1.0 ist jetzt live, Auftrag erledigt nach 3 Pushes')")
        js("document.getElementById('an').click()"); warte('switched off', "document.getElementById('an-titel').textContent=='Wächter ist aus'"); time.sleep(.5); warte('idle again', "document.getElementById('taetig').hidden", 30); bild('6_danach')
        js(zeile('Wookie Adaptive') + ".querySelector('.name').click()"); js("[...document.querySelectorAll('.mehr .knopf')].find(b=>b.textContent.startsWith('Workshop')).click()"); time.sleep(.3); assert geoeffnet and '?t=' in geoeffnet[0]
        js("document.querySelector('[data-sicht=mods]').click()"); warte('mods view', "document.querySelectorAll('#mods-da .eintrag').length==12&&document.querySelectorAll('#mods-lokal .eintrag').length==3")
        warte('foreign project is named', "document.getElementById('mods-lokal').textContent.includes('gehört BooNasty, wird nie gepusht')&&document.querySelectorAll('#mods-lokal .knopf').length==2"); warte('no mod row sticks out sideways', SEITLICH); time.sleep(.3); bild('7_mods')
        lokal = lambda n: "[...document.querySelectorAll('#mods-lokal .eintrag')].find(m=>m.textContent.includes('%s')).querySelector('.knopf').click()" % n
        js(lokal('Silencer')); warte('first version: open form with a hint', "document.getElementById('push').open&&document.getElementById('push-seite').open&&document.getElementById('push-info').textContent.startsWith('Diese Mod war noch nie im Workshop')&&document.getElementById('push-version').value=='1.0.0'&&document.getElementById('push-name').value=='Wookie Silencer'&&document.getElementById('push-notiz-feld').hidden"); time.sleep(.3); bild('7b_erste_version')
        js("document.getElementById('push-ok').click()"); warte('first version: what is missing is named', "document.getElementById('push-hindernis').textContent=='Es fehlt noch: Kategorien, Kurztext, Beschreibung.'"); js("document.querySelector('#push [value=zu]').click()")
        js(lokal('Billboard')); warte('hard reason: nothing but the explanation', "document.getElementById('push').open&&document.getElementById('push-hindernis').textContent.includes('EnfusionMCP')&&document.getElementById('push-ok').hidden&&document.getElementById('push-felder').hidden"); time.sleep(.3); bild('7c_geht_nicht'); js("document.querySelector('#push [value=zu]').click()")
        js("document.querySelector('[aria-label=\"Simple_Ricehat überwachen\"]').click()"); warte('mod not watched any more', "!document.getElementById('lage').textContent.includes('Ricehat')", 30)
        js("document.querySelector('[data-sicht=protokoll]').click()"); warte('log view', "document.querySelectorAll('#log li').length>5"); time.sleep(.3); bild('8_protokoll')
        # English: every view once, no German word may be left (notes and the log path stay as they are)
        deutsch = lambda wo: "(()=>{const e=document.getElementById('%s').cloneNode(true);e.querySelectorAll('.notiz,code').forEach(x=>x.remove());return (e.textContent.match(/[äöüßÄÖÜ]|\\b(ist|nicht|wird|und|der|die|das|noch|Dateien|Auftrag|geschätzt|seit|gepusht|heute|vor|bis)\\b/g)||[]).join()})()" % wo
        def englisch(wo):
            rest = js(deutsch(wo)); assert not rest, 'German left in %s: %s' % (wo, rest); ok[0] += 1; print('ok   no German left in', wo)
        js("document.getElementById('sprache').click()"); warte('switched to English', "document.documentElement.lang=='en'&&document.getElementById('sprache').textContent=='Deutsch'&&document.getElementById('an-titel').textContent=='Watcher is off'")
        assert K.laden('einstellungen.json', {})['sprache'] == 'en', 'choice is stored'
        englisch('log'); warte('log in English', "document.getElementById('log').textContent.includes('2.1.0 is live now, job done after 3 pushes')"); time.sleep(.3); bild('10_en_log')
        js("document.querySelector('[data-sicht=mods]').click()"); warte('mods in English', "document.getElementById('mods-lokal').textContent.includes('belongs to BooNasty, never pushed')&&document.getElementById('mods-titel').textContent.includes('by WallBangZ')&&document.getElementById('suche').placeholder=='Name or GUID'"); englisch('mods'); time.sleep(.3); bild('11_en_mods')
        js("document.querySelector('[data-sicht=lage]').click()"); js(zeile('Wookie Modular') + ".querySelector('.name').click()"); warte('details in English', "document.querySelector('.mehr').textContent.includes('Change note')&&document.querySelector('.mehr').textContent.includes('not live yet')"); englisch('lage'); time.sleep(.3); bild('12_en_uebersicht')
        js(zeile('Wookie Modular') + ".querySelector('.name').click()"); js(zeile('Wookie_Ghilliesuit') + ".querySelector('.knopf').click()"); warte('push window in English', "document.getElementById('push').open&&document.getElementById('push-weg').textContent.startsWith('This mod currently only works')"); js("document.getElementById('push-kurz').value=document.getElementById('push-lang').value='';document.getElementById('push-seite').open=true"); englisch('push'); time.sleep(.3); bild('13_en_push')
        js("document.querySelector('#push [value=zu]').click()")
        js("document.querySelector('[data-sicht=lage]').click()"); K.seite = lambda p='': 1 / 0; js("document.getElementById('pruefen').click()"); warte('Workshop down is said, rows stay', "!document.getElementById('fehler').hidden&&document.querySelectorAll('#lage .mod').length>5", 30)
        warte('the error is English too', "document.getElementById('fehler').textContent.startsWith('The Workshop cannot be read right now')")
        f.resize(940, 640); time.sleep(.8); bild('9_klein'); warte('nothing sticks out sideways', 'document.documentElement.scrollWidth<=innerWidth')
        js("document.getElementById('sprache').click()"); warte('back to German', "document.documentElement.lang=='de'&&document.getElementById('an-titel').textContent=='Wächter ist aus'&&document.querySelector('[data-sicht=protokoll]').textContent=='Protokoll'&&document.getElementById('fehler').textContent.startsWith('Der Workshop ist gerade')&&document.getElementById('titel').textContent.includes('unterwegs')")
        time.sleep(.3); bild('14_klein_de'); warte('nothing sticks out sideways in German', 'document.documentElement.scrollWidth<=innerWidth'); js("document.querySelector('[data-sicht=mods]').click()"); warte('nor in the small list of mods', "document.querySelectorAll('#mods-lokal .eintrag').length==3&&" + SEITLICH); js("document.querySelector('[data-sicht=lage]').click()"); assert K.laden('einstellungen.json', {})['sprache'] == 'de'
        assert laut, 'important messages must be noticed'
        # the symbol next to the clock
        from System import Action
        s = api._symbol; gui = lambda was: f.native.Invoke(Action(was)); klick = lambda p: gui(lambda: s.punkte[p].PerformClick()); lies = lambda p: (gui(lambda: s.zeigen(True)), s.punkte[p])[1]
        def sym(name, a, b=True): assert a == b, (name, a, b); ok[0] += 1; print('ok  ', name)
        sym('symbol is there and says the watcher is off', (lies('schalten').Text, s.icon.Visible, 'Wächter ist aus' in s.icon.Text), ('Wächter einschalten', True, True)); K.seite = lambda p='': 1 / 0
        klick('schalten'); sym('switched on from there', api._w.an and lies('schalten').Text == 'Wächter ausschalten'); klick('schalten'); sym('and off', not api._w.an)
        klick('minimiert'); sym('start minimized is stored', (K.laden('einstellungen.json', {})['start'], lies('minimiert').Checked, s.punkte['normal'].Checked), ('minimiert', True, False))
        sym('start with Windows is off at first', lies('windows').Checked, False); klick('windows'); sym('on by a click', lies('windows').Checked and L.autostart()); klick('windows'); sym('off by the next', L.autostart(), False)
        u = ctypes.windll.user32; da = lambda: bool(u.IsWindowVisible(ctypes.c_void_p(u.FindWindowW(None, A.NAME)))); u.FindWindowW.restype = ctypes.c_void_p
        klick('weiter'); u.PostMessageW(ctypes.c_void_p(u.FindWindowW(None, A.NAME)), 0x10, 0, 0); time.sleep(1); sym('closing keeps it running next to the clock', (da(), s.icon.Visible), (False, True)); klick('auf'); time.sleep(.5); sym('open brings it back', da()); klick('weiter')
        print(ok[0], 'window checks ok')
    except Exception as e:
        import traceback; traceback.print_exc(); print('FEHLER', repr(e)); bild('fehler')
    for a, p in publish: p.kill()
    import winreg
    for x in (L.LAUF, L.FREIGABE, r'Software\EnfusionControlVorschau'):
        try: winreg.DeleteKey(winreg.HKEY_CURRENT_USER, x)
        except OSError: pass
    f.destroy()


def neuling(f, api):
    """First start: nothing is known, two accounts share the name, and nothing is pushed before the Workbench has named the account."""
    ok, js = [0], f.evaluate_js
    def warte(name, ausdruck, sek=15):
        t = time.time()
        while time.time() - t < sek:
            if js('!!(%s)' % ausdruck): ok[0] += 1; print('ok  ', name); return
            time.sleep(.15)
        raise AssertionError('%s | %s | %s' % (name, ausdruck, js('document.body.innerText')[:1500]))
    da = lambda i: "!document.getElementById('%s').hidden" % i; text = lambda i: "document.getElementById('%s').textContent" % i
    suche = lambda t: js("document.getElementById('start-name').value='%s';document.getElementById('start-suchen').click()" % t)
    def log(n, wer): o = K.LOGS / ('logs_2027-01-01_0%d-00-00' % n); o.mkdir(); (o / 'console.log').write_text('10:00:00.000 NETWORK : ### Updating player: PlayerId=1, Name=x, rplIdentity=0xFFFFFFFE, IdentityId=' + wer)
    echt, falsch = '11111111-2222-3333-4444-555555555555', '99999999-2222-3333-4444-555555555555'
    try:
        for x in shop.values(): x['author'] = {**x['author'], 'id': {'c0c0': echt, 'faelschung': falsch}.get(x['author']['id'], x['author']['id'])}
        warte('the first page asks for the name', da('start') + "&&document.getElementById('lage').hidden&&document.getElementById('bereiche').hidden&&document.getElementById('waechter').hidden&&document.getElementById('start-zurueck').hidden"); time.sleep(.4); bild('20_start')
        suche('Niemand Da'); warte('unknown name is explained', da('start-fehler') + '&&' + text('start-fehler') + ".includes('keine Mod von „Niemand Da“')")
        suche('wallbangz'); warte('both accounts with the name are offered, told apart by their mods', "document.querySelectorAll('.treffer').length==2&&document.querySelector('.treffer').textContent.includes('11 Mods: ')&&document.getElementById('start-fehler').hidden"); time.sleep(.3); bild('21_treffer')
        js("document.querySelector('.treffer .knopf').click()"); warte('the overview shows the mods of this account', da('lage') + "&&document.getElementById('start').hidden&&document.querySelectorAll('#lage .mod').length>=11&&!document.getElementById('lage').textContent.includes('falschen')", 30)
        warte('not proven yet: says so and what to do, switch is locked', da('konto') + '&&' + text('konto') + ".includes('Es ist noch nicht bestätigt, dass WallBangZ dein Konto ist')&&document.getElementById('an').disabled"); time.sleep(.3); bild('22_unbestaetigt')
        api.schalten(True); assert not api._w.an, 'the symbol next to the clock must not switch it on either'; ok[0] += 1
        js("document.querySelector('#lage .mod .name').click();[...document.querySelectorAll('.mehr .knopf')].find(b=>/pushen|ändern/.test(b.textContent)).click()"); warte('no push window without a proof', da('push-hindernis') + '&&' + text('push-hindernis') + ".includes('noch nicht bestätigt')&&document.getElementById('push-ok').hidden"); js("document.querySelector('#push [value=zu]').click()")
        log(1, falsch); js("document.getElementById('konto-pruefen').click()"); warte('another account in the Workbench is named', text('konto') + ".includes('ein anderes Konto angemeldet, nicht WallBangZ')")
        f.resize(940, 640); js("document.getElementById('sprache').click()"); warte('the same in English', text('konto') + ".startsWith('\\n  Another account is signed in to the Workbench, not WallBangZ.')&&!/[äöü]/.test(" + text('konto') + ")&&document.documentElement.scrollWidth<=innerWidth"); time.sleep(.3); bild('23_klein_en')
        log(2, echt); js("document.getElementById('konto-pruefen').click()"); warte('proven by the Workbench', "document.getElementById('konto').hidden&&!document.getElementById('an').disabled&&" + text('log') + ".includes('Account confirmed: WallBangZ')")
        assert K.laden('autor.json', {})['belegt']; js("document.getElementById('an').click()"); warte('now it can be switched on', text('an-titel') + "=='Watcher is on'")
        js("document.querySelector('[data-sicht=mods]').click()"); warte('no ghillie order for others', "document.querySelectorAll('#mods-da .eintrag').length>=11&&![...document.querySelectorAll('[data-sortierung] option')].some(o=>o.value=='ghillie')&&S.sortierung[0]=='name'")
        js("document.querySelector('#mods [data-start]').click()"); warte('other name: back is possible', da('start') + '&&' + da('start-zurueck')); suche(GUID(61)); warte('a GUID finds its account', "document.querySelectorAll('.treffer').length==1")
        js("document.querySelector('.treffer .knopf').click()"); warte('changing the author switches off and locks again', "!!document.querySelector('#lage .mod')&&!document.getElementById('lage').textContent.includes('Simple_Ricehat')&&document.getElementById('an').disabled&&" + text('an-titel') + "=='Watcher is off'", 30)
        assert not publish and not K.eigene; print(ok[0], 'first start checks ok')
    except Exception as e:
        import traceback; traceback.print_exc(); print('FEHLER', repr(e)); bild('fehler_start')
    f.destroy()


def schliessen(f, api):
    """Closing during a push: 'no' keeps everything running, 'yes' ends the own Workbench as well."""
    u = ctypes.windll.user32; u.FindWindowW.restype = ctypes.c_void_p
    def warte(was, sek=20):
        t = time.time()
        while time.time() - t < sek:
            if was(): return True
            time.sleep(.1)
        print('FEHLER', was.__name__ if hasattr(was, '__name__') else was); os._exit(1)
    frage = lambda: u.FindWindowW('#32770', A.NAME)
    def antwort(knopf):
        u.PostMessageW(ctypes.c_void_p(u.FindWindowW(None, A.NAME)), 0x10, 0, 0); warte(frage); time.sleep(.3)
        assert K.eigene, 'push must still run while the question is open'
        u.PostMessageW(ctypes.c_void_p(frage()), 0x111, knopf, 0); warte(lambda: not frage())
    api.schalten(True); warte(lambda: K.eigene); p = list(K.eigene)[0]
    antwort(2); time.sleep(.5); assert p.poll() is None and u.FindWindowW(None, A.NAME); print('ok   no: window and push go on')
    antwort(1); warte(lambda: p.poll() is not None); print('ok   yes: own Workbench is closed')


if __name__ == '__main__':
    if '--schliessen' in sys.argv:
        A.NAME, A.SPERRE = 'Enfusion Control (Schließen)', 'EnfusionControlSchliessen'; os.environ['ENFUSION_TEST_LAGE'] = 'tot'
        A.main(schliessen, focus=False); print('ok   window is closed')
    elif '--start' in sys.argv:
        A.NAME, A.SPERRE = 'Enfusion Control (Neuling)', 'EnfusionControlNeuling'
        A.main(neuling, focus=False)
    elif '--bilder' in sys.argv:
        A.NAME = A.SPERRE = 'EnfusionControlBilder_' + B.SPRACHE; os.environ['ENFUSION_TEST_PAUSE'] = '4'
        A.main(B.machen, focus=False, x=-4000, y=0)
    else:
        A.main(pruefen if '--pruefen' in sys.argv else None, **(dict(focus=False) if '--pruefen' in sys.argv else {}))
