"""Check the book-inspired drafts without modifying application data or trust.

Optional real Stockfish searches are a content preflight, not a publication
attestation. Original packages keep validations=[] and status=draft.
"""
import argparse
import hashlib
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import chess
from sqlalchemy import select, func

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'backend'))
from app.classification import classify_pair, is_exact
from app.db import Database, User, ModuleExercise, OpeningModuleVersion
from app.engine import Stockfish
from app.knowledge import compile_package, editorial_gaps, ingest, board_from_context, available, KnowledgeError
from app.knowledge_learning import public_exercise
from app.knowledge_schema import DraftPackage

DIRECTORY = PROJECT / 'backend/data/knowledge/how-to-win'


def structural_checks():
    results = []
    packages = []
    with tempfile.TemporaryDirectory(prefix='chess-htw-import-') as tmp:
        db = Database('sqlite:///' + str(Path(tmp) / 'imports.db'))
        db.create_schema_for_tests()
        try:
            with db.transaction() as s:
                actor = User(username='htw-preflight', password_hash='non-login-test-actor')
                s.add(actor); s.flush()
                for file in sorted(DIRECTORY.glob('*.json')):
                    raw = json.loads(file.read_text())
                    package = DraftPackage.model_validate(raw)
                    compiled = compile_package(package)
                    assert not raw['validations'] and raw['module']['status'] == 'draft'
                    first = ingest(s, raw, actor.id)
                    second = ingest(s, raw, actor.id)
                    assert first.id == second.id
                    assert first.status == 'draft' and not first.validation.get('passed')
                    try:
                        available(s, first.id)
                    except KnowledgeError as e:
                        assert e.status == 404
                    else:
                        raise AssertionError('Draft exposed as published content')
                    tasks = list(s.scalars(select(ModuleExercise).where(ModuleExercise.version_id == first.id)))
                    assert len(tasks) == 6
                    for task in tasks:
                        public = public_exercise(task)
                        assert not {'solutions', 'correct_option_ids', 'hints', 'explanation'} & public.keys()
                        assert len(task.data['hints']) == 3
                    # Check all mate-in-one solutions exhaustively, independently of
                    # numerical WDL saturation. Other equivalent moves remain subject
                    # to the application's actual alternative-search evaluator.
                    mates = []
                    for eid, ex in compiled['exercises'].items():
                        if ex['type'] != 'move_choice':
                            continue
                        b = board_from_context(ex['context'])
                        winning = []
                        for move in b.legal_moves:
                            branch = b.copy(); branch.push(move)
                            if branch.is_checkmate(): winning.append(move.uci())
                        if winning:
                            assert set(winning) == set(ex['solutions']), (file.name, eid, winning)
                            mates.append(eid)
                    results.append(dict(file=file.name, sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                        schema='passed', graph_and_legality='passed', isolated_import='passed',
                        duplicate_import='same_version_id', learning_catalog='draft_hidden',
                        public_task_answer_keys='hidden', exercises=len(tasks),
                        exhaustive_mate_in_one=mates, editorial_gaps=editorial_gaps(raw, compiled)))
                    packages.append((raw, compiled))
                assert s.scalar(select(func.count()).select_from(OpeningModuleVersion)) == 6
                assert s.scalar(select(func.count()).select_from(ModuleExercise)) == 36
        finally:
            db.engine.dispose()
    return results, packages


def factual_checks(packages):
    """Independent board facts underlying choice keys; no semantic-review claim."""
    modules = {raw['module']['id']: compiled for raw, compiled in packages}
    def board(slug, eid):
        return board_from_context(modules['htw-'+slug]['exercises'][eid]['context'])
    checks = {}
    def check(key, condition):
        assert condition, key
        checks[key] = True
    b = board('eroeffnung-mit-plan','X3')
    check('01-c4-controls-d5', chess.D5 in b.attacks(chess.C4))
    b = board('eroeffnung-mit-plan','X4')
    check('01-short-castle-legal', b.is_castling(b.parse_san('O-O')))
    b = board('eroeffnung-mit-plan','X5')
    b.push_san('Nf6'); b.push_san('Qxf7#')
    check('01-development-misses-mate', b.is_checkmate())
    b = board('eroeffnung-mit-plan','X6'); b.push_san('Bxc6'); b.push_san('dxc6')
    check('01-exchange-changes-pawns', b.piece_at(chess.C6) == chess.Piece(chess.PAWN,chess.BLACK))
    b = board('figurensicherheit','X3')
    check('02-queen-undefended', not b.attackers(chess.BLACK,chess.D5))
    b = board('figurensicherheit','X4')
    check('02-e5-attacked-and-defended', chess.F3 in b.attackers(chess.WHITE,chess.E5) and chess.C6 in b.attackers(chess.BLACK,chess.E5))
    b = board('figurensicherheit','X5')
    check('02-absolute-pin', b.is_pinned(chess.BLACK,chess.E7) and chess.Move.from_uci('e7c6') not in b.legal_moves)
    b = board('figurensicherheit','X6')
    check('02-relative-pin-not-absolute', not b.is_pinned(chess.BLACK,chess.F6) and chess.F6 in b.attacks(chess.G5))
    b = board('kandidaten-und-antworten','X3'); b.push_san('Nc6+')
    check('03-fork-targets', b.is_check() and {chess.E7,chess.B8} <= set(b.attacks(chess.C6)))
    b = board('kandidaten-und-antworten','X4')
    check('03-e4-threat', chess.E4 in b.attacks(chess.F6))
    b = board('kandidaten-und-antworten','X5'); b.push_san('Bxf7+'); b.push_san('Kxf7')
    check('03-check-can-lose-bishop', not b.pieces(chess.BISHOP,chess.WHITE))
    b = board('kandidaten-und-antworten','X6'); b.push_san('Nc6+')
    check('03-more-than-one-king-reply', b.legal_moves.count()>1 and b.parse_san('Kd6') in b.legal_moves)
    b = board('matt-ohne-patt','X3')
    check('04-stalemate', b.is_stalemate() and not b.is_check())
    b = board('matt-ohne-patt','X4'); b.push_san('Rf8#')
    check('04-ladder-mate', b.is_checkmate() and chess.H7 in b.attacks(chess.A7))
    b = board('matt-ohne-patt','X5'); b.push_san('Qb7#')
    check('04-queen-protected', chess.B7 in b.attacks(chess.C6) and chess.Move.from_uci('a8b7') not in b.legal_moves)
    b = board('matt-ohne-patt','X6'); b.push_san('Rh8#')
    check('04-king-rook-mate', b.is_checkmate())
    b = board('bauernendspiele','X4'); b.push_san('h8=Q'); b.push_san('Kxh8')
    check('05-promotion-can-be-captured', b.is_insufficient_material())
    b = board('bauernendspiele','X5'); b.push_san('Kb6')
    check('05-rook-pawn-draw', b.is_stalemate())
    b = board('bauernendspiele','X6')
    check('05-pawn-blocked-by-own-king', chess.Move.from_uci('e5e6') not in b.legal_moves)
    b.push_san('Kd6')
    check('05-king-supports-pawn', chess.E6 in b.attacks(chess.D6))
    b = board('stellungsplan','X1')
    check('06-open-file', not (b.pawns & chess.BB_FILE_E))
    b = board('stellungsplan','X2')
    for san in ('c4','dxc4','Bxc4'): b.push_san(san)
    check('06-break-repositions-bishop', b.piece_at(chess.C4) == chess.Piece(chess.BISHOP,chess.WHITE) and not (b.pawns & chess.BB_FILE_D & b.occupied_co[chess.BLACK]))
    b = board('stellungsplan','X3')
    check('06-mirrored-open-file', not (b.pawns & chess.BB_FILE_E) and b.parse_san('Re8') in b.legal_moves)
    b = board('stellungsplan','X4'); b.push_san('Ra7'); b.push_san('Re1#')
    check('06-activity-misses-mate', b.is_checkmate())
    b = board('stellungsplan','X5'); b.push_san('Rc1'); b.push_san('Re1+'); b.push_san('Rxe1')
    check('06-concrete-defense-remains', not b.is_check() and not b.pieces(chess.ROOK,chess.BLACK))
    return checks


def engine_checks(packages, checkpoint):
    engine = Stockfish()
    report = dict(identity=engine.identity, executed_at=datetime.now(timezone.utc).isoformat(),
        policy='htw-author-preflight-v1', searches={}, checks=[], findings=[],
        scope='Actual local content preflight; not the release worker and not a system validation status.')
    def save():
        checkpoint.parent.mkdir(parents=True,exist_ok=True)
        checkpoint.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    def search(b, budget, move=None):
        context = dict(initial_fen=b.root().fen(), history=[m.uci() for m in b.move_stack],
                       budget=budget, root_move=move.uci() if move else None)
        key = hashlib.sha256(json.dumps(context,sort_keys=True).encode()).hexdigest()
        if key not in report['searches']:
            value = engine.evaluate(b.copy(stack=True),budget,30,move)
            report['searches'][key] = dict(context=context, value=value)
            save()
        return key, report['searches'][key]['value']
    def compare(b, uci, label, budgets=(100000,1000000), error=False):
        move = chess.Move.from_uci(uci)
        grades, pairs, refs = [], [], []
        for n in budgets:
            best_key,best = search(b,n)
            same = best.get('pv') and best['pv'][0]['uci']==uci
            played_key,played = (best_key,best) if same else search(b,n,move)
            grade = classify_pair(best,played,b.turn,uci)
            grades.append(grade); pairs.append((best,played))
            refs.append(dict(budget=n,best_search=best_key,played_search=played_key,identical_root_alias=bool(same),grade=grade))
        exact = all(is_exact(v) for pair in pairs for v in pair)
        drift = abs(grades[0]['expected_loss']-grades[1]['expected_loss']) if all(g['expected_loss'] is not None for g in grades) else None
        good = exact and all(g['status']=='provisional' and g['expected_loss'] is not None and
            (g['expected_loss']>=.10 if error else g['expected_loss']<=.02 and (g['cp_loss'] is None or g['cp_loss']<=50)) for g in grades)
        passed = good and drift is not None and round(drift*2000)<=20
        entry = dict(label=label,uci=uci,role='error' if error else 'candidate',passed=passed,loss_drift=drift,evidence=refs)
        report['checks'].append(entry)
        if not passed:
            report['findings'].append(entry)
        save()
    try:
        for raw,compiled in packages:
            mid = raw['module']['id']
            for eid,ex in compiled['exercises'].items():
                if ex['type'] != 'move_choice': continue
                b = board_from_context(ex['context'])
                for uci in ex['solutions']:
                    compare(b,uci,mid+':'+eid)
            for eid,pattern in compiled['errors'].items():
                b = board_from_context(pattern['context'])
                compare(b,pattern['move'],mid+':'+eid+':bad',(1000000,3000000),True)
                for uci in pattern['better_moves']:
                    compare(b,uci,mid+':'+eid+':correction')
                b.push_uci(pattern['move'])
                if b.is_game_over(claim_draw=False):
                    assert not pattern['refutation']
                    # An immediate terminal outcome has no opponent continuation.
                    # The current release worker requires a nonempty refutation;
                    # retain this as an explicit unresolved compatibility issue.
                    report.setdefault('release_compatibility',[]).append(dict(module_id=mid,pattern=eid,
                        outcome=str(b.outcome()),finding='Current release worker requires nonempty refutation, but this legal error immediately ends in stalemate. Resolve in a new content version or extend terminal-error validation before release.'))
                for i,uci in enumerate(pattern['refutation']):
                    compare(b,uci,mid+':'+eid+f':reply{i}')
                    b.push_uci(uci)
            print(f'{mid}: Engine-Vorprüfung ausgeführt',flush=True)
        report['passed'] = not report['findings']
        save()
        return report
    finally:
        engine.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',action='store_true')
    parser.add_argument('--report',type=Path,default=PROJECT/'docs/learning/how-to-win/Pruefbericht_0.1.0.json')
    args = parser.parse_args()
    structural,packages = structural_checks()
    facts = factual_checks(packages)
    report = dict(executed_at=datetime.now(timezone.utc).isoformat(), packages=structural,
        choice_board_facts=facts, status='draft', published=False, production_database_changed=False,
        human_review='pending', source_usage_review='pending',
        release_validation='not_run; editorial gates intentionally remain closed')
    if args.engine:
        checkpoint = args.report.with_name('Engine_Vorpruefung_0.1.0.json')
        actual = engine_checks(packages,checkpoint)
        report['engine'] = dict(report=checkpoint.name,identity=actual['identity'],searches=len(actual['searches']),
            comparisons=len(actual['checks']),passed=actual['passed'],findings=actual['findings'],
            release_compatibility=actual.get('release_compatibility',[]))
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(packages=len(structural),exercises=36,board_facts=len(facts),engine=report.get('engine')),ensure_ascii=False,indent=2))
    if args.engine and not report['engine']['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
