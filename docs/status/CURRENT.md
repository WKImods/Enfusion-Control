# Enfusion Control: Stand

## Nächste Schritte (Vorgaben des Nutzers, 01.01.2027)
1. Erledigt: Software als `App\Enfusion Control.exe`, Verknüpfung auf dem Desktop, Sprachknopf Deutsch/Englisch.
2. Jetzt: der Nutzer testet eine Weile.
3. Erst danach: Public-Version PLANEN. Man trägt den eigenen Workshop-Namen ein, die Software prüft über die Workshop-Identität, ob es wirklich dieser Autor ist, und bietet dann dieselben Möglichkeiten. Grundlage: `AUTOR` in `kern.py` (feste ID). Offen: wie jemand nachweist, dass der Account seiner ist.

## Vorschläge (noch nicht beauftragt)
Stand 01.01.2027: 10 von 31 Mods lassen sich aus der Software pushen, bei 13 fehlen die Workshop-Texte, bei 6 liegt `EnfusionMCP` im Projekt, 2 haben hier kein Projekt. Alle fünf Mods unter "Noch nicht gepusht" sind dadurch gesperrt.
1. Workshop-Texte und Bilder von der eigenen Workshop-Seite holen, statt einmal das Publish-Fenster zu verlangen.
2. Private Reste wie `.claude` vor dem Push erkennen und sperren (steckt in den Paks von Wookie_Ghilliesuit 1.3.26 und Wookie_Backpacks 1.0.13).
3. Meldung aufs Handy oder in Discord, wenn etwas live geht oder verloren ist.
4. Weiterlaufen im Infobereich bei geschlossenem Fenster. Autostart nur nach ausdrücklichem Ja.
5. Crash-Wächter als eigener Bereich.

## Nicht getestet
- Ein echter Push aus der Software (nur mit nachgemachter Workbench), auch neue Versionen und Mods mit fremden Abhängigkeiten.
- Dauerlauf über Stunden mit eingeschaltetem Wächter.

## Tests
`tests/test_kern.py`, `tests/test_upload.py`, `tests/test_sprache.py` (braucht node), `tests/vorschau.py --pruefen` und `--schliessen` (echtes Fenster, erfundene Daten).

## Sprache
Deutsch ist die Quelle. `kern.py` und `app.py` liefern deutsche Sätze, `web/sprache.js` übersetzt bei der Anzeige. Neuer Text ohne englischen Eintrag lässt `test_sprache.py` scheitern.

## Grenzen
- Nur der Nutzer schaltet den Wächter ein. Kein echter Push zu Testzwecken.
- Live-Mods unter `ArmaReforgerWorkbench\addons` nur lesen.
- `Workshop_Waechter` (alte Fassung) bleibt unverändert stehen. Beide teilen sich die Sperre `WorkshopWaechter`.

## Erkenntnisse
- Die normale Mod-Seite im Workshop kommt aus einem Zwischenspeicher, bis zu 24 Stunden alt. Nur `?t=<Zeit>` zeigt den echten Stand. Die alte Fassung meldete deshalb Live-Mods als verloren.
- `versions[].createdAt` = Zeitpunkt des Pushs, `updatedAt` = live. `asset.updatedAt` springt schon beim Eintreffen eines Uploads und belegt ihn.
- "Publishing canceled by user!" nach "uploaded successfully" schadet nicht (Chaos 2.0.23 ging danach live).
- `data.pak` enthält die Dateien unverändert (teils zlib), ein Vergleich Datei für Datei braucht keine Workbench.
