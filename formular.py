"""Fills the publish window of the Workbench from outside, over the accessibility interface of Windows. Needed for everything the command line
of the Workbench does not take: name, categories, tags, license, visibility, summary, description and the very first version.
Nothing in here ever presses Publish, that stays with the person in front of the screen."""
import ctypes
import ctypes.wintypes as w
import subprocess
import sys
import threading
import time

TITEL, HAUPT = 'Publish Project', 'Enfusion Workbench - '
MENUE, PUNKT, HELFER = 'File', 'Publish to Workshop', '--publish-fenster'
KATEGORIEN = ('VEHICLES', 'WEAPONS', 'STRUCTURES', 'CHARACTERS', 'ANIMALS', 'VEGETATION', 'PROPS', 'COMPOSITIONS', 'SCENARIOS_SP', 'SCENARIOS_MP', 'TERRAINS', 'SYSTEMS', 'EFFECTS', 'MISC')      # as the list shows them, the entries themselves have no readable text
LIZENZEN = ('Arma Public License (APL)', 'Arma Public License Share Alike (APL-SA)', 'Arma Public License No Derivatives (APL-ND)', 'Custom license')
SICHTBAR = ('Public', 'Unlisted', 'Test')
# label in the window -> name of the value, in the order they are filled in
FELDER = {'Project Name': 'name', 'Preview Image': 'vorschau', 'Screenshots': 'bilder', 'Category': 'kategorien', 'Tags': 'tags', 'License': 'lizenz', 'Version': 'version',
          'Visibility': 'sichtbar', 'Summary': 'kurz', 'Description': 'lang', 'Change Notes': 'notiz'}
HOME, AB, ENTER, ESC = 0x24, 0x28, 0x0D, 0x1B
U = ctypes.WinDLL('user32')
U.PostMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
U.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
_uia = None


class Fehler(Exception):
    """The window could not be opened or filled, the text says why."""


def uia():
    """Loaded late: only needed here."""
    global _uia
    if not _uia:
        sys.path.append('C:/Windows/Microsoft.NET/Framework64/v4.0.30319/WPF')
        import clr
        clr.AddReference('UIAutomationClient')
        clr.AddReference('UIAutomationTypes')
        import System.Windows.Automation as A
        _uia = A
    return _uia


# ---------- reading ----------
def fenster(pid):
    """Visible windows of one process: [(handle, title, class)]"""
    r = []

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def jedes(h, _):
        p, t, c = w.DWORD(), ctypes.create_unicode_buffer(300), ctypes.create_unicode_buffer(300)
        U.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and U.IsWindowVisible(h):
            U.GetWindowTextW(h, t, 300)
            U.GetClassNameW(h, c, 300)
            r.append((h, t.value, c.value))
        return True
    U.EnumWindows(jedes, 0)
    return r


def element(h):
    A = uia()
    from System import IntPtr
    return A.AutomationElement.FromHandle(IntPtr(h))


def suche(e, tiefe='Descendants'):
    """All elements below e with name, kind and place read in one go: each single question costs a frame of the Workbench."""
    A = uia()
    c = A.CacheRequest()
    for x in (A.AutomationElement.NameProperty, A.AutomationElement.ControlTypeProperty, A.AutomationElement.BoundingRectangleProperty):
        c.Add(x)
    z = c.Activate()
    try:
        return list(e.FindAll(getattr(A.TreeScope, tiefe), A.Condition.TrueCondition))
    finally:
        z.Dispose()


def art(e):
    return e.Cached.ControlType.ProgrammaticName.replace('ControlType.', '')


def muster(e, name):
    return e.GetCurrentPattern(getattr(uia(), name).Pattern)


def wert(e):
    return muster(e, 'ValuePattern').Current.Value.replace('\r', '')


def felder(d):
    """{name of the value: element}, found by the label on the same line."""
    alle = suche(d)
    r = {}
    for t in alle:
        if art(t) == 'Text' and t.Cached.Name in FELDER:
            b = t.Cached.BoundingRectangle
            nah = sorted((abs(e.Cached.BoundingRectangle.Y - b.Y), i) for i, e in enumerate(alle) if art(e) in ('Edit', 'ComboBox') and e.Cached.BoundingRectangle.X > b.X)
            if nah and nah[0][0] < 12:
                r[FELDER[t.Cached.Name]] = alle[nah[0][1]]
    return r


# ---------- operating ----------
def druecke(e):
    """Presses a button or a menu entry. In a thread: the call only returns once the window behind it is closed."""
    def los():
        try:
            muster(e, 'InvokePattern').Invoke()
        except Exception:                            # the Workbench answers late, what counts is the window that opens
            pass
    threading.Thread(target=los, daemon=True).start()


def taste(h, *welche):
    """Keys for one window only, whatever the person is typing in elsewhere."""
    for k in welche:
        U.PostMessageW(h, 0x100, k, 1)
        U.PostMessageW(h, 0x101, k, 0xC0000001)
        time.sleep(.05)


def klick(h, x, y):
    """A click for one window only, the real mouse stays where it is."""
    p = w.POINT(int(x), int(y))
    U.ScreenToClient(h, ctypes.byref(p))
    for m, k in ((0x200, 0), (0x201, 1), (0x202, 0)):
        U.PostMessageW(h, m, k, p.y << 16 | p.x & 0xFFFF)
        time.sleep(.08)


def liste(pid, oeffnen, wie):
    """Opens a list and returns (window, entries) as soon as it shows entries of that kind."""
    vorher, ende = {h for h, _, _ in fenster(pid)}, time.time() + 15
    oeffnen()
    while time.time() < ende:
        time.sleep(.2)
        for h in [h for h, _, _ in fenster(pid) if h not in vorher]:
            z = [x for x in suche(element(h)) if art(x) == wie]
            if z:
                return h, z
    return None, []


def zu(pid, h):
    ende = time.time() + 5
    while h in {x for x, _, _ in fenster(pid)} and time.time() < ende:
        time.sleep(.1)


def waehle(pid, e, was):
    """Picks an entry of a drop-down list."""
    h, z = liste(pid, lambda: druecke(e), 'ListItem')
    if h:
        namen = [x.Cached.Name for x in z]
        taste(h, *([HOME] + [AB] * namen.index(was) + [ENTER] if was in namen else [ESC]))
        zu(pid, h)


def ankreuzen(pid, d, e, sollen):
    """The category list only opens with the mouse and holds one check box per line."""
    b = e.Cached.BoundingRectangle
    h, z = liste(pid, lambda: klick(d, b.X + b.Width - 10, b.Y + b.Height / 2), 'MenuItem')
    if h:
        sind = {x.strip() for x in wert(e).split(',')}
        if len(z) == len(KATEGORIEN):                # a list that grew would put the marks on the wrong lines
            for n, x in zip(KATEGORIEN, z):
                if (n in sind) != (n in sollen):
                    klick(h, x.Cached.BoundingRectangle.X + 9, x.Cached.BoundingRectangle.Y + x.Cached.BoundingRectangle.Height / 2)
        taste(h, ESC)
        zu(pid, h)


def steht(e, v):
    return {x.strip() for x in wert(e).split(',')} - {'---', ''} == set(v) if isinstance(v, (list, tuple)) else wert(e) == v


def fuelle(pid, d, werte):
    """Writes the values into the open publish window and reads them back. Returns the names of those that did not arrive."""
    U.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))      # the places of the elements come in real pixels
    da, nicht, ende = {}, [], time.time() + 60
    while not set(werte) <= set(da) and time.time() < ende:          # the window does not answer while it draws itself
        try:
            da = felder(element(d))
        except Exception:
            pass
        time.sleep(.5)
    for k in [k for k in FELDER.values() if k in werte]:
        v = werte[k]
        for _ in range(3):                           # a list that opens for the first time sometimes misses the keys
            try:
                e = da[k]
                if steht(e, v):
                    break
                if isinstance(v, (list, tuple)):
                    ankreuzen(pid, d, e, v)
                elif art(e) == 'ComboBox':
                    waehle(pid, e, v)
                else:
                    muster(e, 'ValuePattern').SetValue(v)
            except Exception:
                time.sleep(.5)
        try:
            fertig = steht(da[k], v)
        except Exception:
            fertig = False
        if not fertig:
            nicht.append(k)
    return nicht


def menuepunkt(h):
    """The publish entry in the menu of the main window. The entries only exist while the menu is open."""
    A = uia()
    P, E = A.PropertyCondition, A.AutomationElement
    eintrag = lambda e, name: e.FindFirst(A.TreeScope.Descendants, A.AndCondition([P(E.ControlTypeProperty, A.ControlType.MenuItem), P(E.NameProperty, name)]))
    m = eintrag(element(h), MENUE)
    if m is None:
        return None
    muster(m, 'ExpandCollapsePattern').Expand()
    time.sleep(.3)
    return eintrag(m, PUNKT)


def helfer(pid, h):
    """Presses the publish entry, in a process of its own: until the publish window is closed again the Workbench answers
    no further question of the process that pressed it."""
    try:
        punkt = menuepunkt(h)
    except Exception:                                # still starting, oeffne() tries again
        return
    if punkt:
        druecke(punkt)
        ende = time.time() + 12
        while time.time() < ende and not [1 for _, t, _ in fenster(pid) if t.startswith(TITEL)]:
            time.sleep(.2)


def oeffne(pid, lebt, frist=240):
    """Waits for the main window, opens the publish window and returns its handle once the Workshop data are in it."""
    ende, gedrueckt, meldung = time.time() + frist, 0, [None, 0]
    while True:
        if not lebt():
            raise Fehler('die Workbench wurde beendet')
        if time.time() > ende:
            raise Fehler('das Publish-Fenster ging nicht auf')
        alle = [(h, t) for h, t, c in fenster(pid) if t and 'Popup' not in c and c != 'SysShadow']
        fertig = [h for h, t in alle if t == TITEL]
        if fertig:
            return fertig[0]
        if not [1 for h, t in alle if t.startswith(TITEL)]:          # the title is longer while it still reads the Workshop
            haupt = [h for h, t in alle if t.startswith(HAUPT)]
            frei = haupt and U.IsWindowEnabled(haupt[0])             # a question of the Workbench locks its main window, other editors do not
            fremd = [] if frei else [(h, t) for h, t in alle if not t.startswith(HAUPT)]
            if fremd and fremd[0][0] == meldung[0]:
                if time.time() - meldung[1] > 8:     # the start picture has no button, a progress bar goes away by itself
                    meldung[1] = time.time()
                    try:
                        z = suche(element(fremd[0][0]))
                    except Exception:                # closed in the meantime, or busy
                        continue
                    arten = {art(x) for x in z}
                    if 'Button' in arten and 'ProgressBar' not in arten:
                        raise Fehler('die Workbench meldet: %s' % ' '.join((' '.join(x.Cached.Name for x in z if art(x) == 'Text' and x.Cached.Name) or fremd[0][1]).split())[:300])
            else:
                meldung = [fremd[0][0] if fremd else None, time.time()]
            if frei and time.time() - gedrueckt > 15:      # right after the start the entry is there but does nothing yet
                gedrueckt = time.time()
                subprocess.Popen([sys.executable, *([] if getattr(sys, 'frozen', False) else [__file__]), HELFER, str(pid), str(haupt[0])], creationflags=0x08000000)
        time.sleep(1)


def nach_vorn(h):
    U.ShowWindow(w.HWND(h), 5)
    U.SetForegroundWindow(w.HWND(h))


if __name__ == '__main__' and sys.argv[1:2] == [HELFER]:
    helfer(int(sys.argv[2]), int(sys.argv[3]))
