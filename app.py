"""Enfusion Control: the window. All decisions are made in kern.py, all drawing happens in web/."""
import base64, ctypes, datetime as D, os, queue, re, sys, threading, time, webbrowser
from ctypes import wintypes
from pathlib import Path
import kern as K
import leiste as L

NAME, VERSION = 'Enfusion Control', '1.0.1'
SPERRE = os.environ.get('ENFUSION_CONTROL_SPERRE') or 'WorkshopWaechter'      # same lock as the old version: only one of the two can run. Another one only to try out a build
RUNDE = 300                         # seconds between two rounds
FRAGE = dict(de='Gerade läuft ein Push. Beim Schließen wird er abgebrochen.\n\nTrotzdem schließen?', en='A push is running. Closing the window aborts it.\n\nClose anyway?')
ALTE = dict(de='Der alte Workshop-Wächter läuft noch. Schließ sein Fenster, dann startet %s.\n\nSo laden nie zwei Programme dieselbe Mod hoch.', en='The old Workshop-Wächter is still running. Close its window, then %s can start.\n\nThis way two programs never upload the same mod.')
SORTIERUNG = ('ghillie', 'name', 'live', 'erstellt', 'downloads', 'bewertung', 'spieler', 'server', 'groesse')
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


def einstellungen():
    try:
        return K.laden('einstellungen.json', {})
    except K.Kaputt:                                 # nothing in there is worth stopping for
        return {}


def gewaehlt():
    s = einstellungen().get('sprache')
    return s if s in FRAGE else 'de' if k32.GetUserDefaultUILanguage() & 0x3FF == 7 else 'en'      # like Windows until somebody chooses


def iso(t):
    return t.astimezone().isoformat() if t else None


def merken(**x):
    with K.schreiben:
        K.sichern('einstellungen.json', {**einstellungen(), **x})


def anzeige(quelle):
    """What an <img> can show of a picture: the page has no access to files of this computer."""
    if not quelle or quelle.startswith(K.BILDER):
        return quelle
    f = Path(quelle)
    try:
        return 'data:image/%s;base64,%s' % ('png' if f.suffix.lower() == '.png' else 'jpeg', base64.b64encode(f.read_bytes()).decode()) if f.stat().st_size <= K.BILD_MB * 1024 * 1024 else ''
    except OSError:
        return ''


class Api:
    """Everything web/app.js can call. Names with _ are not visible there."""

    def __init__(self):
        self._w = K.Waechter(self._melde)
        self._jobs, self._schloss = queue.Queue(), threading.RLock()
        self._seq, self._zeilen, self._log, self._tempo = 1, [], [], None
        self._sprache, self._statistik = gewaehlt(), {}
        s = einstellungen().get('sortierung')
        self._wahl = s if isinstance(s, list) and len(s) == 2 and s[0] in SORTIERUNG else ['ghillie', False]
        self._konto, self._treffer, self._wechsel = '', [], None
        self._taetig, self._laedt, self._geprueft, self._fehler, self._nie = '', False, None, '', 0
        self._fenster = self._push = self._formular = None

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
        return dict(guid=s['guid'], name=s['name'], ghillie=s['ghillie'], info=live.get('info') if live else None, gelesen=live.get('gelesen') if live else None, live=dict(version=pub, seit=iso(K.zeit(v['live'])) if v else None, gepusht=iso(K.zeit(v['gepusht'])) if v else None) if live else None,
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
        if self._wechsel and self._formular:         # a publish window was opened in the meantime, its end starts the next round
            return
        if self._wechsel:                            # only ever between two rounds, so no round mixes two authors
            K.autor_setzen(self._wechsel['id'], self._wechsel['name'])
            self._w.art.clear()
            self._neu(wechsel=None, zeilen=[], tempo=None, statistik={}, geprueft=None, konto='', fehler='', nie=0)
            self._melde('Autor ist jetzt %s' % K.AUTOR['name'])
        if not K.AUTOR['id']:
            return
        self._neu(taetig='Lese den Workshop')
        try:
            z = self._w.runde()
        except K.Kaputt as e:
            self._neu(fehler=str(e))
            raise
        except Exception as e:                       # old rows stay on screen, but marked as old, and nothing is pushed
            self._neu(fehler='Der Workshop ist gerade nicht lesbar (%s). Nächster Versuch in %d Minuten.' % (str(e)[:80], RUNDE // 60))
            raise
        self._neu(konto=K.konto_grund())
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

    def _zaehlen(self):
        """Players and servers in the background, so a slow answer never holds up a round."""
        while True:
            try:
                g = [s['guid'] for s in self._zeilen if s['live']]
                if g:
                    self._neu(statistik=K.statistiken(g, lambda s: self._neu(statistik=s)))
            except Exception as e:
                K.protokoll('Statistik: %r' % e)
            time.sleep(60 if self._zeilen else 1)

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
            return dict(seq=self._seq, an=self._w.an, taetig=self._taetig, laedt=self._laedt, geprueft=self._geprueft, tempo=self._tempo, zeilen=self._zeilen, log=self._log, fehler=self._fehler, nie=self._nie, autor=(self._wechsel or K.AUTOR)['name'], konto=self._konto, vorrang=bool(K.AUTOR['vorrang']), nummer=VERSION, sprache=self._sprache,
                        sortierung=self._wahl if self._wahl[0] != 'ghillie' or K.AUTOR['vorrang'] else ['name', False], statistik=self._statistik, formular=self._formular)

    def sprache(self, wahl):
        if wahl in ('de', 'en'):
            merken(sprache=wahl)
            self._neu(sprache=wahl)

    def sortieren(self, feld, absteigend):
        if feld in SORTIERUNG:
            merken(sortierung=[feld, bool(absteigend)])
            self._neu(wahl=[feld, bool(absteigend)])

    def autor_suchen(self, text):
        """Accounts for the first page: dict(treffer), or dict(fehler) when there is nothing to choose from."""
        text = str(text or '').strip()
        if not text:
            return dict(fehler='')
        try:
            self._treffer = K.autor_suchen(text)
        except Exception as e:
            return dict(fehler='Der Workshop antwortet gerade nicht (%s).' % str(e)[:60])
        return dict(treffer=self._treffer) if self._treffer else dict(fehler='Im Workshop gibt es keine Mod von „%s“. Achte auf die genaue Schreibweise oder nimm den Link zu einer deiner Mods.' % text[:60])

    def autor_waehlen(self, id):
        x = next((t for t in self._treffer if t['id'] == id), None)
        if not x:
            return dict(fehler='Bitte such noch einmal.')
        if K.eigene or self._formular:
            return dict(fehler='Gerade läuft ein Push. Versuch es danach noch einmal.')
        self._w.an = False
        self._neu(wechsel=x)
        self._jobs.put('runde')
        return dict(fehler='')

    def schalten(self, an):
        if an and not self._w.an and (self._wechsel or K.konto_grund()):
            return self._melde('Der Wächter geht erst an, wenn dein Konto bestätigt ist')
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
        seit = lambda x: next((iso(K.zeit(v['live'])) for v in x.get('versionen') or [] if v['version'] == x['version']), None)
        da = [dict(guid=x['guid'], name=x['name'], info=k.get(x['guid'], {}).get('info'), gelesen=k.get(x['guid'], {}).get('gelesen'), seit=seit(k.get(x['guid'], {})), version=k.get(x['guid'], {}).get('version', ''), ordner=lokal.get(x['guid'], ''), nachschub=bool(x.get('nachschub')), aus=bool(x.get('aus')), ghillie=bool(k.get(x['guid'], {}).get('ghillie')) or K.vorn(x['name']))
              for x in K.laden('mods.json', []) if k.get(x['guid'], {}).get('mein') or not k.get(x['guid'], {}).get('version')]
        kennt = {x['guid'] for x in da}
        return dict(da=sorted(da, key=lambda x: (not x['ghillie'], x['name'].lower())), lokal=[x for x in self._lokale() if x['guid'] not in kennt])

    def push_daten(self, guid):
        """What the push window shows before an order is placed."""
        d = self._push = K.push_daten(guid)
        if not d:
            return None
        v = d.get('vorschlag') or {}
        alle = [x for x in [d.get('bild'), *d.get('galerie', []), v.get('bild'), *v.get('galerie', [])] if x]
        return {**d, 'an': self._w.an, 'zeigen': {x: anzeige(x) for x in alle}, 'grenzen': K.GRENZEN, 'auswahl': dict(kategorien=K.formular.KATEGORIEN, lizenz=K.formular.LIZENZEN, sichtbar=K.formular.SICHTBAR)}

    def bild_waehlen(self, mehrere):
        """Pictures from this computer: [(path, what an <img> can show)]"""
        import webview
        r = self._fenster.create_file_dialog(webview.FileDialog.OPEN, allow_multiple=bool(mehrere), file_types=('%s (*.png;*.jpg;*.jpeg)' % ('Pictures' if self._sprache == 'en' else 'Bilder'),))
        return [(x, anzeige(x)) for x in r or []]

    def beauftragen(self, guid, w):
        """Order out of the push window: dict(fehler) when it does not go out, otherwise dict(weg) with the way it takes."""
        d = self._push
        if not d or d['guid'] != guid or d['hindernis']:
            return dict(fehler='Öffne das Fenster bitte noch einmal.')
        text = lambda k: str(w.get(k) or '').replace('\r', '').strip()
        w = dict(version=text('version'), name=text('name'), kurz=text('kurz'), lang=text('lang'), notiz=text('notiz'), lizenz=text('lizenz'), sichtbar=text('sichtbar'), vorschau=text('vorschau'),
                 tags=' '.join(re.split(r'[\s,;]+', text('tags'))), kategorien=[str(x) for x in w.get('kategorien') or []], galerie=[str(x) for x in w.get('galerie') or []])
        grund = K.einwand(d, w)
        if grund:
            return dict(fehler=grund)
        if K.braucht_fenster(d, w):
            if K.eigene:
                return dict(fehler='Gerade läuft ein Push. Versuch es danach noch einmal.')
            if self._formular or K.workbench_offen():
                return dict(fehler='Die Workbench ist schon offen. Schließ sie bitte zuerst.')
            self._w.fenster = True                   # no push of our own in between
            self._neu(formular='%s %s: die Workbench geht auf' % (w['name'], w['version']))
            threading.Thread(target=self._publish_fenster, args=(d, w), daemon=True).start()
            return dict(weg='fenster')
        try:
            neu = K.bilder_bereit(d, w, K.DATEN / 'auftrag' / guid / str(time.time_ns())) if K.geaendert(d, w)[1] else None
        except Exception as e:
            return dict(fehler='Geht gerade nicht: %s.' % ('die Bilder sind nicht lesbar (%s)' % str(e)[:60]))
        grund = self._w.beauftragen(guid, w['version'], w['notiz'], neu)
        if not grund:
            self._jobs.put('runde')
        return dict(fehler=grund) if grund else dict(weg='ohne')

    def _publish_fenster(self, d, w):
        try:
            self._im_fenster(d, w)
        except Exception as e:
            self._melde('%s %s nicht gepusht: %s' % (w['name'], w['version'], (str(e) or repr(e)).split('\n')[0][:200]), True)
        self._w.fenster = False
        self._neu(formular=None)
        self._jobs.put('runde')

    def _im_fenster(self, d, w):
        """Fills the publish window and then waits until the Workbench is closed. Publish is pressed by hand."""
        wer, ab, oben = '%s %s' % (w['name'], w['version']), time.time(), 0

        def sag(text, wichtig=False):
            self._melde(text, wichtig)
            self._neu(formular=text)
        p, nicht = K.im_fenster(d, w, sag)
        sag('%s steht im Publish-Fenster der Workbench. Prüf es dort und drück auf Publish' % wer + ('. Trag bitte selbst ein: %s' % ', '.join(nicht) if nicht else ''), True)
        while p.poll() is None:
            time.sleep(K.TAKT)
            n = K.fenster_log(d['guid'], ab)
            if n > oben:
                oben = n
                sag('%s ist oben, der Workshop verarbeitet. Die Workbench kannst du schließen' % wer, True)
                self._jobs.put('runde')
        if not max(oben, K.fenster_log(d['guid'], ab)):
            self._melde('%s: die Workbench wurde ohne Push geschlossen' % wer)
        K.fenster_weg()

    def abbestellen(self, guid):
        x = K.auftrag_weg(guid)
        if x:
            self._melde('Auftrag zurückgenommen: %s' % x['version'])
            self._jobs.put('runde')

    def seite(self, guid):
        if re.fullmatch('[0-9A-F]{16}', guid):
            webbrowser.open('%s/%s?t=%d' % (K.SEITE, guid, time.time()))     # past the page cache, see kern.frisch

    def statistik(self, guid):
        if re.fullmatch('[0-9A-F]{16}', guid):
            webbrowser.open('%s/mod/%s' % (K.STATISTIK, guid))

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
    try:
        K.autor_laden()
    except K.Kaputt as e:                            # the first page asks for the name again
        K.protokoll(str(e))
    api, symbol, ende = Api(), [], []
    beginn = einstellungen().get('start')
    f = api._fenster = webview.create_window(NAME, str(WEB / 'index.html'), js_api=api, width=1220, height=800, min_size=(940, 600), background_color='#14170F',
                                             **{**dict(minimized=beginn == 'minimiert', maximized=beginn == 'maximiert'), **fenster})

    def auf():
        f.show()
        h = wintypes.HWND(f.native.Handle.ToInt64())
        u32.ShowWindow(h, 9 if u32.IsIconic(h) else 5)
        u32.SetForegroundWindow(h)

    def beenden():
        ende.append(1)
        f.destroy()

    def zu():
        """False keeps the window open."""
        if not ende and symbol and einstellungen().get('weiter') and not u32.GetSystemMetrics(0x2000):      # not while Windows shuts down
            f.hide()
            symbol[0].sagen('laeuft')
            return False
        if K.eigene and not f.create_confirmation_dialog(NAME, FRAGE[api._sprache]):
            ende.clear()
            return False
        api._w.an = False
        K.beenden()
        for s in symbol:
            s.weg()
        symbol.clear()
    f.events.closing += zu

    def los():
        threading.Thread(target=api._arbeiten, daemon=True).start()
        threading.Thread(target=api._zaehlen, daemon=True).start()
        f.events.shown.wait(30)
        try:
            def lage(alles):
                x = dict(an=api._w.an, sprache=api._sprache, offen=sum(z['art'] in ('laeuft', 'stau', 'verloren', 'unklar') for z in api._zeilen))
                e = einstellungen() if alles else {}
                return {**x, 'windows': L.autostart(), 'weiter': e.get('weiter'), 'start': e.get('start') or 'normal'} if alles else x
            symbol.append(L.Leiste(f.native, WEB, lage, dict(
                auf=auf, schalten=lambda: api.schalten(not api._w.an), pruefen=api.pruefen, start=lambda s: merken(start=s), windows=lambda: L.autostart(not L.autostart()),
                weiter=lambda: merken(weiter=not einstellungen().get('weiter')), ende=beenden)))
        except Exception as x:                       # the program works without it
            K.protokoll('Symbol: %r' % x)
        api._symbol = symbol[0] if symbol else None
        if nach_start:
            nach_start(f, api)
    webview.start(los)
    del sperre


if __name__ == '__main__':
    if sys.argv[1:2] == [K.formular.HELFER]:         # started by formular.oeffne()
        K.formular.helfer(int(sys.argv[2]), int(sys.argv[3]))
    else:
        main()
