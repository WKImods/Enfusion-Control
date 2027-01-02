'use strict';
// German is the source. T() is for the texts of this page, P() for the sentences that come from kern.py and app.py.
// tests/test_sprache.py fails as soon as a German text has no entry here.
const EN = {
  'Bereiche': 'Sections', 'Workshop': 'Workshop', 'Mods': 'Mods', 'Protokoll': 'Log', 'Enfusion Control': 'Enfusion Control',
  'Wächter ist aus': 'Watcher is off', 'Wächter ist an': 'Watcher is on', 'Es wird nur angezeigt.': 'Display only.', 'Er pusht, bis alles live ist.': 'It pushes until everything is live.',
  'Inoffizielles Tool, nicht von Bohemia Interactive. ARMA, ARMA REFORGER und ENFUSION sind Marken der Bohemia Interactive a.s.': 'Unofficial tool, not made by Bohemia Interactive. ARMA, ARMA REFORGER and ENFUSION are trademarks of Bohemia Interactive a.s.',
  'Lese den Workshop': 'Reading the Workshop', 'Jetzt prüfen': 'Check now',
  'Gepusht, noch nicht live': 'Pushed, not live yet', 'Pushen, bis live': 'Push until live', 'Abgebrochen': 'Aborted', 'Noch nicht gepusht': 'Not pushed yet', 'Live und aktuell': 'Live and up to date',
  'Die Liste kommt aus dem Workshop und ergänzt sich selbst. Entscheidend ist das Konto, nicht der Name: Mods anderer Autoren werden nie gepusht.': 'The list comes from the Workshop and grows by itself. The account decides, not the name: mods of other authors are never pushed.',
  'Wie heißt du im Workshop?': 'What is your name in the Workshop?', 'Name im Workshop oder Link zu einer Mod': 'Name in the Workshop or link to a mod', 'Suchen': 'Search', 'Zurück': 'Back', 'Anderer Name': 'Other name', 'Noch einmal prüfen': 'Check again',
  'Enfusion Control kümmert sich nur um die Mods von einem Konto. Gib deinen Namen so ein, wie er im Workshop steht, oder den Link zu einer deiner Mods.': 'Enfusion Control only looks after the mods of one account. Enter your name as it is written in the Workshop, or the link to one of your mods.',
  'Solange zeigt Enfusion Control alles an, pusht aber nichts. So geht es: Starte die Workbench mit deinem Konto, öffne irgendeine Welt und drück einmal auf Play. Dabei schreibt sie dein Konto ins Log.': 'For now Enfusion Control shows everything but pushes nothing. What to do: start the Workbench with your account, open any world and press Play once. It writes your account into its log then.',
  'In deiner Workbench angemeldet': 'Signed in to your Workbench', 'Das bin ich': 'This is me', 'Trotzdem nehmen': 'Use it anyway', 'Unter diesem Namen gibt es noch keine Mod im Workshop. Stimmt die Schreibweise?': 'There is no mod under this name in the Workshop yet. Is it spelled correctly?', 'Der Workshop antwortet nicht': 'The Workshop does not answer',
  'Sortieren nach': 'Sort by', 'Ghillie zuerst': 'Ghillie first', 'Name': 'Name', 'Live seit': 'Live since', 'Erste Version': 'First version', 'Downloads': 'Downloads', 'Bewertung': 'Rating', 'Spieler': 'Players', 'Server': 'Servers', 'Größe': 'Size',
  'absteigend': 'descending', 'aufsteigend': 'ascending', '1 Download': '1 download', '{0} Downloads': '{0} downloads', '{0} auf {1}': '{0} on {1}', '1 Spieler': '1 player', '{0} Spieler': '{0} players', '1 Server': '1 server', '{0} Servern': '{0} servers',
  '{0} % aus {1}': '{0} % of {1}', '1 Stimme': '1 vote', '{0} Stimmen': '{0} votes', 'Spielversion': 'Game version', 'Rang': 'Rank', 'Szenarien': 'Scenarios', 'Lizenz': 'License', 'Braucht': 'Needs', 'Oft zusammen mit': 'Often used with', 'Tags': 'Tags', 'Vollste Server': 'Fullest servers',
  'Workshop, Stand {0}.': 'Workshop as of {0}.', 'Spieler und Server von reforgermods.com, Stand {0}.': 'Players and servers from reforgermods.com as of {0}.', 'reforgermods.com führt diese Mod gerade nicht.': 'reforgermods.com does not list this mod right now.', 'Auf reforgermods.com ansehen': 'View on reforgermods.com',
  'Name oder GUID': 'Name or GUID', 'Mods durchsuchen': 'Search mods', 'Mod': 'Mod', 'Live': 'Live', 'Projekt auf diesem Rechner': 'Project on this computer', 'Überwachen': 'Watch', 'Nur auf diesem Rechner': 'Only on this computer',
  'Seit dem letzten Start. Alles Ältere steht auf Deutsch in': 'Since the last start. Everything older is in German in',
  'Was ist neu?': 'What is new?', 'Auftrag anlegen': 'Create job', 'Abbrechen': 'Cancel',
  'In Verarbeitung': 'Processing', 'Verloren': 'Lost', 'Workshop steht': 'Workshop is stuck', 'Unklar': 'Unclear', 'Auftrag wartet': 'Job is waiting',
  'heute {0}': 'today {0}', 'vor {0} Min': '{0} min ago', 'vor {0} Std': '{0} h ago', 'vor {0} Tagen': '{0} days ago',
  '{0} Std': '{0} h', 'Push': 'Push', 'üblich': 'usual', 'zu lange': 'too long',
  '{0} überwachen': 'Watch {0}', '{0} pushen, bis es live ist': 'Push {0} until it is live',
  'live {0}': 'live {0}', 'noch nie live': 'never live so far', 'live seit {0}': 'live since {0}',
  '1 Datei': '1 file', '{0} Dateien': '{0} files', '1 Push': '1 push', '{0} Pushes': '{0} pushes', '1 Projekt': '1 project', '{0} Projekte': '{0} projects', '1 Mod': '1 mod', '{0} Mods': '{0} mods',   '{0} anders als {1}': '{0} different from {1}', '{0} neuer als der Push von {1}': '{0} newer than the push of {1}', 'Update pushen': 'Push update',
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
  'Anderes Bild wählen': 'Choose another picture', 'Bild wählen': 'Choose picture', 'Bild entfernen': 'Remove picture', 'Bilder hinzufügen': 'Add pictures', 'Vorschaubild': 'Preview picture', 'Galerie': 'Gallery', 'Beschreibung': 'Description', 'Kurztext': 'Summary', 'Kategorien': 'Categories', 'Sichtbarkeit': 'Visibility', 'Tags, mit Leerzeichen getrennt': 'Tags, separated by spaces',
  'Workshop-Seite: Name, Bilder, Texte, Kategorien, Lizenz': 'Workshop page: name, pictures, texts, categories, license', 'Publish-Fenster ausfüllen': 'Fill in publish window', 'Erste Version pushen': 'Push first version', 'Workshop-Seite ändern': 'Change Workshop page',
  'Diese Mod war noch nie im Workshop, dort fehlen also noch Bilder, Beschreibung und Lizenz.': 'This mod was never in the Workshop, so pictures, description and license are still missing there.', 'Mit diesen Angaben wird sie veröffentlicht.': 'It will be released with what you enter here.',
  'Die erste Version nimmt die Workbench nur in ihrem Publish-Fenster an.': 'The Workbench only takes the first version in its publish window.', 'Diese Mod geht gerade nur über das Publish-Fenster der Workbench.': 'This mod currently only works through the publish window of the Workbench.', 'Diese Änderungen nimmt die Workbench nur in ihrem Publish-Fenster an: {0}.': 'The Workbench only takes these changes in its publish window: {0}.',
  'Enfusion Control öffnet es und füllt alles aus, das dauert etwa eine Minute. Dort prüfst du es und drückst selbst auf Publish.': 'Enfusion Control opens it and fills in everything, which takes about a minute. There you check it and press Publish yourself.', 'Texte und Lizenz bleiben, wie sie im Workshop stehen.': 'Texts and license stay as they are in the Workshop.',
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
  // whose mods
  [/^trag zuerst deinen Workshop-Namen ein$/, 'enter your Workshop name first'], [/^in der Workbench ist ein anderes Konto angemeldet, nicht (.+)$/, 'another account is signed in to the Workbench, not $1'], [/^es ist noch nicht bestätigt, dass (.+) dein Konto ist$/, 'it is not confirmed yet that $1 is your account'],
  [/^Der Workshop antwortet gerade nicht \((.*)\)\.$/, 'The Workshop does not answer right now ($1).'], [/^Im Workshop gibt es keine Mod von „(.+)“\. Achte auf die genaue Schreibweise oder nimm den Link zu einer deiner Mods\.$/, 'There is no mod by “$1” in the Workshop. Check the exact spelling or use the link to one of your mods.'],
  [/^Bitte such noch einmal\.$/, 'Please search again.'], [/^Autor ist jetzt (.+)$/, 'The author is now $1'], [/^Konto bestätigt: (.+)$/, 'Account confirmed: $1'], [/^Der Wächter geht erst an, wenn dein Konto bestätigt ist$/, 'The watcher can only be switched on once your account is confirmed'],
  // what speaks against a push
  [/^Arma Reforger oder die Arma Reforger Tools wurden auf diesem Rechner nicht gefunden$/, 'Arma Reforger or the Arma Reforger Tools were not found on this computer'],
  [/^kein eindeutiger Projektordner auf diesem Rechner$/, 'no single project folder on this computer'], [/^im Projekt liegt noch (.+), das darf nicht mit in den Workshop$/, '$1 is still in the project and must not go to the Workshop'],
  [/^die Workshop-Texte fehlen auf diesem Rechner, bitte einmal über „Update pushen“ gehen$/, 'the Workshop texts are missing on this computer, please go through “Push update” once'],
  [/^eine Mod, die sie braucht, fehlt auf diesem Rechner: (.+)$/, 'a mod it needs is missing on this computer: $1'], [/^das Vorschaubild fehlt auf diesem Rechner$/, 'the preview picture is missing on this computer'],
  [/^zur Mod gehören (\d+) Galerie-Bilder, hier liegen nur (\d+), bitte einmal über „Update pushen“ gehen$/, 'the mod has $1 gallery pictures, only $2 are here, please go through “Push update” once'],
  [/^der Ordner des Pushs wurde inzwischen überschrieben$/, 'the folder of the push has been overwritten since'], [/^die Mod wurde seitdem geändert \(1 Datei\), bitte als neue Version pushen$/, 'the mod has changed since (1 file), please push it as a new version'], [/^die Mod wurde seitdem geändert \((\d+) Dateien\), bitte als neue Version pushen$/, 'the mod has changed since ($1 files), please push it as a new version'],
  [/^die Mod wurde noch nie über den Workshop veröffentlicht, deshalb gibt es dort keine Bilder, keine Beschreibung und keine Lizenz\. Trag das unter „Erste Version pushen“ ein$/, 'the mod was never released on the Workshop, so there are no pictures, no description and no license there. Enter them with “Push first version”'],
  [/^mit diesem Push kamen neue Angaben für die Workshop-Seite \((.+)\), die nimmt die Workbench nur im Publish-Fenster\. Bitte noch einmal über „Update pushen“$/, 'this push brought new details for the Workshop page ($L1), the Workbench only takes them in its publish window. Please go through “Push update” again'],
  [/^gehört (.+), nicht (.+)$/, 'belongs to $1, not $2'], [/^ist schon live$/, 'is live already'],
  [/^die ausgewählten Bilder sind nicht mehr da, bitte neu beauftragen$/, 'the chosen pictures are gone, please create the job again'], [/^der Workshop antwortet nicht \((.*)\)$/, 'the Workshop does not answer ($1)'],
  [/^nächster Versuch um (.+)$/, 'next try at $1'], [/^wartet, bis die Workbench zu ist$/, WARTET[1]], [/^wartet auf (.+)$/, 'waiting for $1'], [/^inzwischen hat sich etwas getan, nächste Runde$/, 'something changed in the meantime, next round'],
  [/^der Workshop antwortet nicht, kein Push ohne Autor-Prüfung \((.*)\)$/, 'the Workshop does not answer, no push without checking the author ($1)'],
  // answers of the push window
  [/^Diese Mod gehört nicht (.+)\.$/, 'This mod does not belong to $1.'], [/^Geht noch nicht: (.+)\.$/, 'Not possible yet: $P1.'],
  [/^Gerade läuft ein Push\. Versuch es danach noch einmal\.$/, 'A push is running. Please try again after it.'],
  [/^Öffne das Fenster bitte noch einmal\.$/, 'Please open this window again.'], [/^Die Workbench ist schon offen\. Schließ sie bitte zuerst\.$/, 'The Workbench is already open. Please close it first.'], [/^die Bilder sind nicht lesbar \((.*)\)$/, 'the pictures cannot be read ($1)'],
  [/^Der Name ist zu lang: (\d+) von höchstens (\d+) Zeichen\.$/, 'The name is too long: $1 of at most $2 characters.'], [/^Der Kurztext ist zu lang: (\d+) von höchstens (\d+) Zeichen\.$/, 'The summary is too long: $1 of at most $2 characters.'], [/^Die Beschreibung ist zu lang: (\d+) von höchstens (\d+) Zeichen\.$/, 'The description is too long: $1 of at most $2 characters.'], [/^Der Änderungstext ist zu lang: (\d+) von höchstens (\d+) Zeichen\.$/, 'The change note is too long: $1 of at most $2 characters.'],
  [/^Es fehlt noch: (.+)\.$/, 'Still missing: $L1.'], [/^Diese Auswahl kennt die Workbench nicht\.$/, 'The Workbench does not know this choice.'], [/^Für „Custom license“ muss der Lizenztext als license\.txt im Projektordner liegen\.$/, 'For “Custom license” the license text has to be in the project folder as license.txt.'],
  [/^Das Bild (.+) ist nicht lesbar, es gehen nur PNG und JPG\.$/, 'The picture $1 cannot be read, only PNG and JPG work.'], [/^Das Bild (.+) ist größer als (\d+) MB\.$/, 'The picture $1 is larger than $2 MB.'],
  // publish window of the Workbench
  [/^(.+): die Workbench geht auf$/, '$1: opening the Workbench'], [/^(.+): das Publish-Fenster wird ausgefüllt$/, '$1: filling in the publish window'], [/^(.+): die Workbench wurde ohne Push geschlossen$/, '$1: the Workbench was closed without a push'],
  [/^(.+) steht im Publish-Fenster der Workbench\. Prüf es dort und drück auf Publish\. Trag bitte selbst ein: (.+)$/, '$1 is in the publish window of the Workbench. Check it there and press Publish. Please enter yourself: $L2'], [/^(.+) steht im Publish-Fenster der Workbench\. Prüf es dort und drück auf Publish$/, '$1 is in the publish window of the Workbench. Check it there and press Publish'],
  [/^(.+) ist oben, der Workshop verarbeitet\. Die Workbench kannst du schließen$/, '$1 is uploaded, the Workshop is processing it. You can close the Workbench'],
  [/^die Workbench ist schon offen, schließ sie bitte zuerst$/, 'the Workbench is already open, please close it first'], [/^die Workbench wurde beendet$/, 'the Workbench was closed'], [/^das Publish-Fenster ging nicht auf$/, 'the publish window did not open'], [/^die Workbench meldet: (.+)$/, 'the Workbench says: $1'],
  [/^Die Version braucht die Form 1\.2\.3\.$/, 'The version needs the form 1.2.3.'], [/^Die Version muss höher sein als (.+)\.$/, 'The version must be higher than $1.'], [/^Es gibt nichts Neues zu pushen, das Projekt ist gleich mit (.+)\.$/, 'There is nothing new to push, the project is the same as $1.'], [/^Geht gerade nicht: (.+)\.$/, 'Not possible right now: $P1.'],
  // messages
  [/^(.+): (.+) ist schon gepusht, Auftrag (.+) beendet$/, '$1: $2 is pushed already, job $3 ended'],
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
    if (m) return en.replace(/\$([PL]?)(\d)/g, (_, p, i) => p === 'P' ? P(m[i]) : p ? m[i].split(', ').map(x => EN[x] || x).join(', ') : m[i]);      // $P1: a sentence of its own, $L1: a list of names
  }
  return de;
}
if (typeof module !== 'undefined') module.exports = { EN, T, P, sprache: s => { SPRACHE = s; } };
