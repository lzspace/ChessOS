"""Build immutable import content from research and selected transcripts.

This prepares content and source traceability. It confers no engine or human
review status; those remain the responsibility of the release pipeline.
"""
import hashlib
import json
import sys
from pathlib import Path

import chess

PROJECT = Path(__file__).resolve().parents[1]
VERSION = '0.2.2'
sys.path.insert(0, str(PROJECT / 'backend'))
from app.knowledge_adapter import adapt
from app.knowledge import compile_package, editorial_gaps
from app.knowledge_schema import DraftPackage


TRANSCRIPTS = [
    ('T01', 'Das Damengambit Schacheröffnungen erklärt.md', 'Carlsbad structure', 'Abtauschstruktur, Entwicklungsfolge, Ne2 gegenüber Nf3 und Zentralhebel.'),
    ('T02', "How To Play The Queen's Gambit.md", 'solid foundation', 'Grundlagen zuerst, Varianten nach Voraussetzungen lernen; keine pauschalen Angriffsgarantien.'),
    ('T03', "Queen's Gambit Accepted - Mainlines with 3.Nf3, Plans & Strategies.md", 'control e5 square', 'Nf3 gegen den Hebel e5; schwarzer Zentraldruck mit c5; a6 und Isolani als bedingte Ideen.'),
    ('T04', "Queen's Gambit Accepted - Mainlines without 3.Nf3.md", 'focus on the lines without', 'Unterschiede von e3 und e4 sowie schwarzes Gegenspiel gegen d4.'),
    ('T05', 'Queen’s Gambit - Basic Ideas, Plans & Strategies.md', 'undermine', 'Zentralspannung, Läufer c8, Isolani und hängende Bauern als Strukturfragen.'),
]


def build():
    raw = json.loads((PROJECT / 'docs/openings/damengambit/Damengambit.draft.json').read_text())
    data = adapt(raw).model_dump()
    data['module']['version'] = VERSION
    data['module']['exclusions'] += [
        'Explorerstatistiken und externer ECO-Feinabgleich sind nicht enthalten; es werden keine Häufigkeiten behauptet.',
        'Illustrative gegnerische Fortsetzungen und Fehlerbeispiele sind entsprechend gekennzeichnet und keine Bestzugempfehlungen.',
        'Transkriptideen sind eigenständig paraphrasiert und stellungsbezogen eingegrenzt; keine vollständige Video-/Kursübernahme.',
        'Pilotfassung mit KI-gestütztem redaktionellem Review; kein unabhängiges menschliches Fachreview und keine empirisch bestätigte Trainingswirkung.',
    ]
    data['open_questions'] = []
    data['review_checklist'] = [
        'Quellen und Transkript-Fundstellen in der Inhaltsfassung dokumentiert.',
        'Engineprüfung wird ausschließlich durch den aktuellen Worker vergeben.',
        'Die Freigabe benennt die tatsächlich ausgeführte Prüfart; ein unabhängiges menschliches Fachreview wird nicht behauptet.',
        'Statistik/ECO sind bewusste Umfangsgrenzen und keine verdeckten Recherchebehauptungen.',
    ]
    source_map = []
    for source in data['sources']:
        source['usage'] = 'cleared'
        source['usage_note'] = ('Nur Tatsachen, Titel, Zugfolgen und eigenständige Zusammenfassungen. '
            'Keine fremden Kommentare, Kursmedien oder langen Passagen werden übernommen.')
        if source['id'] == 'S07':
            source['uri'] = 'docs/openings/damengambit/Damengambit_Pruefprotokoll.json'
        elif source['id'] == 'S01':
            source['uri'] = 'backend/data/openings/starter-1.0.0.json'
        if source['id'] in ('S02', 'S03', 'S04', 'S05', 'S08', 'S10', 'S11'):
            source['access'] = 'fulltext'
    for sid, name, anchor, use in TRANSCRIPTS:
        source_path = PROJECT / 'docs' / name
        if not source_path.exists():
            source_path = PROJECT / name
        content = source_path.read_text()
        start = content.lower().find(anchor.lower())
        if start < 0:
            raise ValueError(f'Transkriptanker nicht gefunden: {name}')
        digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
        relative = str(source_path.relative_to(PROJECT))
        data['sources'].append(dict(id=sid, uri=relative, title=Path(name).stem, author='Vom Nutzer bereitgestelltes Transkript; ursprüngliche Video-Metadaten nicht mitgeliefert',
            locator=f'Zeile 1; Zeichenbereich ab {start + 1}; Suchanker: {anchor}; SHA-256 {digest}',
            accessed_at='2026-12-01', access='fulltext', role='analysis', usage='cleared',
            usage_note='Nur eigenständige Paraphrase der stellungsbezogen geprüften Idee; keine Neuveröffentlichung des Transkripts oder Behauptung einer Kurslizenz.'))
        source_map.append(dict(id=sid, file=relative, sha256=digest, anchor=anchor, character_start=start + 1, use=use))
        data['claims'].append(dict(id='C'+sid, text=use, context='Didaktische Einordnung innerhalb des abgegrenzten Moduls; konkrete Zugfolgen werden separat legal/maschinell geprüft.',
            source_ids=[sid, 'S07'], kind='editorial_judgment', status='supported'))
    for claim in data['claims']:
        claim['status'] = 'supported'
        if claim['id'] == 'C02':
            claim['text'] = 'Die Kommentare beschreiben legal nachgespielte Brettveränderungen und bedingte Prüfroutinen; sie behaupten keine allgemeinen Zugpflichten.'
            claim['source_ids'] += ['T01', 'T02', 'T05']
        if claim['id'] == 'C04':
            claim['text'] = 'Die Stellung des weißen Königsspringers beeinflusst die Vorbereitung zentraler Hebel; ein f3/e4-Aufbau mit Ne2 ist von der hier gewählten Nf3-Linie zu unterscheiden.'
            claim['source_ids'] = ['T01', 'S07']
    chapter_texts = {
        'CH01': 'Mit 1.d4 d5 2.c4 greifst du den Zentralbauern d5 an. Vergleiche anschließend, ob Schwarz auf c4 schlägt, d5 mit e6 oder c6 stützt oder mit e5 Gegenspiel sucht. Prüfe Zentrum, Entwicklung und Königssicherheit gemeinsam. Ein angenommener Bauer ist weder ein Beweis für schwarzen Vorteil noch automatisch zurückgewonnen.',
        'CH02': 'Die Abtauschlinie cxd5 exd5 schafft die Karlsbader Struktur und halboffene Linien. Erkläre zunächst beide Entwicklungspläne. Ein vorbereiteter Minderheitsangriff kann c6 zum Ziel machen; schwarzes Zentral- und Königsflügelspiel bleibt zu beachten. Nf3 und Ne2 sind verschiedene Aufbauten. Das Transkript nennt f3/e4 besonders für Ne2; das ist keine Aufforderung, denselben Plan ungeprüft mit Nf3 zu kopieren.',
        'CH03': 'Im angenommenen Damengambit darf der Bauernrückgewinn mit Entwicklung verbunden werden. 3.Nf3 unterstützt d4 und kontrolliert e5; 3.e3 öffnet die Läuferdiagonale zum Bauern c4, während 3.e4 sofort mehr Raum beansprucht und andere konkrete Antworten zulässt. Unser Lernpfad zeigt e3 und eine Zugumstellung mit Nf3. Schwarz plant Aktivität gegen d4, oft mit c5. Ein Isolani entsteht erst durch die passenden Abtäusche, nicht allein durch den Eröffnungsnamen.',
        'CH04': 'Slawisch stützt d5 mit c6 und hält dem Läufer c8 zunächst seinen Weg frei. In der gezeigten Hauptlinie erschwert a4 eine stabile Bauernstütze b5; b5 ist dadurch nicht illegal. Vergleiche das mit dem angenommenen Damengambit und beachte, dass dieselbe Idee bei anderer Figurenentwicklung andere Folgen haben kann.',
        'CH05': 'Lerne eine konkrete geöffnete Diagonale zu erkennen, bevor du routinemäßig entwickelst. Die Lehrbeispiele enthalten absichtlich ungünstige gegnerische Antworten. Qf3 erzielt hier einen materiellen Vorteil; es gibt aber mehrere Verteidigungen, sodass nicht pauschal immer derselbe Turmgewinn erzwungen ist. Das e4-Gegenbeispiel prüft die Grenze des Musters: Ein eigener Bauer kann die Diagonale blockieren.',
        'CH06': 'Albins Gegengambit schafft nach dxe5 d4 einen Raumkeil. Prüfe vor einem Materialgewinn zuerst gegnerische Schachgebote. Die klassische Lasker-Sequenz ist eine taktische Lehrfolge, keine durchgehend optimale Verteidigungsvariante. Vergleiche fxe3 mit Bxb4 und bei der Umwandlung das Tempo: Ein Springer gibt gegen Ke2 Schach, eine Dame auf g1 hier nicht. Ein weiterführender Vergleichspfad bleibt bis zum Test verborgen.',
    }
    for chapter in data['chapters']:
        chapter['introduction'] = chapter_texts[chapter['id']]
        if chapter['id'] == 'CH05':
            chapter['path_ids'] = ['P05', 'P12', 'P13', 'P10']
    by_move = {edge['id']: edge for edge in data['moves']}
    original = {edge['id']: edge for edge in raw['moves']}
    paths = {path['id']: path for path in data['paths']}
    active = {mid for pid in ('P01', 'P02', 'P03', 'P11') for mid in paths[pid]['move_ids']}
    for edge in data['moves']:
        old = original[edge['id']]
        edge['role'] = 'repertoire' if edge['id'] in active else 'illustration'
        edge['alternatives'] = ('Die gezeigte Fortsetzung ist ein begrenztes Lernbeispiel. '
            'Weitere legale Züge sind dadurch nicht automatisch falsch; die konkrete Stellung entscheidet.')
        candidates = sorted({value['uci'] for value in old.get('alternatives', [])})
        if candidates:
            edge['alternatives'] += ' Separat untersuchte Kandidaten: '+', '.join(candidates)+'. Ihre Gleichwertigkeit wird nicht allein aus Legalität abgeleitet.'
        replies = []
        for reply in old.get('reply_examples', []):
            path = paths[reply['path_id']]
            index = path['move_ids'].index(edge['id'])
            if index + 1 < len(path['move_ids']):
                following = by_move[path['move_ids'][index+1]]
                text = following['san']+': '+following['purpose']
                if text not in replies:
                    replies.append(text)
        edge['counterplay'] = ' Gezeigte Antwortmöglichkeiten: '+' / '.join(replies) if replies else (
            'Der Lernpfad endet hier. Beide Seiten müssen anschließend Entwicklung, Königssicherheit und aktuelle Zentralspannung neu beurteilen; eine forcierte Fortsetzung wird nicht behauptet.')
        edge['why_now'] = edge['attention']+' '+edge['rule']
        if 'Bg5' == edge['san']:
            edge['why_now'] = 'Der Damenläufer kommt vor e3 heraus. Dadurch wird er in diesem Aufbau nicht durch den eigenen Bauern eingeschränkt. Die relative Fesselung muss nach jeder schwarzen Entfesselung neu beurteilt werden.'
        if edge['san'] == 'Nf3' and edge['role'] == 'repertoire':
            edge['why_now'] = 'Der Springer kontrolliert wichtige Zentralfelder und bereitet kurze Rochade vor. Die andere Route Ne2 erfordert einen eigenen, damit abgestimmten Aufbau; f3/e4 wird nicht blind übertragen.'
        if edge['san'] == 'a6' and 'P02' in old['context_path_ids']:
            edge['attention'] += ' Anders als im frühen Bauernklammern ist hier bereits entwickelt; trotzdem muss ein späteres b5 konkret berechnet werden.'
        source_claims = ['CT01', 'CT02', 'CT05']
        if any(pid in old['context_path_ids'] for pid in ('P02', 'P05', 'P10', 'P12', 'P13')):
            source_claims += ['CT03', 'CT04']
        edge['claim_ids'] = list(dict.fromkeys(edge['claim_ids']+source_claims))
    for error in data['error_patterns']:
        by_move[next(mid for mid, edge in by_move.items() if edge['from_node'] == error['node_id'] and edge['uci'] == error['move'])]['role'] = 'example_error'
        if error['id'] == 'E02':
            # First concrete best response; the historical Ke2 continuation is
            # separately labelled illustration, not forced or best defence.
            error['refutation'] = ['e3f2']
            error['explanation'] += ' Die klassische Weiterführung mit Ke2 wird separat als Beispiel gezeigt; andere legale Königsreaktionen bleiben möglich.'
    # Reach the accepted setup through the Nf3 move order discussed in T03.
    b = chess.Board(); mids = []; node_ids = {row['position_key']: row['id'] for row in data['positions']}
    def node(board):
        key = board.epd(en_passant='legal')
        if key not in node_ids:
            node_ids[key] = 'N'+hashlib.sha256(key.encode()).hexdigest()[:12]
            data['positions'].append(dict(id=node_ids[key], fen=board.fen(), position_key=key))
        return node_ids[key]
    for san in 'd4 d5 c4 dxc4 Nf3 Nf6 e3 e6 Bxc4 c5 O-O a6'.split():
        move=b.parse_san(san); from_node=node(b); before=b.copy(stack=True); b.push(move); to_node=node(b)
        existing=next((edge for edge in data['moves'] if edge['from_node']==from_node and edge['uci']==move.uci()),None)
        if existing:
            mids.append(existing['id']); continue
        purpose = {'Nf3':'Nf3 entwickelt den Springer, deckt d4 und kontrolliert e5; der Bauernrückgewinn wird kurz aufgeschoben.',
            'Nf6':'Nf6 entwickelt eine Figur und kontrolliert e4; Schwarz plant eigenes Zentralspiel.',
            'e3':'e3 öffnet die Läuferdiagonale nach c4 und stützt d4.',
            'e6':'e6 öffnet den Läufer f8 und kontrolliert d5; der Läufer c8 braucht später eine passende Route.',
            'Bxc4':'Bxc4 gewinnt den ungedeckten Bauern zurück und entwickelt den Läufer.'}[san]
        eid='M'+hashlib.sha256((before.epd(en_passant='legal')+'|'+move.uci()).encode()).hexdigest()[:12]
        edge=dict(id=eid,from_node=from_node,to_node=to_node,uci=move.uci(),san=before.san(move),purpose=purpose,
            change=f'{before.piece_at(move.from_square).symbol()}: {chess.square_name(move.from_square)} → {chess.square_name(move.to_square)}.',
            attention='Vor dem Rückgewinn Deckung, gegnerische Zentralhebel und Schachgebote prüfen.',
            counterplay='Schwarz kann nach passender Entwicklung c5 gegen d4 vorbereiten; Weiß verbindet Rückgewinn mit Entwicklung.',
            alternatives='e3 und Nf3 können zu diesem Aufbau führen; ein sofortiges e4 schafft andere konkrete Bedingungen und gehört nicht zu dieser Pfadfortsetzung.',
            why_now='Nf3 kontrolliert e5 vor dem Bauernrückgewinn; die gezeigte Zugreihenfolge ist keine einzige legale Möglichkeit.',
            typical_error='Keine allgemeine Fehlerhäufigkeit behauptet. Ein Bauernschlag ist erst nach Prüfung der konkreten Deckung sinnvoll.',
            rule='Erst den aktuellen Zentralhebel prüfen, dann Rückgewinn und Entwicklung koordinieren.',objective_id='O03',claim_ids=['CT03','CT04','C02'],role='repertoire')
        data['moves'].append(edge); mids.append(eid)
    data['paths'].append(dict(id='P14',root_id='R01',start_node=paths['P02']['start_node'],move_ids=mids,
        role='branch',selection_reason='Angenommenes Damengambit mit 3.Nf3: eigenständig formulierte Zugumstellung nach T03.',end_condition='Entwicklung und zentrale Spannung im selben Aufbau wie P02 erreicht.'))
    next(chapter for chapter in data['chapters'] if chapter['id']=='CH03')['path_ids'].append('P14')
    # Introductory chapter has its own short, fully explained entry path.
    data['paths'].append(dict(id='P15', root_id=paths['P01']['root_id'], start_node=paths['P01']['start_node'],
        move_ids=paths['P01']['move_ids'][:3], role='branch', selection_reason='Zentrum und Varianten unterscheiden: Einstieg bis 2.c4.',
        end_condition='Grundstellung nach 2.c4; die Antworten werden in den folgenden Kapiteln vertieft.'))
    next(ch for ch in data['chapters'] if ch['id']=='CH01')['path_ids']=['P15']
    distractors = {
        'X01': {'B':'Mit c4 vor allem die Diagonale d1–a4 für die Dame öffnen; der Druck auf d5 ist dabei nebensächlich.',
                'C':'Mit c4 zuerst einen geschützten Vorposten auf c3 für den Springer b1 vorbereiten; die Zentralspannung kann warten.'},
        'X05': {'B':'Mit a4 vor allem den Turm a1 aktivieren; den Bauern c4 sollte Weiß anschließend ohne weitere Vorbereitung zurücknehmen.',
                'C':'Mit a4 einen eigenen Bauernvorstoß b4 vorbereiten; die schwarze Bauernstütze b5 spielt dabei keine Rolle.'},
        'X07': {'C':'Nein, weil der weiße Bauer auf d4 die Diagonale f3–a8 blockiert.'},
        'X08': {'C':'Weiß sollte b4-b5 vor jeder weiteren Figurenentwicklung ausführen, weil der Minderheitsangriff in dieser Struktur Vorrang hat.',
                'D':'Schwarz sollte den Bauern d5 grundsätzlich nur verteidigen; zentrale Befreiungsversuche würden die Stellung unnötig öffnen.'}}
    for ex in data['exercises']:
        for option in ex.get('options',[]):
            option['text']=distractors.get(ex['id'],{}).get(option['id'],option['text'])
        if ex['id']=='X01':
            ex['explanation'] += ' c4 räumt auch c2 und öffnet damit die Diagonale d1–a4. Das ist eine Nebenwirkung; die eröffnungsspezifische Hauptidee ist der Angriff auf d5. Ein Springer auf c3 wird durch einen Bauern c4 nicht gedeckt: Dieser kontrolliert b5 und d5.'
    data['coverage'].update(content_version=VERSION,transcript_sources=[row[0] for row in TRANSCRIPTS],
        alternative_coverage='Bekannte Aufgabenlösungen und Korrekturen werden geprüft; andere legale Antworten bei Bedarf nachprüfen.',
        statistics_status='Bewusste Umfangsgrenze: keine gefilterten Häufigkeitsbehauptungen.',human_review='not_performed',review_kind='ai_assisted_editorial_pilot')
    package=DraftPackage.model_validate(data)
    compiled=compile_package(package)
    gaps=editorial_gaps(package.model_dump(),compiled)
    if gaps:
        raise ValueError(gaps)
    out=PROJECT/f'backend/data/knowledge/damengambit-{VERSION}.json'
    out.write_text(json.dumps(package.model_dump(),ensure_ascii=False,indent=2)+'\n')
    review=PROJECT/f'docs/openings/damengambit/Transkript_Abgleich_{VERSION}.json'
    review.write_text(json.dumps(dict(version=VERSION,sources=source_map,
        decisions=[
            'ASR-Fehler wie efore, III, poem und rug werden nicht als Zugnotation importiert; SAN/UCI stammt aus legalem Parserlauf.',
            'Pauschaler Turmgewinn nach Qf3 auf konkret geprüften Materialvorteil mit mehreren Verteidigungen begrenzt.',
            'Angreifende Flügelbauernzüge und Opfer ohne vollständige Brett-/Variantenangabe nicht als neue Repertoirepflicht übernommen.',
            'Aussagen wie nie gleich, unbreakable oder Tarrasch schlecht nicht als objektive Bewertungen übernommen.',
            'Ne2/f3/e4 und Nf3-Aufbau getrennt; Isolani und hängende Bauern nur nach passenden tatsächlichen Abtäuschen benennen.',
            'Originalvideo, Sprecheridentität und Zeitmarken wurden nicht erfunden; Fundstelle über Dateihash und Textanker.'
        ],review_scope='KI-gestützte redaktionelle Überarbeitung und Stellungsabgleich; kein unabhängiges menschliches Review.'),ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(file=str(out),nodes=len(compiled['nodes']),moves=len(data['moves']),paths=len(compiled['paths']),exercises=len(compiled['exercises']),gaps=gaps),ensure_ascii=False))


if __name__=='__main__':
    build()
