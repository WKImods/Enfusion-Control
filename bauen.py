"""Builds App/Enfusion Control.exe. App/daten stays as it is. Close the program first, or let it wait for that.

.venv/Scripts/python bauen.py [--warten]"""
import pathlib, re, shutil, subprocess, sys, time
from PIL import Image, ImageDraw

H = pathlib.Path(__file__).parent
APP, BAU = H / 'App', H / 'build'
BAU.mkdir(exist_ok=True)
b = Image.new('RGBA', (1024, 1024)); d = ImageDraw.Draw(b)                     # the time scale of the window: two pushes and the limit
d.rounded_rectangle((32, 32, 992, 992), 200, '#1c2016')
d.rounded_rectangle((170, 270, 640, 400), 65, '#8cc0d6')
d.rounded_rectangle((170, 450, 860, 580), 65, '#ff8c0a')
d.rounded_rectangle((170, 630, 480, 760), 65, '#93c46a')
b.save(BAU / 'symbol.ico', sizes=[(s, s) for s in (16, 20, 24, 32, 48, 64, 128, 256)])
for name, farben in (('an', ('#8cc0d6', '#ff8c0a', '#93c46a')), ('aus', ('#8a8d78',) * 3)):      # next to the clock: in color while the watcher is on
    b = Image.new('RGBA', (1024, 1024)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 1023, 1023), 200, '#1c2016')
    for y, x, f in zip((170, 420, 670), (640, 900, 460), farben): d.rounded_rectangle((120, y, x, y + 180), 70, f)
    b.save(H / 'web' / (name + '.ico'), sizes=[(s, s) for s in (16, 20, 24, 32, 48)])
subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', '--log-level', 'WARN', '--windowed', '--name', 'Enfusion Control', '--icon', BAU / 'symbol.ico', '--add-data', '%s;web' % (H / 'web'),
                '--exclude-module', 'PIL', '--exclude-module', 'tkinter', '--distpath', BAU / 'dist', '--workpath', BAU / 'work', '--specpath', BAU, H / 'app.py'], check=True)
neu, exe, bereit, alt = BAU / 'dist/Enfusion Control', APP / 'Enfusion Control.exe', APP / '_neu', APP / '_alt'
APP.mkdir(exist_ok=True)
for o in (bereit, alt):
    shutil.rmtree(o, ignore_errors=True)
shutil.copytree(neu, bereit)                                                    # everything is there before the old one goes, the change itself takes no time
while exe.exists():
    try:
        exe.unlink()                                                            # fails while the program runs, nothing is half replaced then
    except PermissionError:
        if '--warten' not in sys.argv:
            shutil.rmtree(bereit)
            raise
        time.sleep(1)
if (APP / '_internal').exists():
    (APP / '_internal').rename(alt)
(bereit / '_internal').rename(APP / '_internal')
(bereit / 'Enfusion Control.exe').rename(exe)
for o in (bereit, alt):
    shutil.rmtree(o, ignore_errors=True)
(APP / 'LIESMICH.md').write_text(re.sub(r'(?m)^(!\[|\*Alle Bilder).*\n\n?', '', (H / 'LIESMICH.md').read_text(encoding='utf-8')), encoding='utf-8')      # the pictures are only on GitHub
print('fertig:', exe)
