"""hochladen() from start to end against tests/falsche_workbench.py. Nothing leaves this computer. python tests/test_upload.py"""
import json, os, pathlib, subprocess, sys, tempfile, threading, time
HIER = pathlib.Path(__file__).parent
TMP = pathlib.Path(tempfile.mkdtemp(prefix='mit leerzeichen ')); os.environ['ENFUSION_CONTROL_DATEN'] = str(TMP / 'daten')
sys.path.insert(0, str(HIER.parent)); sys.stdout.reconfigure(encoding='utf-8')
import kern as W
ok, GU = 0, 'AAAABBBBCCCCDDDD'


def gleich(name, a, b):
    global ok
    assert a == b, (name, a, b)
    ok += 1
    print('ok  ', name)


W.ADDONS, W.LOGS, W.PUBLISH, W.CACHE, W.INSTALLIERT = (TMP / n for n in ('addons', 'logs', 'publish', 'cache', 'installiert'))
W.TAKT, W.NACHLAUF, W.AUFGEBEN = .1, .02, .08
W.WB = pathlib.Path('Z:/gibt/es/nicht.exe')                     # a real Workbench can not even be started from here
W.start = lambda args: subprocess.Popen('"%s" "%s" %s' % (sys.executable, HIER / 'falsche_workbench.py', args), creationflags=0x08000000)
os.environ['ENFUSION_TEST_LOGS'] = str(W.LOGS)
mod, alt = W.ADDONS / 'Meine Mod', W.PUBLISH / 'Meine Mod_1.1'
for o in (mod, alt, W.LOGS, W.CACHE / GU): o.mkdir(parents=True)
fremd = W.INSTALLIERT / 'NastySKS_66F53818138515ED'; fremd.mkdir(parents=True); (fremd / 'data.pak').write_text('fremd'); (fremd / 'ServerData.json').write_text('{"revision": {"version": "0.0.3"}}')
(mod / 'addon.gproj').write_text('GUID "%s"' % GU); (alt / 'previewImage.png').write_text('bild')
for i in range(11): (alt / ('screenshot%d.jpg' % i)).write_text(str(i))
u = dict(guid=GU, name='Meine Mod', version='1.1', ordner=str(alt), notiz='Größer & "besser"\nZeile 2\r\nZeile 3', hash={}, bilder=11, braucht=[])


def lauf(lage, **mehr):
    os.environ['ENFUSION_TEST_LAGE'] = lage
    m, t, vorher = [], time.time(), set(W.PUBLISH.iterdir())
    r = W.hochladen({**u, **mehr}, lambda x, wichtig=False: m.append(x))
    neu = (set(W.PUBLISH.iterdir()) - vorher).pop()
    f = neu / 'aufruf.json'
    time.sleep(1.1)                                             # folder names carry seconds
    return r, m, json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}, neu


r, m, a, neu = lauf('gut'); arg = a['args']; wert = lambda n: arg[arg.index(n) + 1]
gleich('good upload', r, True)
gleich('messages', m, ['Meine Mod 1.1 wird hochgeladen', 'Meine Mod 1.1 ist oben, der Workshop verarbeitet'])
gleich('project, paths with spaces', wert('-gproj'), str(mod / 'addon.gproj'))
gleich('same version', wert('-publishAddonVersion'), '1.1')
gleich('output folder is a new one', wert('-publishAddonDir'), str(neu))
gleich('texts from the cache of this mod', wert('-publishAddonCacheDir'), str(W.CACHE / GU))
gleich('change note unchanged', a['notiz'], u['notiz'])
gleich('preview picture', a['vorschau'], 'bild')
gleich('eleven pictures in order', a['bilder'], ['shot%02d.jpg' % i for i in range(11)])
gleich('old upload folder untouched', len(list(alt.iterdir())), 12)
gleich('helper files are gone', (W.DATEN / '_upload').exists(), False)
r, m, a, _ = lauf('gut', bilder=0, notiz=''); gleich('no pictures, no change note', (r, a['bilder'], a['notiz']), (True, None, 'Update'))


(mod / 'addon.gproj').write_text('GUID "%s"\n Dependencies {\n  "%s" "66F53818138515ED"\n }' % (GU, W.BASIS))
r, m, a, _ = lauf('gut'); arg = a['args']
gleich('foreign dependency is offered through one folder', (r, a['mods']), (True, ['NastySKS_66F53818138515ED']))
gleich('the dependency itself is untouched', (fremd / 'data.pak').read_text(), 'fremd')
gleich('helper files are gone again', (W.DATEN / '_upload').exists(), False)


def lebt(pid):
    return str(pid) in subprocess.run(['tasklist', '/fi', 'PID eq %d' % pid], capture_output=True, text=True, errors='replace').stdout


r, m, a, _ = lauf('haengt'); gleich('hanging after the upload counts as uploaded', r, True); gleich('hanging Workbench was closed', lebt(a['pid']), False)
r, m, a, _ = lauf('scheitert'); gleich('failed upload', (r, len(m)), (False, 1))
r, m, a, _ = lauf('tot'); gleich('dead Workbench gives up', r, False); gleich('dead Workbench was closed', lebt(a['pid']), False)

def anders(lage, nach, tat, darf=lambda: True, **mehr):
    """A push while something happens on this computer: (result, messages, new folders, still running)"""
    os.environ['ENFUSION_TEST_LAGE'] = lage
    m, vorher, p = [], set(W.PUBLISH.iterdir()), []
    echt = W.start; W.start = lambda a: p.append(echt(a)) or p[0]
    threading.Timer(nach, tat).start()
    try: r = W.hochladen({**u, **mehr}, lambda x, wichtig=False: m.append(x), darf)
    except OSError as e: r = repr(e)
    W.start = echt; time.sleep(1.1)
    return r, m, len(set(W.PUBLISH.iterdir()) - vorher), lebt(p[0].pid)


an = [True]; aus = lambda: an.__setitem__(0, False)
r, m, neu, da = anders('packt', .8, aus, lambda: an[0]); gleich('switched off while packing: stopped, nothing left behind', (r, m[1:], neu, da), (None, ['Meine Mod 1.1 gestoppt, es wurde nichts hochgeladen'], 0, False)); an[0] = True
r, m, neu, da = anders('laedt', 1, aus, lambda: an[0]); gleich('switched off while uploading: finishes and says so', (r, m[1:], neu), (True, ['Meine Mod 1.1 lädt schon hoch, dieser Push wird noch fertig', 'Meine Mod 1.1 ist oben, der Workshop verarbeitet'], 1)); an[0] = True
(mod / 'a.emat').write_text('1'); r, m, neu, da = anders('packt', 1, lambda: (mod / 'a.emat').write_text('halb fertig')); gleich('saved while packing: stopped', (r, m[1:], neu, da), (None, ['Meine Mod 1.1 gestoppt, im Projekt wurde während des Packens gespeichert'], 0, False))
r, m, neu, da = anders('packt', 1, lambda: (mod / 'notizen.txt').write_text('x')); gleich('saving something that is not packed does not matter', r, True)
echt = W.abdruck; W.abdruck = lambda q, n=[]: n.append(1) or (_ for _ in ()).throw(OSError('weg')) if n else n.append(1) or echt(q)
r, m, neu, da = anders('packt', 9, lambda: 0); W.abdruck = echt; gleich('an error in the middle closes the own Workbench', ('weg' in str(r), da, (W.DATEN / '_upload').exists()), (True, False, False))
(alt / 'previewImage.png').rename(alt / 'previewImage.jpg'); r, m, a, _ = lauf('gut'); gleich('preview picture keeps its ending', a['args'][a['args'].index('-publishAddonPreviewImage') + 1][-4:], '.jpg')
(W.DATEN / '_upload/mods').mkdir(parents=True); W._winapi.CreateJunction(str(fremd), str(W.DATEN / '_upload/mods/rest')); lauf('gut'); gleich('leftover link of a crash: target stays', (fremd / 'data.pak').read_text(), 'fremd')
# a program that is ended the hard way takes its Workbench along
code = "import sys, subprocess, time; sys.path.insert(0, %r); import kern; p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); print(p.pid if kern.festbinden(p) else 0, flush=True); time.sleep(60)" % str(HIER.parent)
p = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE, text=True); kind = int(p.stdout.readline()); gleich('tied process is running', bool(kind) and lebt(kind), True); p.kill(); p.wait(); time.sleep(.5); gleich('and ends with the program', lebt(kind), False)
gleich('no own process left', len(W.eigene), 0)
gleich('log is read as real uploads', sum(x[2] for f in W.LOGS.glob('logs_*/console.log') for x in W.log_lesen(f)), 8)
print(ok, 'cases ok')
