"""Core of Enfusion Control: what is live, pushed, aborted or not pushed yet, and pushing until it is live.

No window code in here. Grown out of Workshop_Waechter/waechter.py, its made-up cases still run in tests/test_kern.py.

python kern.py --liste          overview as text, uploads nothing
"""
import _winapi, ctypes, datetime as D, hashlib, html, itertools, json, os, re, shutil, statistics, struct, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request, winreg, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import formular

ORDNER = Path(sys.executable if getattr(sys, 'frozen', False) else __file__).parent.resolve()
DATEN = Path(os.environ.get('ENFUSION_CONTROL_DATEN') or ORDNER / 'daten')
ALTE_FASSUNG = Path.home() / 'Documents/CLAUDE_Projects/Workshop_Waechter'


def dokumente():
    """Documents as Windows knows it: it may lie in OneDrive or on another drive."""
    p = ctypes.create_unicode_buffer(260)
    return Path(p.value) if not ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, p) and p.value else Path.home() / 'Documents'


def steam(app, datei=''):
    """File in the folder of a Steam app, in whatever library it lies. None when it is not installed."""
    wurzeln = []
    for h, k, n in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam', 'SteamPath'), (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath')):
        try:
            with winreg.OpenKey(h, k) as x:
                wurzeln.append(Path(winreg.QueryValueEx(x, n)[0]))
        except OSError:
            continue
    for w in list(wurzeln):
        try:
            wurzeln += [Path(x.replace('\\\\', '\\')) for x in re.findall(r'"path"\s+"([^"]+)"', (w / 'steamapps/libraryfolders.vdf').read_text(encoding='utf-8', errors='replace'))]
        except OSError:
            continue
    for w in wurzeln:
        try:
            o = w / 'steamapps/common' / re.search(r'"installdir"\s+"([^"]+)"', (w / ('steamapps/appmanifest_%d.acf' % app)).read_text(encoding='utf-8', errors='replace'))[1] / datei
        except (OSError, TypeError):
            continue
        if o.exists():
            return o
    return None


DOCS = dokumente() / 'My Games'
ADDONS, LOGS, PUBLISH = DOCS / 'ArmaReforgerWorkbench/addons', DOCS / 'ArmaReforgerWorkbench/logs', DOCS / 'ArmaReforger/publish'
INSTALLIERT = DOCS / 'ArmaReforger/addons'
CACHE = Path(os.environ['LOCALAPPDATA']) / 'Temp/Arma Reforger Workbench/Publishing'
TOOLS_APP, SPIEL_APP = 1874910, 1874880       # numbers of the Tools and the game on Steam
WB, SPIEL = steam(TOOLS_APP, 'Workbench/ArmaReforgerWorkbenchSteamDiag.exe'), steam(SPIEL_APP)
SEITE = 'https://reforger.armaplatform.com/workshop'
STATISTIK = 'https://modiscover.eu'          # its terms allow programs to read public data, 120 requests a minute without an account
ABSENDER = 'EnfusionControl (+https://github.com/WKImods/Enfusion-Control)'      # so its operator knows who asks and where to complain
BILDER = 'https://ar-gcp-cdn.bistudio.com/'      # pictures are only ever loaded from there
BASIS = '58D0FB3206B6F859'          # base game, always there
# whose mods these are, chosen in the window and kept in autor.json. The id decides, a name can be copied. belegt: this computer has proven to be that account.
# vorrang: mods with this word stand first, and only they are repeated without being asked
AUTOR = dict(id='', name='', belegt=False, vorrang='')
SEITEN = 12                         # pages of one search at most, a name like "Arma" finds thousands of mods
MIN_STUNDEN = 3.0                   # never lost before this age
UEBERHOLT = 3                       # later uploads of others that must be public already
PAUSE = 30                          # minutes between two attempts for the same version, also after a failed one
NACHLAUF = 5                        # minutes after the upload until the own Workbench is closed
AUFFRISCHEN = 60                    # minutes until the numbers of a mod are read again
AUFGEBEN = 30                       # minutes without a finished upload until the own Workbench is closed
TAKT = 3                            # seconds between two looks at the running Workbench
# file types that end up in data.pak, counted in all packs on this computer; sources like .fbx or .png do not
PACKBAR = set('.edds .et .ntile .emat .xob .ttile .c .anm .conf .wav .acp .ptc .layer .asi .layout .json .agf .ent .agr .pap .gamemat .aw .ast .siga .snd .sig .imageset .ct .fnt .nmn .topo .terr .bt .ettf .vhcsurf .ragdoll .smap .xml .physmat .asy .afm .smd .ae .aex'.split())
ERSTE = 'die Mod wurde noch nie über den Workshop veröffentlicht, deshalb gibt es dort keine Bilder, keine Beschreibung und keine Lizenz. Trag das unter „Erste Version pushen“ ein'
NEUE_TEXTE = 'mit diesem Push kamen neue Angaben für die Workshop-Seite (%s), die nimmt die Workbench nur im Publish-Fenster. Bitte noch einmal über „Update pushen“'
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


class Kaputt(Exception):
    """An own file is there but cannot be read. Nothing may be pushed or written over it then."""


def laden(name, sonst, ordner=None):
    """sonst only stands in for a missing file. An unreadable one would otherwise be replaced by nothing at the next save."""
    for i in range(5):
        try:
            r = json.loads(((ordner or DATEN) / name).read_text(encoding='utf-8'))
            if not isinstance(sonst, (dict, list)) or type(r) is type(sonst):
                return r
        except FileNotFoundError:
            return sonst
        except (OSError, ValueError):
            pass
        time.sleep(.05)                              # another program may be writing it right now
    raise Kaputt('Die Datei %s ist nicht lesbar. Bis sie wieder stimmt, wird nichts gepusht und nichts überschrieben.' % name)


def sichern(name, was):
    with schreiben:
        DATEN.mkdir(parents=True, exist_ok=True)
        t = DATEN / ('%s.%d.neu' % (name, os.getpid()))
        t.write_text(json.dumps(was, indent=1, ensure_ascii=False), encoding='utf-8')
        for i in range(20):
            try:
                return t.replace(DATEN / name)
            except PermissionError:                  # open in another program for a moment
                time.sleep(.05)
        t.replace(DATEN / name)


def protokoll(text):
    DATEN.mkdir(parents=True, exist_ok=True)
    with open(DATEN / 'protokoll.log', 'a', encoding='utf-8') as f:
        f.write(D.datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + text + '\n')


def uebernehmen():
    """First start: take the watched mods and the upload history of the old version along, its folder stays untouched."""
    for name in ('mods.json', 'uploads.json'):
        try:
            if not (DATEN / name).exists() and (was := laden(name, None, ALTE_FASSUNG)) is not None:
                sichern(name, was)
        except Kaputt:
            continue


# ---------- public side ----------
laufend = itertools.count()         # the clock alone gives the same number twice within a few milliseconds


def seite(pfad=''):
    """Data behind one Workshop page. Plain addresses come out of caches: mod pages up to a day old, the list of the newest mods
    an hour or more, and that one does not even say so. Only an address nobody asked for before shows what is really live."""
    r = urllib.request.Request('%s%s%st=%d' % (SEITE, pfad, '&' if '?' in pfad else '?', time.time_ns() + next(laufend)), headers={'User-Agent': 'Mozilla/5.0'})
    a = urllib.request.urlopen(r, timeout=40)
    if int(a.headers.get('Age') or 0) > 60:
        raise OSError('Antwort aus einem Zwischenspeicher, %s Sekunden alt' % a.headers['Age'])
    t = a.read().decode('utf-8', 'replace')
    return json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S)[1])['props']['pageProps']


def frisch(guid):
    """Page data of a mod, None when it is not public. A page without a mod on it is a disturbance, not an answer."""
    try:
        s = seite('/' + guid)
        if not s.get('asset'):
            raise OSError('Antwort ohne Mod')
        return {**s['asset'], 'downloads': (s.get('getAssetDownloadTotal') or {}).get('total')}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def suche(name):
    """Rows the Workshop finds for a name, of all authors."""
    def blatt(n):
        a = seite('?search=%s&page=%d' % (urllib.parse.quote(name), n))['assets']
        return a['count'], a['rows']
    anzahl, r = blatt(1)
    with ThreadPoolExecutor(4) as ex:
        for _, x in ex.map(blatt, range(2, min(SEITEN, -(-anzahl // max(len(r), 1))) + 1)):
            r = r + x
    return [x for x in r if (x.get('author') or {}).get('id')]


def autor_mods():
    """All public mods of AUTOR: {guid: row}. The search also finds other authors, they are dropped by id."""
    return {x['id']: x for x in suche(AUTOR['name']) if x['author']['id'] == AUTOR['id']}


# ---------- whose mods these are ----------
def autor_laden():
    x = laden('autor.json', {})
    AUTOR.update(id=str(x.get('id') or ''), name=str(x.get('name') or ''), belegt=bool(x.get('belegt')), vorrang=str(x.get('vorrang') or '').lower())


def autor_setzen(id, name):
    """Another author: lists and orders of the one before go into a folder of their own, nothing is deleted."""
    with schreiben:
        if AUTOR['id'] and id != AUTOR['id']:        # lists without an author are from a version before autor.json, they stay
            weg = [DATEN / n for n in ('mods.json', 'karten.json', 'auftraege.json', 'versuche.json', 'auftrag') if (DATEN / n).exists()]
            if weg:
                ziel = DATEN / 'frueher' / D.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                ziel.mkdir(parents=True)
                for x in weg:
                    x.rename(ziel / x.name)
        if id != AUTOR['id']:
            AUTOR.update(belegt=False, vorrang='')
        AUTOR.update(id=id, name=name)
        sichern('autor.json', AUTOR)


def autor_suchen(text):
    """Accounts behind a name or the link to a mod: [dict(id, name, anzahl, mods, ich)]. Several accounts can share a name, so the person
    picks one by its mods. ich: the Workbench here is signed in with it."""
    hier, r, m = konto(), {}, re.search(r'(?<![0-9A-Za-z])[0-9A-Fa-f]{16}(?![0-9A-Za-z])', text)
    a = frisch(m[0].upper()) if m else None
    name = a['author']['username'] if a else text
    for x in ([a] if a else []) + suche(name):
        if x['author']['id'] == a['author']['id'] if a else x['author']['username'].casefold() == name.casefold():
            r.setdefault(x['author']['id'], dict(id=x['author']['id'], name=x['author']['username'], mods={}))['mods'][x['id']] = x['name']
    if not r and hier and not m:                     # nothing released yet: the account itself is known from the Workbench
        r[hier] = dict(id=hier, name=name, mods={})
    return sorted((dict(id=x['id'], name=x['name'], anzahl=len(x['mods']), mods=sorted(x['mods'].values(), key=str.lower)[:6], ich=x['id'] == hier) for x in r.values()), key=lambda x: (not x['ich'], -x['anzahl']))


konten = {}                         # log: (size, account in it), so no log is read twice


def konto():
    """Account id the Workbench is signed in with, '' when no log tells. It is written down whenever a world is played in there."""
    for f in sorted(LOGS.glob('logs_*/console.log'), reverse=True):
        try:
            n = f.stat().st_size
            if konten.get(f, (-1,))[0] != n:
                konten[f] = n, (re.findall(r'Updating player: .*rplIdentity=0xFFFFFFFE, IdentityId=([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})', f.read_text(encoding='utf-8', errors='replace')) or [''])[-1]
        except OSError:                              # the Workbench clears old logs away while we look
            continue
        if konten[f][1]:
            return konten[f][1]
    return ''


def belegen(k, ups):
    """Proof that AUTOR sits here: the Workbench names the account, or a mod of AUTOR was uploaded from this computer and went live.
    Returns True when it was proven just now."""
    if AUTOR['belegt'] or not AUTOR['id'] or not (konto() == AUTOR['id'] or any(u['sicher'] and not u.get('abbruch') and (x := k.get(u['guid'], {})).get('mein') and u['version'] in {v['version'] for v in x['versionen']} for u in ups)):
        return False
    with schreiben:
        AUTOR['belegt'] = True
        sichern('autor.json', AUTOR)
    return True


def konto_grund():
    """Why nothing may be pushed for AUTOR from this computer, '' when everything is fine. The Workshop would refuse it as well, but only after the upload."""
    if not AUTOR['id']:
        return 'trag zuerst deinen Workshop-Namen ein'
    if konto() not in ('', AUTOR['id']):
        return 'in der Workbench ist ein anderes Konto angemeldet, nicht %s' % AUTOR['name']
    return '' if AUTOR['belegt'] else 'es ist noch nicht bestätigt, dass %s dein Konto ist' % AUTOR['name']


def vorn(text):
    return bool(AUTOR['vorrang']) and AUTOR['vorrang'] in text.lower()


def karte(a):
    """What is remembered about one public mod."""
    text = ' '.join([a['name'], a.get('summary') or '', *(t['name'] for t in a.get('tags') or [])])
    v = [dict(version=x['version'], gepusht=x['createdAt'], live=x['updatedAt']) for x in a.get('versions') or [] if x.get('published')]
    return dict(name=a['name'], version=a.get('currentVersionNumber') or '', versionen=v[:30], autor=a['author']['username'], mein=a['author']['id'] == AUTOR['id'],
                bilder=len(a.get('screenshots') or []), ghillie=vorn(text), geaendert=a['updatedAt'], gelesen=jetzt().isoformat(), info=angaben(a))


def texte(a):
    """The page as the publish window shows it: categories are the tags it offers as a list, all others are typed in."""
    t = [x['name'] for x in a.get('tags') or []]
    return dict(name=a.get('name') or '', kategorien=[x for x in formular.KATEGORIEN if x in t], tags=' '.join(x for x in t if x not in formular.KATEGORIEN), lizenz=a.get('license') or formular.LIZENZEN[0],
                sichtbar='Test' if a.get('private') else 'Unlisted' if a.get('unlisted') else 'Public', kurz=(a.get('summary') or '').replace('\r', ''), lang=(a.get('description') or '').replace('\r', ''))


def anders(a, b):
    """Names of the page texts in b that differ from a. Order of tags and blank space around a text do not count."""
    gleich = lambda x: sorted(x) if isinstance(x, list) else ' '.join(str(x).split())
    return [n for k, n in SEITE_FELDER.items() if k in b and (sorted(a[k].upper().split()) != sorted(b[k].upper().split()) if k == 'tags' else gleich(a[k]) != gleich(b[k]))]


SEITE_FELDER = dict(name='Name', kategorien='Kategorien', tags='Tags', lizenz='Lizenz', sichtbar='Sichtbarkeit', kurz='Kurztext', lang='Beschreibung')


def angaben(a):
    """What the page tells about a mod besides its versions. Everything may be missing."""
    klein = [x for b in (a.get('previews') or [])[:1] for y in (b.get('thumbnails') or {}).values() for x in y if x.get('width', 0) >= 400]
    bild = min(klein, key=lambda x: x['width'])['url'] if klein else ''
    return dict(text=a.get('summary') or '', bild=bild if bild.startswith(BILDER) else '', downloads=a.get('downloads'), bewertung=a.get('averageRating'), stimmen=a.get('ratingCount') or 0,
                groesse=a.get('currentVersionSize'), spielversion=a.get('gameVersion') or '', erstellt=a.get('createdAt'), lizenz=a.get('license') or '', szenarien=len(a.get('scenarios') or []),
                tags=[t['name'] for t in a.get('tags') or []], braucht=[(d.get('asset') or {}).get('name') or '?' for d in a.get('dependencies') or []])


def tempo():
    """(uploaded, public) of the newest first versions of all authors: the speed of the Workshop right now."""
    r = [x for p in (1, 2, 3) for x in seite('?sort=newest&page=%d' % p)['assets']['rows']]
    r = {x['id']: (zeit(x['createdAt']), zeit(x['updatedAt'])) for x in r if x.get('currentVersionNumber') == '1.0.0'}
    return sorted(v for v in r.values() if v[1] - v[0] < D.timedelta(hours=24))


# ---------- players and servers, from modiscover.eu ----------
def statistik_seite(guid, ab=0):
    """200 running servers with this mod, the fullest ones first."""
    return urllib.request.urlopen(urllib.request.Request('%s/api/v1/arma-servers?mod_ids=%s&sort_by=players_desc&limit=200&offset=%d' % (STATISTIK, guid, ab), headers={'User-Agent': ABSENDER}), timeout=30).read().decode('utf-8')


def statistik_lesen(guid):
    """{} when no server runs the mod right now."""
    r = {}
    for ab in range(0, 2000, 200):
        x = json.loads(statistik_seite(guid, ab)) or []                   # null when there is none
        r.update((s['id'], s) for s in x)                                 # the order may change between two pages
        if len(x) < 200:
            break
    s = sorted(((int(x.get('current_players') or 0), int(x.get('player_count_limit') or 0), str(x.get('name') or '?')[:120]) for x in r.values()), key=lambda x: -x[0])
    return dict(spieler=sum(x[0] for x in s), server=len(s), liste=[dict(name=n, spieler=a, plaetze=b) for a, b, n in s[:5]]) if s else {}


def statistiken(guids, melde=lambda s: None):
    """Brings statistik.json up to date, one mod after the other and each at most once an hour.
    Only for show: whatever goes wrong here keeps the old numbers and never stops a push."""
    try:
        s = {g: x for g, x in laden('statistik.json', {}).items() if 'rang' not in x}      # with a rank: from another site, up to version 1.0.0
    except Kaputt:
        s = {}
    alt = (jetzt() - D.timedelta(minutes=AUFFRISCHEN)).isoformat()
    for g in [g for g in guids if s.get(g, {}).get('versucht', '') < alt]:
        try:
            s[g] = {**statistik_lesen(g), 'gelesen': jetzt().isoformat()}
        except urllib.error.HTTPError as e:
            if e.code == 429:                        # too many requests: the rest waits for the next time
                break
            s.setdefault(g, {})
        except Exception:
            s.setdefault(g, {})
        s[g]['versucht'] = jetzt().isoformat()
        sichern('statistik.json', s)
        melde(dict(s))
        time.sleep(.6)                               # stays below the allowed 120 requests a minute
    return s


# ---------- own uploads ----------
def manifest(ordner):
    """What a push folder contains. ValueError when the file is half written or something else."""
    m = json.loads((Path(ordner) / 'manifest.json').read_text(encoding='utf-8-sig'))
    try:
        a = m['asset']
        return dict(guid=a['id'], name=a['name'], version=a['version'], ordner=str(ordner), notiz=a.get('changelog') or '',
                    hash={f['name']: f['sha256'] for f in m['files'] if f['name'] in ('data.pak', 'addon.gproj')},
                    bilder=len(a.get('screenshots') or []), braucht=[d.get('assetId') or d.get('id') for d in a.get('dependencies') or []])
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError('kein vollständiges Manifest') from e


def manifest_texte(ordner):
    """Page texts a push went out with, None when its manifest does not hold any."""
    try:
        a = json.loads((Path(ordner) / 'manifest.json').read_text(encoding='utf-8-sig'))['asset']
        r = texte({**a, 'tags': [dict(name=x) for x in a.get('tags') or []]})
        da = dict(name='name', kategorien='tags', tags='tags', lizenz='license', sichtbar='unlisted', kurz='summary', lang='description')
        return {k: v for k, v in r.items() if da[k] in a} if 'summary' in a or 'description' in a else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def log_lesen(f, nur_gepackt=None):
    """Uploads of one Workbench log: [[folder, time, uploaded?, packed at, why it stopped, GUID, version]]
    The last two are the only trace when the folder is gone, the version is '' after a push through the window.
    nur_gepackt: list that gets (folder, packed at) of everything that was packed but never published."""
    tag = D.datetime.strptime(f.parent.name[5:15], '%Y-%m-%d')
    vorher, ziel, r, guid, version, falte = '', None, [], '', '', 0
    for z in f.read_text(encoding='utf-8', errors='replace').splitlines():
        u = re.match(r'(\d\d:\d\d:\d\d)\.\d+', z)
        if not u:
            continue
        if u[1] < vorher:
            if int(vorher[:2]) - int(u[1][:2]) > 12:
                tag += D.timedelta(days=1)  # the log ran past midnight
            elif int(vorher[:2]) - int(u[1][:2]) == 1 or vorher[:2] == u[1][:2] == '02':
                falte = 1                   # the clock was set back to winter time
        vorher = u[1]
        t = D.datetime.combine(tag, D.time.fromisoformat(u[1])).replace(fold=falte).astimezone(UTC)
        if 'CLI Params:' in z and (m := re.search(r'-publishAddonVersion (\S+)', z)):
            version = m[1]
        elif not guid and (m := re.search(r"gproj: '.*' guid: '([0-9A-F]{16})'", z)):
            guid = m[1]                     # the first one is the opened project, the rest are its dependencies and neighbours
        if 'Bundle successfully saved into: ' in z:
            if ziel and nur_gepackt is not None:
                nur_gepackt.append(ziel)
            ziel = (Path(z.split('saved into: ')[1].strip()), t)
        elif 'Publishing project to Workshop' in z and ziel:
            n = ziel[0].name
            r.append([ziel[0], t, False, ziel[1], '', n if re.fullmatch('[0-9A-F]{16}', n) else guid, version])
            letztes, ziel = ziel, None
        elif 'Project uploaded successfully' in z and r:
            r[-1][1:3] = [t, True]
        elif r and not r[-1][2] and ('Uploading failed' in z or 'Publishing canceled by user' in z):      # canceling after the upload changes nothing, it still goes live
            r[-1][4] = 'Upload fehlgeschlagen' if 'failed' in z else 'von Hand abgebrochen'
            ziel = letztes                  # the window offers the same bundle again
    if ziel and nur_gepackt is not None and not any(x[0] == ziel[0] and x[3] == ziel[1] for x in r):
        nur_gepackt.append(ziel)
    return r


def uploads():
    """All known uploads, kept in uploads.json because the Workbench deletes old logs. Aborted ones carry the reason in 'abbruch'.
    A proven upload whose folder is gone stays in the list without content ('blind'), so nothing is pushed over it."""
    with schreiben:
        alt, nie = laden('uploads.json', {}), laden('gepackt.json', [])
        vorher, nie_vorher = json.dumps(alt), list(nie)
        aus_log = []                                 # (folder, packed at) of everything a log explains

        def gepackt_am(o):
            return (Path(o) / 'manifest.json').stat().st_mtime
        for u in alt.values():                       # entries of older versions do not know yet when they were packed
            if 'gepackt' not in u and unberuehrt(u) and gepackt_am(u['ordner']) < zeit(u['zeit']).timestamp() + 60:
                u['gepackt'] = gepackt_am(u['ordner'])
        for f in sorted(LOGS.glob('logs_*/console.log')):
            nur = []
            try:
                zeilen, laeuft = log_lesen(f, nur), time.time() - f.stat().st_mtime < 15 * 60
            except (OSError, ValueError):
                continue
            for ordner, t in nur:
                aus_log.append((ordner, t.timestamp()))
                if not laeuft and [str(ordner), t.timestamp()] not in nie:
                    nie.append([str(ordner), t.timestamp()])
            for ordner, t, fertig, gepackt, warum, guid, version in zeilen:
                aus_log.append((ordner, gepackt.timestamp()))
                k = ordner.name + '|' + t.isoformat()
                if k in alt and not alt[k].get('blind'):
                    continue
                if not fertig and not warum:
                    if laeuft:
                        continue
                    warum = 'Workbench vorher beendet'
                try:                                 # the cache folder is overwritten by the next publish: only trust it when it is the one from this log
                    m = manifest(ordner) if abs(gepackt_am(ordner) - gepackt.timestamp()) <= 120 else None
                except (OSError, ValueError):
                    m = None
                if m:
                    alt[k] = {**m, 'zeit': t.isoformat(), 'sicher': fertig, 'abbruch': '' if fertig else warum, 'gepackt': gepackt.timestamp()}
                elif fertig and guid and k not in alt:
                    alt[k] = dict(guid=guid, name='', version=version, ordner=str(ordner), notiz='', hash={}, bilder=0, braucht=[], zeit=t.isoformat(), sicher=True, abbruch='', gepackt=gepackt.timestamp(), blind=True)
        aus_log += [(Path(o), t) for o, t in nie]
        for f in [*PUBLISH.glob('*/manifest.json'), *CACHE.glob('*/manifest.json')]:       # the log is gone already: shown, never repeated on its own
            try:
                o, am = f.parent, f.stat().st_mtime
                if time.time() - am > 3 * 86400 or any(x == o and abs(t - am) <= 120 for x, t in aus_log):
                    continue
                m = manifest(o)
            except (OSError, ValueError):            # a publish is writing it right now
                continue
            if not any(Path(u['ordner']) == o and (abs(u['gepackt'] - am) <= 120 if 'gepackt' in u else (u['version'], u['hash']) == (m['version'], m['hash'])) for u in alt.values()):
                t = D.datetime.fromtimestamp(am, UTC)
                alt[o.name + '|' + t.isoformat()] = {**m, 'zeit': t.isoformat(), 'sicher': False, 'abbruch': '', 'gepackt': am}
        if json.dumps(alt) != vorher:
            sichern('uploads.json', alt)
        if nie != nie_vorher:
            sichern('gepackt.json', nie[-500:])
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
    blind = [u for u in ups if not u['version'] and not any(x['version'] and x['zeit'] > u['zeit'] for x in ups)]
    if blind:
        return {**r, 'art': 'unklar', 'hoch': '?', 'zeit': max(zeit(u['zeit']) for u in blind), 'text': 'ein späterer Push ist belegt, aber seine Version ist hier nicht mehr bekannt'}
    if not offen:
        return r
    ziel = max(offen, key=lambda u: (vt(u['version']), u['zeit']))
    t = max(zeit(u['zeit']) for u in offen)          # any of them may still come through, so the last one counts
    r.update(hoch=ziel['version'], zeit=t, ziel=ziel)
    if ziel['hash'] and any(u['version'] == pub and u['hash'] == ziel['hash'] and u['zeit'] > ziel['zeit'] for u in ups):      # pushed after the live one it brings new pictures or texts
        return {**r, 'text': '%s hat denselben Inhalt' % ziel['version']}
    dauer = stunden(welt)
    alter = (nun - t).total_seconds() / 3600
    spaeter = sum(a > t + D.timedelta(minutes=10) for a, _ in welt)
    if alter < grenze(welt):
        bis = t + D.timedelta(hours=statistics.median(dauer) if dauer else 2)
        return {**r, 'art': 'laeuft', 'text': 'erwartet gegen %s' % lokal(bis) if bis > nun else 'müsste jeden Moment kommen'}
    if not welt:
        return {**r, 'art': 'unklar', 'text': 'der Vergleich mit anderen Uploads ist gerade nicht möglich'}
    if spaeter >= UEBERHOLT:
        if not ziel['sicher']:                       # only proven versions are repeated, here the newest one with the same content
            ziel = max((u for u in offen if u['sicher'] and u['hash'] and u['hash'] == ziel['hash']), key=lambda u: (vt(u['version']), u['zeit']), default=None)
            if not ziel:
                return {**r, 'art': 'unklar', 'text': 'nicht live, und der Push ist hier nicht belegt'}
            r.update(hoch=ziel['version'], ziel=ziel)
        return {**r, 'art': 'verloren', 'text': '%d spätere Uploads anderer sind schon live' % spaeter}
    return {**r, 'art': 'stau', 'text': 'bei anderen kommt auch nichts durch, warten'}


# ---------- repeating an upload ----------
def workbench_offen():
    """Also True when Windows does not answer: in doubt nothing is started."""
    r = subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace', creationflags=0x08000000)
    return r.returncode != 0 or not r.stdout.strip() or 'armareforgerworkbench' in r.stdout.lower()


def start(args):
    si = subprocess.STARTUPINFO()
    si.dwFlags, si.wShowWindow = subprocess.STARTF_USESHOWWINDOW, 0
    return subprocess.Popen('"%s" -wbModule=ResourceManager -wbsilent %s' % (WB, args), cwd=SPIEL, startupinfo=si, creationflags=0x00000200)


def festbinden(p):
    """Ties a process to this program: Windows closes it as soon as this program ends, also after a crash."""
    global _job
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.CreateJobObjectW.restype = ctypes.c_void_p
    if not _job:
        _job = ctypes.c_void_p(k.CreateJobObjectW(None, None))
        grenzen = ctypes.create_string_buffer(144)   # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
        struct.pack_into('<I', grenzen, 16, 0x2000)  # KILL_ON_JOB_CLOSE
        k.SetInformationJobObject(_job, 9, grenzen, 144)
    return bool(k.AssignProcessToJobObject(_job, ctypes.c_void_p(int(p._handle))))


_job = None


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


def abdruck(q):
    """Names, sizes and dates of everything that gets packed. Differs as soon as somebody saves something in the project."""
    return [(n, s.st_size, s.st_mtime_ns) for n, p in [*sorted(dateien(q).items()), ('addon.gproj', q / 'addon.gproj')] for s in [p.stat()]]


vergleiche = {}                     # guid: (fingerprint, result), so nothing is read twice


def ungepusht(guid, live, ups):
    """What lies in the project but was never pushed. art: gleich, geaendert, vermutlich (only judged by file dates), nie, ohne (no project here)."""
    q = quelle(guid)
    if not q:
        return dict(art='ohne', basis='', dateien=[])
    ups = [u for u in ups if not u.get('abbruch') and u['version']]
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
    h.update(repr(abdruck(q)).encode())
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
    if u.get('vorschau'):
        return next((p for p in [Path(u['vorschau'])] if p.is_file()), None)
    q = quelle(u['guid'])
    return next((p for p in (*sorted(Path(u['ordner']).glob('previewImage.*')), Path(u['ordner'], 'thumbnail.png'), q and q / 'thumbnail.png') if p and p.exists()), None)


def sperre(guid):
    """What speaks against every push of a project, also through the publish window."""
    global WB, SPIEL
    if grund := konto_grund():
        return grund
    if not (WB and SPIEL):                           # may have been installed in the meantime
        WB, SPIEL = steam(TOOLS_APP, 'Workbench/ArmaReforgerWorkbenchSteamDiag.exe'), steam(SPIEL_APP)
        if not (WB and SPIEL):
            return 'Arma Reforger oder die Arma Reforger Tools wurden auf diesem Rechner nicht gefunden'
    q = quelle(guid)
    if not q:
        return 'kein eindeutiger Projektordner auf diesem Rechner'
    for rest in [q / 'data.pak', *q.glob('[Ss]cripts/WorkbenchGame/EnfusionMCP')]:
        if rest.exists():
            return 'im Projekt liegt noch %s, das darf nicht mit in den Workshop' % rest.relative_to(q)
    for g in braucht(q):
        if not quelle(g) and not installiert(g)[0]:
            return 'eine Mod, die sie braucht, fehlt auf diesem Rechner: ' + g
    return ''


def hindernis(u, neu=False):
    """Everything that speaks against a push without the publish window and can be seen on this computer. '' means nothing is in the way.
    neu: a new version, otherwise the repeat of an upload, which must still have the same content."""
    grund, q = sperre(u['guid']), quelle(u['guid'])
    if grund:
        return grund
    if not (CACHE / u['guid'] / 'manifest.json').exists():      # without the last publish the Workbench may not know the page
        return 'die Workshop-Texte fehlen auf diesem Rechner, bitte einmal über „Update pushen“ gehen'
    if not vorschaubild(u):
        return 'das Vorschaubild fehlt auf diesem Rechner'
    if 'galerie' in u:                               # chosen in the push window, copied to our own folder
        return '' if all(Path(f).is_file() for f in u['galerie']) else 'die ausgewählten Bilder sind nicht mehr da, bitte neu beauftragen'
    da = len(bilder(u['ordner']))
    soll = laden('karten.json', {}).get(u['guid'], {}).get('bilder', 0) if neu else u['bilder']
    if da < soll:                                    # a push without them could empty the gallery of the page
        return 'zur Mod gehören %d Galerie-Bilder, hier liegen nur %d, bitte einmal über „Update pushen“ gehen' % (soll, da)
    if neu:
        return ''
    if not unberuehrt(u):
        return 'der Ordner des Pushs wurde inzwischen überschrieben'
    d = unterschiede(Path(u['ordner']) / 'data.pak', q)
    if d:
        return 'die Mod wurde seitdem geändert (%s), bitte als neue Version pushen' % ('1 Datei' if len(d) == 1 else '%d Dateien' % len(d))
    return ''


def fremd(u):
    """Last look at the Workshop right before a push. '' means: this is a mod of AUTOR and the version is still missing there.
    The first version is never pushed from here: pictures, texts and license are only set in the publish window."""
    a, k = frisch(u['guid']), laden('karten.json', {}).get(u['guid'], {})
    war = k.get('version', '') if k.get('mein') else ''
    if a is None and war:
        return 'live war schon %s, der Workshop zeigt das gerade nicht' % war
    if a is None:
        return ERSTE
    if a['id'] != u['guid'] or a['author']['id'] != AUTOR['id']:
        return 'gehört %s, nicht %s' % (a['author']['username'], AUTOR['name'])
    if max(vt(a.get('currentVersionNumber')), vt(war)) >= vt(u['version']):
        return 'ist schon live'
    if not u.get('neu'):      # the command line takes the texts from the page: a repeat would put the old ones back
        m = manifest_texte(u['ordner'])
        n = anders(texte(a), m) if m else []
        if n:
            return NEUE_TEXTE % ', '.join(n)
    return ''


def gebrauchte_mods(q, ordner):
    """Mods of other authors are only found through one common folder: links to them, made in there."""
    links = []
    for g in braucht(q):
        o, _ = installiert(g) if g not in [x['guid'] for x in laden('mods.json', [])] else (None, '')
        if o:
            ordner.mkdir(exist_ok=True)
            _winapi.CreateJunction(str(o), str(ordner / o.name))
            links.append(ordner / o.name)
    return links


def hochladen(u, melde, darf=lambda: True, vorher=None):
    """One push with the change note and the pictures in u. True: the upload itself went through, False: it did not, None: stopped here
    before anything was published. darf: still allowed? vorher: abdruck() of the project when it was checked."""
    q = quelle(u['guid'])
    vorher = vorher or abdruck(q)
    neu = PUBLISH / ('%s_%s_Waechter_%s' % (q.name, u['version'], D.datetime.now().strftime('%Y%m%d_%H%M%S')))
    wer, teile = '%s %s' % (u['name'], u['version']), DATEN / '_upload'
    links, p, oben, gepackt, gesagt, gestoppt, t0 = [], None, None, False, False, '', time.time()

    def mein_log():
        for f in LOGS.glob('logs_*/console.log'):
            try:
                if f.stat().st_ctime >= t0 - 3 and neu.name in (t := f.read_text(encoding='utf-8', errors='replace')):
                    return t
            except OSError:                          # the Workbench clears old logs away while we look
                continue
        return ''

    def erlaubt():
        try:
            return darf()
        except Exception:
            return False
    try:
        shutil.rmtree(teile, ignore_errors=True)
        (teile / 'bilder').mkdir(parents=True)
        (teile / 'notiz.txt').write_text(u['notiz'] or 'Update', encoding='utf-8', newline='')
        v = vorschaubild(u)
        bild = teile / ('vorschau' + v.suffix)
        shutil.copy2(v, bild)
        for i, f in enumerate(u['galerie'] if 'galerie' in u else bilder(u['ordner'])[:u['bilder']]):
            shutil.copy2(f, teile / 'bilder' / ('shot%02d%s' % (i, Path(f).suffix)))
        a = '-gproj "%s" -publishAddon -publishAddonDir "%s" -publishAddonCacheDir "%s" -publishAddonVersion %s -publishAddonChangeNoteFile "%s" -publishAddonPreviewImage "%s"' % (q / 'addon.gproj', neu, CACHE / u['guid'], u['version'], teile / 'notiz.txt', bild)
        if any((teile / 'bilder').iterdir()):
            a += ' -publishAddonScreenshots "%s"' % (teile / 'bilder')
        links = gebrauchte_mods(q, teile / 'mods')
        if links:
            a = '-addonsDir "%s" ' % (teile / 'mods') + a
        neu.mkdir(parents=True)
        t0 = time.time()
        p = start(a)
        eigene.add(p)
        festbinden(p)
        melde('%s wird hochgeladen' % wer)
        while p.poll() is None:
            time.sleep(TAKT if gepackt else min(TAKT, .5))
            t = mein_log()
            if not oben and 'Project uploaded successfully' in t:
                oben = time.time()
                melde('%s ist oben, der Workshop verarbeitet' % wer)
            if not oben and not erlaubt():
                if 'Publishing project to Workshop' not in t:
                    gestoppt = '%s gestoppt, es wurde nichts hochgeladen' % wer
                elif not gesagt:
                    gesagt = True
                    melde('%s lädt schon hoch, dieser Push wird noch fertig' % wer)
            if not oben and not gepackt and 'Bundle successfully saved into' in t:
                gepackt = True                       # what was checked must be what was packed
                if abdruck(q) != vorher:
                    gestoppt = '%s gestoppt, im Projekt wurde während des Packens gespeichert' % wer
            if gestoppt or (oben and time.time() - oben > NACHLAUF * 60) or (not oben and time.time() - t0 > AUFGEBEN * 60):
                break
    finally:
        if p:
            if p.poll() is None:
                p.kill()
            p.wait()
            eigene.discard(p)
        for x in links:
            os.rmdir(x)                              # takes the link away, never what it points to
        shutil.rmtree(teile, ignore_errors=True)
        try:
            neu.rmdir()                              # only when nothing was written into it
        except OSError:
            pass
    oben = oben or 'Project uploaded successfully' in mein_log()       # it may have ended between two looks
    if gestoppt and not oben:
        shutil.rmtree(neu, ignore_errors=True)
        melde(gestoppt, True)
        return None
    return bool(oben)


# ---------- one round ----------
def versuche():
    """Counted pushes per version. The old version counts in its own file."""
    zahl = laden('versuche.json', {})
    for k, v in laden('versuche.json', {}, ALTE_FASSUNG).items():
        zahl.setdefault(k, dict(n=0, grund=''))
        zahl[k]['n'] = max(zahl[k]['n'], v.get('n', 0))
    return zahl


def auftrag_weg(guid):
    """Takes an order out together with the pictures copied for it. Returns what it was."""
    with schreiben:
        a = laden('auftraege.json', {})
        x = a.pop(guid, None)
        if x:
            sichern('auftraege.json', a)
            shutil.rmtree(DATEN / 'auftrag' / guid, ignore_errors=True)
    return x


def naechste(live, ups):
    """Version to suggest: the aborted one when nothing newer exists, otherwise one step up."""
    hoch = max([live['version'] if live else '', *(u['version'] for u in ups if not u.get('abbruch'))], key=vt)
    halb = max([u['version'] for u in ups if u.get('abbruch')], key=vt, default='')
    if vt(halb) > vt(hoch):
        return halb
    v = list(vt(hoch)) + [0, 0]
    return '%d.%d.%d' % (v[0], v[1], v[2] + 1)


def vorlage(guid, name, version, notiz, ups):
    """Everything hochladen() needs for a new version: the pictures come from the newest push that has the whole gallery.
    More than the page shows only counts while that push is not live yet, in older ones those are pictures somebody took out since."""
    orte = [Path(u['ordner']) for u in sorted(ups, key=lambda u: u['zeit'], reverse=True)] + [CACHE / guid]
    k = laden('karten.json', {}).get(guid, {})
    soll, neuer = k.get('bilder', 0), {Path(u['ordner']) for u in ups if vt(u['version']) > vt(k.get('version'))}
    voll = [(x, len(bilder(x))) for x in orte if x.is_dir() and len(bilder(x)) >= soll]
    o = next((x for x, n in voll if n == soll or x in neuer), voll[0][0] if voll else orte[-1])
    return dict(neu=True, guid=guid, name=name, version=version, notiz=notiz, ordner=str(o), bilder=len(bilder(o)), hash={}, braucht=braucht(quelle(guid)) if quelle(guid) else [])


# ---------- push window: everything the publish window of the Workbench offers ----------
GRENZEN = dict(name=30, kurz=1024, lang=5000, notiz=30000)
BILD_MB = 2


def push_daten(guid):
    """Everything the push window shows. None for what can never be pushed from here. 'hindernis' rules out every push,
    'fenster' only the one without the publish window."""
    k, q = laden('karten.json', {}).get(guid) or {}, quelle(guid)
    if k.get('version') and not k.get('mein') or not q and not k.get('version'):
        return None
    titel = next((n for _, g, n in projekte() if g == guid), '')
    r = dict(guid=guid, name=k.get('name') or titel, live=k.get('version', ''), hoch='', nie=not k.get('version'), hindernis=sperre(guid), fenster='', neu=None)
    if r['hindernis']:
        return r
    try:
        a = frisch(guid)
    except Exception as e:
        return {**r, 'hindernis': 'der Workshop antwortet nicht (%s)' % str(e)[:60]}
    if a and a['author']['id'] != AUTOR['id']:
        return None
    if not a and r['live']:
        return {**r, 'hindernis': 'live war schon %s, der Workshop zeigt das gerade nicht' % r['live']}
    ups = [u for u in uploads() if u['guid'] == guid]
    if a and a.get('currentVersionNumber'):
        k = karte(a)
        nur = lambda x: [y['url'] for y in x or [] if str(y.get('url')).startswith(BILDER)]
        v = naechste(k, ups)
        n = ungepusht(guid, k, ups)
        r.update(name=k['name'], live=k['version'], hoch=max([k['version'], *(u['version'] for u in ups if not u.get('abbruch'))], key=vt), nie=False, version=v, texte=texte(a), bild=(nur(a.get('previews')) + [''])[0], galerie=nur(a.get('screenshots')), fenster=hindernis(vorlage(guid, k['name'], v, '', ups), True),
                 neu=dict(art=n['art'], basis=n['basis'], anzahl=len(n['dateien'])))
    else:
        r.update(nie=True, version=max([u['version'] for u in ups] + ['1.0.0'], key=vt), texte=texte(dict(name=titel, license=formular.LIZENZEN[3] if (q / 'license.txt').is_file() else '')), bild=str(q / 'thumbnail.png') if (q / 'thumbnail.png').is_file() else '', galerie=[])
    for u in reversed(ups):                          # texts and pictures of a push that is not live yet are newer than the page
        m = manifest_texte(u['ordner']) if vt(u['version']) > vt(r['live']) else None
        if m:
            if r['nie'] or anders(r['texte'], m) or len(bilder(u['ordner'])) > len(r['galerie']):
                r['vorschlag'] = dict(texte={**r['texte'], **m}, bild=str(vorschaubild(u) or ''), galerie=[str(x) for x in bilder(u['ordner'])])
            break
    return {**r, 'lizenztext': (q / 'license.txt').is_file()}


def geaendert(d, w):
    """(names of the page texts that change, do the pictures change)"""
    return anders(d['texte'], w), (w['vorschau'], w['galerie']) != (d['bild'], d['galerie'])


def braucht_fenster(d, w):
    """The command line of the Workbench only takes version, change note and pictures."""
    return bool(d['nie'] or d['fenster'] or geaendert(d, w)[0] or d['galerie'] and not w['galerie'])


def einwand(d, w):
    """What is wrong with the values of the push window, '' when they can go out."""
    (neu, bilder_neu), fenster = geaendert(d, w), braucht_fenster(d, w)
    lang = {k: len(w[k]) + w[k].count('\n') for k in GRENZEN}        # Windows line ends count twice
    if not re.fullmatch(r'\d{1,4}\.\d{1,4}\.\d{1,4}', w['version']):
        return 'Die Version braucht die Form 1.2.3.'
    if vt(w['version']) <= vt(d['hoch']):
        return 'Die Version muss höher sein als %s.' % d['hoch']
    if not d['nie'] and not neu and not bilder_neu and d['neu']['art'] == 'gleich' and not (fenster and vt(d['neu']['basis']) > vt(d['live'])):      # a lost push may go out again through the window
        return 'Es gibt nichts Neues zu pushen, das Projekt ist gleich mit %s.' % d['neu']['basis']
    for k, n in dict(name='Der Name', kurz='Der Kurztext', lang='Die Beschreibung', notiz='Der Änderungstext').items():
        if (d['nie'] or SEITE_FELDER.get(k) in neu or k == 'notiz') and lang[k] > GRENZEN[k]:
            return '%s ist zu lang: %d von höchstens %d Zeichen.' % (n, lang[k], GRENZEN[k])
    leer = [n for k, n in SEITE_FELDER.items() if not w[k] and ((d['nie'] or neu) and k in ('name', 'kategorien') or d['nie'] and k in ('kurz', 'lang'))] + ['Vorschaubild'] * bool((fenster or bilder_neu) and not w['vorschau'])
    if leer:
        return 'Es fehlt noch: %s.' % ', '.join(leer)
    if d['nie'] or neu:
        if w['lizenz'] not in formular.LIZENZEN or w['sichtbar'] not in formular.SICHTBAR or not set(w['kategorien']) <= set(formular.KATEGORIEN):
            return 'Diese Auswahl kennt die Workbench nicht.'
    if fenster and w['lizenz'] == 'Custom license' and not d['lizenztext']:
        return 'Für „Custom license“ muss der Lizenztext als license.txt im Projektordner liegen.'
    for b in [w['vorschau']] * bool(w['vorschau']) + w['galerie']:
        if not b.startswith(BILDER):
            f = Path(b)
            if not f.is_file() or f.suffix.lower() not in ('.png', '.jpg', '.jpeg'):
                return 'Das Bild %s ist nicht lesbar, es gehen nur PNG und JPG.' % f.name
            if f.stat().st_size > BILD_MB * 1024 * 1024:
                return 'Das Bild %s ist größer als %d MB.' % (f.name, BILD_MB)
    return ''


def bilder_bereit(d, w, ordner):
    """Copies preview and gallery into a folder of our own, pictures that only exist on the page are fetched from there.
    Returns (preview, [gallery])."""
    shutil.rmtree(ordner, ignore_errors=True)
    ordner.mkdir(parents=True)
    alles = [w['vorschau']] + w['galerie']
    if d['texte'] and not d['nie'] and not geaendert(d, w)[1]:       # unchanged: the originals of the last push are better than what the page made of them
        u = vorlage(d['guid'], d['name'], w['version'], '', [u for u in uploads() if u['guid'] == d['guid']])
        v, g = vorschaubild(u), bilder(u['ordner'])
        if v and len(g) == len(d['galerie']):
            alles = [str(v)] + [str(x) for x in g]
    r = []
    for i, b in enumerate(alles):
        ziel = ordner / (('bild%02d' % i) + Path(b).suffix.lower())
        if b.startswith(BILDER):
            ziel.write_bytes(urllib.request.urlopen(urllib.request.Request(b, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
        else:
            shutil.copy2(b, ziel)
        r.append(str(ziel))
    return r[0], r[1:]


def fenster_start(args):
    """The Workbench with its windows. It belongs to the person in front of it and stays open when this program closes."""
    return subprocess.Popen('"%s" -wbModule=ResourceManager -run %s' % (WB, args), cwd=SPIEL, creationflags=0x00000200)


def im_fenster(d, w, melde):
    """Opens the publish window of the Workbench with everything filled in, Publish is pressed by hand.
    Returns (process, names of the values that did not arrive)."""
    if workbench_offen():
        raise formular.Fehler('die Workbench ist schon offen, schließ sie bitte zuerst')
    if grund := sperre(d['guid']):                   # the form may have been open for a while
        raise formular.Fehler(grund)
    teile, q, wer = DATEN / '_fenster', quelle(d['guid']), '%s %s' % (w['name'], w['version'])
    fenster_weg()
    vorschau, galerie = bilder_bereit(d, w, teile)
    neu = geaendert(d, w)[0]
    werte = {k: w[k] for k, n in SEITE_FELDER.items() if d['nie'] or n in neu}
    werte.update(version=w['version'], vorschau=vorschau, bilder='\n'.join(galerie))
    if not d['nie']:
        werte['notiz'] = w['notiz'] or 'Update'
    a = '-gproj "%s"' % (q / 'addon.gproj')
    if gebrauchte_mods(q, teile / 'mods'):
        a = '-addonsDir "%s" ' % (teile / 'mods') + a
    melde('%s: die Workbench geht auf' % wer)
    p = fenster_start(a)
    h = formular.oeffne(p.pid, lambda: p.poll() is None)
    melde('%s: das Publish-Fenster wird ausgefüllt' % wer)
    nicht = formular.fuelle(p.pid, h, werte)
    formular.nach_vorn(h)
    namen = {**SEITE_FELDER, 'version': 'Version', 'vorschau': 'Vorschaubild', 'bilder': 'Galerie', 'notiz': 'Änderungstext'}
    return p, [namen[k] for k in nicht]


def fenster_weg():
    """Clears away what im_fenster() laid out. The links go first: only the link is removed, never what it points to."""
    for x in (DATEN / '_fenster' / 'mods').glob('*'):
        os.rmdir(x)
    shutil.rmtree(DATEN / '_fenster', ignore_errors=True)


def fenster_log(guid, ab):
    """How many uploads the Workbench opened by im_fenster() since then has finished. Other Workbenches may run next to it."""
    q = quelle(guid)
    meins = re.compile(r'CLI Params: .*-run\b.*' + re.escape(str(q / 'addon.gproj')) if q else '$^')
    for f in LOGS.glob('logs_*/console.log'):
        try:
            if f.stat().st_ctime >= ab - 3 and meins.search(t := f.read_text(encoding='utf-8', errors='replace')):
                return t.count('Project uploaded successfully')
        except OSError:
            continue
    return 0


class Waechter:
    def __init__(self, melde=lambda t, wichtig=False: None):
        self.melde, self.an, self.welt, self.welt_zeit = melde, False, [], 0
        self.art, self.fenster = {}, False           # fenster: the publish window is being filled in

    def workshop(self, ups):
        """Brings karten.json up to date: every mod of AUTOR, and who owns the other projects on this computer."""
        k = laden('karten.json', {})
        reihen = autor_mods()
        offen = {u['guid'] for u in ups if vt(u['version']) > vt(k.get(u['guid'], {}).get('version')) and not u.get('abbruch')}
        alt, stunde = (jetzt() - D.timedelta(hours=24)).isoformat(), (jetzt() - D.timedelta(minutes=AUFFRISCHEN)).isoformat()
        holen = {g for g, x in reihen.items() if 'info' not in k.get(g, {}) or (k[g]['version'], k[g]['geaendert']) != (x['currentVersionNumber'], x['updatedAt'])}
        holen |= offen | {g for g in {*k, *(g for _, g, _ in projekte())} if g not in reihen and (k.get(g, {}).get('mein') or k.get(g, {}).get('gelesen', '') < alt)}
        holen |= {g for g, x in k.items() if x.get('mein') and x.get('gelesen', '') < stunde}      # downloads and ratings go on without a new version
        neu = {}
        with ThreadPoolExecutor(4) as ex:
            for g, a in zip(holen, ex.map(frisch, holen)):
                neu[g] = karte(a) if a else dict(name='', version='', versionen=[], autor='', mein=False, bilder=0, ghillie=False, geaendert='', gelesen=jetzt().isoformat())
        for g, x in neu.items():
            v = k.get(g, {})
            if v.get('mein') and v['version'] and (not x['version'] or x['mein'] and vt(x['version']) < vt(v['version'])):
                neu[g] = {**v, 'weg': True}          # was live already: keep what is known, show it, push nothing
                continue
            if v.get('version') and not v['mein'] and not x['version']:
                neu[g] = {**v, 'gelesen': x['gelesen']}      # a foreign mod stays foreign, also when its page is gone
                continue
            if x['mein'] and v.get('mein') and vt(x['version']) > vt(v['version']) or x['mein'] and g in k and not v.get('version') and x['version']:
                n = sum(u['guid'] == g and u['version'] == x['version'] and not u.get('abbruch') for u in ups)
                self.melde('%s %s ist jetzt live%s' % (x['name'], x['version'], ', Auftrag erledigt nach %d %s' % (n, 'Push' if n == 1 else 'Pushes') if n else ''), True)
        k.update(neu)
        sichern('karten.json', k)
        anders_da = [x['autor'] for x in neu.values() if x['mein'] and x['autor'] and x['autor'] != AUTOR['name']]
        if anders_da:                                # renamed in the Workshop, or typed in wrongly: the account is the same
            autor_setzen(AUTOR['id'], anders_da[0])
        return k

    def liste(self, k, ups):
        """mods.json with every mod of AUTOR added. Entries switched off by hand stay off."""
        with schreiben:
            m = list({x['guid']: dict(name='', nachschub=False) | x for x in reversed(laden('mods.json', [])) if isinstance(x, dict) and x.get('guid')}.values())[::-1]
            da = {x['guid'] for x in m}              # every mod once, whoever edited the file
            neu = [dict(name=x['name'], guid=g, nachschub=x['ghillie'] or not AUTOR['vorrang']) for g, x in k.items() if x['mein'] and g not in da]
            m += neu
            if neu:
                self.melde('%s von %s neu in der Liste: %s' % ('1 Mod' if len(neu) == 1 else '%d Mods' % len(neu), AUTOR['name'], ', '.join(x['name'] for x in neu)))
            for u in ups:                            # a first version has no page yet, the proven own push is enough to watch it
                if u['guid'] not in {x['guid'] for x in m} and not u.get('abbruch') and not k.get(u['guid'], {}).get('version'):
                    m.append(dict(name=u['name'] or u['guid'], guid=u['guid'], nachschub=vorn(u['name']) or not AUTOR['vorrang']))
            for x in m:
                x['name'] = k.get(x['guid'], {}).get('name') or x['name']
            sichern('mods.json', m)
        return m

    def runde(self):
        """Overview of all watched mods: list of rows, ghillie mods first. Raises when the Workshop cannot be read."""
        ups = uploads()
        k = self.workshop(ups)
        if belegen(k, ups):
            self.melde('Konto bestätigt: %s' % AUTOR['name'])
        nah = lambda a, b, sek: abs((zeit(a) - zeit(b)).total_seconds()) < sek
        mehr = False
        for u in ups:                                # the page remembers when the last upload arrived: proof without a log
            x = k.get(u['guid'], {})
            g, v = x.get('geaendert'), x.get('versionen') or []
            if not u['sicher'] and not u.get('abbruch') and g and nah(g, u['zeit'], 600) and not any(nah(g, y[n], 60) for y in v for n in ('gepusht', 'live')):
                u['sicher'] = mehr = True
            if not u['version'] and (y := next((y for y in v if nah(y['gepusht'], u['zeit'], 600)), None)):
                u['version'] = y['version']          # a push without a folder shows its number once it is live
                mehr = True
        if mehr:
            with schreiben:
                a = laden('uploads.json', {})
                neu = {(u['ordner'], u['zeit']): u for u in ups}
                a = {n: neu.get((u['ordner'], u['zeit']), u) for n, u in a.items()}
                sichern('uploads.json', a)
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
                 'ghillie': bool(x.get('ghillie') or vorn(m['name'])), 'neu': ungepusht(m['guid'], live, eigen), 'abbruch': None}
            halb = [u for u in eigen if u.get('abbruch') and vt(u['version']) > vt(x.get('version'))]
            if halb and not any(not u.get('abbruch') and u['zeit'] > halb[-1]['zeit'] for u in eigen):
                s['abbruch'] = halb[-1]
                if s['art'] == 'ruhig':
                    s.update(art='abgebrochen', hoch=halb[-1]['version'], zeit=None, text=halb[-1]['abbruch'])
            if x.get('weg'):
                s.update(art='unklar', text='live war schon %s, der Workshop zeigt das gerade nicht' % x['version'])
            elif not live and s['art'] == 'verloren':
                s['grund'] = ERSTE
            elif not live and s['art'] == 'ruhig':
                s.update(art='unklar', text='keine Workshop-Seite und kein Push gefunden')
            a = auftraege.get(m['guid'])
            hoeher = [u for u in eigen if a and not u.get('abbruch') and vt(u['version']) > vt(a['version']) and zeit(u['zeit']) > zeit(a['zeit'])]
            if hoeher:                               # went out through the publish window meanwhile: an older number must not follow
                self.melde('%s: %s ist schon gepusht, Auftrag %s beendet' % (m['name'], hoeher[-1]['version'], a['version']), True)
            if a and (hoeher or vt(x.get('version')) >= vt(a['version'])):
                auftrag_weg(m['guid'])
                a = None
            s['auftrag'] = a
            if s['art'] == 'verloren' and self.art.get(m['guid'], 'verloren') != 'verloren':
                self.melde('%s %s ging verloren' % (m['name'], s['hoch']), True)
            self.art[m['guid']] = s['art']
            r.append(s)
        return sorted(r, key=lambda s: (not s['ghillie'], s['name'].lower()))

    def beauftragen(self, guid, version, notiz, bilder=None):
        """New version, to be pushed until it is live. Returns what speaks against it, '' when the order stands.
        bilder: (preview, [gallery]) when they change, as copies of our own."""
        k, ups = laden('karten.json', {}).get(guid, {}), [u for u in uploads() if u['guid'] == guid]
        if not k.get('mein'):
            return 'Diese Mod gehört nicht %s.' % AUTOR['name'] if k.get('version') else 'Geht noch nicht: %s.' % ERSTE
        if not re.fullmatch(r'\d{1,4}\.\d{1,4}\.\d{1,4}', version):
            return 'Die Version braucht die Form 1.2.3.'
        hoch = max([k['version'], *(u['version'] for u in ups if not u.get('abbruch'))], key=vt)
        if vt(version) <= vt(hoch):
            return 'Die Version muss höher sein als %s.' % hoch
        n = ungepusht(guid, k, ups)
        if n['art'] == 'gleich' and not bilder:
            return 'Es gibt nichts Neues zu pushen, das Projekt ist gleich mit %s.' % n['basis']
        dazu = dict(vorschau=bilder[0], galerie=bilder[1]) if bilder else {}
        grund = hindernis({**vorlage(guid, k['name'], version, notiz, ups), **dazu}, True)
        if grund:
            return 'Geht gerade nicht: %s.' % grund
        with schreiben:
            a = laden('auftraege.json', {})
            a[guid] = dict(version=version, notiz=notiz.strip() or 'Update', zeit=jetzt().isoformat(), **dazu)
            sichern('auftraege.json', a)
        self.melde('Auftrag: %s %s pushen, bis es live ist' % (k['name'], version))
        return ''

    def darf(self, guid, version, neu):
        """Read again right before and during a push: switch, 'push until live' and orders can change while a round is running."""
        m = next((x for x in laden('mods.json', []) if x.get('guid') == guid), {})
        a = laden('auftraege.json', {}).get(guid)
        return bool(self.an and not m.get('aus') and (a and a['version'] == version or not neu and m.get('nachschub')))

    def nachschub(self, zeilen):
        """At most one push per round. Every doubt ends in a message instead of a push."""
        zahl = versuche()
        for s in zeilen:
            a = s.get('auftrag')
            ups = s.get('uploads', [])
            neu = bool(a) and not any(u['version'] == a['version'] and not u.get('abbruch') for u in ups)
            if not self.an or not (neu or s['art'] == 'verloren' and (s.get('nachschub') or a)):
                continue
            if neu and s['neu']['art'] == 'gleich' and 'galerie' not in a:  # the change was taken back or went out another way
                auftrag_weg(s['guid'])
                s['auftrag'] = None
                self.melde('%s: nichts Neues mehr zu pushen, Auftrag %s beendet' % (s['name'], a['version']), True)
                continue
            u = {**vorlage(s['guid'], s['name'], a['version'], a['notiz'], ups), **{k: a[k] for k in ('vorschau', 'galerie') if k in a}} if neu else s['ziel']
            z = zahl.setdefault(s['guid'] + ' ' + u['version'], dict(n=0, grund=''))
            naechster = zeit(z['letzter']) + D.timedelta(minutes=PAUSE) if z.get('letzter') else jetzt()
            q = quelle(s['guid'])
            vorher = abdruck(q) if q else None       # taken before the check, so the pack can be held against it
            wartet = [x['name'] for x in zeilen if x['guid'] in u['braucht'] and x['art'] not in ('ruhig', 'abgebrochen')]
            try:
                wartet = wartet or [d for d in u['braucht'] if d != BASIS and not frisch(d)]
                grund = 'nächster Versuch um %s' % lokal(naechster) if naechster > jetzt() else 'wartet auf ' + ', '.join(wartet) if wartet else 'wartet, bis die Workbench zu ist' if self.fenster or workbench_offen() else hindernis(u, neu) or fremd(u)
                if not grund and (not self.an or self.fenster or workbench_offen() or any(x['zeit'] > max((y['zeit'] for y in ups), default='') for x in uploads() if x['guid'] == s['guid'])):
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
            if not self.darf(s['guid'], u['version'], neu):
                continue
            davor = dict(z)
            z.update(n=z['n'] + 1, grund='', letzter=jetzt().isoformat())
            sichern('versuche.json', zahl)           # written before the push, so a crash can never cause a loop
            ok = hochladen(u, self.melde, lambda: self.darf(s['guid'], u['version'], neu), vorher)
            if ok is None:                           # does not count, but a project somebody is working on gets its pause
                z.pop('letzter')
                z.update(davor, **(dict(letzter=jetzt().isoformat()) if self.darf(s['guid'], u['version'], neu) else {}))
                sichern('versuche.json', zahl)
                return True
            self.melde('%s %s %s (Push %d)' % (s['name'], u['version'], 'ist gepusht, warte bis es live ist' if ok else 'ließ sich nicht pushen, neuer Versuch in %d Minuten' % PAUSE, z['n']), True)
            return True
        return False

    def tempo_daten(self):
        """Numbers for the time scale: usual duration, loss limit, last release. The upper third is mostly later page edits, so it is left out."""
        d = stunden(self.welt)
        r = dict(grenze=round(grenze(self.welt), 2), median=None, von=None, bis=None, letzte=None, anzahl=len(d))
        if d:
            bis = min(d[len(d) * 2 // 3], grenze(self.welt))
            r.update(median=round(statistics.median(d), 2), von=round(d[len(d) // 10], 2), bis=round(bis, 2), letzte=lokal(max(b for a, b in self.welt if (b - a).total_seconds() / 3600 <= bis)))
        return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    uebernehmen()
    autor_laden()
    if sys.argv[1:] == ['--liste'] and AUTOR['id']:
        w = Waechter(lambda t, wichtig=False: print('!', t))
        for s in w.runde():
            l, n = s['live'], s['neu']
            v = next((v for v in l['versionen'] if v['version'] == l['version']), None) if l else None
            print('%-31s live %-8s %-13s %-11s %-8s %-13s %-52s nicht gepusht: %s' % (s['name'], l['version'] if l else '-', lokal(zeit(v['live'])) if v else '', s['art'], s['hoch'], lokal(s['zeit']) if s['zeit'] else '', s['text'],
                  n['art'] + (' (%d gegen %s)' % (len(n['dateien']), n['basis']) if n['dateien'] else '')))
        print(w.tempo_daten())
    else:
        print(__doc__)
