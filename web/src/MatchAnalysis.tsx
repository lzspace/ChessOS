import { useEffect, useRef, useState, type PointerEvent } from 'react';
import { api } from './api';
import { scoreLabel, type VariationStep } from './Analysis';
import { BoardArrows } from './BoardArrows';
import { strategyPracticeBase } from './strategyPracticeRoute';
import './training.css';
type Source = { white: string; black: string; moves: { ply: number; san: string }[] };
type Position = { fen: string; legal_moves: string[]; engine: { name: string }; lines: { score_white: Parameters<typeof scoreLabel>[0]; bound: string; complete: boolean; depth: number; pv: VariationStep[] }[] };
const symbols: Record<string, string> = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };
export function MatchAnalysis() {
  const query = new URLSearchParams(window.location.hash.split('?')[1] || '');
  const gameId = query.get('game') || '';
  const moduleId = query.get('module') || '';
  const pathId = query.get('path') || '';
  const exerciseId = query.get('exercise');
  const practiceAttempt = query.get('attempt') || undefined;
  const preview = query.get('preview') === '1';
  const sessionId = query.get('session') || undefined;
  const [ply, setPly] = useState(Math.max(0, Number(query.get('ply')) || 0));
  const [moves, setMoves] = useState<string[]>((query.get('moves') || '').split(',').filter(Boolean));
  const [source, setSource] = useState<Source | null>(null), [position, setPosition] = useState<Position | null>(null);
  const [busy, setBusy] = useState(false), [error, setError] = useState(''), [flipped, setFlipped] = useState(false), [promotion, setPromotion] = useState('');
  const [pendingMove, setPendingMove] = useState('');
  const board = useRef<HTMLDivElement>(null), drag = useRef<{ from: string; x: number; y: number } | null>(null);
  useEffect(() => { if (moduleId) return; const abort = new AbortController(); api<Source>('/games/' + encodeURIComponent(gameId), 'GET', undefined, abort.signal).then(setSource).catch(e => { if (e.name !== 'AbortError') setError(e.message); }); return () => abort.abort(); }, [gameId]);
  useEffect(() => {
    const abort = new AbortController(); setBusy(true); setError(''); setPromotion('');
    const endpoint = exerciseId
      ? `${strategyPracticeBase(moduleId, preview)}/${encodeURIComponent(exerciseId)}/position-analysis`
      : moduleId ? `/opening-modules/${encodeURIComponent(moduleId)}/position-analysis`
      : `/games/${encodeURIComponent(gameId)}/position-analysis`;
    const body = exerciseId ? { moves, attempt_id: practiceAttempt } : { ply, moves, ...(moduleId ? { path_id: pathId, session_id: sessionId } : {}) };
    api<Position>(endpoint, 'POST', body, abort.signal).then(next => { if (!abort.signal.aborted) { setPosition(next); setPendingMove(''); } }).catch(e => { if (e.name !== 'AbortError') { setError(e.message); setPendingMove(''); } }).finally(() => { if (!abort.signal.aborted) setBusy(false); });
    return () => abort.abort();
  }, [gameId, moduleId, pathId, exerciseId, practiceAttempt, preview, sessionId, ply, moves]);
  function play(uci: string) { if (position?.legal_moves.includes(uci)) { setPendingMove(uci); setMoves([...moves, uci]); } }
  function down(event: PointerEvent<HTMLButtonElement>, square: string) { if (busy || !position?.legal_moves.some(move => move.startsWith(square)) || event.button !== 0) return; drag.current = { from: square, x: event.clientX, y: event.clientY }; event.currentTarget.setPointerCapture(event.pointerId); }
  function up(event: PointerEvent<HTMLButtonElement>) {
    const start = drag.current, rect = board.current?.getBoundingClientRect(); drag.current = null;
    if (!start || !rect || Math.hypot(event.clientX - start.x, event.clientY - start.y) < 4 || event.clientX < rect.left || event.clientX >= rect.right || event.clientY < rect.top || event.clientY >= rect.bottom) return;
    const x = Math.floor((event.clientX - rect.left) / rect.width * 8), y = Math.floor((event.clientY - rect.top) / rect.height * 8);
    const to = flipped ? 'hgfedcba'[x] + (y + 1) : 'abcdefgh'[x] + (8 - y);
    const uci = start.from + to;
    if (position?.legal_moves.some(move => move.startsWith(uci) && move.length === 5)) setPromotion(uci); else play(uci);
  }
  const cells: { square: string; piece: string | null; dark: boolean }[] = [];
  position?.fen.split(' ')[0].split('/').forEach((rank, row) => { let file = 0; for (const token of rank) { const count = /\d/.test(token) ? Number(token) : 1; for (let i = 0; i < count; i++, file++) cells.push({ square: 'abcdefgh'[file] + (8 - row), piece: /\d/.test(token) ? null : token, dark: (row + file) % 2 === 1 }); } });
  if (pendingMove) {
    const from = cells.find(cell => cell.square === pendingMove.slice(0, 2)), to = cells.find(cell => cell.square === pendingMove.slice(2, 4));
    if (from?.piece && to) {
      const piece = from.piece;
      if (piece.toLowerCase() === 'p' && from.square[0] !== to.square[0] && !to.piece) {
        const victim = cells.find(cell => cell.square === to.square[0] + from.square[1]); if (victim) victim.piece = null;
      }
      if (piece.toLowerCase() === 'k' && Math.abs(from.square.charCodeAt(0) - to.square.charCodeAt(0)) === 2) {
        const rook = cells.find(cell => cell.square === (to.square[0] === 'g' ? 'h' : 'a') + from.square[1]);
        const destination = cells.find(cell => cell.square === (to.square[0] === 'g' ? 'f' : 'd') + from.square[1]);
        if (rook && destination) { destination.piece = rook.piece; rook.piece = null; }
      }
      to.piece = pendingMove[4] ? piece === piece.toUpperCase() ? pendingMove[4].toUpperCase() : pendingMove[4] : piece;
      from.piece = null;
    }
  }
  const top = position?.lines[0]?.pv[0]?.uci;
  return <main className="standalone-analysis"><header><p className="eyebrow">STOCKFISH · MATCHANALYSE</p><h1>{source ? `${source.white} – ${source.black}` : exerciseId ? 'Übungsstellung analysieren' : moduleId ? 'Modulstellung analysieren' : 'Stellungsanalyse'}</h1><p>{exerciseId ? 'Strategische Übung' : `Partie nach Halbzug ${ply}`}{moves.length ? ` · eigene Variante: ${moves.length} Halbzüge` : ''}</p></header>{error && <p className="error" role="alert">{error}</p>}<div className="training-layout"><section><div ref={board} className="board training-board" aria-label="Analysebrett">{(flipped ? [...cells].reverse() : cells).map((cell, index) => <button key={cell.square} aria-label={cell.square} disabled={busy} className={'square ' + (cell.dark ? 'dark' : 'light')} onPointerDown={event => down(event, cell.square)} onPointerUp={up} onPointerCancel={() => { drag.current = null; }} onLostPointerCapture={() => { drag.current = null; }}>{index % 8 === 0 && <small className="rank">{cell.square[1]}</small>}{index >= 56 && <small className="file">{cell.square[0]}</small>}{cell.piece && <span className={'piece ' + (cell.piece === cell.piece.toUpperCase() ? 'white-piece' : 'black-piece')}>{symbols[cell.piece.toLowerCase()]}</span>}</button>)}{top && !busy && <BoardArrows flipped={flipped} arrows={[{ from_square: top.slice(0, 2), to_square: top.slice(2, 4), kind: 'solution' }]} />}</div>{promotion && <label>Umwandlung<select value="" onChange={event => play(event.target.value)}><option value="">Figur wählen</option>{position?.legal_moves.filter(move => move.startsWith(promotion)).map(move => <option key={move} value={move}>{({ q: 'Dame', r: 'Turm', b: 'Läufer', n: 'Springer' })[move[4]]}</option>)}</select></label>}<div className="board-controls"><button disabled={busy || (!moves.length && (!ply || !!moduleId))} onClick={() => moves.length ? setMoves(moves.slice(0, -1)) : setPly(ply - 1)} aria-label="Analyseschritt zurück">‹</button><button onClick={() => setFlipped(!flipped)} aria-label="Analysebrett drehen">↻</button><button disabled={busy || moves.length > 0 || !source || ply >= source.moves.length} onClick={() => setPly(ply + 1)} aria-label="Nächster Partiezug">›</button></div></section><aside className="training-feedback"><h2>Analyse</h2><p role="status">{busy ? 'Stockfish analysiert die aktuelle Stellung …' : position?.engine.name}</p><small>Brettbewertung aus Weißsicht · bis zu drei separat geprüfte Kandidaten mit 100.000 Knoten; keine laufende unbeschränkte Tiefensuche.</small>{position?.lines.map((value, i) => <div className="live-engine-line" key={i}><strong>{value.bound === 'lower' ? '≥ ' : value.bound === 'upper' ? '≤ ' : ''}{scoreLabel(value.score_white)}</strong><span> · Tiefe {value.depth}{value.complete ? '' : ' · vorläufig'}</span><p>{value.pv.map(step => step.san).join(' ') || 'Keine Fortsetzung.'}</p>{value.pv[0] && <button className="secondary" disabled={busy} onClick={() => play(value.pv[0].uci)}>Kandidat am Brett spielen</button>}</div>)}<p>Ziehe eine Figur, um eine eigene Variante zu prüfen. Nach jedem Zug wird Stockfish neu gestartet.</p>{source && <details className="source-notation"><summary>Partiezüge</summary><button onClick={() => { setPly(0); setMoves([]); }}>Anfangsstellung</button>{source?.moves.map(move => <button key={move.ply} onClick={() => { setPly(move.ply); setMoves([]); }}>{move.ply}: {move.san}</button>)}</details>}</aside></div></main>;
}
