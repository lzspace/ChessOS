import { useEffect, useRef, useState, type PointerEvent } from 'react';
import { api } from './api';
import './training.css';
import { Icon } from './Icon';
import { ExerciseHint, ExercisePrompt, TurnIndicator } from './ExerciseUI';
import { useArrowNavigation } from './useArrowNavigation';
import { BoardArrows, type BoardArrow } from './BoardArrows';
export type Task = { id: string; fen: string; color: string; ply?: number; game_id?: string; origin?: 'game_task' | 'module_exercise'; version_id?: string; exercise_type?: string; options?: { id: string; text: string }[]; context?: { path_id: string; ply: number }; goal: string; prerequisites: string; transfer: string; legal_moves: string[]; hint_level: number };
type Step = { uci: string; san: string; fen_after: string };
type Result = { outcome: string; independent: boolean; explanation: Record<string, string>; solution: Step[]; attempted_line: Step[]; source: { game_id: string; ply: number; white: string; black: string }; attempt_id: string; review?: { stage: number; due_at: number; updated: boolean } };
const symbols: Record<string, string> = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };
export function Training({ taskId, taskIds, studyItemId, studyTask, onStudyResult, onStudyNext, studyZone, moduleTask, moduleSessionId }: { moduleTask?: Task; moduleSessionId?: string; studyZone?: string; taskId?: string; taskIds?: string[]; studyItemId?: string; studyTask?: Task; onStudyResult?: () => void; onStudyNext?: () => void }) {
  const [tasks, setTasks] = useState<Task[]>([]), [task, setTask] = useState<Task | null>(null);
  const [arrows, setArrows] = useState<BoardArrow[]>([]);
  const [showThreats, setShowThreats] = useState(false);
  const [selected, setSelected] = useState(''), [move, setMove] = useState(''), [hint, setHint] = useState('');
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false), [error, setError] = useState('');
  const [requestId, setRequestId] = useState(crypto.randomUUID());
  const [retrySessionId, setRetrySessionId] = useState<string | null>(null);
  const [rehearsing, setRehearsing] = useState(false);
  const [line, setLine] = useState<Step[]>([]), [step, setStep] = useState(0);
  useArrowNavigation(!!result, () => setStep(value => Math.max(0, value - 1)), () => setStep(value => Math.min(line.length, value + 1)));
  const boardRef = useRef<HTMLDivElement>(null);
  const gesture = useRef<{ from: string; piece: string; x: number; y: number; moved: boolean } | null>(null);
  const [drag, setDrag] = useState<{ from: string; piece: string; x: number; y: number } | null>(null);
  function selectMove(from: string, to: string) {
    if (!task || !task.legal_moves.some(uci => uci.startsWith(from + to))) return;
    setMove(from + to); setRequestId(crypto.randomUUID()); setSelected('');
  }
  function startDrag(event: PointerEvent<HTMLButtonElement>, square: string, piece: string | null) {
    if (busy || result || move || !piece || !task?.legal_moves.some(uci => uci.startsWith(square)) || event.button !== 0) return;
    gesture.current = { from: square, piece, x: event.clientX, y: event.clientY, moved: false };
    event.currentTarget.setPointerCapture(event.pointerId);
  }
  function moveDrag(event: PointerEvent<HTMLButtonElement>) {
    const current = gesture.current, rect = boardRef.current?.getBoundingClientRect();
    if (!current || !rect) return;
    if (Math.hypot(event.clientX - current.x, event.clientY - current.y) > 4) current.moved = true;
    if (current.moved) setDrag({ from: current.from, piece: current.piece, x: event.clientX - rect.left, y: event.clientY - rect.top });
  }
  function endDrag(event: PointerEvent<HTMLButtonElement>) {
    const current = gesture.current, rect = boardRef.current?.getBoundingClientRect();
    gesture.current = null; setDrag(null);
    if (!current?.moved) return;
    if (!rect || event.clientX < rect.left || event.clientX >= rect.right || event.clientY < rect.top || event.clientY >= rect.bottom) return;
    const col = Math.floor((event.clientX - rect.left) / rect.width * 8);
    const row = Math.floor((event.clientY - rect.top) / rect.height * 8);
    const square = task?.color === 'black' ? 'hgfedcba'[col] + (row + 1) : 'abcdefgh'[col] + (8 - row);
    selectMove(current.from, square);
  }
  function choose(next: Task) { setRehearsing(false); setRetrySessionId(null); gesture.current = null; setDrag(null); setTask(next); setArrows([]); setShowThreats(false); setSelected(''); setMove(''); setHint(next.hint_level ? `Bereits verwendete Hinweisstufe: ${next.hint_level}/3` : ''); setResult(null); setError(''); setLine([]); setStep(0); setRequestId(crypto.randomUUID()); }
  async function load() { if (moduleTask) { setTasks([moduleTask]); choose(moduleTask); return; } if (studyTask && studyItemId) { setBusy(true); try { const data = await api<{ task: Task }>(`/study/items/${studyItemId}/begin`, 'POST'); setTasks([data.task]); choose(data.task); } catch (e) { setError((e as Error).message); } finally { setBusy(false); } return; } setBusy(true); setError(''); try { const data = await api<{ items: Task[] }>('/training/tasks', 'POST'); if (taskIds) data.items = data.items.filter(value => taskIds.includes(value.id)); const first = data.items.find(value => value.id === taskId); const ordered = first ? [first, ...data.items.filter(value => value.id !== first.id)] : data.items; setTasks(ordered); if (ordered.length) choose(ordered[0]); else setTask(null); } catch (e) { setError((e as Error).message); } finally { setBusy(false); } }
  useEffect(() => { void load(); }, [taskId, taskIds, studyItemId, moduleTask?.id]);
  async function submit() { if (!task || !move) return; setBusy(true); setError(''); try { const next = await api<Result>(moduleSessionId ? `/learning-sessions/${retrySessionId || moduleSessionId}/attempts` : `/training/tasks/${task.id}/attempts`, 'POST', { request_id: requestId, move, session_item_id: rehearsing ? undefined : studyItemId, ...(moduleSessionId ? { exercise_id: task.id } : {}) }); setResult(next); if (!rehearsing) onStudyResult?.(); setLine(next.attempted_line); setStep(next.attempted_line.length ? 1 : 0); } catch (e) { setError((e as Error).message); } finally { setBusy(false); } }
  useEffect(() => { if (task?.legal_moves.includes(move) && !result && !busy) void submit(); }, [move]);
  function click(square: string) {
    if (!task || busy || result || move) return;
    if (task.legal_moves.some(uci => uci.startsWith(selected + square))) { selectMove(selected, square); }
    else setSelected(task.legal_moves.some(uci => uci.startsWith(square)) ? square : '');
  }
  const fen = step > 0 ? line[step - 1].fen_after : task?.fen;
  const cells: { square: string; piece: string | null; dark: boolean }[] = [];
  fen?.split(' ')[0].split('/').forEach((rank, row) => { let file = 0; for (const token of rank) { const count = /\d/.test(token) ? Number(token) : 1; for (let i = 0; i < count; i++, file++) cells.push({ square: 'abcdefgh'[file] + (8 - row), piece: /\d/.test(token) ? null : token, dark: (row + file) % 2 === 1 }); } });
  // Preview only a server-listed legal move; grading remains server-side.
  if (!result && move.length >= 4) {
    const from = cells.find(cell => cell.square === move.slice(0, 2));
    const to = cells.find(cell => cell.square === move.slice(2, 4));
    if (from?.piece && to) {
      const piece = from.piece;
      if (piece.toLowerCase() === 'p' && from.square[0] !== to.square[0] && !to.piece) {
        const captured = cells.find(cell => cell.square === to.square[0] + from.square[1]);
        if (captured) captured.piece = null;
      }
      if (piece.toLowerCase() === 'k' && Math.abs(from.square.charCodeAt(0) - to.square.charCodeAt(0)) === 2) {
        const rook = cells.find(cell => cell.square === (to.square[0] === 'g' ? 'h' : 'a') + from.square[1]);
        const rookTo = cells.find(cell => cell.square === (to.square[0] === 'g' ? 'f' : 'd') + from.square[1]);
        if (rook && rookTo) { rookTo.piece = rook.piece; rook.piece = null; }
      }
      to.piece = move[4] ? piece === piece.toUpperCase() ? move[4].toUpperCase() : move[4] : piece;
      from.piece = null;
    }
  }
  const oriented = task?.color === 'black' ? [...cells].reverse() : cells;
  const currentIndex = task ? tasks.findIndex(value => value.id === task.id) : -1;
  const helpBase = moduleSessionId && task ? `/learning-sessions/${moduleSessionId}/exercises/${task.id}` : studyItemId ? `/study/items/${studyItemId}` : `/training/tasks/${task?.id}`;
  const solutionShown = result && line === result.solution;
  const analysisMoves = result ? line.slice(0, step).map(value => value.uci).join(',') : '';
  const analysisUrl = moduleSessionId && task?.context ? `/#analyse?module=${encodeURIComponent(task.version_id!)}&path=${task.context.path_id}&ply=${task.context.ply}&session=${moduleSessionId}${analysisMoves ? '&moves=' + encodeURIComponent(analysisMoves) : ''}` : task ? `/#analyse?game=${encodeURIComponent(task.game_id || '')}&ply=${(task.ply || 1) - 1}${analysisMoves ? '&moves=' + encodeURIComponent(analysisMoves) : ''}` : '#';
  async function retry() {
    if (!task) return;
    setBusy(true); setError('');
    try {
      let practiceSession: string | null = null;
      if (moduleSessionId) {
        const response = await api<{ session_id: string }>(`/learning-sessions/${retrySessionId || moduleSessionId}/exercises/${task.id}/retry`, 'POST');
        practiceSession = response.session_id;
      }
      choose(task); setRetrySessionId(practiceSession); setRehearsing(true); setHint('Wiederholung nach Rückmeldung – kein selbstständiger Erstversuch.');
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  const markedMove = result && step === 1 ? line[0]?.uci : null;
  const visibleArrows: BoardArrow[] = step === 0 ? [...(showThreats ? arrows : []), ...(result?.solution[0] ? [{ from_square: result.solution[0].uci.slice(0, 2), to_square: result.solution[0].uci.slice(2, 4), kind: 'solution' as const }] : [])] : showThreats && line[step] && step % 2 === 1 ? [{ from_square: line[step].uci.slice(0, 2), to_square: line[step].uci.slice(2, 4), kind: 'threat' }] : [];
  const promotions = task?.legal_moves.filter(uci => uci.length === 5 && uci.startsWith(move.slice(0, 4))) || [];
  async function nextHint() {
    setBusy(true); setError('');
    try { const next = await api<{ level: number; text: string }>(helpBase + '/hint', 'POST'); setHint(`Hinweis ${next.level}/3: ${next.text}`); }
    catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function toggleThreats() {
    if (showThreats) { setShowThreats(false); return; }
    setBusy(true);
    try { const data = await api<{ arrows: BoardArrow[] }>(helpBase + '/threats', 'POST'); setArrows(data.arrows); setShowThreats(true); }
    catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function savedAttempt() {
    setBusy(true);
    try {
      const history = await api<{ items: { result: Result }[] }>(`/training/tasks/${task!.id}/attempts`);
      if (history.items.length) {
        const saved = history.items[history.items.length - 1].result;
        setResult(saved); setLine(saved.attempted_line); setStep(saved.attempted_line.length ? 1 : 0);
      } else setHint('Für diese Stellung gibt es noch keinen gespeicherten Versuch.');
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  return <section className="training-section exercise-workspace" aria-label="Eigene Fehler trainieren">
    {!studyItemId && !moduleSessionId && <div className="section-heading"><h2>Übungsmodus</h2><button className="secondary" disabled={busy} onClick={load}>Geprüfte Aufgaben laden</button></div>}
    {error && <p role="alert" className="error">{error}</p>}
    {!task ? <p className="empty">Lade Aufgaben aus bestätigten eigenen Fehlern. Nur stabile Lösungen mit geprüfter gegnerischer Antwort werden angeboten. Falls keine Aufgabe erscheint, muss zuerst eine geeignete Partie vollständig analysiert sein.</p> : <>
      <div className="training-layout exercise-layout">
        <div className="exercise-board-column">
          <div className="board-topline"><TurnIndicator color={fen?.split(' ')[1] === 'w' ? 'white' : 'black'} /><span>{result ? 'Variante nachspielen' : 'Deine Entscheidung am Brett'}</span></div>
          {result && <div className="reader-navigation"><button className="secondary" disabled={!step} onClick={() => setStep(step - 1)}>← Vorherigen Zug</button><button className="primary" disabled={step === line.length} onClick={() => setStep(step + 1)}>Nächsten Zug zeigen →</button><small>Pfeiltasten ← / →</small></div>}
          <div ref={boardRef} className="board training-board" aria-label="Aufgabenbrett">
            {oriented.map((cell, index) => <button key={cell.square} aria-label={cell.square} aria-pressed={selected === cell.square} disabled={busy || !!result}
              className={'square ' + (cell.dark ? 'dark' : 'light') + (selected === cell.square || move.slice(2, 4) === cell.square ? ' last-move' : '')}
              onPointerDown={event => startDrag(event, cell.square, cell.piece)} onPointerMove={moveDrag} onPointerUp={endDrag}
              onPointerCancel={() => { gesture.current = null; setDrag(null); }} onLostPointerCapture={() => { gesture.current = null; setDrag(null); }}
              onClick={event => { if (event.detail === 0) click(cell.square); }}>
              {index % 8 === 0 && <small className="rank">{cell.square[1]}</small>}{index >= 56 && <small className="file">{cell.square[0]}</small>}
              {cell.piece && <span className={'piece ' + (drag?.from === cell.square ? 'drag-source ' : '') + (cell.piece === cell.piece.toUpperCase() ? 'white-piece' : 'black-piece')}>{symbols[cell.piece.toLowerCase()]}</span>}
              {markedMove && cell.square === markedMove.slice(2, 4) && <span className={'exercise-move-mark ' + (solutionShown || result?.outcome === 'accepted' ? 'correct' : result?.outcome === 'uncertain' ? 'uncertain' : 'wrong')}>{solutionShown || result?.outcome === 'accepted' ? '✓' : result?.outcome === 'uncertain' ? '…' : '✕'}</span>}
            </button>)}
            <BoardArrows arrows={visibleArrows} flipped={task.color === 'black'} />
            {drag && <span aria-hidden="true" className={'piece drag-piece ' + (drag.piece === drag.piece.toUpperCase() ? 'white-piece' : 'black-piece')} style={{ left: drag.x, top: drag.y }}>{symbols[drag.piece.toLowerCase()]}</span>}
          </div>
          {result && <div className="board-controls"><button aria-label="Variante zurück" disabled={!step} onClick={() => setStep(step - 1)}>‹</button><span>{step ? line[step - 1].san : 'Ausgangsstellung'} · {step}/{line.length}</span><button aria-label="Variante weiter" disabled={step === line.length} onClick={() => setStep(step + 1)}>›</button></div>}
        </div>
        <div className="training-feedback exercise-feedback">
          <ExercisePrompt title={task.goal} color={task.color} kind={moduleSessionId ? 'Modulübung' : studyItemId ? 'Tagestraining' : 'Brettaufgabe'} />
          {!studyItemId && !moduleSessionId && <div className="exercise-progress"><strong>Übung {currentIndex + 1} von {tasks.length}</strong><progress max={tasks.length} value={currentIndex + (result || rehearsing ? 1 : 0)} aria-label="Bearbeitete Aufgaben der Runde" /></div>}
          <div className="exercise-response">
            {!result ? <>
              <p className="exercise-instruction">Ziehe eine Figur auf das Zielfeld. Dein Zug wird direkt geprüft.</p>
              {move && <div className="exercise-move-choice"><span>Dein Zug <strong>{move.slice(0, 2)} → {move.slice(2, 4)}</strong></span><button className="text-button" disabled={busy} onClick={() => { setMove(''); setSelected(''); }}>Zug zurücknehmen</button></div>}
              {promotions.length > 0 && <label>Umwandlung<select aria-label="Umwandlung" value={move.length === 5 ? move : ''} onChange={e => { setMove(e.target.value); setRequestId(crypto.randomUUID()); }}><option value="">Figur wählen</option>{promotions.map(uci => <option key={uci} value={uci}>{({ q: 'Dame', r: 'Turm', b: 'Läufer', n: 'Springer' })[uci[4]]}</option>)}</select></label>}
              {busy && <p role="status" className="exercise-checking">Stockfish prüft deinen Zug …</p>}
              {error && <button className="primary" disabled={busy || !task.legal_moves.includes(move)} onClick={submit}>Erneut prüfen</button>}
              {hint && <ExerciseHint text={hint} />}
            </> : <>
              <h3 className="exercise-outcome" role="status" data-outcome={result.outcome}>{result.outcome === 'accepted' ? result.independent ? 'Selbstständig gelöst' : 'Mit Hilfe gelöst' : result.outcome === 'uncertain' ? 'Noch nicht verlässlich bewertbar' : 'Dieser Zug verbessert die Stellung nicht ausreichend'}</h3>
              {Object.entries(result.explanation).map(([key, text]) => <p key={key}>{text}</p>)}
              <div className="exercise-result-actions"><button className="secondary" disabled={!result.solution.length} onClick={() => { setLine(result.solution); setStep(1); }}><Icon name="check" size={17} /> Richtigen Zug zeigen</button><button className="text-button" onClick={() => { setLine(result.attempted_line); setStep(0); }}>Antwort auf meinen Zug nachspielen</button></div>
              <button className="secondary" disabled={busy} onClick={() => void retry()}>Zug zurücknehmen und erneut versuchen</button>
              <small>Versuch gespeichert.</small>
              {result.review && <small>{result.review.updated ? `Nächste Wiederholung: ${new Date(result.review.due_at * 1000).toLocaleString('de-DE', { timeZone: studyZone })} · Stufe ${result.review.stage}/5` : 'Unsichere Bewertung: Der Lernstand bleibt unverändert.'}</small>}
              <button className="primary next-exercise" disabled={busy || (!onStudyNext && currentIndex >= tasks.length - 1)} onClick={() => onStudyNext ? onStudyNext() : choose(tasks[currentIndex + 1])}>{onStudyNext || currentIndex < tasks.length - 1 ? 'Nächste Übung →' : 'Ende der Übungsrunde'}</button>
            </>}
          </div>
          <footer className="exercise-actions">
            {!result && <><button className="secondary hint-action" disabled={busy} onClick={() => void nextHint()}><Icon name="bulb" size={20} /> Nächster Hinweis</button><small className="exercise-help-note">Mit Hinweisen gelöst zählt als unterstützter Versuch.</small></>}
            <div className="exercise-tools"><button className="secondary" disabled={busy} aria-pressed={showThreats} onClick={() => void toggleThreats()}><Icon name="target" size={17} />{showThreats ? 'Bedrohungspfeile ausblenden' : 'Bedrohungspfeile anzeigen'}</button><a className="secondary" onClick={() => { if (!result) { setBusy(true); void api(helpBase + '/exposure', 'POST').then(() => setHint('Analyse als Hilfestellung gespeichert.')).catch(e => setError(e.message)).finally(() => setBusy(false)); } }} href={analysisUrl} target="_blank" rel="noopener noreferrer">Mit Stockfish analysieren ↗</a></div>
            {showThreats && <small>Unmittelbare gegnerische Schlagmöglichkeiten und Schachgebote. Als Hilfestellung gespeichert.</small>}
            {!studyItemId && !moduleSessionId && !result && <button className="text-button saved-attempt" disabled={busy} onClick={() => void savedAttempt()}>Gespeicherten Versuch ansehen</button>}
          </footer>
        </div>
      </div>
    </>}
  </section>;
}
