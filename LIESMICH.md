# Enfusion Control

> **Inoffizielles Tool.** Enfusion Control gehört nicht zu Bohemia Interactive a.s. und ist nicht von Bohemia genehmigt. Bohemia Interactive, ARMA, ARMA REFORGER, ENFUSION und alle zugehörigen Logos sind Marken oder eingetragene Marken der Bohemia Interactive a.s.

Zeigt für alle Workshop-Mods von WallBangZ, was live ist, was gepusht, aber noch nicht live ist, was abgebrochen wurde und was noch nicht gepusht ist. Eingeschaltet pusht der Wächter so lange, bis die Version wirklich live ist.

![Übersicht: ein verlorener Push wird gerade neu hochgeladen](docs/bilder/uebersicht_de.png)

*Alle Bilder auf GitHub zeigen erfundene Mods und Zahlen.*

## Starten
Doppelklick auf **Enfusion Control** auf dem Desktop. Nach jedem Start ist der Wächter aus und zeigt nur an. Ein zweiter Doppelklick holt das offene Fenster nach vorn.

## Die vier Stände
| Bereich | Bedeutung |
|---|---|
| Gepusht, noch nicht live | Der Balken zeigt, wie lange der Push her ist. Grün hinterlegt ist die Zeit, in der andere gerade live gehen. Hinter der roten Linie dauert es zu lange. |
| Abgebrochen | Der Upload kam nicht durch: von Hand abgebrochen, fehlgeschlagen oder Workbench vorher beendet. |
| Noch nicht gepusht | Dein Projekt ist anders als die letzte gepushte Version. Verglichen wird Datei für Datei. Bei „geschätzt“ liegt die Live-Version hier nicht, dann zählt das Dateidatum. |
| Live und aktuell | Version und Datum, seit wann sie live ist. |

Ein Klick auf eine Mod zeigt Bild, Downloads, Bewertung, Größe, Tags, alle Pushes, die geänderten Dateien und den Link zur Workshop-Seite. Hältst du die Maus auf eine Mod, erscheint das Wichtigste davon kurz daneben. Spieler und Server kommen von reforgermods.com, dort stehen nur Mods, die gerade auf Servern laufen.

![Details einer Mod](docs/bilder/details_de.png)

**Sortieren nach** ordnet nach Name, Datum, Downloads, Bewertung, Spielern, Servern oder Größe, der Pfeil daneben dreht die Reihenfolge.

**Verloren** heißt: über 3 Stunden alt, und mindestens 3 spätere Uploads anderer sind schon live. Steht der ganze Workshop, wird gewartet.

## Der Wächter (Schalter oben rechts)
Er arbeitet nur, solange das Programm läuft und der Schalter an ist.
- Er wiederholt verlorene Pushes mit gleicher Version, gleichem Text und gleichen Bildern, bis die Version live ist. Dann ist der Auftrag beendet.
- Ist nichts Neues gebaut, wird nichts gepusht.
- Neue Versionen pusht er nur, wenn du sie über **Update pushen** in Auftrag gibst. Was du gerade baust, geht nie von selbst raus.
- Zwischen zwei Versuchen liegen mindestens 30 Minuten.

Er pusht nicht, sondern nennt den Grund, wenn
- die Mod laut Workshop nicht dem Konto von WallBangZ gehört (geprüft direkt vor jedem Push),
- die Workbench offen ist oder eine benötigte Mod noch nicht live ist,
- das Projekt seit dem verlorenen Push geändert wurde,
- die Workshop-Texte oder Galerie-Bilder auf diesem Rechner fehlen. Dann einmal über **Update pushen**, danach geht es von selbst.

## Update pushen und Erste Version pushen
Das Formular hat alle Felder des Publish-Fensters: Version, Änderungstext, Name, Vorschaubild, Galerie, Kurztext, Beschreibung, Kategorien, Tags, Lizenz und Sichtbarkeit. Bei Updates steht darin, was gerade im Workshop steht. Über dem Knopf steht immer, welchen Weg der Push nimmt:
- **Auftrag anlegen**: Version, Änderungstext und Bilder gehen ohne Workbench-Fenster raus, sobald der Wächter an ist.

![Formular für ein Update](docs/bilder/update_de.png)

- **Publish-Fenster ausfüllen**: Erste Versionen und geänderte Texte, Tags, Kategorien, Lizenz oder Sichtbarkeit nimmt die Workbench nur in ihrem eigenen Fenster an. Enfusion Control öffnet die Workbench, füllt alles aus (etwa eine Minute, so lange dort nichts anklicken) und holt das Fenster nach vorn. Du prüfst und drückst dort selbst auf **Publish**. Die Workbench muss vorher zu sein.

![Formular für die erste Version](docs/bilder/erste_version_de.png)

Grenzen: Name 30 Zeichen, Kurztext 1024, Beschreibung 5000, Bilder PNG oder JPG bis 2 MB. Für „Custom license“ muss der Text als `license.txt` im Projektordner liegen. Mitwirkende (Contributors) trägst du direkt im Workbench-Fenster ein.

## Symbol neben der Uhr
Solange Enfusion Control läuft, steht neben der Uhr ein Symbol: farbig, wenn der Wächter an ist, grau, wenn er aus ist. Linksklick öffnet das Fenster. Im Menü (Rechtsklick):
- Wächter ein- und ausschalten, Jetzt prüfen
- Fenster beim Start: normal, minimiert oder maximiert
- Mit Windows starten: ist aus, bis du es einschaltest. Der Wächter selbst bleibt auch dann aus.
- Beim Schließen hier weiterlaufen: das X schließt dann nur das Fenster, Beenden geht über das Menü.

![Menü des Symbols](docs/bilder/symbol_de.png)

## Mods
Neue Mods von WallBangZ kommen von selbst in die Liste. Bei Ghillie-Mods ist „Pushen, bis live“ an, bei allen anderen aus. Beides kannst du dort umstellen.

![Liste der Mods](docs/bilder/mods_de.png)

## Sprache
Der Knopf **English** oben schaltet alles auf Englisch, **Deutsch** wieder zurück. Die Wahl bleibt gespeichert. Mod-Namen und deine Änderungstexte werden nicht übersetzt, `protokoll.log` bleibt deutsch.

## Gut zu wissen
- Alte Fassung (`Workshop_Waechter`) und Enfusion Control laufen nie gleichzeitig.
- Alles liegt in `App\daten`. `uploads.json` bitte nicht löschen, die Workbench löscht ihre alten Logs.
- `protokoll.log` enthält alles, was gemeldet und getan wurde.
