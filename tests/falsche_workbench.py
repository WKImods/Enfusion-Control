"""Stands in for the Workbench in tests: writes the log lines of a real publish, uploads nothing.
ENFUSION_TEST_LAGE: gut = ends by itself, haengt = uploaded but never ends, packt = packs for 1.5 seconds, laedt = uploads for 2 seconds, scheitert = upload fails, tot = nothing ever happens"""
import json, os, pathlib, shutil, sys, time
a, lage, logs = sys.argv[1:], os.environ['ENFUSION_TEST_LAGE'], pathlib.Path(os.environ['ENFUSION_TEST_LOGS'])
wert = lambda n: a[a.index(n) + 1] if n in a else None
ziel = pathlib.Path(wert('-publishAddonDir'))
d = logs / time.strftime('logs_%Y-%m-%d_%H-%M-%S'); d.mkdir(parents=True, exist_ok=True)
(ziel / 'aufruf.json').write_text(json.dumps(dict(args=a, mods=os.listdir(wert('-addonsDir')) if wert('-addonsDir') else None, pid=os.getpid(), notiz=pathlib.Path(wert('-publishAddonChangeNoteFile')).read_bytes().decode(), vorschau=pathlib.Path(wert('-publishAddonPreviewImage')).read_bytes().decode(),
                                         bilder=sorted(p.name for p in pathlib.Path(wert('-publishAddonScreenshots')).iterdir()) if wert('-publishAddonScreenshots') else None), ensure_ascii=False), encoding='utf-8')


def zeile(t):
    with open(d / 'console.log', 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S.000 WORKBENCH    : ') + t + '\n')


pause = float(os.environ.get('ENFUSION_TEST_PAUSE', '.15'))
if lage == 'tot':
    time.sleep(60)
zeile('CLI Params: ' + ' '.join(a))
if lage == 'packt':                                   # takes its time before anything is published
    time.sleep(1.5)
zeile('Bundle successfully saved into: %s' % ziel); zeile('Publishing project to Workshop...'); time.sleep(pause if lage != 'laedt' else 2)
if lage == 'scheitert':
    zeile('(E): Uploading failed!'); sys.exit(1)
if 'ENFUSION_TEST_MANIFEST' in os.environ:            # a complete output folder, like the real one
    from pakschreiber import pak
    q = pathlib.Path(wert('-gproj')).parent; g = (q / 'addon.gproj').read_text(); v = wert('-publishAddonVersion')
    pak(ziel / 'data.pak', {p.name: p.read_bytes() for p in q.glob('*.emat')}); shutil.copy(q / 'addon.gproj', ziel); shutil.copy(wert('-publishAddonPreviewImage'), ziel / 'previewImage.png')
    (ziel / 'manifest.json').write_text(json.dumps(dict(asset=dict(id=g.split('GUID "')[1][:16], name=g.split('TITLE "')[1].split('"')[0], version=v, changelog=pathlib.Path(wert('-publishAddonChangeNoteFile')).read_text(encoding='utf-8')), files=[dict(name='data.pak', sha256=v)])))
zeile('Project uploaded successfully'); time.sleep(pause)
if lage == 'haengt':
    time.sleep(60)
zeile('Addon processing successful')
