# Enfusion Control

> **Unofficial tool.** Enfusion Control is not affiliated with or authorized by Bohemia Interactive a.s. Bohemia Interactive, ARMA, ARMA REFORGER, ENFUSION and all associated logos and designs are trademarks or registered trademarks of Bohemia Interactive a.s.

A Windows program for authors of Arma Reforger mods. It shows which of your mods are live in the Workshop, which uploads got stuck or lost, and repeats a lost upload until the version is really live.

Anleitung auf Deutsch: [LIESMICH.md](LIESMICH.md)

![Overview with one lost push that is being uploaded again](docs/bilder/uebersicht_en.png)

*All pictures show made-up mods and numbers.*

## Download and first start
1. Download the zip from the [latest release](https://github.com/WKImods/Enfusion-Control/releases/latest) and unpack it into a folder of your own, for example in Documents. Not into `Program Files`, the program keeps its data next to itself.
2. Start `Enfusion Control.exe`. It is not signed, so Windows may say "Windows protected your PC". If you trust the download, choose **More info** and **Run anyway**.
3. Enter your Workshop name, or the link to one of your mods, and choose your account.
4. If a yellow line says that your account is not confirmed yet: open the Workbench with your account, open any world, press Play once and then **Check again** in Enfusion Control.

You need Windows 11, Arma Reforger and the [Arma Reforger Tools](https://store.steampowered.com/app/1874910/) from Steam. The folders are found by themselves.

![First start: choose your account](docs/bilder/start_en.png)

**Why the confirmation?** A name can be copied. When you play a world in the Workbench, it writes the id of the signed-in account into its log on your computer. Enfusion Control compares this id with the author of the mods. Without a match it only shows the mods and never pushes. A push from this computer that is live already counts as well.

**Update:** close the program and unpack the new version over the old one. Your data in the folder `daten` stays.

## Why
After a push, the Workshop needs time to process it. Sometimes an upload never comes out of this queue: the Workbench said it was successful, but the version never goes live. Without this tool you have to look at the page again and again and push once more by hand.

## What it shows
| Section | Meaning |
|---|---|
| Pushed, not live yet | The bar shows how long ago the push was. The green area is the time in which mods of other authors are going live right now. Behind the red line it takes too long. |
| Aborted | The upload did not get through: canceled, failed, or the Workbench was closed too early. |
| Not pushed yet | Your project differs from the last pushed version, compared file by file. |
| Live and up to date | Version, date, downloads, players and servers. |

A push counts as **lost** when it is more than 3 hours old and at least 3 later uploads of other authors are live already. When nobody's uploads come through, the tool waits instead.

A click on a mod opens its details: numbers from the Workshop, players and servers from [MoDiscover](https://modiscover.eu), all pushes and the files that changed.

![Details of a mod](docs/bilder/details_en.png)

## The watcher
The switch at the top right. It is off after every start, and nothing is uploaded while it is off.

When it is on:
- It repeats lost pushes with the same version, the same change note and the same pictures. Once the version is live, the job is done.
- It pushes a new version only after you created a job for it. What you are building right now never goes out by itself.
- It pushes one mod after the other and waits at least 30 minutes between two tries of the same version.
- It checks the author of the mod in the Workshop right before every push. Mods of other authors are never pushed.

It does not push, and tells you why, when the Workbench is open, when a mod yours depends on is not live yet, when the project was changed after the lost push, or when leftovers such as a `data.pak` are in the project.

## Pushing an update
Enter version and change note, then **Create job**. This works without opening the Workbench window.

![Form for an update](docs/bilder/update_en.png)

## First version and page texts
The Workbench accepts the first version of a mod, and changes to texts, tags, categories, license or visibility, only in its own publish window. You enter everything in Enfusion Control, which then opens the Workbench and fills in that window. **You check it and press Publish yourself.** The tool never presses it for you.

![Form for the first version](docs/bilder/erste_version_en.png)

## Your mods
New mods of yours appear in the list by themselves. For each one you choose whether it is watched and whether lost pushes are repeated. **Other name** switches to another account; the lists of the one before are kept in `daten\frueher`.

![List of mods](docs/bilder/mods_en.png)

## Symbol next to the clock
In color while the watcher is on, gray while it is off. The menu switches the watcher, starts the program with Windows, and chooses how the window opens.

![Menu of the symbol](docs/bilder/symbol_en.png)

## What it does on your computer and online
- It reads public Workshop pages. It needs no password and never asks for one.
- It asks the public interface of [MoDiscover](https://modiscover.eu) for players and servers, at most once an hour for each mod. Only the id of the mod is sent. MoDiscover is an independent site and has nothing to do with this tool.
- Uploads are always done by the Arma Reforger Tools on your computer, with their [startup parameters](https://community.bistudio.com/wiki/Arma_Reforger:Startup_Parameters) and the account you are signed in with there. All of them are described in the wiki except `-publishAddonCacheDir`.
- It reads the logs of the Workbench to see your uploads and which account is signed in.
- It reads your mod projects and never changes them. To compare versions it reads the `data.pak` of your own mods, never one of the game or of other authors.
- Its own data stays in the folder `daten` next to the program.

## Limits
- One Workshop account at a time.
- Tested on Windows 11 only. The window is in German and English, the log file in German.
- First public version: so far it has run for real on one computer and with one account only.
- The Arma Reforger Tools may only be used for non-commercial mods, so the same goes for what you push with this program.

## Build it yourself
You need Windows 11 and Python 3.12.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python bauen.py
```

The program ends up in `App\Enfusion Control.exe`. `bauen.py --paket` makes the zip of the release instead.

## Files
| File | Job |
|---|---|
| `kern.py` | Every decision: reading the Workshop, comparing projects, pushing |
| `formular.py` | Fills in the publish window of the Workbench, never presses Publish |
| `leiste.py` | Symbol next to the clock, start with Windows |
| `app.py` | The window and its interface for the page |
| `web/` | The page, German and English |
| `tests/` | Made-up cases, nothing is ever uploaded |
| `docs/status/CURRENT.md` | State of the work, in German |

## Tests
```powershell
.venv\Scripts\python tests\test_kern.py
.venv\Scripts\python tests\test_upload.py
.venv\Scripts\python tests\test_sprache.py
.venv\Scripts\python tests\vorschau.py --start
.venv\Scripts\python tests\vorschau.py --pruefen
.venv\Scripts\python tests\vorschau.py --schliessen
```
`tests\paket.py <zip> <empty folder>` starts the finished zip like a fresh download. `tests\vorschau.py` without an option opens the window with made-up mods to try out. `--bilder de` and `--bilder en` take the pictures of this page again.

## License
No license has been chosen yet, so all rights stay with the author. You may read the code and use the released program. Please ask before you reuse the code. The licenses of the libraries inside the program are in `THIRD_PARTY_LICENSES.txt` in the zip.
