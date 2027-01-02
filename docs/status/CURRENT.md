# Enfusion Control: Stand

## Nächste Schritte (Vorgaben des Nutzers, 02.01.2027)
1. Erledigt: Software als `App\Enfusion Control.exe`, Verknüpfung auf dem Desktop, Sprachknopf, Sortierung, Infofeld, Zahlen von modiscover.eu, Push-Formular mit allen Publish-Feldern, Symbol neben der Uhr, öffentliches GitHub-Repo mit Bildern (`tests/vorschau.py --bilder de|en`).
2. Erledigt: Public-Version 1.0.0 als Release mit fertiger `.exe`. Man trägt den eigenen Workshop-Namen ein, das Programm prüft das Konto (siehe „Konto“), findet die Ordner selbst und bietet dieselben Möglichkeiten.
3. Offen, Entscheidung des Nutzers: Lizenz fürs Repo, Name ohne „Enfusion“ vorne (eingetragene Marke).

## Konto
- `daten\autor.json`: `id` entscheidet, `name` nur für Suche und Anzeige, `belegt`, `vorrang` (Wort, dessen Mods zuerst kommen).
- Beleg: Kennung des angemeldeten Kontos im Workbench-Log (`IdentityId` beim eigenen Spieler, steht dort nach Play), gleich der Autor-ID im Workshop. Oder ein Push von diesem Rechner, der live ist.
- Ohne Beleg oder mit anderem Konto im neuesten Log: nur Anzeige, `sperre()` hält jeden Push auf.
- Wechsel des Kontos: Listen und Aufträge wandern nach `daten\frueher`, gelöscht wird nichts.

## Release bauen
1. `VERSION` in `app.py` erhöhen, alle Tests, Bilder neu (`tests/vorschau.py --bilder de|en`).
2. `bauen.py --paket` macht `build\Enfusion-Control-<Version>.zip` samt Lizenztexten der Bibliotheken.
3. `tests/paket.py <zip> <leerer Ordner>` startet sie wie frisch heruntergeladen.
4. Release auf GitHub mit Tag `v<Version>`.

## Vorschläge (noch nicht beauftragt)
Stand 01.01.2027: 10 von 31 Mods gehen ohne Fenster raus, 12 über das ausgefüllte Publish-Fenster. Gesperrt sind 6 mit `EnfusionMCP` im Projekt, 1 mit fehlender Abhängigkeit und 2 ohne Projekt auf diesem Rechner.
1. Private Reste wie `.claude` vor dem Push erkennen und sperren (steckt in den Paks von Wookie_Ghilliesuit 1.3.26 und Wookie_Backpacks 1.0.13).
2. Meldung aufs Handy oder in Discord, wenn etwas live geht oder verloren ist.
3. Crash-Wächter als eigener Bereich.

## Nicht getestet
- Mods mit Abhängigkeiten von anderen Autoren über einen echten Push.
- Anderes Workshop-Konto und anderer Rechner: bisher nur mit erfundenen Fällen.
- Dauerlauf über Stunden mit eingeschaltetem Wächter.
- Start mit Windows über eine echte Neuanmeldung (nur mit eigenem Testschlüssel geprüft).

## Echt gelaufen (01.01.2027, vom Nutzer gestartet)
- Verlorener Push von selbst wiederholt, bis er live war: Modular Ghillie 1.4.5.
- Wiederholter Push und neue Version ohne Fenster: Adaptive Camosuit 2.1.0 und Modular Ghillie 1.4.5, beide vollständig hochgeladen.
- Zwei erste Versionen über das ausgefüllte Publish-Fenster, Publish vom Nutzer gedrückt, Upload danach erkannt.

## Rechtliches (Stand 01.01.2027, keine Rechtsberatung)
- Bohemias Nutzungsregeln erlauben eigene Tools ohne Bohemia-Inhalte. Lizenz der Arma Reforger Tools: nur nicht-kommerziell, also nichts verkaufen und nichts nur für Spender.
- Die Wartezeiten vor einem neuen Push (gut 3 Stunden, mindestens 30 Minuten zwischen zwei Versuchen) fest lassen: Bohemia darf den Zugang jederzeit einschränken.
- Hinweis „inoffiziell“ steht im Fenster unten und oben in README und LIESMICH.

## Tests
`tests/test_kern.py`, `tests/test_upload.py`, `tests/test_sprache.py` (braucht node), `tests/vorschau.py --start`, `--pruefen` und `--schliessen` (echtes Fenster, erfundene Daten), `tests/paket.py` (fertige Zip).

## Sprache
Deutsch ist die Quelle. `kern.py`, `app.py` und `formular.py` liefern deutsche Sätze, `web/sprache.js` übersetzt bei der Anzeige. Neuer Text ohne englischen Eintrag lässt `test_sprache.py` scheitern.

## Grenzen
- Nur der Nutzer schaltet den Wächter ein. Kein echter Push zu Testzwecken.
- Live-Mods unter `ArmaReforgerWorkbench\addons` nur lesen.
- `Workshop_Waechter` (alte Fassung) bleibt unverändert stehen. Beide teilen sich die Sperre `WorkshopWaechter`.

## Erkenntnisse
- Spieler und Server kommen seit 1.0.1 von modiscover.eu: Die Nutzungsbedingungen erlauben automatische Abrufe ausdrücklich, offene Schnittstelle ohne Anmeldung (120 Abrufe je Minute), Impressum vorhanden. Vorher reforgermods.com: Schnittstelle laut robots.txt für Programme gesperrt, Zahlen mussten aus der Webseite gelesen werden.
- Dateien aus einer heruntergeladenen Zip tragen eine Markierung, und .NET lädt markierte Bibliotheken nicht: Die `.exe` startete dann gar nicht. Dagegen liegt `Enfusion Control.exe.config` mit `loadFromRemoteSources` daneben.
- `-publishAddon` nimmt nur Version, Änderungstext, Vorschaubild und Galerie. Name, Texte, Tags, Lizenz und Sichtbarkeit holt sich der Befehl von der Workshop-Seite, ein geändertes `manifest.json` im Cache wirkt nicht. Deshalb füllt `formular.py` das Publish-Fenster über die Windows-Bedienhilfen (UI Automation) aus.
- Das Publish-Fenster blockiert den Prozess, der es geöffnet hat: Solange es offen ist, beantwortet die Workbench ihm keine weitere Frage. Der Menüpunkt wird deshalb in einem eigenen Hilfsprozess gedrückt (`--publish-fenster`).
- Bei Updates trägt die Workbench Texte, Tags und Lizenz selbst ein, Vorschaubild und Galerie bleiben leer und müssen immer mit.
- Programme aus der Claude-App heraus schreiben `HKCU` in eine private Kopie. Zum Ausprobieren von „Mit Windows starten“ das Programm über den Explorer öffnen.
- Die normale Mod-Seite im Workshop kommt aus einem Zwischenspeicher, bis zu 24 Stunden alt. Nur `?t=<Zeit>` zeigt den echten Stand. Die alte Fassung meldete deshalb Live-Mods als verloren.
- `versions[].createdAt` = Zeitpunkt des Pushs, `updatedAt` = live. `asset.updatedAt` springt schon beim Eintreffen eines Uploads und belegt ihn.
- "Publishing canceled by user!" nach "uploaded successfully" schadet nicht (Chaos 2.0.23 ging danach live).
- `data.pak` enthält die Dateien unverändert (teils zlib), ein Vergleich Datei für Datei braucht keine Workbench.
