"""Every German text must have an English one: page, scripts and the sentences of kern.py and app.py. Needs node. python tests/test_sprache.py"""
import ast, json, pathlib, re, subprocess, sys
H = pathlib.Path(__file__).parent.parent; sys.stdout.reconfigure(encoding='utf-8')
js, html = (H / 'web/app.js').read_text(encoding='utf-8'), (H / 'web/index.html').read_text(encoding='utf-8')
fest = set(re.findall(r"\bT\('((?:[^'\\]|\\.)*)'", js)) | {x for m in re.findall(r"mehrzahl(?:Gross)?\([^,]+, '([^']+)', '([^']+)'", js) for x in m} | set(re.findall(r": '([^']+)'", re.search(r'const WORT = \{(.*?)\}', js)[1] + re.search(r'const SORT = \{(.*?)\}', js)[1] + re.search(r'const SEITE = \{(.*?)\}', js)[1]))
body = re.sub(r'(?s)<script.*?</script>|<code>.*?</code>|<button id="sprache".*?</button>', '', html[html.index('<body>'):])
fest |= {re.sub(r'\s+', ' ', x).strip() for x in re.findall(r'>([^<]+)<', body)} | set(re.findall(r'(?:placeholder|aria-label)="([^"]+)"', body)); fest.discard('')
DEUTSCH = re.compile(r'[äöüßÄÖÜ]|\b(ist|nicht|der|die|das|ein|eine|wird|live|und|auf|von|bis|Push|Auftrag|Fehler|neu|unbekannt)\b')
ERLAUBT = re.compile(r'^(\.|%|-|<|https?:|[a-z_]+$|[ ,.:)(]*$)|Arma Reforger|Workshop-Waechter|WorkshopWaechter|geändert \($')
saetze = set()
for f in ('kern.py', 'app.py', 'formular.py'):
    baum = ast.parse((H / f).read_text(encoding='utf-8')); aus = set()
    for k in ast.walk(baum):
        if isinstance(k, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(k): aus.add(id(k.body[0].value))
        if isinstance(k, ast.Assign) and getattr(k.targets[0], 'id', '') in ('FRAGE', 'ALTE', 'PACKBAR', '__doc__'): aus |= {id(x) for x in ast.walk(k)}
        if isinstance(k, ast.If) and isinstance(k.test, ast.Compare) and getattr(k.test.left, 'id', '') == '__name__': aus |= {id(x) for x in ast.walk(k)}
    saetze |= {(f, k.lineno, k.value) for k in ast.walk(baum) if isinstance(k, ast.Constant) and isinstance(k.value, str) and id(k) not in aus and DEUTSCH.search(k.value)}
# pieces that only exist inside a longer sentence are put back into it
GANZ = {', Auftrag erledigt nach %d %s': ['M 1.0 ist jetzt live, Auftrag erledigt nach 1 Push', 'M 1.0 ist jetzt live, Auftrag erledigt nach 3 Pushes'], '%s %s ist jetzt live%s': ['M 1.0 ist jetzt live'], '%s von %s neu in der Liste: %s': ['1 Mod von W neu in der Liste: A', '3 Mods von W neu in der Liste: A, B'],
        'die Mod wurde seitdem geändert (%s), bitte als neue Version pushen': ['die Mod wurde seitdem geändert (1 Datei), bitte als neue Version pushen', 'die Mod wurde seitdem geändert (7 Dateien), bitte als neue Version pushen'],
        'ist gepusht, warte bis es live ist': ['M 1.0 ist gepusht, warte bis es live ist (Push 2)'], 'ließ sich nicht pushen, neuer Versuch in %d Minuten': ['M 1.0 ließ sich nicht pushen, neuer Versuch in 30 Minuten (Push 2)'],
        '%s %s nicht gepusht: %s': ['M 1.0 nicht gepusht: gehört X, nicht W'], 'Geht gerade nicht: %s.': ['Geht gerade nicht: das Vorschaubild fehlt auf diesem Rechner.'], 'Push': [], 'neu': ['neu'], 'nächster': [], '%d Mods': [], '1 Mod': [], 'nicht da': [],
        'Der Name': [], 'Der Kurztext': [], 'Die Beschreibung': [], 'Der Änderungstext': [], '%s ist zu lang: %d von höchstens %d Zeichen.': [x + ' ist zu lang: 31 von höchstens 30 Zeichen.' for x in ('Der Name', 'Der Kurztext', 'Die Beschreibung', 'Der Änderungstext')], 'Es fehlt noch: %s.': ['Es fehlt noch: Kategorien, Beschreibung, Vorschaubild.'],
        'mit diesem Push kamen neue Angaben für die Workshop-Seite (%s), die nimmt die Workbench nur im Publish-Fenster. Bitte noch einmal über „Update pushen“': ['mit diesem Push kamen neue Angaben für die Workshop-Seite (Kurztext, Beschreibung), die nimmt die Workbench nur im Publish-Fenster. Bitte noch einmal über „Update pushen“'],
        '. Trag bitte selbst ein: %s': ['M 1.0 steht im Publish-Fenster der Workbench. Prüf es dort und drück auf Publish. Trag bitte selbst ein: Kategorien, Änderungstext'], 'Änderungstext': ['Änderungstext']}
proben = []
for f, z, s in sorted(saetze):
    if s in GANZ or not ERLAUBT.search(s): proben += [(f, z, x) for x in GANZ.get(s, [re.sub(r'%\d*d', '7', s).replace('%s', 'X') + ('X' if s.endswith(' ') else '')])]
node = "const s=require(process.argv[1]);let d='';process.stdin.on('data',x=>d+=x).on('end',()=>{const [f,p]=JSON.parse(d);s.sprache('en');console.log(JSON.stringify([f.filter(x=>!(x in s.EN)),p.filter(x=>s.P(x[2])===x[2]&&!(x[2] in s.EN)),p.map(x=>s.P(x[2])),Object.keys(s.EN)]))})"
r = subprocess.run(['node', '-e', node, str(H / 'web/sprache.js')], input=json.dumps([sorted(fest), proben]).encode(), capture_output=True); assert not r.returncode, r.stderr.decode()
ohne, offen, en, alle = json.loads(r.stdout)
print(len(fest), 'page texts without English:', ohne); print(len(proben), 'sentences without English:', offen)
rest = [x for x in en if re.search(r'[äöüß]|\b(ist|nicht|wird|der|das|bitte|Dateien|Auftrag)\b', x)]; print('German left inside English sentences:', rest)
print('entries nobody uses:', [x for x in alle if x not in fest and x not in {p[2] for p in proben} and x not in js])
assert not (ohne or offen or rest); print('language ok')
