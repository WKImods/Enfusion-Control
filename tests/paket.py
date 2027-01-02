"""The zip of bauen.py --paket as a stranger gets it: unpacked into an empty folder, marked as a download from the internet, started once. Ends only what it started.

.venv/Scripts/python tests/paket.py <Enfusion-Control-x.zip> <empty folder>"""
import ctypes, os, pathlib, subprocess, sys, time, zipfile
from ctypes import wintypes

u, ziel = ctypes.windll.user32, pathlib.Path(sys.argv[2]) / ('Frisch ü %d' % time.time())
zipfile.ZipFile(sys.argv[1]).extractall(ziel)
for f in [x for x in ziel.rglob('*') if x.is_file()]:
    open(str(f) + ':Zone.Identifier', 'w').write('[ZoneTransfer]\r\nZoneId=3\r\n')
assert not list(ziel.rglob('daten')), 'own data in the zip'
umgebung = {k: v for k, v in os.environ.items() if not k.startswith('ENFUSION')} | {'ENFUSION_CONTROL_SPERRE': 'EnfusionControlFrisch'}      # a lock of its own, the real program may be running
p = subprocess.Popen([str(ziel / 'Enfusion Control/Enfusion Control.exe')], env=umgebung, cwd=ziel)


def titel():
    r = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def jedes(h, _):
        n, t = wintypes.DWORD(), ctypes.create_unicode_buffer(300)
        u.GetWindowThreadProcessId(ctypes.c_void_p(h), ctypes.byref(n)); u.GetWindowTextW(ctypes.c_void_p(h), t, 300)
        if n.value == p.pid and u.IsWindowVisible(ctypes.c_void_p(h)): r.append(t.value)
        return True
    u.EnumWindows(jedes, None)
    return r


try:
    t = time.time()
    while time.time() - t < 25 and not titel(): time.sleep(.3)
    time.sleep(4)
    assert titel() == ['Enfusion Control'], titel()      # an error at the start has a window of its own: "Unhandled exception in script"
    print('ok   starts as a download')
finally:
    p.terminate()
