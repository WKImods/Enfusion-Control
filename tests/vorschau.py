"""The real window with invented uploads in every state. Nothing is read from or sent to the Workshop, the Workbench is tests/falsche_workbench.py.

python tests/vorschau.py            look at it and press everything, even the switch is harmless here
python tests/vorschau.py --schliessen  closes the window in the middle of a push, with the real question
python tests/vorschau.py --pruefen  clicks through it by itself, checks the results and saves pictures to build/bilder
"""
import ctypes, datetime as D, json, os, pathlib, subprocess, sys, tempfile, time, urllib.error
from ctypes import wintypes
HIER = pathlib.Path(__file__).parent
TMP = pathlib.Path(tempfile.mkdtemp(prefix='enfusion_vorschau_'))
os.environ['ENFUSION_CONTROL_DATEN'] = str(TMP / 'daten')
sys.path.insert(0, str(HIER.parent)); sys.stdout.reconfigure(encoding='utf-8')
import kern as K, app as A
from pakschreiber import pak

h = lambda x: D.timedelta(hours=x)
NUN = K.jetzt()
iso = lambda t: t.strftime('%Y-%m-%dT%H:%M:%S.000Z')
GUID = lambda i: '%016X' % (0xA000000000000000 + i)
K.ALTE_FASSUNG = TMP / 'alt'
K.ADDONS, K.LOGS, K.PUBLISH, K.CACHE, K.INSTALLIERT = (TMP / n for n in ('addons', 'logs', 'publish', 'cache', 'installiert'))
for o in (K.LOGS, K.INSTALLIERT): o.mkdir()
K.WB = pathlib.Path('Z:/gibt/es/nicht.exe')
K.TAKT, K.NACHLAUF = .2, .05
K.start = lambda args: subprocess.Popen('"%s" "%s" %s' % (sys.executable, HIER / 'falsche_workbench.py', args), creationflags=0x08000000)
K.workbench_offen = lambda: False
geoeffnet, laut = [], []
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
shop, hist = {}, {}
inhalt = lambda i: b'Inhalt %d' % i


def projekt(ordner, guid, name, anders=0):
    o = K.ADDONS / ordner; o.mkdir(parents=True); (o / 'addon.gproj').write_text('GUID "%s"\n TITLE "%s"' % (guid, name))
    for i in range(130):
        (o / ('%d.emat' % i)).write_bytes(inhalt(i) + (b' neu' if i < anders else b''))
        if i >= anders: os.utime(o / ('%d.emat' % i), (1e9, 1e9))


def im_workshop(guid, name, versionen, autor=K.AUTOR['id'], wer=K.AUTOR['name']):
    v = [dict(version=n, createdAt=iso(NUN - h(a + 2)), updatedAt=iso(NUN - h(a)), published=True) for n, a in versionen]
    shop[guid] = dict(id=guid, name=name, summary='', tags=[dict(name='GHILLIE')] if 'Adaptive' in name else [], author=dict(id=autor, username=wer), currentVersionNumber=versionen[0][0], createdAt=v[0]['createdAt'], updatedAt=v[0]['updatedAt'], versions=v)


for i, (name, live, pushes, anders) in enumerate(MODS):
    g = GUID(i)
    if live: im_workshop(g, name, live)
    if anders is not None: projekt(name, g, name, anders)
    (K.CACHE / g).mkdir(parents=True)
    for v, vor, belegt, warum in pushes:
        z = K.PUBLISH / ('%s_%s_%s' % (name, v, vor)); z.mkdir(parents=True); (z / 'previewImage.png').write_text('bild'); pak(z / 'data.pak', {'%d.emat' % i: inhalt(i) for i in range(130)}); (z / 'addon.gproj').write_bytes((K.ADDONS / name / 'addon.gproj').read_bytes())
        (z / 'manifest.json').write_text(json.dumps(dict(asset=dict(id=g, name=name, version=v, changelog='- Erfundener Änderungstext\n- <b>kein HTML</b>'), files=[dict(name='data.pak', sha256=v)])), encoding='utf-8')
        hist[z.name] = {**K.manifest(z), 'zeit': (NUN - h(vor)).isoformat(), 'sicher': bool(belegt), 'abbruch': warum}
    if name != 'Wookie_Ghilliesuit':
        (K.CACHE / g / 'manifest.json').write_text(json.dumps(dict(asset=dict(id=g, name=name, version='0'), files=[]))); (K.CACHE / g / 'previewImage.png').write_text('bild')
        os.utime(K.CACHE / g / 'manifest.json', (1, 1))
for i, n in enumerate(('Wookie Silencer', 'Wookie_Billboard')): projekt(n, GUID(50 + i), n)
projekt('NastySKS', GUID(60), 'Nasty SKS'); im_workshop(GUID(60), 'Nasty SKS', [('0.0.3', 5000)], 'fremd', 'BooNasty')
im_workshop(GUID(61), 'Ghillie vom falschen WallBangZ', [('1.0.0', 50)], 'faelschung', 'WallBangZ')


def seite(pfad=''):
    if 'sort=newest' in pfad:
        return dict(assets=dict(rows=[dict(id='n%d' % i, currentVersionNumber='1.0.0', createdAt=iso(NUN - h(i * .25 + 2 + (i % 5) * .08)), updatedAt=iso(NUN - h(i * .25))) for i in range(30)]))
    if 'search=' in pfad:
        return dict(assets=dict(count=len(shop), rows=list(shop.values())))
    if pfad[1:17] not in shop:
        raise urllib.error.HTTPError(pfad, 404, 'nicht da', {}, None)
    return dict(asset=shop[pfad[1:17]])


K.seite = seite
K.sichern('uploads.json', hist)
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
        js(zeile('Wookie_Ghilliesuit') + ".querySelector('.knopf').click()"); warte('push window explains why not', "document.getElementById('push').open&&document.getElementById('push-hindernis').textContent.includes('Texte fehlen')&&document.getElementById('push-ok').hidden"); time.sleep(.3); bild('3_push_geht_nicht')
        js("document.querySelector('#push [value=zu]').click()"); warte('push window closes', "!document.getElementById('push').open")
        js(zeile('Wookie_Ghillieboots') + ".querySelector('.knopf').click()"); warte('push window suggests the next version', "document.getElementById('push').open&&document.getElementById('push-version').value=='1.4.17'")
        js("document.getElementById('push-version').value='1.4.16';document.getElementById('push-ok').click()"); warte('too low a version is refused', "document.getElementById('push-hindernis').textContent.includes('höher sein als 1.4.16')")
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
        warte('foreign project is named', "document.getElementById('mods-lokal').textContent.includes('gehört BooNasty, wird nie gepusht')"); time.sleep(.3); bild('7_mods')
        js("document.querySelector('[aria-label=\"Simple_Ricehat überwachen\"]').click()"); warte('mod not watched any more', "!document.getElementById('lage').textContent.includes('Ricehat')", 30)
        js("document.querySelector('[data-sicht=protokoll]').click()"); warte('log view', "document.querySelectorAll('#log li').length>5"); time.sleep(.3); bild('8_protokoll')
        # English: every view once, no German word may be left (notes and the log path stay as they are)
        deutsch = lambda wo: "(()=>{const e=document.getElementById('%s').cloneNode(true);e.querySelectorAll('.notiz,code').forEach(x=>x.remove());return (e.textContent.match(/[äöüßÄÖÜ]|\\b(ist|nicht|wird|und|der|die|das|noch|Dateien|Auftrag|geschätzt|seit|gepusht|heute|vor|bis)\\b/g)||[]).join()})()" % wo
        def englisch(wo):
            rest = js(deutsch(wo)); assert not rest, 'German left in %s: %s' % (wo, rest); ok[0] += 1; print('ok   no German left in', wo)
        js("document.getElementById('sprache').click()"); warte('switched to English', "document.documentElement.lang=='en'&&document.getElementById('sprache').textContent=='Deutsch'&&document.getElementById('an-titel').textContent=='Watcher is off'")
        assert K.laden('einstellungen.json', {}) == {'sprache': 'en'}, 'choice is stored'
        englisch('log'); warte('log in English', "document.getElementById('log').textContent.includes('2.1.0 is live now, job done after 3 pushes')"); time.sleep(.3); bild('10_en_log')
        js("document.querySelector('[data-sicht=mods]').click()"); warte('mods in English', "document.getElementById('mods-lokal').textContent.includes('belongs to BooNasty, never pushed')&&document.getElementById('mods-titel').textContent.includes('by WallBangZ')&&document.getElementById('suche').placeholder=='Name or GUID'"); englisch('mods'); time.sleep(.3); bild('11_en_mods')
        js("document.querySelector('[data-sicht=lage]').click()"); js(zeile('Wookie Modular') + ".querySelector('.name').click()"); warte('details in English', "document.querySelector('.mehr').textContent.includes('Change note')&&document.querySelector('.mehr').textContent.includes('not live yet')"); englisch('lage'); time.sleep(.3); bild('12_en_uebersicht')
        js(zeile('Wookie Modular') + ".querySelector('.name').click()"); js(zeile('Wookie_Ghilliesuit') + ".querySelector('.knopf').click()"); warte('push window in English', "document.getElementById('push').open&&document.getElementById('push-hindernis').textContent.startsWith('Not possible right now: the Workshop texts are missing')"); englisch('push'); time.sleep(.3); bild('13_en_push')
        js("document.querySelector('#push [value=zu]').click()")
        js("document.querySelector('[data-sicht=lage]').click()"); K.seite = lambda p='': 1 / 0; js("document.getElementById('pruefen').click()"); warte('Workshop down is said, rows stay', "!document.getElementById('fehler').hidden&&document.querySelectorAll('#lage .mod').length>5", 30)
        warte('the error is English too', "document.getElementById('fehler').textContent.startsWith('The Workshop cannot be read right now')")
        f.resize(940, 640); time.sleep(.8); bild('9_klein'); warte('nothing sticks out sideways', 'document.documentElement.scrollWidth<=innerWidth')
        js("document.getElementById('sprache').click()"); warte('back to German', "document.documentElement.lang=='de'&&document.getElementById('an-titel').textContent=='Wächter ist aus'&&document.querySelector('[data-sicht=protokoll]').textContent=='Protokoll'&&document.getElementById('fehler').textContent.startsWith('Der Workshop ist gerade')&&document.getElementById('titel').textContent.includes('unterwegs')")
        time.sleep(.3); bild('14_klein_de'); warte('nothing sticks out sideways in German', 'document.documentElement.scrollWidth<=innerWidth'); assert K.laden('einstellungen.json', {})['sprache'] == 'de'
        assert laut, 'important messages must be noticed'
        print(ok[0], 'window checks ok')
    except Exception as e:
        print('FEHLER', repr(e)); bild('fehler')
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
    else:
        A.main(pruefen if '--pruefen' in sys.argv else None, **(dict(focus=False) if '--pruefen' in sys.argv else {}))
