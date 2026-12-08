"""Validate the AP02 exchange package without publishing or writing user data."""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import re

import chess
import chess.pgn

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/openings/damengambit'


def read(name):
    return json.loads((BASE/name).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(rows):
    ids=[r['id'] for r in rows]
    assert len(ids)==len(set(ids)),f'Duplicate IDs: {ids}'
    return {r['id']:r for r in rows}


def replay(reference):
    b=chess.Board(reference['initial_fen'])
    for uci in reference['history_uci']:
        move=chess.Move.from_uci(uci)
        assert move in b.legal_moves,(reference['id'],uci)
        b.push(move)
    assert b.is_valid()
    assert b.fen()==reference['fen'],reference['id']
    return b


def main():
    sources=read('AP02_Quelleninventar.json')
    knowledge=read('AP02_Wissensextraktion.json')
    mechanism_data=read('AP02_Mechanismenbibliothek.json')
    matrix=read('AP02_Variantenmatrix.json')
    reference_data=read('AP02_Referenzstellungen.json')
    task_data=read('AP02_Uebungskandidaten.json')
    source_by=unique(sources['sources'])
    ref_by=unique(reference_data['items'])
    mechanism_by=unique(mechanism_data['items'])
    knowledge_by=unique(knowledge['items'])
    task_by=unique(task_data['items'])
    variant_by=unique(matrix['variants'])
    game_by=unique(reference_data['model_games'])
    all_ids=[]
    for records in [sources['sources'],reference_data['items'],mechanism_data['items'],knowledge['items'],
                    task_data['items'],reference_data['model_games'],knowledge['structure_profiles'],knowledge['pawn_break_profiles']]:
        all_ids.extend(r['id'] for r in records)
    assert len(all_ids)==len(set(all_ids)),'Cross-file ID collision'

    baseline=ROOT/'backend/data/knowledge/damengambit-0.2.2.json'
    assert digest(baseline)==sources['baseline_sha256']
    course=json.loads(baseline.read_text())
    for source in sources['sources']:
        path=source.get('path') or source.get('uri')
        if source.get('sha256'):
            assert digest(ROOT/path)==source['sha256'],f'Source changed: {path}'
    assert source_by['N09']['duplicate_of']=='N03'
    assert len({s['work_id'] for s in sources['sources'] if re.fullmatch(r'N\d{2}',s['id'])})==8
    all_annotations=[]
    for ref in ref_by.values():
        b=replay(ref)
        game=chess.pgn.read_game(io.StringIO(ref['pgn']))
        assert game and not game.errors
        assert game.end().board().fen()==b.fen()
        assert ref['variant_id'] in variant_by
        assert set(ref['mechanism_ids']) <= set(mechanism_by)
        for annotation in ref['annotations']:
            all_annotations.append(annotation['id'])
            assert annotation['requires_position_match']
            assert annotation['display_stage']=='explanation_after_answer'
            if annotation.get('to_square'):
                target=chess.parse_square(annotation['to_square'])
                if annotation['kind'] in ['blocker','weak_pawn','passed_pawn']:
                    assert b.piece_at(target),(ref['id'],annotation)
            if annotation.get('from_square'):
                start=chess.parse_square(annotation['from_square'])
                assert b.piece_at(start),(ref['id'],annotation)
                if annotation['kind']=='concrete_attack':
                    assert target in b.attacks(start)
            if annotation.get('sequence_uci'):
                branch=b.copy(stack=True)
                for uci in annotation['sequence_uci']:
                    assert chess.Move.from_uci(uci) in branch.legal_moves
                    branch.push_uci(uci)
    assert len(all_annotations)==len(set(all_annotations)),'Duplicate annotation ID'

    def references(row):
        assert set(row.get('reference_position_ids',[])) <= set(ref_by)
        assert set(row.get('mechanism_ids',[])) <= set(mechanism_by)
        for c in row.get('source_refs',[]):
            assert c['source_id'] in source_by,c
            source=source_by[c['source_id']]
            if c.get('pdf_pages'):
                assert all(1<=n<=source['pdf_pages'] for n in c['pdf_pages']),c
            assert c.get('pdf_pages') or c.get('anchor'),c
    for rows in [knowledge['items'],knowledge['structure_profiles'],mechanism_data['items'],reference_data['items']]:
        for row in rows:references(row)
    for w in knowledge['items']:
        assert w['white_plan'] and w['black_plan']
        assert w['statement_kind'] in knowledge['epistemic_kinds']
        for side in ['white','black']:
            for kind in ['immediate','potential']:
                for t in w['threats'][side][kind]:
                    if not isinstance(t,dict):continue
                    b=replay(ref_by[w['reference_position_ids'][0]])
                    for uci in t['conditional_sequence_uci']:
                        assert chess.Move.from_uci(uci) in b.legal_moves
                        b.push_uci(uci)
                    assert t['legal_sequence_checked']
    for pb in knowledge['pawn_break_profiles']:
        r=ref_by[pb['reference_position_id']]
        b=replay(r);piece=b.piece_at(chess.parse_square(pb['pawn_from']))
        assert piece and piece.piece_type==chess.PAWN
        assert piece.color==(pb['executing_side']=='white')
        assert pb['fen']==r['fen']
        references(pb)

    pairs=[]
    positive=0
    for a in matrix['assignments']:
        assert a['variant_id'] in variant_by and a['mechanism_id'] in mechanism_by
        pairs.append((a['variant_id'],a['mechanism_id']))
        references(a)
        if a['relationship'] in ['characteristic','regularly_occurring','situational']:
            positive+=1
            assert a['reference_position_ids'] and a['source_refs']
            assert all(ref_by[r]['variant_id']==a['variant_id'] for r in a['reference_position_ids'])
    assert len(pairs)==len(set(pairs))==len(variant_by)*len(mechanism_by)
    for c in matrix['comparisons']:
        if c['same_position']:
            assert len({ref_by[r]['position_key'] for r in c['references']})==1

    stream=io.StringIO((BASE/'AP02_Modellpartien.pgn').read_text())
    pgn_count=0
    while (game:=chess.pgn.read_game(stream)) is not None:
        assert not game.errors
        meta=game_by[game.headers['AP02Id']]
        board=game.board()
        for move in game.mainline_moves():
            assert move in board.legal_moves
            board.push(move)
        assert len(board.move_stack)==meta['halfmoves']
        if not meta['complete']:
            assert game.headers['Result']=='*' and not meta['result_known']
        for rid in meta['reference_position_ids']:
            rb=game.board()
            for move in list(game.mainline_moves())[:ref_by[rid]['ply']]:rb.push(move)
            assert rb.fen()==ref_by[rid]['fen']
        pgn_count+=1
    assert pgn_count==len(game_by)

    chapter_ids={c['id'] for c in course['chapters']}
    objective_ids={o['id'] for o in course['objectives']}
    existing_exercise_ids={e['id'] for e in course['exercises']}
    for ex in task_by.values():
        assert ex['existing_chapter_id'] in chapter_ids
        assert ex['existing_objective_id'] in objective_ids
        assert ex['fen']==ref_by[ex['reference_position_id']]['fen']
        assert not ex['free_text_required']
        assert set(ex['comparison_reference_ids']) <= set(ref_by)
        if ex['existing_exercise_id']:assert ex['existing_exercise_id'] in existing_exercise_ids
        if ex['format']=='single_choice':
            correct={o['id'] for o in ex['options'] if o['correct']}
            assert len(correct)==1 and correct==set(ex['solution']['correct_option_ids'])
            assert all(o['text'] and o['feedback'] for o in ex['options'])
        if ex['format']=='guided_board_sequence':
            b=replay(ref_by[ex['reference_position_id']])
            for uci in ex['solution']['accepted_sequence_uci']:
                assert chess.Move.from_uci(uci) in b.legal_moves
                b.push_uci(uci)
        if ex['format']=='square_select':
            assert all(chess.parse_square(s) in chess.SQUARES for s in ex['solution']['accepted_squares'])
        if ex['format']=='arrow_select':
            b=replay(ref_by[ex['reference_position_id']])
            for a in ex['solution']['accepted_arrows']:
                assert chess.parse_square(a['to_square']) in b.attacks(chess.parse_square(a['from_square']))
        references(ex)
    assert {e['existing_chapter_id'] for e in task_by.values()}==chapter_ids

    engine=read('AP02_Enginepruefung.json')
    assert engine['baseline_sha256']==sources['baseline_sha256']
    actual_searches=0
    for case in engine['cases']:
        b=replay(ref_by[case['reference_position_id']])
        assert b.fen()==case['fen']
        assert case['history_uci']==ref_by[case['reference_position_id']]['history_uci']
        evaluations=list(case['root_evaluations'])
        for cand in case['candidates']:
            assert chess.Move.from_uci(cand['uci']) in b.legal_moves
            assert len(cand['losses'])==len(cand['evaluations'])
            for e in cand['evaluations']:
                assert e['pv'][0]['uci']==cand['uci']
            evaluations+=cand['evaluations']
        for e in evaluations:
            assert e['complete'] and e['bound']=='exact'
            branch=b.copy(stack=True)
            for step in e['pv']:
                move=chess.Move.from_uci(step['uci'])
                assert move in branch.legal_moves
                branch.push(move)
                assert branch.fen()==step['fen_after']
        actual_searches+=len(evaluations)
    assert actual_searches==engine['search_count']
    assert task_by['UE025']['validation_status'].startswith('hold_')
    for w in knowledge['items']:
        assert set(w['validation']['engine_evidence_ids']) <= {c['id'] for c in engine['cases']}

    for path in BASE.glob('AP02_*.md'):
        width=None
        for n,line in enumerate(path.read_text().splitlines(),1):
            if line.startswith('|'):
                value=len(line.split('|'))
                assert width in [None,value],f'Table width {path.name}:{n}'
                width=value
            else:width=None
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if '://' not in target:assert (BASE/target).exists(),(path,target)
    extensions=(BASE/'AP02_Lektionserweiterungen.md').read_text()
    ap01=read('AP01_Inventar.json')
    assert all(e['id'] in extensions for c in ap01['lessons'] for e in c['required_extensions'])
    print(json.dumps(dict(status='passed',sources=len(source_by),knowledge_blocks=len(knowledge_by),
        mechanisms=len(mechanism_by),reference_positions=len(ref_by),model_records=pgn_count,
        exercises=len(task_by),positive_variant_associations=positive,engine_searches=actual_searches,
        baseline_unchanged=True,all_30_ap01_extensions_mapped=True),ensure_ascii=False,indent=2))


if __name__=='__main__':main()
