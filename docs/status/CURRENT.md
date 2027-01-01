# Enfusion Control: Stand

## Nächste Schritte (Vorgaben des Nutzers, 01.01.2027)
1. Erledigt: Software als `App\Enfusion Control.exe`, Verknüpfung auf dem Desktop, Sprachknopf, Sortierung, Infofeld, Zahlen von reforgermods.com, Push-Formular mit allen Publish-Feldern, Symbol neben der Uhr, öffentliches GitHub-Repo mit Bildern (`tests/vorschau.py --bilder de|en`).
2. Jetzt: der Nutzer testet eine Weile.
3. Erst danach: Public-Version PLANEN. Man trägt den eigenen Workshop-Namen ein, die Software prüft über die Workshop-Identität, ob es wirklich dieser Autor ist, und bietet dann dieselben Möglichkeiten. Grundlage: `AUTOR` in `kern.py` (feste ID). Offen: wie jemand nachweist, dass der Account seiner ist. Vorher klären: Name ohne „Enfusion“ vorne (eingetragene Marke), kurze Anfrage an Bohemia, Lizenz fürs Repo, Lizenztexte der Bibliotheken bei einer fertigen `.exe`.

## Vorschläge (noch nicht beauftragt)
Stand 01.01.2027: 10 von 31 Mods gehen ohne Fenster raus, 12 über das ausgefüllte Publish-Fenster. Gesperrt sind 6 mit `EnfusionMCP` im Projekt, 1 mit fehlender Abhängigkeit und 2 ohne Projekt auf diesem Rechner.
1. Private Reste wie `.claude` vor dem Push erkennen und sperren (steckt in den Paks von Wookie_Ghilliesuit 1.3.26 und Wookie_Backpacks 1.0.13).
2. Meldung aufs Handy oder in Discord, wenn etwas live geht oder verloren ist.
3. Crash-Wächter als eigener Bereich.

## Nicht getestet
- Mods mit Abhängigkeiten von anderen Autoren über einen echten Push.
- Ob der Wächter einen verlorenen Push im echten Betrieb so lange wiederholt, bis er live ist.
- Dauerlauf über Stunden mit eingeschaltetem Wächter.
- Start mit Windows über eine echte Neuanmeldung (nur mit eigenem Testschlüssel geprüft).

## Echt gelaufen (01.01.2027, vom Nutzer gestartet)
- Wiederholter Push und neue Version ohne Fenster: Adaptive Camosuit 2.1.0 und Modular Ghillie 1.4.5, beide vollständig hochgeladen.
- Zwei erste Versionen über das ausgefüllte Publish-Fenster, Publish vom Nutzer gedrückt, Upload danach erkannt.

## Rechtliches (Stand 01.01.2027, keine Rechtsberatung)
- Bohemias Nutzungsregeln erlauben eigene Tools ohne Bohemia-Inhalte. Lizenz der Arma Reforger Tools: nur nicht-kommerziell, also nichts verkaufen und nichts nur für Spender.
- Die Wartezeiten vor einem neuen Push (gut 3 Stunden, mindestens 30 Minuten zwischen zwei Versuchen) fest lassen: Bohemia darf den Zugang jederzeit einschränken.
- Hinweis „inoffiziell“ steht im Fenster unten und oben in README und LIESMICH.

## Tests
`tests/test_kern.py`, `tests/test_upload.py`, `tests/test_sprache.py` (braucht node), `tests/vorschau.py --pruefen` und `--schliessen` (echtes Fenster, erfundene Daten).

## Sprache
Deutsch ist die Quelle. `kern.py`, `app.py` und `formular.py` liefern deutsche Sätze, `web/sprache.js` übersetzt bei der Anzeige. Neuer Text ohne englischen Eintrag lässt `test_sprache.py` scheitern.

## Grenzen
- Nur der Nutzer schaltet den Wächter ein. Kein echter Push zu Testzwecken.
- Live-Mods unter `ArmaReforgerWorkbench\addons` nur lesen.
- `Workshop_Waechter` (alte Fassung) bleibt unverändert stehen. Beide teilen sich die Sperre `WorkshopWaechter`.

## Erkenntnisse
- `-publishAddon` nimmt nur Version, Änderungstext, Vorschaubild und Galerie. Name, Texte, Tags, Lizenz und Sichtbarkeit holt sich der Befehl von der Workshop-Seite, ein geändertes `manifest.json` im Cache wirkt nicht. Deshalb füllt `formular.py` das Publish-Fenster über die Windows-Bedienhilfen (UI Automation) aus.
- Das Publish-Fenster blockiert den Prozess, der es geöffnet hat: Solange es offen ist, beantwortet die Workbench ihm keine weitere Frage. Der Menüpunkt wird deshalb in einem eigenen Hilfsprozess gedrückt (`--publish-fenster`).
- Bei Updates trägt die Workbench Texte, Tags und Lizenz selbst ein, Vorschaubild und Galerie bleiben leer und müssen immer mit.
- Programme aus der Claude-App heraus schreiben `HKCU` in eine private Kopie. Zum Ausprobieren von „Mit Windows starten“ das Programm über den Explorer öffnen.
- Die normale Mod-Seite im Workshop kommt aus einem Zwischenspeicher, bis zu 24 Stunden alt. Nur `?t=<Zeit>` zeigt den echten Stand. Die alte Fassung meldete deshalb Live-Mods als verloren.
- `versions[].createdAt` = Zeitpunkt des Pushs, `updatedAt` = live. `asset.updatedAt` springt schon beim Eintreffen eines Uploads und belegt ihn.
- "Publishing canceled by user!" nach "uploaded successfully" schadet nicht (Chaos 2.0.23 ging danach live).
- `data.pak` enthält die Dateien unverändert (teils zlib), ein Vergleich Datei für Datei braucht keine Workbench.
