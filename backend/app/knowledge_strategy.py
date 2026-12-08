"""Structural and chess checks for editorial strategy, separate from engine evidence."""
import hashlib
import json

import chess

from .knowledge_strategy_schema import ArrowAnswer, ChoiceAnswer, ClearRay, PieceAt, SequenceAnswer, SquareAnswer


def replay(initial_fen, history):
    board = chess.Board(initial_fen)
    if not board.is_valid():
        raise ValueError('Ungültige strategische Ausgangsstellung.')
    push_line(board, history)
    return board


def push_line(board, history):
    for uci in history:
        if board.is_game_over(claim_draw=False):
            raise ValueError('Strategische Zugfolge setzt eine beendete Partie fort.')
        board.push_uci(uci)
    return board


def condition_matches(board, condition):
    if isinstance(condition, PieceAt):
        actual = board.piece_at(chess.parse_square(condition.square)) == chess.Piece.from_symbol(condition.piece)
    elif isinstance(condition, ClearRay):
        start, end = map(chess.parse_square, (condition.from_square, condition.to_square))
        if start == end or not chess.ray(start, end):
            raise ValueError('Ein Strahl benötigt zwei verschiedene, ausgerichtete Felder.')
        actual = not bool(chess.between(start, end) & board.occupied)
    return actual == condition.expected


def compile_annotation(board, annotation):
    start, target = annotation.from_square, annotation.to_square
    if annotation.kind == 'numbered_sequence':
        if start or target or not annotation.sequence_uci or annotation.executable_now or annotation.promotion:
            raise ValueError(f'Unvollständige Sequenzannotation {annotation.id}.')
        branch = board.copy(stack=True)
        steps = []
        for uci in annotation.sequence_uci:
            before = branch.fen()
            push_line(branch, [uci])
            steps.append(dict(uci=uci, fen_before=before, fen_after=branch.fen()))
        return steps
    arrows = {'strategic_direction', 'pawn_break', 'potential_threat', 'move_candidate', 'concrete_attack'}
    if annotation.sequence_uci or not target or (annotation.kind in arrows) != bool(start) or start == target:
        raise ValueError(f'Ungültige Markierungsform {annotation.id}.')
    if annotation.kind == 'concrete_attack' and chess.parse_square(target) not in board.attacks(chess.parse_square(start)):
        raise ValueError(f'Angriffspfeil {annotation.id} passt nicht zur Stellung.')
    if annotation.promotion and not annotation.executable_now:
        raise ValueError(f'Umwandlung ohne ausführbaren Zug in {annotation.id}.')
    if annotation.executable_now:
        if annotation.kind not in {'move_candidate', 'pawn_break'} or board.is_game_over(claim_draw=False):
            raise ValueError(f'Annotation {annotation.id} kann keinen Zug ausführen.')
        board.parse_uci(start + target + (annotation.promotion or ''))
    return []


def check_answer(answer, board, candidate_id):
    if isinstance(answer, ChoiceAnswer):
        options = [option.id for option in answer.options]
        valid = len(options) == len(set(options)) and answer.correct_option_id in options
    elif isinstance(answer, SequenceAnswer):
        indices = answer.learner_move_indices
        valid = indices == sorted(set(indices)) and 0 <= indices[0] and indices[-1] < len(answer.accepted_sequence_uci)
        push_line(board.copy(stack=True), answer.accepted_sequence_uci)
    elif isinstance(answer, SquareAnswer):
        valid = len(answer.accepted_squares) == len(set(answer.accepted_squares))
    elif isinstance(answer, ArrowAnswer):
        squares = [(chess.parse_square(arrow.from_square), chess.parse_square(arrow.to_square))
                   for arrow in answer.accepted_arrows]
        valid = len(squares) == len(set(squares)) and all(end in board.attacks(start) for start, end in squares)
    if not valid:
        raise ValueError(f'Ungültiger Antwortschlüssel für {candidate_id}.')


def compile_strategy(strategy, course, paths):
    if strategy.base_version == course.module.version:
        raise ValueError('Ein Strategieentwurf benötigt eine neue Inhaltsversion.')
    fields = ('works', 'files', 'passages', 'variants', 'mechanisms', 'claims', 'plan_applications', 'references',
              'structures', 'pawn_breaks', 'model_games', 'candidates', 'comparisons', 'disagreements',
              'open_questions', 'external_checks')
    index = {name: {obj.id: obj for obj in getattr(strategy, name)} for name in fields}
    index.update({name: {row.id: row for row in getattr(course, name)}
                  for name in ('paths', 'chapters', 'objectives', 'exercises')})
    for name in fields:
        if len(index[name]) != len(getattr(strategy, name)):
            raise ValueError(f'Doppelte Strategie-ID in {name}.')

    def refs(kind, ids):
        if not set(ids) <= index[kind].keys():
            raise ValueError(f'Unaufgelöster Strategieverweis auf {kind}: {sorted(set(ids) - index[kind].keys())}.')
    for name in ('mechanisms', 'claims', 'references', 'structures', 'pawn_breaks', 'model_games',
                 'candidates', 'disagreements'):
        for row in getattr(strategy, name):
            refs('passages', row.passage_ids)
    for file in strategy.files:
        refs('works', [file.work_id])
        if any(not file.pdf_pages or not 1 <= page <= file.pdf_pages for page in file.analyzed_pdf_pages):
            raise ValueError(f'Bearbeitete PDF-Seite fehlt in {file.id}.')
    for passage in strategy.passages:
        refs('files', [passage.file_id])
        pages = index['files'][passage.file_id].pdf_pages
        if not (passage.pdf_pages or passage.book_pages or passage.anchor) or any(
                not pages or not 1 <= page <= pages for page in passage.pdf_pages):
            raise ValueError(f'Keine gültige Fundstelle für {passage.id}.')
    for variant in strategy.variants:
        refs('paths', variant.existing_path_ids)
    boards, reference_facts, annotation_ids = {}, {}, set()
    for reference in strategy.references:
        refs('variants', [reference.variant_id])
        refs('mechanisms', reference.mechanism_ids)
        if reference.existing_path_id:
            refs('paths', [reference.existing_path_id])
            if not any(context['initial_fen'] == reference.initial_fen and context['history'] == reference.history_uci
                       for context in paths[reference.existing_path_id]['contexts']):
                raise ValueError(f'Referenz {reference.id} passt nicht zur Historie ihres Kurspfads.')
        if reference.model_game_id:
            refs('model_games', [reference.model_game_id])
        board = replay(reference.initial_fen, reference.history_uci)
        if (reference.ply != len(reference.history_uci) or reference.fen != board.fen()
                or reference.position_key != board.epd() or reference.side_to_move != chess.COLOR_NAMES[board.turn]):
            raise ValueError(f'Stellung und Historie widersprechen sich in {reference.id}.')
        if not all(condition_matches(board, condition) for condition in reference.conditions):
            raise ValueError(f'Brettbedingungen nicht erfüllt in {reference.id}.')
        annotations = {}
        for annotation in reference.annotations:
            if annotation.id in annotation_ids or annotation.mechanism_id not in reference.mechanism_ids:
                raise ValueError(f'Ungültige Zuordnung für Annotation {annotation.id}.')
            annotation_ids.add(annotation.id)
            annotations[annotation.id] = compile_annotation(board, annotation)
        boards[reference.id] = board
        pawns = {chess.COLOR_NAMES[color]: [chess.square_name(sq) for sq in board.pieces(chess.PAWN, color)]
                 for color in chess.COLORS}
        reference_facts[reference.id] = dict(pawns=pawns, annotation_steps=annotations)
    for evidence in strategy.external_checks:
        refs('references', [evidence.reference_position_id])
    for claim in strategy.claims:
        refs('variants', claim.variant_ids)
        refs('mechanisms', claim.mechanism_ids)
        refs('references', claim.reference_position_ids)
        refs('external_checks', claim.external_check_ids)
    for plan in strategy.plan_applications:
        refs('claims', [plan.claim_id])
        claim = index['claims'][plan.claim_id]
        if (not set(plan.reference_position_ids) <= set(claim.reference_position_ids)
                or not set(plan.mechanism_ids) <= set(claim.mechanism_ids)):
            raise ValueError(f'Plan {plan.id} passt nicht zum Aussagekontext.')
        for context in plan.reference_position_ids:
            for threat in plan.threats.immediate + plan.threats.potential + plan.threats.strategic:
                if not isinstance(threat, str):
                    push_line(boards[context].copy(stack=True), threat.conditional_sequence_uci)
    for structure in strategy.structures:
        refs('mechanisms', structure.mechanism_ids)
        refs('references', structure.reference_position_ids)
    for pawn_break in strategy.pawn_breaks:
        refs('mechanisms', [pawn_break.mechanism_id])
        refs('references', [pawn_break.reference_position_id])
        board = boards[pawn_break.reference_position_id]
        piece = board.piece_at(chess.parse_square(pawn_break.pawn_from))
        if piece != chess.Piece(chess.PAWN, pawn_break.executing_side == 'white') or pawn_break.pawn_from == pawn_break.pawn_to:
            raise ValueError(f'Bauernhebel {pawn_break.id} hat keinen passenden Ausgangsbauern.')
    for game in strategy.model_games:
        refs('variants', [game.variant_id])
        refs('mechanisms', game.mechanism_ids)
        refs('references', game.reference_position_ids)
        replay(game.initial_fen, game.mainline_uci)
        plies = len(game.mainline_uci)
        if (not game.complete and game.result != '*' or any(not section.start_ply < section.end_ply <= plies
                  for section in game.relevant_sections) or any(step.ply > plies for step in game.critical_decisions)):
            raise ValueError(f'Ungültiges Resultat oder Partieabschnitt in {game.id}.')
        for ref_id in game.reference_position_ids:
            reference = index['references'][ref_id]
            if (reference.model_game_id != game.id or reference.initial_fen != game.initial_fen
                    or reference.ply > plies or reference.history_uci != game.mainline_uci[:reference.ply]):
                raise ValueError(f'Referenz {ref_id} passt nicht zur Hauptlinie {game.id}.')
    for reference in strategy.references:
        if reference.model_game_id and reference.id not in index['model_games'][reference.model_game_id].reference_position_ids:
            raise ValueError(f'Referenz {reference.id} fehlt in ihrer Modellpartie.')
    for candidate in strategy.candidates:
        refs('chapters', [candidate.existing_chapter_id])
        refs('objectives', [candidate.existing_objective_id])
        refs('mechanisms', candidate.mechanism_ids)
        refs('references', [candidate.reference_position_id, *candidate.comparison_reference_ids])
        refs('external_checks', candidate.hold_check_ids)
        if candidate.existing_exercise_id:
            refs('exercises', [candidate.existing_exercise_id])
            if candidate.existing_family != index['exercises'][candidate.existing_exercise_id].family:
                raise ValueError(f'Wiederverwendete Übung {candidate.id} braucht ihre ursprüngliche Aufgabenfamilie.')
        elif candidate.existing_family:
            raise ValueError(f'Aufgabenfamilie von {candidate.id} ist im Kurs nicht belegt.')
        check_answer(candidate.answer, boards[candidate.reference_position_id], candidate.id)
    pairs = set()
    for assignment in strategy.coverage:
        refs('variants', [assignment.variant_id])
        refs('mechanisms', [assignment.mechanism_id])
        refs('passages', assignment.passage_ids)
        refs('references', assignment.reference_position_ids)
        key = (assignment.variant_id, assignment.mechanism_id)
        if key in pairs:
            raise ValueError(f'Doppelte Variantenabdeckung {key}.')
        pairs.add(key)
        if assignment.relationship in {'characteristic', 'regularly_occurring', 'situational'} and (
                not assignment.reference_position_ids or not assignment.passage_ids
                or not assignment.limitation.strip()
                or any(index['references'][rid].variant_id != assignment.variant_id
                       for rid in assignment.reference_position_ids)):
            raise ValueError(f'Positive Variantenabdeckung ohne passenden Beleg {key}.')
    for comparison in strategy.comparisons:
        refs('references', comparison.references)
        refs('mechanisms', comparison.mechanisms)
        same = len({boards[rid].epd() for rid in comparison.references}) == 1
        if comparison.same_position != same:
            raise ValueError(f'Stellungsvergleich widerspricht den Referenzen in {comparison.id}.')
    for disagreement in strategy.disagreements:
        refs('references', disagreement.reference_ids)
    for question in strategy.open_questions:
        refs('chapters', question.chapters)
    for lesson in strategy.lessons:
        refs('chapters', [lesson.chapter_id])
        refs('references', [lesson.reference_position_id])
        refs('plan_applications', lesson.plan_ids)
        refs('structures', lesson.structure_ids)
        refs('model_games', [lesson.model_game_id])
        refs('candidates', [lesson.candidate_id])
        candidate = index['candidates'][lesson.candidate_id]
        if (candidate.existing_chapter_id != lesson.chapter_id
                or candidate.reference_position_id != lesson.reference_position_id
                or lesson.reference_position_id not in index['model_games'][lesson.model_game_id].reference_position_ids
                or any(lesson.reference_position_id not in index[kind][key].reference_position_ids
                       for kind, ids in [('plan_applications', lesson.plan_ids), ('structures', lesson.structure_ids)]
                       for key in ids)):
            raise ValueError(f'Strategielektion {lesson.chapter_id} hat widersprüchliche Stellungskontexte.')
    canonical = json.dumps(strategy.model_dump(), sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return dict(validation=dict(checker='opening-strategy-structure-v1', status='passed',
                                scope=['references', 'legal_replay', 'answer_keys'],
                                strategy_sha256=hashlib.sha256(canonical.encode()).hexdigest()),
                reference_facts=reference_facts)
