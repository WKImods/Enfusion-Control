# Enfusion Control

Windows desktop program that watches the Arma Reforger Workshop mods of one author and pushes updates until they are really live.

It shows what is live, what was pushed but is not live yet, what was aborted and what was never pushed. While the watcher is switched on, lost pushes are repeated until the version appears in the Workshop. Nothing is pushed while it is off, and it is off after every start.

The user guide is in German: [LIESMICH.md](LIESMICH.md). State of the work: [docs/status/CURRENT.md](docs/status/CURRENT.md).

## Build
Needs Windows 11, Python 3.12 and the Arma Reforger Tools.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python bauen.py
```

The program ends up in `App\Enfusion Control.exe`, its data in `App\daten`. Neither is part of this repository.

The author account and the folders of the Workbench are constants at the top of `kern.py`.

## Files
| File | Job |
|---|---|
| `kern.py` | Every decision: reading the Workshop, comparing projects, pushing |
| `formular.py` | Fills in the publish window of the Workbench, never presses Publish |
| `leiste.py` | Symbol next to the clock, start with Windows |
| `app.py` | The window and its interface for the page |
| `web/` | The page, German and English |
| `tests/` | Made-up cases, nothing is ever uploaded |

## Tests
```powershell
.venv\Scripts\python tests\test_kern.py
.venv\Scripts\python tests\test_upload.py
.venv\Scripts\python tests\test_sprache.py
.venv\Scripts\python tests\vorschau.py --pruefen
.venv\Scripts\python tests\vorschau.py --schliessen
```
