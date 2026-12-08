"""Compile and assess strategy exercises attached to an immutable course version."""
from types import SimpleNamespace

import chess

from .engine import EngineError
from .knowledge import KnowledgeError, board_from_context
from .knowledge_chapter_guides import is_reserved_reference, reserved_positions
from .knowledge_strategy import check_answer
from .knowledge_strategy_schema import ArrowAnswer, SequenceAnswer, SquareAnswer
from .openings import position_key
from .training import threats

FORMATS = {
    'threat': 'arrow_select', 'direction': 'region', 'key_square': 'square_select',
    'development': 'move', 'maneuver': 'guided_board_sequence', 'pawn_break': 'move',
    'prophylaxis': 'move', 'plan': 'choice', 'comparison': 'comparison',
    'mistake': 'square_select', 'transfer': 'choice', 'sparring': 'sparring',
}
REGIONS = {'queenside': 'Damenflügel', 'center': 'Zentrum', 'kingside': 'Königsflügel'}
ANSWER_FIELDS = {
    'region': 'regions', 'square_select': 'accepted_squares',
    'choice': 'correct_option_ids', 'comparison': 'correct_reference_ids',
}
PRACTICE_ENGINE_BUDGETS = (100_000, 500_000)


def practice_engine_cases(tasks):
    for task in tasks.values():
        board = board_from_context(task['context'])
        answer = task['answer']
        fmt = answer['format']
        if fmt == 'move':
            for item in answer['moves']:
                yield f'{task["id"]}:0:{item["uci"]}', board, item['uci']
        elif fmt == 'sparring':
            for uci in answer['goal_moves']:
                yield f'{task["id"]}:0:{uci}', board, uci
        elif fmt == 'guided_board_sequence':
            for ply, uci in enumerate(answer['accepted_sequence_uci']):
                if ply in answer['learner_move_indices']:
                    yield f'{task["id"]}:{ply}:{uci}', board.copy(stack=True), uci
                board.push_uci(uci)


def practice_move_loss(board, best, played):
    from .classification import is_exact

    if not is_exact(best) or not is_exact(played):
        raise ValueError('Unvollständige Suche.')
    first, second = best['score_white'], played['score_white']
    if first['type'] != 'cp' or second['type'] != 'cp':
        raise ValueError('Mattbewertung gesondert prüfen.')
    loss = (first['value'] - second['value']) * (1 if board.turn else -1)
    if not -50 <= loss <= 50:
        raise ValueError(f'Engineabweichung {loss} cp überschreitet die Toleranz.')
    return loss


def play(board, history):
    steps = []
    for uci in history:
        if board.is_game_over(claim_draw=False):
            raise ValueError('Die Stellung ist bereits beendet.')
        move = board.parse_uci(uci)
        san = board.san(move)
        board.push(move)
        steps.append(dict(uci=uci, san=san, fen_after=board.fen()))
    return steps


def compile_practice(strategy, course, paths, exercises):
    references = {ref.id: ref for ref in strategy.references}
    chapters = {chapter.id: chapter for chapter in course.chapters}
    mechanisms = {mechanism.id: mechanism for mechanism in strategy.mechanisms}
    candidates = {candidate.id: candidate for candidate in strategy.candidates}
    works = {work.id: work for work in strategy.works}
    files = {file.id: file for file in strategy.files}
    passages = {passage.id: passage for passage in strategy.passages}
    reserved = reserved_positions(strategy.chapter_guides or [], paths, exercises)
    known = {position_key(context['fen']) for path in paths.values() for context in path['contexts']}
    known.update(ref.position_key for ref in references.values())
    for game in strategy.model_games:
        board = chess.Board(game.initial_fen)
        known.add(position_key(board.fen()))
        known.update(position_key(step['fen_after']) for step in play(board, game.mainline_uci))

    def reference(ref_id):
        ref = references[ref_id]
        if is_reserved_reference(ref, paths, reserved):
            raise ValueError(f'Kursübung verwendet die reservierte Stellung {ref_id}.')
        return ref

    def source(passage_id):
        passage = passages[passage_id]
        work = works[files[passage.file_id].work_id]
        return dict(title=work.title, authors=work.authors, anchor=passage.anchor,
                    book_pages=passage.book_pages, pdf_pages=passage.pdf_pages)

    compiled = {}
    for entry in strategy.practice_exercises:
        ref = reference(entry.reference_id)
        if (entry.id in compiled or entry.id in exercises or entry.answer.format != FORMATS[entry.kind]
                or entry.objective_id not in chapters[entry.chapter_id].objective_ids
                or len(set(entry.mechanism_ids)) != len(entry.mechanism_ids)
                or not set(entry.mechanism_ids) <= set(ref.mechanism_ids)
                or not all(text.strip() for text in (entry.prompt, entry.hint, entry.explanation))):
            raise ValueError(f'Ungültige Aufgabenmerkmale für {entry.id}.')
        if entry.candidate_id:
            candidate = candidates[entry.candidate_id]
            if (candidate.editorial_hold or candidate.hold_check_ids or candidate.existing_exercise_id
                    or candidate.reference_position_id != ref.id
                    or candidate.existing_chapter_id != entry.chapter_id):
                raise ValueError(f'Kandidat {candidate.id} kann nicht für {entry.id} übernommen werden.')

        if bool(entry.continuation_uci) != (entry.kind == 'transfer'):
            raise ValueError(f'Transferaufgabe {entry.id} braucht eine eigene Stellung.')
        context = dict(initial_fen=ref.initial_fen, history=ref.history_uci + entry.continuation_uci)
        board = board_from_context(context)
        if board.is_game_over(claim_draw=False):
            raise ValueError(f'Übung {entry.id} benötigt eine spielbare Stellung.')
        if entry.kind == 'transfer':
            key = position_key(board.fen())
            if key in known:
                raise ValueError(f'Transferstellung {entry.id} ist bereits im Kursmaterial enthalten.')
            known.add(key)

        answer = entry.answer.model_dump()
        comparisons = []
        if answer['format'] == 'comparison':
            comparisons = [reference(key) for key in answer['reference_ids']]
            keys = {item.position_key for item in comparisons}
            if len(keys) != len(comparisons) or ref.position_key in keys:
                raise ValueError(f'Vergleichsstellungen für {entry.id} müssen verschieden sein.')
        passage_ids = {key for item in [ref, *comparisons] for key in item.passage_ids}
        if len(set(entry.passage_ids)) != len(entry.passage_ids) or not set(entry.passage_ids) <= passage_ids:
            raise ValueError(f'Quellenbezug für {entry.id} muss durch die verwendeten Referenzen belegt sein.')
        validate_answer(entry, board, answer)
        compiled[entry.id] = dict(
            id=entry.id, kind=entry.kind, chapter_id=entry.chapter_id, objective_id=entry.objective_id,
            prompt=entry.prompt, hint=entry.hint, explanation=entry.explanation, context=context,
            mechanisms=[dict(id=key, name=mechanisms[key].name) for key in entry.mechanism_ids],
            sources=[source(key) for key in entry.passage_ids], answer=answer,
            options=[dict(id=option['id'], text=option['text']) for option in answer.get('options', [])],
            comparisons=[dict(id=item.id, fen=item.fen) for item in comparisons],
        )
    return compiled


def validate_answer(entry, board, answer):
    fmt = answer['format']
    if isinstance(entry.answer, (ArrowAnswer, SequenceAnswer, SquareAnswer)):
        check_answer(entry.answer, board, entry.id)
    if fmt == 'guided_board_sequence':
        line = answer['accepted_sequence_uci']
        if answer['learner_move_indices'] != list(range(0, len(line), 2)) or len(line) < 3:
            raise ValueError(f'Manöver {entry.id} braucht mindestens zwei eigene Züge mit Gegenzug.')
        play(board.copy(), line)
    if fmt in ('move', 'sparring'):
        moves = answer['goal_moves'] if fmt == 'sparring' else [move['uci'] for move in answer['moves']]
        if len(moves) != len(set(moves)) or any(chess.Move.from_uci(uci) not in board.legal_moves for uci in moves):
            raise ValueError(f'Doppelte oder illegale Zugantwort für {entry.id}.')
    if fmt in ('choice', 'comparison', 'region'):
        correct = answer[ANSWER_FIELDS[fmt]]
        allowed = {
            'choice': [option['id'] for option in answer.get('options', [])],
            'comparison': answer.get('reference_ids', []), 'region': list(REGIONS),
        }[fmt]
        if len(set(allowed)) != len(allowed) or len(correct) != len(set(correct)) or not set(correct) < set(allowed):
            raise ValueError(f'Ungültige Auswahlantworten für {entry.id}.')


def board_state(board):
    return dict(fen=board.fen(), legal_moves=[move.uci() for move in board.legal_moves]
                if not board.is_game_over(claim_draw=False) else [])


def public_exercise(task):
    board = board_from_context(task['context'])
    result = dict(id=task['id'], kind=task['kind'], chapter_id=task['chapter_id'], prompt=task['prompt'],
                  format=task['answer']['format'], options=task['options'], comparisons=task['comparisons'],
                  color='white' if board.turn else 'black', **board_state(board))
    if result['format'] == 'sparring':
        result['turns'] = task['answer']['turns']
    return result


def practice_board(task, history):
    board = board_from_context(task['context'])
    try:
        steps = play(board, history)
    except ValueError:
        raise KnowledgeError('Illegale Zugfolge für diese Aufgabe.') from None
    return board, steps


def explain(task, outcome, **details):
    return dict(outcome=outcome, explanation=task['explanation'], sources=task['sources'],
                mechanisms=task['mechanisms'], **details)


def selection_answer(task, board, selection):
    answer = task['answer']
    fmt = answer['format']
    feedback = None
    option_labels = {}
    if fmt == 'move':
        try:
            played = play(board.copy(), [selection])
        except ValueError:
            raise KnowledgeError('Dieser Zug ist nicht legal.') from None
        solutions = [dict(value=move['uci'], label=board.san(chess.Move.from_uci(move['uci'])),
                          feedback=move['feedback']) for move in answer['moves']]
        accepted = selection in {item['value'] for item in solutions}
        feedback = next((item['feedback'] for item in solutions if item['value'] == selection),
                        f'{played[0]["san"]} erfüllt die hier geprüfte Aufgabe nicht in der vorgesehenen Weise.')
        return explain(task, 'accepted' if accepted else 'rejected', solutions=solutions, feedback=feedback)
    if fmt == 'arrow_select':
        if len(selection) != 4 or selection[:2] == selection[2:] or any(square not in chess.SQUARE_NAMES
                for square in (selection[:2], selection[2:])):
            raise KnowledgeError('Bitte zwei verschiedene Felder für den Pfeil auswählen.')
        correct = [arrow['from_square'] + arrow['to_square'] for arrow in answer['accepted_arrows']]
        option_labels = {value: f'{value[:2]} → {value[2:]}' for value in correct}
    else:
        correct = answer[ANSWER_FIELDS[fmt]]
        option_labels = {
            'choice': {option['id']: option['text'] for option in task['options']},
            'comparison': {ref['id']: f'Stellung {index}' for index, ref in enumerate(task['comparisons'], 1)},
            'region': REGIONS,
            'square_select': {square: square for square in chess.SQUARE_NAMES},
        }[fmt]
        if selection not in option_labels:
            raise KnowledgeError('Diese Auswahl gehört nicht zur Aufgabe.')
        if fmt == 'choice':
            feedback = next(option['feedback'] for option in answer['options'] if option['id'] == selection)
    return explain(task, 'accepted' if selection in correct else 'rejected', feedback=feedback,
                   solutions=[dict(value=value, label=option_labels[value]) for value in correct])


def answer_exercise(task, selection, history, engine_factory):
    board, _ = practice_board(task, history)
    answer = task['answer']
    fmt = answer['format']
    if fmt not in ('sparring', 'guided_board_sequence'):
        if history:
            raise KnowledgeError('Diese Aufgabe erwartet eine einzelne Antwort.')
        return selection_answer(task, board, selection)

    if len(history) % 2:
        raise KnowledgeError('Der gegnerische Antwortzug fehlt.')
    try:
        played = play(board.copy(), [selection])
    except ValueError:
        raise KnowledgeError('Dieser Zug ist nicht legal.') from None

    if fmt == 'guided_board_sequence':
        return maneuver(task, board, selection, history)
    return spar(task, board, played, history, engine_factory)


def maneuver(task, board, selection, history):
    goal = task['answer']['accepted_sequence_uci']
    index = len(history)
    if index >= len(goal) or history != goal[:index]:
        raise KnowledgeError('Der bisherige Zugverlauf passt nicht zum Manöver.')
    next_move = goal[index]
    correct = selection == next_move
    solution = dict(value=next_move, label=board.san(chess.Move.from_uci(next_move)))
    moves = goal[index:index + 2] if correct else []
    steps = play(board, moves)
    state = dict(steps=steps, history=history + moves, **board_state(board))
    if correct and index + len(moves) < len(goal):
        return dict(outcome='continue', **state)
    line = play(board_from_context(task['context']), goal)
    return explain(task, 'accepted' if correct else 'rejected', line=line, solutions=[solution], **state)


def spar(task, board, played, history, engine_factory):
    answer = task['answer']
    if len(history) >= 2 * answer['turns']:
        raise KnowledgeError('Diese Engine-Runde ist beendet.')
    moves = [played[0]['uci']]
    play(board, moves)
    if not board.is_game_over(claim_draw=False):
        engine = engine_factory()
        try:
            reply = engine.evaluate(board, 100000, 5)
            if not reply['pv']:
                raise EngineError('missing_reply', 'Stockfish hat keinen Antwortzug geliefert.')
            moves.append(reply['pv'][0]['uci'])
            played += play(board, moves[1:])
        finally:
            engine.close()
    line = history + moves
    state = dict(steps=played, history=line, **board_state(board))
    if len(line) < 2 * answer['turns'] and not board.is_game_over(claim_draw=False):
        return dict(outcome='continue', **state)
    goal_reached = any(move in answer['goal_moves'] for move in line[::2])
    return explain(task, 'completed', **state, goal_reached=goal_reached,
                   line=practice_board(task, line)[1])


def practice_threats(task, history):
    board, _ = practice_board(task, history)
    return threats(SimpleNamespace(fen=board.fen(), hint_level=0))
