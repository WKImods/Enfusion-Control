"""Core of Enfusion Control: what is live, pushed, aborted or not pushed yet, and pushing until it is live.

No window code in here. Grown out of Workshop_Waechter/waechter.py, its made-up cases still run in tests/test_kern.py.

python kern.py --liste          overview as text, uploads nothing
"""
import _winapi, datetime as D, hashlib, json, os, re, shutil, statistics, struct, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ORDNER = Path(sys.executable if getattr(sys, 'frozen', False) else __file__).parent.resolve()
DATEN = Path(os.environ.get('ENFUSION_CONTROL_DATEN') or ORDNER / 'daten')
ALTE_FASSUNG = Path.home() / 'Documents/CLAUDE_Projects/Workshop_Waechter'
DOCS = Path.home() / 'Documents/My Games'
ADDONS, LOGS, PUBLISH = DOCS / 'ArmaReforgerWorkbench/addons', DOCS / 'ArmaReforgerWorkbench/logs', DOCS / 'ArmaReforger/publish'
INSTALLIERT = DOCS / 'ArmaReforger/addons'
CACHE = Path(os.environ['LOCALAPPDATA']) / 'Temp/Arma Reforger Workbench/Publishing'
WB = Path('D:/SteamLibrary/steamapps/common/Arma Reforger Tools/Workbench/ArmaReforgerWorkbenchSteamDiag.exe')
SPIEL = Path('D:/SteamLibrary/steamapps/common/Arma Reforger')
SEITE = 'https://reforger.armaplatform.com/workshop'
BASIS = '58D0FB3206B6F859'          # base game, always there
AUTOR = dict(id='c388a0b0-1a6d-4dc9-b4c9-f6f1064020a5', name='WallBangZ')      # the id decides, a name can be copied
MIN_STUNDEN = 3.0                   # never lost before this age
UEBERHOLT = 3                       # later uploads of others that must be public already
PAUSE = 30                          # minutes between two attempts for the same version, also after a failed one
NACHLAUF = 5                        # minutes after the upload until the own Workbench is closed
AUFGEBEN = 30                       # minutes without a finished upload until the own Workbench is closed
TAKT = 3                            # seconds between two looks at the running Workbench
# file types that end up in data.pak, counted in all packs on this computer; sources like .fbx or .png do not
PACKBAR = set('.edds .et .ntile .emat .xob .ttile .c .anm .conf .wav .acp .ptc .layer .asi .layout .json .agf .ent .agr .pap .gamemat .aw .ast .siga .snd .sig .imageset .ct .fnt .nmn .topo .terr .bt .ettf .vhcsurf .ragdoll .smap .xml .physmat .asy .afm .smd .ae .aex'.split())
UTC = D.timezone.utc
schreiben = threading.RLock()       # the window and the worker both change the json files
eigene = set()                      # Workbench processes started from here, nothing else is ever closed


def jetzt():
    return D.datetime.now(UTC)


def vt(v):
    return tuple(int(x) for x in re.findall(r'\d+', v or '')) or (0,)


def lokal(t):
    t = t.astimezone()
    return t.strftime('%H:%M' if t.date() == D.date.today() else '%d.%m. %H:%M')


def zeit(s):
    return D.datetime.fromisoformat(s.replace('Z', '+00:00'))


def laden(name, sonst, ordner=None):
    try:
        return json.loads(((ordner or DATEN) / name).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return sonst


def sichern(name, was):
    with schreiben:
        DATEN.mkdir(parents=True, exist_ok=True)
        t = DATEN / (name + '.neu')
        t.write_text(json.dumps(was, indent=1, ensure_ascii=False), encoding='utf-8')
        t.replace(DATEN / name)


def protokoll(text):
    DATEN.mkdir(parents=True, exist_ok=True)
    with open(DATEN / 'protokoll.log', 'a', encoding='utf-8') as f:
        f.write(D.datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + text + '\n')


def uebernehmen():
    """First start: take the watched mods and the upload history of the old version along, its folder stays untouched."""
    for name in ('mods.json', 'uploads.json'):
        if not (DATEN / name).exists() and (was := laden(name, None, ALTE_FASSUNG)) is not None:
            sichern(name, was)


# ---------- public side ----------
def seite(pfad=''):
    r = urllib.request.Request(SEITE + pfad, headers={'User-Agent': 'Mozilla/5.0'})
    t = urllib.request.urlopen(r, timeout=40).read().decode('utf-8', 'replace')
    return json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S)[1])['props']['pageProps']


def frisch(guid):
    """Page data of a mod, None when it is not public. The plain address comes out of a page cache that can be
    a whole day old, only an address nobody asked for before shows what is really live."""
    try:
        return seite('/%s?t=%d' % (guid, time.time() * 1000)).get('asset')
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def autor_mods():
    """All public mods of AUTOR: {guid: row}. The search also finds other authors, they are dropped by id."""
    def blatt(n):
        a = seite('?search=%s&page=%d' % (urllib.parse.quote(AUTOR['name']), n))['assets']
        return a['count'], a['rows']
    anzahl, r = blatt(1)
    with ThreadPoolExecutor(4) as ex:
        for _, x in ex.map(blatt, range(2, -(-anzahl // max(len(r), 1)) + 1)):
            r = r + x
    return {x['id']: x for x in r if (x.get('author') or {}).get('id') == AUTOR['id']}


def karte(a):
    """What is remembered about one public mod."""
    text = ' '.join([a['name'], a.get('summary') or '', *(t['name'] for t in a.get('tags') or [])]).lower()
    v = [dict(version=x['version'], gepusht=x['createdAt'], live=x['updatedAt']) for x in a.get('versions') or [] if x.get('published')]
    return dict(name=a['name'], version=a.get('currentVersionNumber') or '', versionen=v[:30], autor=a['author']['username'], mein=a['author']['id'] == AUTOR['id'],
                bilder=len(a.get('screenshots') or []), ghillie='ghillie' in text, geaendert=a['updatedAt'], gelesen=jetzt().isoformat())


def tempo():
    """(uploaded, public) of the newest first versions of all authors: the speed of the Workshop right now."""
    r = [x for p in (1, 2, 3) for x in seite('?sort=newest&page=%d' % p)['assets']['rows']]
    r = {x['id']: (zeit(x['createdAt']), zeit(x['updatedAt'])) for x in r if x.get('currentVersionNumber') == '1.0.0'}
    return sorted(v for v in r.values() if v[1] - v[0] < D.timedelta(hours=24))


# ---------- own uploads ----------
def manifest(ordner):
    m = json.loads((Path(ordner) / 'manifest.json').read_text(encoding='utf-8-sig'))
    a = m['asset']
    return dict(guid=a['id'], name=a['name'], version=a['version'], ordner=str(ordner), notiz=a.get('changelog') or '',
                hash={f['name']: f['sha256'] for f in m['files'] if f['name'] in ('data.pak', 'addon.gproj')},
                bilder=len(a.get('screenshots') or []), braucht=[d.get('assetId') or d.get('id') for d in a.get('dependencies') or []])


def log_lesen(f):
    """Uploads of one Workbench log: [[folder, time, uploaded?, packed at, why it stopped]]"""
    tag = D.datetime.strptime(f.parent.name[5:15], '%Y-%m-%d')
    vorher, ziel, r = '', None, []
    for z in f.read_text(encoding='utf-8', errors='replace').splitlines():
        u = re.match(r'(\d\d:\d\d:\d\d)\.\d+', z)
        if not u:
            continue
        if u[1] < vorher:
            tag += D.timedelta(days=1)      # the log ran past midnight
        vorher = u[1]
        t = D.datetime.combine(tag, D.time.fromisoformat(u[1])).astimezone(UTC)
        if 'Bundle successfully saved into: ' in z:
            ziel = (Path(z.split('saved into: ')[1].strip()), t)
        elif 'Publishing project to Workshop' in z and ziel:
            r.append([ziel[0], t, False, ziel[1], ''])
        elif 'Project uploaded successfully' in z and r:
            r[-1][1:3] = [t, True]
        elif r and not r[-1][2] and ('Uploading failed' in z or 'Publishing canceled by user' in z):      # canceling after the upload changes nothing, it still goes live
            r[-1][4] = 'Upload fehlgeschlagen' if 'failed' in z else 'von Hand abgebrochen'
    return r


def uploads():
    """All known uploads, kept in uploads.json because the Workbench deletes old logs. Aborted ones carry the reason in 'abbruch'."""
    with schreiben:
        alt = laden('uploads.json', {})
        vorher = len(alt)
        bekannt = {u['ordner'] for u in alt.values()}
        for f in sorted(LOGS.glob('logs_*/console.log')):
            try:
                zeilen = log_lesen(f)
            except (OSError, ValueError):
                continue
            for ordner, t, fertig, gepackt, warum in zeilen:
                bekannt.add(str(ordner))
                k = ordner.name + '|' + t.isoformat()
                if k in alt or not (ordner / 'manifest.json').exists():
                    continue
                if not fertig and not warum:
                    if time.time() - f.stat().st_mtime < 15 * 60:
                        continue                         # may still be running
                    warum = 'Workbench vorher beendet'
                # the cache folder is overwritten by the next publish: only trust it when it is the one from this log
                if abs((ordner / 'manifest.json').stat().st_mtime - gepackt.timestamp()) > 120:
                    continue
                alt[k] = {**manifest(ordner), 'zeit': t.isoformat(), 'sicher': fertig, 'abbruch': '' if fertig else warum}
        bekannt = {str(Path(b)) for b in bekannt}
        for f in [*PUBLISH.glob('*/manifest.json'), *CACHE.glob('*/manifest.json')]:       # the log is gone already: shown, never repeated on its own
            t = D.datetime.fromtimestamp(f.stat().st_mtime, UTC)
            if str(f.parent) in bekannt or jetzt() - t > D.timedelta(days=3):
                continue
            try:
                alt[f.parent.name + '|' + t.isoformat()] = {**manifest(f.parent), 'zeit': t.isoformat(), 'sicher': False, 'abbruch': ''}
            except (OSError, ValueError, KeyError):      # a publish is writing it right now
                continue
        if len(alt) != vorher:
            sichern('uploads.json', alt)
    return sorted(alt.values(), key=lambda u: u['zeit'])


def stunden(welt):
    return sorted((b - a).total_seconds() / 3600 for a, b in welt)


def grenze(welt):
    """Age in hours from which an upload can count as lost. Median, because later page edits of other authors stretch single values."""
    d = stunden(welt)
    return min(max(MIN_STUNDEN, 1.6 * statistics.median(d)), 8) if d else 8


def stand(pub, ups, welt, nun):
    """Pure decision for one mod. pub: public version or '', ups: its uploads, welt: tempo()."""
    offen = [u for u in ups if vt(u['version']) > vt(pub)]
    r = dict(oeffentlich=pub or 'noch nie', hoch='', zeit=None, ziel=None, art='ruhig', text='')
    if not offen:
        return r
    ziel = max(offen, key=lambda u: (vt(u['version']), u['zeit']))
    t = max(zeit(u['zeit']) for u in offen)          # any of them may still come through, so the last one counts
    r.update(hoch=ziel['version'], zeit=t, ziel=ziel)
    if any(u['version'] == pub and u['hash'] == ziel['hash'] for u in ups):
        return {**r, 'text': '%s hat denselben Inhalt' % ziel['version']}
    dauer = stunden(welt)
    alter = (nun - t).total_seconds() / 3600
    spaeter = sum(a > t + D.timedelta(minutes=10) for a, _ in welt)
    if alter < grenze(welt):
        bis = t + D.timedelta(hours=statistics.median(dauer) if dauer else 2)
        return {**r, 'art': 'laeuft', 'text': 'erwartet gegen %s' % lokal(bis) if bis > nun else 'müsste jeden Moment kommen'}
    if spaeter >= UEBERHOLT:
        if not any(u['sicher'] and u['hash'] == ziel['hash'] for u in offen):
            return {**r, 'art': 'unklar', 'text': 'nicht live, und der Push ist hier nicht belegt'}
        return {**r, 'art': 'verloren', 'text': '%d spätere Uploads anderer sind schon live' % spaeter}
    return {**r, 'art': 'stau', 'text': 'bei anderen kommt auch nichts durch, warten'}


# ---------- repeating an upload ----------
def workbench_offen():
    return 'armareforgerworkbench' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace', creationflags=0x08000000).stdout.lower()


def start(args):
    si = subprocess.STARTUPINFO()
    si.dwFlags, si.wShowWindow = subprocess.STARTF_USESHOWWINDOW, 0
    return subprocess.Popen('"%s" -wbModule=ResourceManager -wbsilent %s' % (WB, args), cwd=SPIEL, startupinfo=si, creationflags=0x00000200)


def beenden():
    """Closes the Workbench processes started from here, called when the window closes in the middle of an upload."""
    for p in list(eigene):
        if p.poll() is None:
            p.kill()


def projekte():
    """Local mods: [(folder, GUID, title)], backups do not count."""
    r = []
    for f in sorted(ADDONS.glob('*/addon.gproj')):
        t = f.read_text(encoding='utf-8-sig', errors='replace')
        g = re.search(r'GUID "([0-9A-F]{16})"', t)
        if g and 'backup' not in f.parent.name.lower():
            n = re.search(r'TITLE "([^"]+)"', t)
            r.append((f.parent, g[1], n[1] if n else f.parent.name))
    return r


def quelle(guid):
    r = [o for o, g, _ in projekte() if g == guid]
    return r[0] if len(r) == 1 else None


def braucht(q):
    """GUIDs a local project depends on, without the base game."""
    m = re.search(r'Dependencies \{([^}]*)\}', (q / 'addon.gproj').read_text(encoding='utf-8-sig', errors='replace'))
    return [g for g in re.findall(r'"([0-9A-F]{16})"', m[1]) if g != BASIS] if m else []


def installiert(guid):
    """Downloaded copy of a mod: (folder, version)"""
    for o in INSTALLIERT.glob('*_' + guid):
        try:
            return o, json.loads((o / 'ServerData.json').read_text(encoding='utf-8-sig'))['revision']['version']
        except (OSError, ValueError, KeyError):
            continue
    return None, ''


def tafel(pak):
    """File table of a data.pak: {name: (offset, packed size, size, compression)}"""
    with open(pak, 'rb') as f:
        f.read(12)
        while True:
            art, n = f.read(4), struct.unpack('>I', f.read(4))[0]
            if art == b'FILE':
                t = f.read(n)
                break
            f.seek(n, 1)
    r, p = {}, 0

    def lies(pfad):
        nonlocal p
        typ, n = t[p], t[p + 1]
        g = pfad + t[p + 2:p + 2 + n].decode('utf-8', 'replace')
        p += 2 + n
        if typ == 0:
            n = struct.unpack_from('<I', t, p)[0]
            p += 4
            for _ in range(n):
                lies(g + '/' if g else '')
        else:
            r[g] = (*struct.unpack_from('<III', t, p), struct.unpack_from('>I', t, p + 16)[0])
            p += 24
    lies('')
    return r


def dateien(q):
    """{relative path: path} of everything in a project that gets packed. Hidden folders and links are left out."""
    r = {}
    for o, unter, namen in os.walk(q):
        unter[:] = [x for x in unter if not x.startswith('.')]
        for n in namen:
            p = Path(o, n)
            if p.suffix.lower() in PACKBAR:
                r[p.relative_to(q).as_posix()] = p
    return r


def unterschiede(pak, q):
    """Files of the project that differ from a data.pak: [(name, 'geändert' | 'neu' | 'gelöscht')]. Byte by byte, needs no Workbench."""
    t, da, r = tafel(pak), dateien(q), []
    with open(pak, 'rb') as f:
        for n, (ab, gepackt, gross, art) in t.items():
            if any(x.startswith('.') for x in n.split('/')):
                continue
            p = da.get(n) or q / n
            if not p.exists():
                r.append((n, 'gelöscht'))
                continue
            if p.stat().st_size == gross:
                f.seek(ab)
                b = f.read(gepackt)
                if (zlib.decompress(b) if art else b) == p.read_bytes():
                    continue
            r.append((n, 'geändert'))
    alt = pak.parent / 'addon.gproj'
    if alt.exists() and alt.read_bytes() != (q / 'addon.gproj').read_bytes():
        r.append(('addon.gproj', 'geändert'))
    return sorted(r + [(n, 'neu') for n in da if n not in t])


def unberuehrt(u):
    """Is the folder of this upload still the one that was uploaded?"""
    try:
        m = manifest(u['ordner'])
    except (OSError, ValueError, KeyError):
        return False
    return (m['version'], m['hash']) == (u['version'], u['hash']) and (Path(u['ordner']) / 'data.pak').exists()


vergleiche = {}                     # guid: (fingerprint, result), so nothing is read twice


def ungepusht(guid, live, ups):
    """What lies in the project but was never pushed. art: gleich, geaendert, vermutlich (only judged by file dates), nie, ohne (no project here)."""
    q = quelle(guid)
    if not q:
        return dict(art='ohne', basis='', dateien=[])
    ups = [u for u in ups if not u.get('abbruch')]
    live_v = live['version'] if live else ''
    if not live_v and not ups:
        return dict(art='nie', basis='', dateien=[])
    neu = max(ups, key=lambda u: (vt(u['version']), u['zeit']), default=None)
    pak = basis = None
    if neu and vt(neu['version']) >= vt(live_v):
        basis = neu['version']
        pak = Path(neu['ordner']) / 'data.pak' if unberuehrt(neu) else None
    else:
        basis = live_v
        o, v = installiert(guid)
        pak = o / 'data.pak' if o and v == live_v and (o / 'data.pak').exists() else None
    h = hashlib.sha1(('%s|%s|%s' % (basis, pak, pak and pak.stat().st_mtime_ns)).encode())
    for n, p in [*sorted(dateien(q).items()), ('addon.gproj', q / 'addon.gproj')]:
        s = p.stat()
        h.update(('%s|%d|%d\n' % (n, s.st_size, s.st_mtime_ns)).encode())
    if vergleiche.get(guid, ('',))[0] == h.hexdigest():
        return vergleiche[guid][1]
    if pak:
        d = unterschiede(pak, q)
        r = dict(art='geaendert' if d else 'gleich', basis=basis, dateien=d)
    else:
        seit = zeit(neu['zeit'] if neu and neu['version'] == basis else next((v['gepusht'] for v in live['versionen'] if v['version'] == basis), live['geaendert'])).timestamp()
        d = sorted((n, 'neuer') for n, p in dateien(q).items() if p.stat().st_mtime > seit + 300)
        r = dict(art='vermutlich' if d else 'gleich', basis=basis, dateien=d)
    vergleiche[guid] = (h.hexdigest(), r)
    return r


def bilder(ordner):
    """Gallery pictures of a push in their order."""
    return sorted(Path(ordner).glob('screenshot*.*'), key=lambda p: vt(p.stem))


def vorschaubild(u):
    q = quelle(u['guid'])
    return next((p for p in (Path(u['ordner'], 'previewImage.png'), Path(u['ordner'], 'thumbnail.png'), q and q / 'thumbnail.png') if p and p.exists()), None)


def hindernis(u, neu=False):
    """Everything that speaks against a push and can be seen on this computer. '' means nothing is in the way.
    neu: a new version, otherwise the repeat of an upload, which must still have the same content."""
    q = quelle(u['guid'])
    if not q:
        return 'kein eindeutiger Projektordner auf diesem Rechner'
    for rest in [q / 'data.pak', *q.glob('[Ss]cripts/WorkbenchGame/EnfusionMCP')]:
        if rest.exists():
            return 'im Projekt liegt noch %s, das darf nicht mit in den Workshop' % rest.relative_to(q)
    if not (CACHE / u['guid'] / 'manifest.json').exists():      # the page texts only live there
        return 'die Workshop-Texte fehlen auf diesem Rechner, diese Mod bitte einmal über das Publish-Fenster der Workbench pushen'
    for g in braucht(q):
        if not quelle(g) and not installiert(g)[0]:
            return 'eine Mod, die sie braucht, fehlt auf diesem Rechner: ' + g
    if not vorschaubild(u):
        return 'das Vorschaubild fehlt auf diesem Rechner'
    da = len(bilder(u['ordner']))
    soll = laden('karten.json', {}).get(u['guid'], {}).get('bilder', 0) if neu else u['bilder']
    if da < soll:                                    # a push without them could empty the gallery of the page
        return 'zur Mod gehören %d Galerie-Bilder, hier liegen nur %d, bitte über das Publish-Fenster der Workbench pushen' % (soll, da)
    if neu:
        return ''
    if not unberuehrt(u):
        return 'der Ordner des Pushs wurde inzwischen überschrieben'
    d = unterschiede(Path(u['ordner']) / 'data.pak', q)
    if d:
        return 'die Mod wurde seitdem geändert (%s), bitte als neue Version pushen' % ('1 Datei' if len(d) == 1 else '%d Dateien' % len(d))
    return ''


def fremd(u, ups):
    """Last look at the Workshop right before a push. '' means: this is a mod of AUTOR and the version is still missing there."""
    a = frisch(u['guid'])
    if a is None:
        return '' if any(x['sicher'] and x['guid'] == u['guid'] for x in ups) else 'nicht im Workshop, und kein eigener Push belegt'
    if a['id'] != u['guid'] or a['author']['id'] != AUTOR['id']:
        return 'gehört %s, nicht %s' % (a['author']['username'], AUTOR['name'])
    if vt(a.get('currentVersionNumber')) >= vt(u['version']):
        return 'ist schon live'
    return ''


def hochladen(u, melde):
    """One push with the change note and the pictures in u. True when the upload itself went through."""
    q = quelle(u['guid'])
    neu = PUBLISH / ('%s_%s_Waechter_%s' % (q.name, u['version'], D.datetime.now().strftime('%Y%m%d_%H%M%S')))
    teile = DATEN / '_upload'
    shutil.rmtree(teile, ignore_errors=True)
    (teile / 'bilder').mkdir(parents=True)
    neu.mkdir(parents=True)
    (teile / 'notiz.txt').write_text(u['notiz'] or 'Update', encoding='utf-8', newline='')
    shutil.copy2(vorschaubild(u), teile / 'vorschau.png')
    for i, f in enumerate(bilder(u['ordner'])[:u['bilder']]):
        shutil.copy2(f, teile / 'bilder' / ('shot%02d%s' % (i, f.suffix)))
    a = '-gproj "%s" -publishAddon -publishAddonDir "%s" -publishAddonCacheDir "%s" -publishAddonVersion %s -publishAddonChangeNoteFile "%s" -publishAddonPreviewImage "%s"' % (q / 'addon.gproj', neu, CACHE / u['guid'], u['version'], teile / 'notiz.txt', teile / 'vorschau.png')
    if u['bilder']:
        a += ' -publishAddonScreenshots "%s"' % (teile / 'bilder')
    links = []
    for g in braucht(q):                             # mods of other authors are only found through one common folder
        if g in [x['guid'] for x in laden('mods.json', [])]:
            continue
        o, _ = installiert(g)
        if o:
            (teile / 'mods').mkdir(exist_ok=True)
            links.append(teile / 'mods' / o.name)
            _winapi.CreateJunction(str(o), str(links[-1]))
    if links:
        a = '-addonsDir "%s" ' % (teile / 'mods') + a

    def mein_log():
        for f in LOGS.glob('logs_*/console.log'):
            if f.stat().st_ctime >= t0 - 3:
                t = f.read_text(encoding='utf-8', errors='replace')
                if neu.name in t:
                    return t
        return ''
    t0, oben = time.time(), None
    p = start(a)
    eigene.add(p)
    melde('%s %s wird hochgeladen' % (u['name'], u['version']))
    while p.poll() is None:
        time.sleep(TAKT)
        if not oben and 'Project uploaded successfully' in mein_log():
            oben = time.time()
            melde('%s %s ist oben, der Workshop verarbeitet' % (u['name'], u['version']))
        if (oben and time.time() - oben > NACHLAUF * 60) or (not oben and time.time() - t0 > AUFGEBEN * 60):
            p.kill()
    eigene.discard(p)
    oben = oben or 'Project uploaded successfully' in mein_log()       # it may have ended between two looks
    for x in links:
        os.rmdir(x)                                  # takes the link away, never what it points to
    shutil.rmtree(teile, ignore_errors=True)
    return bool(oben)


# ---------- one round ----------
def versuche():
    """Counted pushes per version. The old version counts in its own file."""
    zahl = laden('versuche.json', {})
    for k, v in laden('versuche.json', {}, ALTE_FASSUNG).items():
        zahl.setdefault(k, dict(n=0, grund=''))
        zahl[k]['n'] = max(zahl[k]['n'], v.get('n', 0))
    return zahl


def naechste(live, ups):
    """Version to suggest: the aborted one when nothing newer exists, otherwise one step up."""
    hoch = max([live['version'] if live else '', *(u['version'] for u in ups if not u.get('abbruch'))], key=vt)
    halb = max([u['version'] for u in ups if u.get('abbruch')], key=vt, default='')
    if vt(halb) > vt(hoch):
        return halb
    v = list(vt(hoch)) + [0, 0]
    return '%d.%d.%d' % (v[0], v[1], v[2] + 1)


def vorlage(guid, name, version, notiz, ups):
    """Everything hochladen() needs for a new version: the pictures come from the newest push that has the whole gallery."""
    orte = [Path(u['ordner']) for u in sorted(ups, key=lambda u: u['zeit'], reverse=True)] + [CACHE / guid]
    soll = laden('karten.json', {}).get(guid, {}).get('bilder', 0)
    o = next((x for x in orte if x.is_dir() and len(bilder(x)) >= soll), orte[-1])
    return dict(guid=guid, name=name, version=version, notiz=notiz, ordner=str(o), bilder=len(bilder(o)), hash={}, braucht=braucht(quelle(guid)) if quelle(guid) else [])


class Waechter:
    def __init__(self, melde=lambda t, wichtig=False: None):
        self.melde, self.an, self.welt, self.welt_zeit = melde, False, [], 0
        self.art = {}

    def workshop(self, ups):
        """Brings karten.json up to date: every mod of AUTOR, and who owns the other projects on this computer."""
        k = laden('karten.json', {})
        reihen = autor_mods()
        offen = {u['guid'] for u in ups if vt(u['version']) > vt(k.get(u['guid'], {}).get('version')) and not u.get('abbruch')}
        alt = (jetzt() - D.timedelta(hours=24)).isoformat()
        holen = {g for g, x in reihen.items() if 'bilder' not in k.get(g, {}) or (k[g]['version'], k[g]['geaendert']) != (x['currentVersionNumber'], x['updatedAt'])}
        holen |= offen | {g for g in {*k, *(g for _, g, _ in projekte())} if g not in reihen and k.get(g, {}).get('gelesen', '') < alt}
        neu = {}
        with ThreadPoolExecutor(4) as ex:
            for g, a in zip(holen, ex.map(frisch, holen)):
                neu[g] = karte(a) if a else dict(name='', version='', versionen=[], autor='', mein=False, bilder=0, ghillie=False, geaendert='', gelesen=jetzt().isoformat())
        for g, x in neu.items():
            v = k.get(g, {})
            if x['mein'] and v.get('mein') and vt(x['version']) > vt(v['version']) or x['mein'] and g in k and not v.get('version') and x['version']:
                n = sum(u['guid'] == g and u['version'] == x['version'] and not u.get('abbruch') for u in ups)
                self.melde('%s %s ist jetzt live%s' % (x['name'], x['version'], ', Auftrag erledigt nach %d %s' % (n, 'Push' if n == 1 else 'Pushes') if n else ''), True)
        k.update(neu)
        sichern('karten.json', k)
        return k

    def liste(self, k, ups):
        """mods.json with every mod of AUTOR added. Entries switched off by hand stay off."""
        with schreiben:
            m = laden('mods.json', [])
            da = {x['guid'] for x in m}
            neu = [dict(name=x['name'], guid=g, nachschub=x['ghillie']) for g, x in k.items() if x['mein'] and g not in da]
            m += neu
            if neu:
                self.melde('%s von %s neu in der Liste: %s' % ('1 Mod' if len(neu) == 1 else '%d Mods' % len(neu), AUTOR['name'], ', '.join(x['name'] for x in neu)))
            for u in ups:                            # a first version has no page yet, the proven own push is enough to watch it
                if u['guid'] not in {x['guid'] for x in m} and not u.get('abbruch') and not k.get(u['guid'], {}).get('version'):
                    m.append(dict(name=u['name'], guid=u['guid'], nachschub='ghillie' in u['name'].lower()))
            for x in m:
                x['name'] = k.get(x['guid'], {}).get('name') or x['name']
            sichern('mods.json', m)
        return m

    def runde(self):
        """Overview of all watched mods: list of rows, ghillie mods first. Raises when the Workshop cannot be read."""
        ups = uploads()
        k = self.workshop(ups)
        belegt = False
        for u in ups:                                # the page remembers when the last upload arrived: proof without a log
            g = k.get(u['guid'], {}).get('geaendert')
            if not u['sicher'] and not u.get('abbruch') and g and abs((zeit(g) - zeit(u['zeit'])).total_seconds()) < 600:
                u['sicher'] = belegt = True
        if belegt:
            sichern('uploads.json', {Path(u['ordner']).name + '|' + u['zeit']: u for u in ups})
        if time.time() - self.welt_zeit > 600:
            try:
                self.welt, self.welt_zeit = tempo(), time.time()
            except Exception as e:
                self.welt = []                       # without a comparison nothing is ever called lost
                self.melde('Workshop-Liste nicht lesbar: %s' % e)
        auftraege, r = laden('auftraege.json', {}), []
        for m in self.liste(k, ups):
            if m.get('aus'):
                continue
            x = k.get(m['guid']) or {}
            if x.get('version') and not x['mein']:   # a foreign mod can never be a row, whoever put it into the list
                continue
            eigen = [u for u in ups if u['guid'] == m['guid']]
            live = x if x.get('version') else None
            s = {**m, **stand(x.get('version', ''), [u for u in eigen if not u.get('abbruch')], self.welt, jetzt()), 'live': live, 'uploads': eigen,
                 'ghillie': bool(x.get('ghillie') or 'ghillie' in m['name'].lower()), 'neu': ungepusht(m['guid'], live, eigen), 'abbruch': None}
            halb = [u for u in eigen if u.get('abbruch') and vt(u['version']) > vt(x.get('version'))]
            if halb and not any(not u.get('abbruch') and u['zeit'] > halb[-1]['zeit'] for u in eigen):
                s['abbruch'] = halb[-1]
                if s['art'] == 'ruhig':
                    s.update(art='abgebrochen', hoch=halb[-1]['version'], zeit=None, text=halb[-1]['abbruch'])
            a = auftraege.get(m['guid'])
            if a and vt(x.get('version')) >= vt(a['version']):
                del auftraege[m['guid']]
                sichern('auftraege.json', auftraege)
                a = None
            s['auftrag'] = a
            if s['art'] == 'verloren' and self.art.get(m['guid'], 'verloren') != 'verloren':
                self.melde('%s %s ging verloren' % (m['name'], s['hoch']), True)
            self.art[m['guid']] = s['art']
            r.append(s)
        return sorted(r, key=lambda s: (not s['ghillie'], s['name'].lower()))

    def beauftragen(self, guid, version, notiz):
        """New version, to be pushed until it is live. Returns what speaks against it, '' when the order stands."""
        k, ups = laden('karten.json', {}).get(guid, {}), [u for u in uploads() if u['guid'] == guid]
        if not k.get('mein'):
            return 'Diese Mod gehört nicht %s.' % AUTOR['name'] if k.get('version') else 'Die erste Version einer Mod geht nur über das Publish-Fenster der Workbench.'
        if not re.fullmatch(r'\d{1,4}\.\d{1,4}\.\d{1,4}', version):
            return 'Die Version braucht die Form 1.2.3.'
        hoch = max([k['version'], *(u['version'] for u in ups if not u.get('abbruch'))], key=vt)
        if vt(version) <= vt(hoch):
            return 'Die Version muss höher sein als %s.' % hoch
        n = ungepusht(guid, k, ups)
        if n['art'] == 'gleich':
            return 'Es gibt nichts Neues zu pushen, das Projekt ist gleich mit %s.' % n['basis']
        grund = hindernis(vorlage(guid, k['name'], version, notiz, ups), True)
        if grund:
            return 'Geht gerade nicht: %s.' % grund
        with schreiben:
            a = laden('auftraege.json', {})
            a[guid] = dict(version=version, notiz=notiz.strip() or 'Update', zeit=jetzt().isoformat())
            sichern('auftraege.json', a)
        self.melde('Auftrag: %s %s pushen, bis es live ist' % (k['name'], version))
        return ''

    def nachschub(self, zeilen):
        """At most one push per round. Every doubt ends in a message instead of a push."""
        zahl = versuche()
        for s in zeilen:
            a = s.get('auftrag')
            ups = s.get('uploads', [])
            neu = bool(a) and not any(u['version'] == a['version'] and not u.get('abbruch') for u in ups)
            if not self.an or not (neu or s['art'] == 'verloren' and (s.get('nachschub') or a)):
                continue
            if neu and s['neu']['art'] == 'gleich':  # the change was taken back or went out another way
                with schreiben:
                    offen = laden('auftraege.json', {})
                    offen.pop(s['guid'], None)
                    sichern('auftraege.json', offen)
                s['auftrag'] = None
                self.melde('%s: nichts Neues mehr zu pushen, Auftrag %s beendet' % (s['name'], a['version']), True)
                continue
            u = vorlage(s['guid'], s['name'], a['version'], a['notiz'], ups) if neu else s['ziel']
            z = zahl.setdefault(s['guid'] + ' ' + u['version'], dict(n=0, grund=''))
            naechster = zeit(z['letzter']) + D.timedelta(minutes=PAUSE) if z.get('letzter') else jetzt()
            wartet = [x['name'] for x in zeilen if x['guid'] in u['braucht'] and x['art'] not in ('ruhig', 'abgebrochen')]
            try:
                wartet = wartet or [d for d in u['braucht'] if d != BASIS and not frisch(d)]
                grund = 'nächster Versuch um %s' % lokal(naechster) if naechster > jetzt() else 'wartet auf ' + ', '.join(wartet) if wartet else 'wartet, bis die Workbench zu ist' if workbench_offen() else hindernis(u, neu) or fremd(u, ups)
                if not grund and (not self.an or workbench_offen() or any(x['zeit'] > max((y['zeit'] for y in ups), default='') for x in uploads() if x['guid'] == s['guid'])):
                    grund = 'inzwischen hat sich etwas getan, nächste Runde'
            except Exception as e:
                grund = 'der Workshop antwortet nicht, kein Push ohne Autor-Prüfung (%s)' % str(e)[:60]
            if grund:
                s['grund'] = grund
                if grund != z['grund'] and not grund.startswith('nächster'):
                    self.melde('%s %s nicht gepusht: %s' % (s['name'], u['version'], grund), not grund.startswith('wartet'))
                z['grund'] = grund
                sichern('versuche.json', zahl)
                continue
            z.update(n=z['n'] + 1, grund='', letzter=jetzt().isoformat())
            sichern('versuche.json', zahl)           # written before the push, so a crash can never cause a loop
            ok = hochladen(u, self.melde)
            self.melde('%s %s %s (Push %d)' % (s['name'], u['version'], 'ist gepusht, warte bis es live ist' if ok else 'ließ sich nicht pushen, neuer Versuch in %d Minuten' % PAUSE, z['n']), True)
            return True
        return False

    def tempo_daten(self):
        """Numbers for the time scale: usual duration, loss limit, last release. The upper third is mostly later page edits, so it is left out."""
        d = stunden(self.welt)
        r = dict(grenze=round(grenze(self.welt), 2), median=None, von=None, bis=None, letzte=None, anzahl=len(d))
        if d:
            r.update(median=round(statistics.median(d), 2), von=round(d[len(d) // 10], 2), bis=round(min(d[len(d) * 2 // 3], grenze(self.welt)), 2), letzte=lokal(max(b for _, b in self.welt)))
        return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    uebernehmen()
    if sys.argv[1:] == ['--liste']:
        w = Waechter(lambda t, wichtig=False: print('!', t))
        for s in w.runde():
            l, n = s['live'], s['neu']
            v = next((v for v in l['versionen'] if v['version'] == l['version']), None) if l else None
            print('%-31s live %-8s %-13s %-11s %-8s %-13s %-52s nicht gepusht: %s' % (s['name'], l['version'] if l else '-', lokal(zeit(v['live'])) if v else '', s['art'], s['hoch'], lokal(s['zeit']) if s['zeit'] else '', s['text'],
                  n['art'] + (' (%d gegen %s)' % (len(n['dateien']), n['basis']) if n['dateien'] else '')))
        print(w.tempo_daten())
    else:
        print(__doc__)
