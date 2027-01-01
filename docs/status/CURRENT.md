# Enfusion Control: Stand

## Nächste Schritte (Vorgaben des Nutzers, 01.01.2027)
1. Software fertig bauen und prüfen, `.exe`.
2. Verknüpfung "Enfusion Control" auf den Desktop legen.
3. der Nutzer testet eine Weile.
4. Erst danach: Public-Version PLANEN. Man trägt den eigenen Workshop-Namen ein, die Software prüft über die Workshop-Identität, ob es wirklich dieser Autor ist, und bietet dann dieselben Möglichkeiten. Grundlage: `AUTOR` in `kern.py` (feste ID). Offen: wie jemand nachweist, dass der Account seiner ist.

## Grenzen
- Nur der Nutzer schaltet den Wächter ein. Kein echter Push zu Testzwecken.
- Live-Mods unter `ArmaReforgerWorkbench\addons` nur lesen.
- `Workshop_Waechter` (alte Fassung) bleibt unverändert stehen. Beide teilen sich die Sperre `WorkshopWaechter`.

## Erkenntnisse
- Die normale Mod-Seite im Workshop kommt aus einem Zwischenspeicher, bis zu 24 Stunden alt. Nur `?t=<Zeit>` zeigt den echten Stand. Die alte Fassung meldete deshalb Live-Mods als verloren.
- `versions[].createdAt` = Zeitpunkt des Pushs, `updatedAt` = live. `asset.updatedAt` springt schon beim Eintreffen eines Uploads und belegt ihn.
- "Publishing canceled by user!" nach "uploaded successfully" schadet nicht (Chaos 2.0.23 ging danach live).
- `data.pak` enthält die Dateien unverändert (teils zlib), ein Vergleich Datei für Datei braucht keine Workbench.
