"""Builds App/Enfusion Control.exe. App/daten stays as it is. Close the program first, or let it wait for that.

.venv/Scripts/python bauen.py [--warten]
.venv/Scripts/python bauen.py --paket       build/Enfusion-Control-<version>.zip for others, App stays as it is"""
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
neu = BAU / 'dist/Enfusion Control'
# files of a zip from the internet carry a mark, and .NET refuses to load marked libraries: without this nobody could start the download
(neu / 'Enfusion Control.exe.config').write_text('<?xml version="1.0" encoding="utf-8"?>\n<configuration><runtime><loadFromRemoteSources enabled="true"/></runtime></configuration>\n', encoding='utf-8')
ohne_bilder = lambda f: re.sub(r'(?m)^(!\[|\*(Alle Bilder|All pictures)).*\n\n?', '', (H / f).read_text(encoding='utf-8'))      # the pictures are only on GitHub

EIGENE = {                          # texts that do not come with the packages
'proxy_tools': '''The package comes without a license file. Author: Jonathan Tushman. MIT License:

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"),
to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense,
and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
IN THE SOFTWARE.''',
'webview2': '''Copyright (C) Microsoft Corporation. All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

   * Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
   * Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the
documentation and/or other materials provided with the distribution.
   * The name of Microsoft Corporation, or the names of its contributors may not be used to endorse or promote products derived from this software
without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE
GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH
DAMAGE.'''}


def lizenzen():
    """License texts of everything that is packed into the program."""
    import importlib.metadata as M
    r = ['Enfusion Control contains these programs of others. Their licenses:\n']
    for n in ('pywebview', 'pythonnet', 'clr_loader', 'cffi', 'pycparser', 'bottle', 'proxy_tools', 'typing_extensions', 'pyinstaller'):
        d = M.distribution(n)
        t = [f.locate().read_text(encoding='utf-8', errors='replace') for f in d.files if re.search(r'(?i)dist-info.*(licen[sc]e|copying|notice)', str(f)) and f.locate().is_file()]
        r.append('%s\n%s %s, %s, %s\n\n%s' % ('=' * 90, n, d.version, d.metadata.get('License-Expression') or (d.metadata.get('License') or '').split('\n')[0], d.metadata.get('Home-page') or (d.metadata.get_all('Project-URL') or ['https://pypi.org/project/' + n])[0], '\n\n'.join(t) or EIGENE[n]))
    r.append('%s\nPython %s\n\n%s' % ('=' * 90, sys.version.split()[0], (pathlib.Path(sys.base_prefix) / 'LICENSE.txt').read_text(encoding='utf-8', errors='replace')))
    r.append('%s\nMicrosoft Edge WebView2 SDK, part of pywebview\n\n%s' % ('=' * 90, EIGENE['webview2']))
    return '\n\n'.join(r)


if '--paket' in sys.argv:
    nummer = re.search(r"'Enfusion Control', '([\d.]+)'", (H / 'app.py').read_text(encoding='utf-8'))[1]
    ordner = BAU / 'paket' / 'Enfusion Control'
    shutil.rmtree(ordner.parent, ignore_errors=True)
    shutil.copytree(neu, ordner)
    for f in ('README.md', 'LIESMICH.md'):
        (ordner / f).write_text(ohne_bilder(f), encoding='utf-8')
    (ordner / 'THIRD_PARTY_LICENSES.txt').write_text(lizenzen(), encoding='utf-8')
    if (H / 'LICENSE').exists():
        shutil.copy2(H / 'LICENSE', ordner)
    print('fertig:', shutil.make_archive(str(BAU / ('Enfusion-Control-' + nummer)), 'zip', ordner.parent))
    sys.exit()
exe, bereit, alt = APP / 'Enfusion Control.exe', APP / '_neu', APP / '_alt'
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
(bereit / 'Enfusion Control.exe.config').replace(APP / 'Enfusion Control.exe.config')
(bereit / 'Enfusion Control.exe').rename(exe)
for o in (bereit, alt):
    shutil.rmtree(o, ignore_errors=True)
(APP / 'LIESMICH.md').write_text(ohne_bilder('LIESMICH.md'), encoding='utf-8')
print('fertig:', exe)
