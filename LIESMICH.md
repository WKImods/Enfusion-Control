# Enfusion Control

Zeigt für alle Workshop-Mods von WallBangZ, was live ist, was gepusht, aber noch nicht live ist, was abgebrochen wurde und was noch nicht gepusht ist. Eingeschaltet pusht der Wächter so lange, bis die Version wirklich live ist.

## Starten
Doppelklick auf **Enfusion Control** auf dem Desktop. Nach jedem Start ist der Wächter aus und zeigt nur an. Ein zweiter Doppelklick holt das offene Fenster nach vorn.

## Die vier Stände
| Bereich | Bedeutung |
|---|---|
| Gepusht, noch nicht live | Der Balken zeigt, wie lange der Push her ist. Grün hinterlegt ist die Zeit, in der andere gerade live gehen. Hinter der roten Linie dauert es zu lange. |
| Abgebrochen | Der Upload kam nicht durch: von Hand abgebrochen, fehlgeschlagen oder Workbench vorher beendet. |
| Noch nicht gepusht | Dein Projekt ist anders als die letzte gepushte Version. Verglichen wird Datei für Datei. Bei „geschätzt“ liegt die Live-Version hier nicht, dann zählt das Dateidatum. |
| Live und aktuell | Version und Datum, seit wann sie live ist. |

Ein Klick auf eine Mod zeigt alle Pushes, die geänderten Dateien und den Link zur Workshop-Seite.

**Verloren** heißt: über 3 Stunden alt, und mindestens 3 spätere Uploads anderer sind schon live. Steht der ganze Workshop, wird gewartet.

## Der Wächter (Schalter oben rechts)
Er arbeitet nur, solange das Fenster offen und der Schalter an ist.
- Er wiederholt verlorene Pushes mit gleicher Version, gleichem Text und gleichen Bildern, bis die Version live ist. Dann ist der Auftrag beendet.
- Ist nichts Neues gebaut, wird nichts gepusht.
- Neue Versionen pusht er nur, wenn du sie über **Update pushen** in Auftrag gibst. Was du gerade baust, geht nie von selbst raus.
- Zwischen zwei Versuchen liegen mindestens 30 Minuten.

Er pusht nicht, sondern nennt den Grund, wenn
- die Mod laut Workshop nicht dem Konto von WallBangZ gehört (geprüft direkt vor jedem Push),
- die Workbench offen ist oder eine benötigte Mod noch nicht live ist,
- das Projekt seit dem verlorenen Push geändert wurde,
- die Workshop-Texte oder Galerie-Bilder auf diesem Rechner fehlen. Dann einmal über das Publish-Fenster der Workbench pushen, danach geht es hier.

Die allererste Version einer Mod geht immer über das Publish-Fenster.

## Mods
Neue Mods von WallBangZ kommen von selbst in die Liste. Bei Ghillie-Mods ist „Pushen, bis live“ an, bei allen anderen aus. Beides kannst du dort umstellen.

## Sprache
Der Knopf **English** oben schaltet alles auf Englisch, **Deutsch** wieder zurück. Die Wahl bleibt gespeichert. Mod-Namen und deine Änderungstexte werden nicht übersetzt, `protokoll.log` bleibt deutsch.

## Gut zu wissen
- Alte Fassung (`Workshop_Waechter`) und Enfusion Control laufen nie gleichzeitig.
- Alles liegt in `App\daten`. `uploads.json` bitte nicht löschen, die Workbench löscht ihre alten Logs.
- `protokoll.log` enthält alles, was gemeldet und getan wurde.
