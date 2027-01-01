'use strict';
// German is the source. T() is for the texts of this page, P() for the sentences that come from kern.py and app.py.
// tests/test_sprache.py fails as soon as a German text has no entry here.
const EN = {
  'Bereiche': 'Sections', 'Workshop': 'Workshop', 'Mods': 'Mods', 'Protokoll': 'Log', 'Enfusion Control': 'Enfusion Control',
  'Wächter ist aus': 'Watcher is off', 'Wächter ist an': 'Watcher is on', 'Es wird nur angezeigt.': 'Display only.', 'Er pusht, bis alles live ist.': 'It pushes until everything is live.',
  'Lese den Workshop': 'Reading the Workshop', 'Jetzt prüfen': 'Check now',
  'Gepusht, noch nicht live': 'Pushed, not live yet', 'Pushen, bis live': 'Push until live', 'Abgebrochen': 'Aborted', 'Noch nicht gepusht': 'Not pushed yet', 'Live und aktuell': 'Live and up to date',
  'Die Liste kommt aus dem Workshop und ergänzt sich selbst. Entscheidend ist das Konto, nicht der Name: Mods anderer Autoren werden nie gepusht.': 'The list comes from the Workshop and grows by itself. The account decides, not the name: mods of other authors are never pushed.',
  'Name oder GUID': 'Name or GUID', 'Mods durchsuchen': 'Search mods', 'Mod': 'Mod', 'Live': 'Live', 'Projekt auf diesem Rechner': 'Project on this computer', 'Überwachen': 'Watch', 'Nur auf diesem Rechner': 'Only on this computer',
  'Seit dem letzten Start. Alles Ältere steht auf Deutsch in': 'Since the last start. Everything older is in German in',
  'Neue Version': 'New version', 'Änderungstext für die Workshop-Seite': 'Change note for the Workshop page', 'Was ist neu?': 'What is new?', 'Auftrag anlegen': 'Create job', 'Abbrechen': 'Cancel',
  'In Verarbeitung': 'Processing', 'Verloren': 'Lost', 'Workshop steht': 'Workshop is stuck', 'Unklar': 'Unclear', 'Auftrag wartet': 'Job is waiting',
  'heute {0}': 'today {0}', 'vor {0} Min': '{0} min ago', 'vor {0} Std': '{0} h ago', 'vor {0} Tagen': '{0} days ago',
  '{0} Std': '{0} h', 'Push': 'Push', 'üblich': 'usual', 'zu lange': 'too long',
  '{0} überwachen': 'Watch {0}', '{0} pushen, bis es live ist': 'Push {0} until it is live',
  'live {0}': 'live {0}', 'noch nie live': 'never live so far', 'live seit {0}': 'live since {0}',
  '1 Datei': '1 file', '{0} Dateien': '{0} files', '1 Push': '1 push', '{0} Pushes': '{0} pushes', '1 Projekt': '1 project', '{0} Projekte': '{0} projects', '1 Mod': '1 mod', '{0} Mods': '{0} mods', '1 Bild': '1 picture', '{0} Bilder': '{0} pictures',
  '{0} anders als {1}': '{0} different from {1}', '{0} neuer als der Push von {1}': '{0} newer than the push of {1}', 'Update pushen': 'Push update',
  'Version': 'Version', 'Gepusht': 'Pushed', 'Stand': 'State', 'Änderungstext': 'Change note', 'Ordner dieses Pushs öffnen': 'Open the folder of this push',
  'live': 'live', 'war live': 'was live', 'noch nicht live': 'not live yet', 'kam nie live': 'never went live', 'abgebrochen': 'aborted', 'Version unbekannt': 'version unknown', '{0}, ohne Beleg im Log': '{0}, no proof in the log',
  'Auf diesem Rechner ist kein Push dieser Mod mehr gespeichert.': 'No push of this mod is stored on this computer any more.',
  '{0}. Nur nach Dateidatum geschätzt, weil die Live-Version hier nicht zum Vergleich liegt.': '{0}. Only estimated by file date, because the live version is not here to compare with.',
  'geändert': 'changed', 'neu': 'new', 'gelöscht': 'deleted', 'neuer': 'newer', 'und {0} weitere': 'and {0} more',
  'Workshop-Seite öffnen': 'Open Workshop page', 'Auftrag {0} zurücknehmen': 'Take back job {0}', 'Kein Projekt auf diesem Rechner, deshalb nur Anzeige.': 'No project on this computer, so it is only shown.',
  'Auftrag: pushen, bis {0} live ist. Bisher {1}.': 'Job: push until {0} is live. {1} so far.', '{0} bisher.': '{0} so far.', 'Auftrag {0}': 'Job {0}', 'gepusht {0}, {1}': 'pushed {0}, {1}', 'gepusht {0}': 'pushed {0}', 'noch nicht gepusht': 'not pushed yet',
  'wird gleich gepusht': 'will be pushed in a moment', 'startet, sobald der Wächter an ist': 'starts as soon as the watcher is on', 'Außerdem {0}.': 'Also {0}.',
  '{0} kam nicht in den Workshop': '{0} did not reach the Workshop', 'Nichts zu pushen, das Projekt ist gleich mit {0}.': 'Nothing to push, the project is the same as {0}.', 'Noch einmal pushen': 'Push again', '(geschätzt)': '(estimated)',
  '{0} verloren': '{0} lost', '{0} unterwegs': '{0} on the way', '1 Auftrag wartet': '1 job waiting', '{0} Aufträge warten': '{0} jobs waiting', '{0} abgebrochen': '{0} aborted', '{0} nicht gepusht': '{0} not pushed', 'Alles live': 'Everything is live',
  'Bis ein Push live ist, dauert es gerade etwa {0} Stunden. Zuletzt ging bei anderen um {1} etwas live.': 'A push currently takes about {0} hours to go live. The last one of other authors went live at {1}.',
  'Das Tempo des Workshops ist gerade nicht lesbar, deshalb gilt nichts als verloren.': 'The speed of the Workshop cannot be read right now, so nothing counts as lost.', 'Geprüft um {0}.': 'Checked at {0}.',
  'Dazu {0} auf diesem Rechner, die noch nie im Workshop waren. Zu finden unter „Mods“.': 'Plus {0} on this computer never seen in the Workshop. See “Mods”.',
  'Noch nichts passiert.': 'Nothing happened yet.', '{0} von {1}': '{0} by {1}', 'Nichts gefunden.': 'Nothing found.', 'noch nie': 'never', 'keins, nur Anzeige': 'none, only shown', 'noch nie im Workshop': 'never in the Workshop', 'gehört {0}, wird nie gepusht': 'belongs to {0}, never pushed',
  '{0} pushen': 'Push {0}', 'Live ist {0}.': '{0} is live.', 'Dein Projekt ist gleich mit {0}, es gibt nichts Neues.': 'Your project is the same as {0}, there is nothing new.', 'Geht gerade nicht: {0}.': 'Not possible right now: {0}.',
  'Seitentexte und {0} bleiben wie beim letzten Push.': 'Page texts and {0} stay as in the last push.', 'Die Seitentexte bleiben wie beim letzten Push.': 'The page texts stay as in the last push.',
  'Der Wächter ist an und pusht sofort, dann so oft, bis die Version live ist.': 'The watcher is on and pushes right away, then as often as it takes until the version is live.', 'Gepusht wird erst, wenn du den Wächter einschaltest, dann so oft, bis die Version live ist.': 'It is only pushed once you switch the watcher on, then as often as it takes until the version is live.',
};
const WARTET = ['wartet, bis die Workbench zu ist', 'waiting until the Workbench is closed'];
const SATZ = [
  // states
  [/^(\S+) hat denselben Inhalt$/, '$1 has the same content'], [/^erwartet gegen (.+)$/, 'expected around $1'], [/^müsste jeden Moment kommen$/, 'should arrive any moment'],
  [/^nicht live, und der Push ist hier nicht belegt$/, 'not live, and there is no proof of the push here'], [/^(\d+) spätere Uploads anderer sind schon live$/, '$1 later uploads of others are live already'], [/^bei anderen kommt auch nichts durch, warten$/, 'nothing gets through for others either, waiting'],
  [/^Upload fehlgeschlagen$/, 'upload failed'], [/^von Hand abgebrochen$/, 'canceled by hand'], [/^Workbench vorher beendet$/, 'Workbench was closed too early'],
  [/^ein späterer Push ist belegt, aber seine Version ist hier nicht mehr bekannt$/, 'a later push is proven, but its version is not known here any more'], [/^der Vergleich mit anderen Uploads ist gerade nicht möglich$/, 'comparing with other uploads is not possible right now'],
  [/^live war schon (\S+), der Workshop zeigt das gerade nicht$/, '$1 was live already, the Workshop does not show it right now'], [/^keine Workshop-Seite und kein Push gefunden$/, 'no Workshop page and no push found'],
  // what speaks against a push
  [/^kein eindeutiger Projektordner auf diesem Rechner$/, 'no single project folder on this computer'], [/^im Projekt liegt noch (.+), das darf nicht mit in den Workshop$/, '$1 is still in the project and must not go to the Workshop'],
  [/^die Workshop-Texte fehlen auf diesem Rechner, diese Mod bitte einmal über das Publish-Fenster der Workbench pushen$/, 'the Workshop texts are missing on this computer, please push this mod once through the publish window of the Workbench'],
  [/^eine Mod, die sie braucht, fehlt auf diesem Rechner: (.+)$/, 'a mod it needs is missing on this computer: $1'], [/^das Vorschaubild fehlt auf diesem Rechner$/, 'the preview picture is missing on this computer'],
  [/^zur Mod gehören (\d+) Galerie-Bilder, hier liegen nur (\d+), bitte über das Publish-Fenster der Workbench pushen$/, 'the mod has $1 gallery pictures, only $2 are here, please push through the publish window of the Workbench'],
  [/^der Ordner des Pushs wurde inzwischen überschrieben$/, 'the folder of the push has been overwritten since'], [/^die Mod wurde seitdem geändert \(1 Datei\), bitte als neue Version pushen$/, 'the mod has changed since (1 file), please push it as a new version'], [/^die Mod wurde seitdem geändert \((\d+) Dateien\), bitte als neue Version pushen$/, 'the mod has changed since ($1 files), please push it as a new version'],
  [/^nicht im Workshop, und kein eigener Push belegt$/, 'not in the Workshop, and no own push is proven'], [/^gehört (.+), nicht (.+)$/, 'belongs to $1, not $2'], [/^ist schon live$/, 'is live already'],
  [/^nächster Versuch um (.+)$/, 'next try at $1'], [/^wartet, bis die Workbench zu ist$/, WARTET[1]], [/^wartet auf (.+)$/, 'waiting for $1'], [/^inzwischen hat sich etwas getan, nächste Runde$/, 'something changed in the meantime, next round'],
  [/^der Workshop antwortet nicht, kein Push ohne Autor-Prüfung \((.*)\)$/, 'the Workshop does not answer, no push without checking the author ($1)'],
  // answers of the push window
  [/^Diese Mod gehört nicht (.+)\.$/, 'This mod does not belong to $1.'], [/^Die erste Version einer Mod geht nur über das Publish-Fenster der Workbench\.$/, 'The first version of a mod only works through the publish window of the Workbench.'],
  [/^Die Version braucht die Form 1\.2\.3\.$/, 'The version needs the form 1.2.3.'], [/^Die Version muss höher sein als (.+)\.$/, 'The version must be higher than $1.'], [/^Es gibt nichts Neues zu pushen, das Projekt ist gleich mit (.+)\.$/, 'There is nothing new to push, the project is the same as $1.'], [/^Geht gerade nicht: (.+)\.$/, 'Not possible right now: $P1.'],
  // messages
  [/^(.+) ist jetzt live, Auftrag erledigt nach 1 Push$/, '$1 is live now, job done after 1 push'], [/^(.+) ist jetzt live, Auftrag erledigt nach (\d+) Pushes$/, '$1 is live now, job done after $2 pushes'], [/^(.+) ist jetzt live$/, '$1 is live now'], [/^(.+) ging verloren$/, '$1 got lost'],
  [/^1 Mod von (.+) neu in der Liste: (.+)$/, '1 mod by $1 new in the list: $2'], [/^(\d+) Mods von (.+) neu in der Liste: (.+)$/, '$1 mods by $2 new in the list: $3'], [/^Workshop-Liste nicht lesbar: (.+)$/, 'Workshop list cannot be read: $1'],
  [/^Auftrag: (.+) pushen, bis es live ist$/, 'Job: push $1 until it is live'], [/^Auftrag zurückgenommen: (.+)$/, 'Job taken back: $1'], [/^(.+): nichts Neues mehr zu pushen, Auftrag (\S+) beendet$/, '$1: nothing new to push any more, job $2 ended'], [/^(.+?) nicht gepusht: (.+)$/, '$1 not pushed: $P2'],
  [/^(.+) wird hochgeladen$/, '$1 is being uploaded'], [/^(.+) ist oben, der Workshop verarbeitet$/, '$1 is uploaded, the Workshop is processing it'],
  [/^(.+) ist gepusht, warte bis es live ist \(Push (\d+)\)$/, '$1 is pushed, waiting until it is live (push $2)'], [/^(.+) ließ sich nicht pushen, neuer Versuch in (\d+) Minuten \(Push (\d+)\)$/, '$1 could not be pushed, next try in $2 minutes (push $3)'],
  [/^(.+) gestoppt, es wurde nichts hochgeladen$/, '$1 stopped, nothing was uploaded'], [/^(.+) gestoppt, im Projekt wurde während des Packens gespeichert$/, '$1 stopped, something was saved in the project while packing'], [/^(.+) lädt schon hoch, dieser Push wird noch fertig$/, '$1 is uploading already, this push will still finish'],
  [/^Die Datei (\S+) ist nicht lesbar\. Bis sie wieder stimmt, wird nichts gepusht und nichts überschrieben\.$/, 'The file $1 cannot be read. Until that is fixed, nothing is pushed and nothing is overwritten.'],
  [/^Antwort aus einem Zwischenspeicher, (.+) Sekunden alt$/, 'answer out of a cache, $1 seconds old'], [/^Antwort ohne Mod$/, 'answer without a mod'], [/^kein vollständiges Manifest$/, 'no complete manifest'],
  [/^Wächter ausgeschaltet$/, 'Watcher switched off'], [/^Wächter eingeschaltet$/, 'Watcher switched on'], [/^Wächter ausgeschaltet, nur noch Anzeige$/, 'Watcher switched off, only showing'], [/^Fehler in dieser Runde: (.*)$/, 'Error in this round: $1'],
  [/^Der Workshop ist gerade nicht lesbar \((.*)\)\. Nächster Versuch in (\d+) Minuten\.$/, 'The Workshop cannot be read right now ($1). Next try in $2 minutes.'],
];
let SPRACHE = 'de';
const fuellen = (s, a) => s.replace(/\{(\d)\}/g, (_, i) => a[i]);
const T = (de, ...a) => fuellen(SPRACHE === 'en' && EN[de] || de, a);
function P(de) {
  if (SPRACHE !== 'en' || !de) return de;
  if (EN[de]) return EN[de];
  for (const [muster, en] of SATZ) {
    const m = muster.exec(de);
    if (m) return en.replace(/\$(P?)(\d)/g, (_, p, i) => p ? P(m[i]) : m[i]);      // $P1: the part is a sentence of its own
  }
  return de;
}
if (typeof module !== 'undefined') module.exports = { EN, T, P, sprache: s => { SPRACHE = s; } };
