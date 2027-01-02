"""Pictures for README.md and LIESMICH.md: the real window with invented mods. Used by tests/vorschau.py --bilder de|en, saves to docs/bilder."""
import ctypes, io, pathlib, random, sys, time
from ctypes import wintypes
from PIL import Image, ImageDraw, ImageFilter

SPRACHE = 'en' if 'en' in sys.argv else 'de'
T = (lambda de, en: en if SPRACHE == 'en' else de)
AUTOR = T('DeinName', 'YourName')
MODS = [('Desert Ghillie', [('2.0.0', 50)], [('2.1.0', 7.2, 1, ''), ('2.1.0', 4.1, 1, '')], 0),
        ('Swamp Ghillie', [('1.0.13', 700)], [('1.0.14', 2.15, 1, '')], 0),
        ('Forest Ghillie', [('1.4.2', 29)], [('1.4.2', 31, 1, ''), ('1.4.3', 4.9, 1, ''), ('1.4.4', 1.1, 1, '')], 0),
        ('Snow Ghillie Gloves', [('1.0.1', 200)], [('1.0.1', 202, 1, ''), ('1.0.2', 20, 0, 'von Hand abgebrochen')], 6),
        ('Ghillie Boots', [('1.4.16', 58)], [('1.4.16', 60, 1, '')], 4), ('Ghillie Backpack', [('1.3.2', 900)], [('1.3.2', 902, 1, '')], 0),
        ('Canvas Camo Nets', [('1.1.0', 1300)], [], 0), ('Hunter Hat', [('1.0.3', 2100)], [], 0), ('Radio Pouch', [('1.2.0', 3100)], [], 0)]
LOKAL, FREMD = ('Ghillie Mask', 'Field Table'), ('Other Rifle', T('AndererAutor', 'OtherAuthor'))
NOTIZ = T('- Blätter sind dichter\n- Farben passen besser zu nassem Gras', '- Denser leaves\n- Colors match wet grass better')
KURZ = T('Tarnanzug für Arma Reforger mit eigenen Blättern.', 'Ghillie suit for Arma Reforger with its own leaves.')
LANG = T('Ein Tarnanzug mit Kapuze.\nLäuft ohne weitere Mods.', 'A ghillie suit with a hood.\nWorks without other mods.')


def tarn(farbe):
    """A camouflage pattern, always the same one for the same color."""
    r, b = random.Random(farbe), Image.new('RGB', (640, 360), farbe)
    d = ImageDraw.Draw(b)
    for f in (.62, 1.28, .8, 1.5, .45):
        c = tuple(min(255, int(x * f)) for x in b.getpixel((0, 0)))
        for _ in range(13):
            x, y = r.randint(-40, 660), r.randint(-40, 380)
            d.polygon([(x + r.randint(-95, 95), y + r.randint(-48, 48)) for _ in range(7)], fill=c)
    p = io.BytesIO(); b.filter(ImageFilter.ModeFilter(9)).save(p, 'JPEG', quality=88)
    return p.getvalue()


def statistik(g):
    i = int(g, 16) % 97
    if i % 4 == 3:
        return ''
    liste = ''.join('<li><a href="https://reforgermods.com/server/%d">%s</a> <code>1</code> — %d/%d players · Conflict</li>' % (n, s, a, b) for n, (s, a, b) in enumerate(((T('Beispielserver', 'Example server') + ' 1', 96, 128), (T('Beispielserver', 'Example server') + ' 2', 41, 64))))
    return '<li>Rank: <strong>#%d</strong></li><li>Players online: <strong>%d</strong></li><li>Servers: <strong>%d</strong></li>%s %s' % (300 + i * 11, 137 + i, 4 + i % 9, liste, g)


def machen(f, api):
    """Runs in the window of vorschau.py. Closes it at the end, also after an error."""
    ziel = pathlib.Path(__file__).parent.parent / 'docs/bilder'; ziel.mkdir(parents=True, exist_ok=True)
    js, u, g = f.evaluate_js, ctypes.windll.user32, ctypes.windll.gdi32
    for x in (u.GetDC, g.CreateCompatibleDC, g.CreateCompatibleBitmap): x.restype = ctypes.c_void_p
    h = ctypes.c_void_p(f.native.Handle.ToInt64())

    def warte(ausdruck, sek=20):
        t = time.time()
        while time.time() - t < sek:
            if js('!!(%s)' % ausdruck): return
            time.sleep(.15)
        raise AssertionError('%s | %s' % (ausdruck, js('document.body.innerText')[:1500]))

    def bild(name):
        """Only the inside of the own window, by its handle: a running Enfusion Control next to it is never in the picture."""
        time.sleep(.7); r = wintypes.RECT(); u.GetClientRect(h, ctypes.byref(r)); b, t = r.right, r.bottom
        dc = ctypes.c_void_p(u.GetDC(h)); m = ctypes.c_void_p(g.CreateCompatibleDC(dc)); bm = ctypes.c_void_p(g.CreateCompatibleBitmap(dc, b, t)); g.SelectObject(m, bm)
        u.PrintWindow(h, m, 3); puffer = ctypes.create_string_buffer(b * t * 4); kopf = (ctypes.c_uint32 * 10)(40, b, (1 << 32) - t, 1 | 32 << 16)
        g.GetDIBits(m, bm, 0, t, puffer, kopf, 0)
        Image.frombuffer('RGB', (b, t), puffer, 'raw', 'BGRX', 0, 1).quantize(200, dither=Image.Dither.NONE).save(ziel / ('%s_%s.png' % (name, SPRACHE)), optimize=True); print('ok  ', name)
    zeile = lambda n: "[...document.querySelectorAll('#lage .mod')].find(m=>m.querySelector('b').textContent.startsWith('%s'))" % n
    setze = lambda k, w: js("(()=>{const e=document.getElementById('push-%s');e.value=%r;e.dispatchEvent(new Event('input',{bubbles:true}))})()" % (k, w))
    oben = "document.getElementById('lage').scrollTop=0"
    zu = "document.querySelector('#push [value=zu]').click()"
    try:
        warte("document.querySelectorAll('#offen-liste .mod').length==3")
        if SPRACHE == 'en': js("document.getElementById('sprache').click()"); warte("document.documentElement.lang=='en'")
        warte("document.querySelectorAll('.karten .zahlen').length>3")
        f.resize(1220, 900); js(zeile('Forest') + ".querySelector('.name').click()"); warte("document.querySelector('.mehr .wo')&&document.querySelector('.mehr img').complete"); js("(m=>{const l=document.getElementById('lage');l.scrollTop+=m.getBoundingClientRect().top-l.getBoundingClientRect().top-16})(%s)" % zeile('Forest')); bild('details'); js(zeile('Forest') + ".querySelector('.name').click()"); js(oben)
        f.resize(1220, 860); js(oben); js(zeile('Ghillie Boots') + ".querySelector('.knopf').click()"); warte("document.getElementById('push').open"); setze('version', '1.5.0'); setze('notiz', NOTIZ); bild('update'); js(zu)
        js("document.querySelector('[data-sicht=mods]').click()"); warte("document.querySelectorAll('#mods-da .eintrag').length==%d" % len(MODS)); f.resize(1220, 1010); bild('mods')
        f.resize(1220, 560); js("document.querySelector('#mods [data-start]').click()"); js("document.getElementById('start-suchen').click()"); warte("document.querySelector('.treffer')"); bild('start'); js("document.getElementById('start-zurueck').click();document.querySelector('[data-sicht=mods]').click()")
        f.resize(1220, 1390); js("[...document.querySelectorAll('#mods-lokal .eintrag')].find(m=>m.textContent.includes('%s')).querySelector('.knopf').click()" % LOKAL[0]); warte("document.getElementById('push').open&&document.getElementById('push-seite').open")
        setze('kurz', T('Maske mit Blättern, passend zu jedem Tarnanzug.', 'Mask with leaves, made for every ghillie suit.')); setze('lang', T('Eine Maske in acht Farben.\nLäuft ohne weitere Mods.', 'A mask in eight colors.\nWorks without other mods.')); setze('tags', 'GHILLIE CAMO'); js("[...document.querySelectorAll('#push-kategorien button')].filter(b=>['CHARACTERS','MISC'].includes(b.textContent)).forEach(b=>b.click())"); bild('erste_version'); js(zu)
        f.resize(1220, 860); js("document.querySelector('[data-sicht=lage]').click()"); js(oben); js("document.getElementById('an').click()"); warte("document.getElementById('taetig').textContent.includes('%s')" % T('hochgeladen', 'upload')); bild('uebersicht')
        s = api._symbol
        from System import Action
        from System.Drawing import Bitmap, Rectangle
        from System.Drawing.Imaging import ImageFormat

        def menue():
            s.zeigen(True); x = s.menue; x.CreateControl(); x.PerformLayout(); b = Bitmap(x.Width, x.Height); x.DrawToBitmap(b, Rectangle(0, 0, x.Width, x.Height)); b.Save(str(ziel / ('symbol_%s.png' % SPRACHE)), ImageFormat.Png)
        f.native.Invoke(Action(menue)); print('ok   symbol')
    except Exception:
        import traceback; traceback.print_exc()
    f.destroy()
