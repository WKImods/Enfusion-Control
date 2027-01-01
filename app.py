"""Enfusion Control: the window. All decisions are made in kern.py, all drawing happens in web/."""
import ctypes, datetime as D, json, os, queue, re, sys, threading, time, webbrowser
from ctypes import wintypes
from pathlib import Path
import kern as K

NAME = 'Enfusion Control'
SPERRE = 'WorkshopWaechter'         # same lock as the old version: only one of the two can run
RUNDE = 300                         # seconds between two rounds
FRAGE = dict(de='Gerade läuft ein Push. Beim Schließen wird er abgebrochen.\n\nTrotzdem schließen?', en='A push is running. Closing the window aborts it.\n\nClose anyway?')
ALTE = dict(de='Der alte Workshop-Wächter läuft noch. Schließ sein Fenster, dann startet %s.\n\nSo laden nie zwei Programme dieselbe Mod hoch.', en='The old Workshop-Wächter is still running. Close its window, then %s can start.\n\nThis way two programs never upload the same mod.')
WEB = Path(getattr(sys, '_MEIPASS', Path(__file__).parent)) / 'web'
u32, k32 = ctypes.WinDLL('user32', use_last_error=True), ctypes.WinDLL('kernel32', use_last_error=True)
u32.FindWindowW.restype = wintypes.HWND
u32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
u32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
u32.SetForegroundWindow.argtypes = u32.IsIconic.argtypes = [wintypes.HWND]
k32.CreateMutexW.restype = wintypes.HANDLE


class FLASHWINFO(ctypes.Structure):
    _fields_ = [('cbSize', wintypes.UINT), ('hwnd', wintypes.HWND), ('dwFlags', wintypes.DWORD), ('uCount', wintypes.UINT), ('dwTimeout', wintypes.DWORD)]


def aufmerksam():
    """Sound and a flashing taskbar button. The window never jumps in front of a game."""
    u32.MessageBeep(0x40)
    h = u32.FindWindowW(None, NAME)
    if h:
        u32.FlashWindowEx(ctypes.byref(FLASHWINFO(ctypes.sizeof(FLASHWINFO), h, 0x2 | 0xC, 0, 0)))     # until it is opened


def gewaehlt():
    try:
        s = K.laden('einstellungen.json', {}).get('sprache')
    except K.Kaputt:
        s = ''
    return s if s in FRAGE else 'de'


def iso(t):
    return t.astimezone().isoformat() if t else None


class Api:
    """Everything web/app.js can call. Names with _ are not visible there."""

    def __init__(self):
        self._w = K.Waechter(self._melde)
        self._jobs, self._schloss = queue.Queue(), threading.RLock()
        self._seq, self._zeilen, self._log, self._tempo = 1, [], [], None
        self._sprache = gewaehlt()
        self._taetig, self._laedt, self._geprueft, self._fehler, self._nie = '', False, None, '', 0

    # ----- worker -----
    def _neu(self, **werte):
        with self._schloss:
            for k, v in werte.items():
                setattr(self, '_' + k, v)
            self._seq += 1

    def _melde(self, text, wichtig=False):
        K.protokoll(text)
        with self._schloss:
            self._log = (self._log + [dict(zeit=D.datetime.now().strftime('%d.%m. %H:%M'), text=text, wichtig=bool(wichtig))])[-300:]
            if self._laedt:
                self._taetig = text
            self._seq += 1
        if wichtig:
            aufmerksam()

    def _aktuell(self, zeilen):
        """A click during a round has changed the files, not the rows of that round. The files are right."""
        m, a = {x['guid']: x for x in K.laden('mods.json', []) if x.get('guid')}, K.laden('auftraege.json', {})
        return [{**s, 'nachschub': m.get(s['guid'], s).get('nachschub'), 'auftrag': a.get(s['guid'])} for s in zeilen if not m.get(s['guid'], {}).get('aus')]

    def _zeile(self, s):
        """One row as plain data for the window."""
        live, a, neu, halb = s['live'], s['auftrag'], s['neu'], s['abbruch']
        v = next((x for x in live['versionen'] if x['version'] == live['version']), None) if live else None
        war = {x['version'] for x in live['versionen']} if live else set()
        pub = live['version'] if live else ''

        def lage(u):
            return 'Version unbekannt' if not u['version'] else 'abgebrochen' if u.get('abbruch') else 'live' if u['version'] == pub else 'war live' if u['version'] in war else 'noch nicht live' if K.vt(u['version']) > K.vt(pub) else 'kam nie live'
        ziel = a['version'] if a else s['hoch']
        return dict(guid=s['guid'], name=s['name'], ghillie=s['ghillie'], live=dict(version=pub, seit=iso(K.zeit(v['live'])) if v else None, gepusht=iso(K.zeit(v['gepusht'])) if v else None) if live else None,
                    hoch=s['hoch'], zeit=iso(s['zeit']), art=s['art'], text=s['text'], grund=s.get('grund', ''), nachschub=bool(s.get('nachschub')),
                    auftrag=dict(version=a['version'], zeit=iso(K.zeit(a['zeit'])), gepusht=any(u['version'] == a['version'] and not u.get('abbruch') for u in s['uploads'])) if a else None,
                    pushes=sum(u['version'] == ziel and not u.get('abbruch') for u in s['uploads']),
                    neu=dict(art=neu['art'], basis=neu['basis'], anzahl=len(neu['dateien']), dateien=neu['dateien'][:60]),
                    abbruch=dict(version=halb['version'], zeit=iso(K.zeit(halb['zeit'])), warum=halb['abbruch']) if halb else None,
                    uploads=[dict(version=u['version'] or '?', zeit=iso(K.zeit(u['zeit'])), notiz=u['notiz'], belegt=bool(u['sicher'] or u.get('abbruch')), lage=lage(u), da=Path(u['ordner']).is_dir()) for u in reversed(s['uploads'])])

    def _zeigen(self, zeilen):
        zeilen = self._aktuell(zeilen)
        self._neu(zeilen=[self._zeile(s) for s in zeilen], tempo=self._w.tempo_daten(), geprueft=D.datetime.now().strftime('%H:%M'), fehler='', nie=sum(x['art'] == 'nie' and x['guid'] not in {s['guid'] for s in zeilen} for x in self._lokale()))

    def _runde(self):
        self._neu(taetig='Lese den Workshop')
        try:
            z = self._w.runde()
        except K.Kaputt as e:
            self._neu(fehler=str(e))
            raise
        except Exception as e:                       # old rows stay on screen, but marked as old, and nothing is pushed
            self._neu(fehler='Der Workshop ist gerade nicht lesbar (%s). Nächster Versuch in %d Minuten.' % (str(e)[:80], RUNDE // 60))
            raise
        self._zeigen(z)
        if self._w.an:
            self._neu(laedt=True)
            try:
                if self._w.nachschub(z):
                    z = self._w.runde()
                    self._jobs.put('runde')          # the next waiting job does not have to wait five minutes
            finally:
                self._neu(laedt=False)
            self._zeigen(z)

    def _arbeiten(self):
        while True:
            try:
                self._jobs.get(timeout=.01)
            except queue.Empty:
                pass
            while not self._jobs.empty():            # several clicks are one round
                self._jobs.get()
            try:
                self._runde()
            except Exception as e:
                self._melde('Fehler in dieser Runde: %s' % (str(e) or repr(e)))
            self._neu(taetig='')
            try:
                self._jobs.put(self._jobs.get(timeout=RUNDE))
            except queue.Empty:
                pass

    def _lokale(self):
        """Projects on this computer that are not in the Workshop under AUTOR."""
        k, r = K.laden('karten.json', {}), {}
        for o, g, n in K.projekte():
            x = k.get(g)
            if x and not x['mein']:
                r[g] = dict(guid=g, name=n, ordner=o.name, art='fremd' if x['version'] else 'nie', autor=x['autor'])
        return sorted(r.values(), key=lambda x: (x['art'] != 'nie', x['name'].lower()))

    # ----- called from the page -----
    def stand(self, seq=0):
        with self._schloss:
            if seq == self._seq:
                return None
            return dict(seq=self._seq, an=self._w.an, taetig=self._taetig, laedt=self._laedt, geprueft=self._geprueft, tempo=self._tempo, zeilen=self._zeilen, log=self._log, fehler=self._fehler, nie=self._nie, autor=K.AUTOR['name'], sprache=self._sprache)

    def sprache(self, wahl):
        if wahl in ('de', 'en'):
            K.sichern('einstellungen.json', dict(sprache=wahl))
            self._neu(sprache=wahl)

    def schalten(self, an):
        if bool(an) != self._w.an:
            self._w.an = bool(an)
            self._melde('Wächter eingeschaltet' if an else 'Wächter ausgeschaltet' if K.eigene else 'Wächter ausgeschaltet, nur noch Anzeige')
            self._jobs.put('runde')

    def pruefen(self):
        self._w.welt_zeit = 0
        self._jobs.put('runde')

    def einstellen(self, guid, feld, wert):
        """feld: nachschub (may be pushed again) or aus (not watched)"""
        if feld not in ('nachschub', 'aus'):
            return
        with K.schreiben:
            K.sichern('mods.json', [{**x, feld: bool(wert)} if x['guid'] == guid else x for x in K.laden('mods.json', [])])
        with self._schloss:
            for s in self._zeilen:
                if s['guid'] == guid:
                    s[feld] = bool(wert)
            self._seq += 1
        if feld == 'aus':
            self._jobs.put('runde')

    def mods(self):
        k, lokal = K.laden('karten.json', {}), {g: o.name for o, g, _ in K.projekte()}
        da = [dict(guid=x['guid'], name=x['name'], version=k.get(x['guid'], {}).get('version', ''), ordner=lokal.get(x['guid'], ''), nachschub=bool(x.get('nachschub')), aus=bool(x.get('aus')), ghillie=bool(k.get(x['guid'], {}).get('ghillie')) or 'ghillie' in x['name'].lower())
              for x in K.laden('mods.json', []) if k.get(x['guid'], {}).get('mein') or not k.get(x['guid'], {}).get('version')]
        kennt = {x['guid'] for x in da}
        return dict(da=sorted(da, key=lambda x: (not x['ghillie'], x['name'].lower())), lokal=[x for x in self._lokale() if x['guid'] not in kennt])

    def push_daten(self, guid):
        """What the push window shows before an order is placed."""
        k, ups = K.laden('karten.json', {}).get(guid), [u for u in K.uploads() if u['guid'] == guid]
        if not k or not k['mein']:
            return None
        v = K.naechste(k, ups)
        u = K.vorlage(guid, k['name'], v, '', ups)
        n = K.ungepusht(guid, k, ups)
        return dict(guid=guid, name=k['name'], live=k['version'], version=v, bilder=u['bilder'], hindernis=K.hindernis(u, True), neu=dict(art=n['art'], basis=n['basis'], anzahl=len(n['dateien'])), an=self._w.an)

    def beauftragen(self, guid, version, notiz):
        r = self._w.beauftragen(guid, str(version).strip(), str(notiz))
        if not r:
            self._jobs.put('runde')
        return r

    def abbestellen(self, guid):
        with K.schreiben:
            a = K.laden('auftraege.json', {})
            x = a.pop(guid, None)
            K.sichern('auftraege.json', a)
        if x:
            self._melde('Auftrag zurückgenommen: %s' % x['version'])
            self._jobs.put('runde')

    def seite(self, guid):
        if re.fullmatch('[0-9A-F]{16}', guid):
            webbrowser.open('%s/%s?t=%d' % (K.SEITE, guid, time.time()))     # past the page cache, see kern.frisch

    def ordner(self, guid, version):
        for u in reversed(K.uploads()):
            if u['guid'] == guid and u['version'] == version and Path(u['ordner']).is_dir():
                os.startfile(u['ordner'])
                return


def schon_offen():
    """Second double click: show the running window. Old version running: say so."""
    h = u32.FindWindowW(None, NAME)
    if h:
        u32.ShowWindow(h, 9 if u32.IsIconic(h) else 5)
        u32.SetForegroundWindow(h)
    else:
        u32.MessageBoxW(None, ALTE[gewaehlt()] % NAME, NAME, 0x40)


def main(nach_start=None, **fenster):
    import webview
    sperre = k32.CreateMutexW(None, False, SPERRE)
    if ctypes.get_last_error() == 183:
        return schon_offen()
    K.uebernehmen()
    api = Api()
    f = webview.create_window(NAME, str(WEB / 'index.html'), js_api=api, width=1220, height=800, min_size=(940, 600), background_color='#14170F', **fenster)

    def zu():
        """False keeps the window open."""
        if K.eigene and not f.create_confirmation_dialog(NAME, FRAGE[api._sprache]):
            return False
        api._w.an = False
        K.beenden()
    f.events.closing += zu

    def los():
        threading.Thread(target=api._arbeiten, daemon=True).start()
        if nach_start:
            nach_start(f, api)
    webview.start(los)
    del sperre


if __name__ == '__main__':
    main()
