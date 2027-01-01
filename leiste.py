"""The symbol next to the clock: shows that the program runs and whether the watcher is on, and holds its settings."""
import sys
import winreg
from pathlib import Path

NAME = 'Enfusion Control'
LAUF = r'Software\Microsoft\Windows\CurrentVersion\Run'
FREIGABE = r'Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run'      # the switch in the Task Manager
START = ('normal', 'minimiert', 'maximiert')
T = dict(
    de=dict(auf='Öffnen', an='Wächter einschalten', aus='Wächter ausschalten', pruefen='Jetzt prüfen', start='Fenster beim Start', normal='Normal', minimiert='Minimiert', maximiert='Maximiert',
            windows='Mit Windows starten (Wächter bleibt dabei aus)', weiter='Beim Schließen hier weiterlaufen', ende='Beenden', ist_an='Wächter ist an', ist_aus='Wächter ist aus', weg='{0} noch nicht live', laeuft='Läuft hier weiter. Beenden geht über die rechte Maustaste.'),
    en=dict(auf='Open', an='Switch watcher on', aus='Switch watcher off', pruefen='Check now', start='Window at start', normal='Normal', minimiert='Minimized', maximiert='Maximized',
            windows='Start with Windows (watcher stays off)', weiter='Keep running here when closed', ende='Quit', ist_an='Watcher is on', ist_aus='Watcher is off', weg='{0} not live yet', laeuft='Still running here. Right click to quit.'))


def befehl():
    return '"%s"' % sys.executable if getattr(sys, 'frozen', False) else '"%s" "%s"' % (Path(sys.executable).with_name('pythonw.exe'), Path(__file__).with_name('app.py'))


def _wert(pfad):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, pfad) as k:
            return winreg.QueryValueEx(k, NAME)[0]
    except OSError:
        return None


def autostart(an=None):
    """Starts with Windows? With a value it is switched, only ever by a click in the menu."""
    if an is not None:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, LAUF) as k:
            if an:
                winreg.SetValueEx(k, NAME, 0, winreg.REG_SZ, befehl())
            elif _wert(LAUF) is not None:
                winreg.DeleteValue(k, NAME)
        if an and _wert(FREIGABE) is not None:       # switched off in the Task Manager before
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, FREIGABE) as k:
                winreg.DeleteValue(k, NAME)
    sperre = _wert(FREIGABE)
    return _wert(LAUF) == befehl() and not (isinstance(sperre, bytes) and sperre and sperre[0] & 1)


class Leiste:
    """Lives on the thread of the window. tut: dict of functions for the entries, lage(alles): what to show."""

    def __init__(self, form, bilder, lage, tut):
        import clr
        clr.AddReference('System.Windows.Forms')
        clr.AddReference('System.Drawing')
        import System.Windows.Forms as F
        from System import Action
        from System.Drawing import Icon
        self.F, self.lage, self.tut, self.zuletzt, self.form, self.Action = F, lage, tut, None, form, Action
        self.icons = {an: Icon(str(Path(bilder) / n)) for an, n in ((True, 'an.ico'), (False, 'aus.ico'))}
        form.Invoke(Action(self._bauen))

    def _bauen(self):
        F = self.F
        self.icon, self.menue, self.punkte = F.NotifyIcon(), F.ContextMenuStrip(), {}
        for k in ('auf', None, 'schalten', 'pruefen', None, 'start', 'windows', 'weiter', None, 'ende'):
            if not k:
                self.menue.Items.Add(F.ToolStripSeparator())
                continue
            p = self.punkte[k] = F.ToolStripMenuItem()
            if k == 'start':
                for s in START:
                    u = self.punkte[s] = F.ToolStripMenuItem()
                    u.Click += lambda o, e, s=s: self._los('start', s)
                    p.DropDownItems.Add(u)
            else:
                p.Click += lambda o, e, k=k: self._los(k)
            self.menue.Items.Add(p)
        self.menue.Opening += lambda o, e: self.zeigen(True)
        self.icon.ContextMenuStrip = self.menue
        self.icon.MouseClick += lambda o, e: self._los('auf') if e.Button == F.MouseButtons.Left else None
        self.zeigen(True)
        self.icon.Visible = True
        self.uhr = F.Timer()
        self.uhr.Interval = 1000
        self.uhr.Tick += lambda o, e: self.zeigen()
        self.uhr.Start()

    def _los(self, was, *a):
        try:
            self.tut[was](*a)
            if was != 'ende':
                self.zeigen(True)
        except Exception as x:                       # Windows may refuse the entry for the start, a full disk the settings
            self.icon.ShowBalloonTip(4000, NAME, str(x)[:200], self.F.ToolTipIcon.Error)

    def zeigen(self, alles=False):
        """Symbol and hint every second, the entries of the menu only when it opens."""
        x = self.lage(alles)
        t = T[x['sprache']]
        jetzt = (x['an'], x['offen'], x['sprache'])
        if jetzt != self.zuletzt:
            self.zuletzt = jetzt
            self.icon.Icon = self.icons[x['an']]
            self.icon.Text = ', '.join([NAME + ': ' + t['ist_an' if x['an'] else 'ist_aus']] + [t['weg'].format(x['offen'])] * bool(x['offen']))[:63]      # Windows takes no more
        if alles:
            p = self.punkte
            for k in ('auf', 'pruefen', 'start', 'windows', 'weiter', 'ende', *START):
                p[k].Text = t[k]
            p['schalten'].Text = t['aus' if x['an'] else 'an']
            for k, v in (('windows', x['windows']), ('weiter', x['weiter']), *((s, x['start'] == s) for s in START)):
                p[k].Checked = bool(v)

    def sagen(self, text):
        self.icon.ShowBalloonTip(4000, NAME, T[self.lage(False)['sprache']][text], self.F.ToolTipIcon.Info)

    def weg(self):
        """Without this a dead symbol stays next to the clock until the mouse touches it."""
        self.uhr.Stop()
        self.icon.Visible = False
        self.icon.Dispose()
