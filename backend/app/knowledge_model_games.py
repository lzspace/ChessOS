"""Compile source-backed model games into read-only lesson playback."""
from collections import defaultdict
from typing import get_args

import chess

from .knowledge_chapter_guides import reserved_positions
from .knowledge_strategy_schema import GameStudyTopic


def compile_model_game_studies(strategy, compiled):
    guides = compiled.get('chapter_guides')
    if not guides:
        raise ValueError('Modellpartien benötigen Kapitel-Leitfäden.')
    games = {game.id: game for game in strategy.model_games}
    studies = strategy.model_game_studies
    game_ids = {game['id'] for guide in guides.values() for game in guide['model_games']}
    if len(studies) != len(game_ids) or {row.game_id for row in studies} != game_ids:
        raise ValueError('Jede in den Lektionen verlinkte Modellpartie braucht genau einen Lernablauf.')

    passages = {row.id: row for row in strategy.passages}
    files = {row.id: row for row in strategy.files}
    works = {row.id: row for row in strategy.works}
    mechanisms = {row.id: row.name for row in strategy.mechanisms}
    reference_by_id = {row.id: row for row in strategy.references}
    annotated = compiled.get('study_boards', {}).get('references', {})
    reserved = reserved_positions(strategy.chapter_guides, compiled['paths'], compiled['exercises'])

    def source(passage_id):
        passage = passages[passage_id]
        file = files[passage.file_id]
        work = works[file.work_id]
        return dict(id=passage.id, title=work.title, authors=work.authors, file_id=file.id,
                    pdf_pages=passage.pdf_pages, book_pages=passage.book_pages, anchor=passage.anchor)

    catalogue, covered = {}, defaultdict(list)
    for study in studies:
        game = games[study.game_id]
        if (tuple(stage.topic for stage in study.stages) != get_args(GameStudyTopic)
                or [stage.ply for stage in study.stages] != sorted({stage.ply for stage in study.stages})
                or study.stages[-1].ply > len(game.mainline_uci)
                or game.complete != (game.result != '*')):
            raise ValueError(f'Ungültige Lernphasen oder Partiemetadaten für {game.id}.')

        taught = set()
        for stage in study.stages:
            if (not stage.commentary.strip() or len(set(stage.mechanism_ids)) != len(stage.mechanism_ids)
                    or not set(stage.mechanism_ids) <= set(game.mechanism_ids)):
                raise ValueError(f'Lernphase {stage.topic} verweist auf unbelegte Mechanismen in {game.id}.')
            taught.update(stage.mechanism_ids)
        for key in taught:
            covered[key].append(game.id)
        positions = defaultdict(list)
        for reference_id in annotated:
            ref = reference_by_id[reference_id]
            if ref.initial_fen == game.initial_fen and ref.history_uci == game.mainline_uci[:ref.ply]:
                positions[ref.ply].append(reference_id)

        # The strategy compiler has already checked the complete main line and reference histories.
        board = chess.Board(game.initial_fen)
        frames = [dict(fen=board.fen(), notation=None, reference_ids=positions[0])]
        for ply, uci in enumerate(game.mainline_uci, 1):
            move = chess.Move.from_uci(uci)
            prefix = f'{board.fullmove_number}.' + ('' if board.turn else '..')
            notation = f'{prefix} {board.san(move)}'
            board.push(move)
            frames.append(dict(fen=board.fen(), notation=notation, reference_ids=positions[ply]))
        if any(' '.join(frame['fen'].split()[:4]) in reserved for frame in frames):
            raise ValueError(f'Modellpartie {game.id} enthält eine reservierte Teststellung.')

        catalogue[game.id] = dict(id=game.id, white=game.white, black=game.black, event=game.event,
            year=game.year, complete=game.complete, result=game.result, source_scope=game.source_scope,
            sources=[source(key) for key in game.passage_ids], frames=frames,
            stages=[stage.model_dump() for stage in study.stages],
            decisions=[decision.model_dump() for decision in game.critical_decisions])

    return dict(games=catalogue, mechanisms=mechanisms,
                coverage={key: dict(full_games=[game for game in covered[key] if games[game].complete],
                                    excerpts=[game for game in covered[key] if not games[game].complete])
                          for key in mechanisms})
