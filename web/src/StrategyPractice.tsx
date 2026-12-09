import { useEffect, useRef, useState } from 'react';
import { api } from './api';
import { boardCells, pieceSymbols } from './boardPosition';
import { BoardArrows, type BoardArrow } from './BoardArrows';
import { ExerciseHint, ExercisePrompt, TurnIndicator } from './ExerciseUI';
import { TheoryBoard } from './TheoryBoard';
import type { VariationStep } from './Analysis';
import { strategyPracticeBase, type PracticeRound } from './strategyPracticeRoute';
import { evidenceLabel, StrategyCompetencies, type StrategyAssessment } from './StrategyCompetencies';
import './strategy-practice.css';

const kinds = {
  threat: 'Bedrohung erkennen', direction: 'Spielrichtung bestimmen', key_square: 'Schlüsselfeld erkennen',
  development: 'Figurenentwicklung', maneuver: 'Figurenmanöver', pawn_break: 'Bauernhebel erkennen',
  prophylaxis: 'Prophylaxe', plan: 'Plan auswählen', comparison: 'Stellung vergleichen',
  mistake: 'Fehler erkennen', transfer: 'Transfertraining', sparring: 'Praktisches Training',
};
const regions = { queenside: 'Damenflügel', center: 'Zentrum', kingside: 'Königsflügel' };
const promotions: Record<string, string> = { q: 'Dame', r: 'Turm', b: 'Läufer', n: 'Springer' };
type Position = { fen: string; legal_moves: string[] };
export type StrategyTask = Position & {
  id: string; kind: keyof typeof kinds; chapter_id: string; prompt: string; color: string;
  format: 'arrow_select' | 'region' | 'square_select' | 'move' | 'guided_board_sequence' | 'choice' | 'comparison' | 'sparring';
  turns?: number;
  options: { id: string; text: string }[];
  comparisons: { id: string; fen: string }[];
};
type Advance = Position & { history: string[]; steps: VariationStep[] };
type Response = { outcome: 'continue' } & Advance | {
  outcome: 'accepted' | 'rejected' | 'completed'; explanation: string; feedback?: string;
  mechanisms: { id: string; name: string }[];
  sources: { title: string; authors: string[]; anchor: string | null; book_pages: string | null; pdf_pages: number[] }[];
  solutions?: { value: string; label: string; feedback?: string }[];
  line?: VariationStep[]; goal_reached?: boolean; assessment?: StrategyAssessment;
} & Partial<Advance>;
export type StrategyResult = Exclude<Response, { outcome: 'continue' }>;
type Task = StrategyTask;
type Result = StrategyResult;
type Threats = { arrows: BoardArrow[]; scope: string };
function region(square: string) {
  return square[0] <= 'c' ? 'queenside' : square[0] <= 'e' ? 'center' : 'kingside';
}

function PracticeBoard({ fen, flipped, arrows, selected, canDrag, locked, marks, onSquare, onPair }: {
  fen: string; flipped: boolean; arrows: BoardArrow[]; selected: string; canDrag: (square: string) => boolean;
  locked: boolean; marks: Record<string, string>; onSquare: (square: string) => void; onPair: (pair: string) => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const pointer = useRef<{ from: string; x: number; y: number } | null>(null);
  const suppressClick = useRef(false);
  const cells = boardCells(fen);
  if (flipped) cells.reverse();
  return <div ref={ref} className="board training-board strategic-board" role="group" aria-label="Aufgabenbrett">
    {cells.map((cell, index) => <button key={cell.square} type="button" aria-label={cell.square}
      disabled={locked} aria-pressed={selected === cell.square}
      className={'square ' + (cell.dark ? 'dark' : 'light') + (selected === cell.square ? ' last-move' : '')}
      data-answer={marks[cell.square]}
      onPointerDown={event => {
        suppressClick.current = false;
        if (event.button !== 0 || !canDrag(cell.square)) return;
        pointer.current = { from: cell.square, x: event.clientX, y: event.clientY };
        event.currentTarget.setPointerCapture(event.pointerId);
      }}
      onPointerUp={event => {
        const start = pointer.current, rect = ref.current?.getBoundingClientRect();
        pointer.current = null;
        if (!start || !rect || Math.hypot(event.clientX - start.x, event.clientY - start.y) < 4) return;
        suppressClick.current = true;
        const col = Math.floor((event.clientX - rect.left) / rect.width * 8);
        const row = Math.floor((event.clientY - rect.top) / rect.height * 8);
        if (col < 0 || col > 7 || row < 0 || row > 7) return;
        const target = flipped ? 'hgfedcba'[col] + (row + 1) : 'abcdefgh'[col] + (8 - row);
        if (target !== start.from) onPair(start.from + target);
      }}
      onPointerCancel={() => { pointer.current = null; }}
      onLostPointerCapture={() => { pointer.current = null; }}
      onClick={event => { if (!suppressClick.current || event.detail === 0) onSquare(cell.square); }}>
      {index % 8 === 0 && <small className="rank">{cell.square[1]}</small>}
      {index >= 56 && <small className="file">{cell.square[0]}</small>}
      {cell.piece && <span className={'piece ' + (cell.piece === cell.piece.toUpperCase() ? 'white-piece' : 'black-piece')}>
        {pieceSymbols[cell.piece.toLowerCase()]}
      </span>}
    </button>)}
    {arrows.length > 0 && <BoardArrows arrows={arrows} flipped={flipped} />}
  </div>;
}

export function PracticeExercise({ task, round, base, onNext, onRepeat, onEvidence, last, guided, onResult, nextLabel, boardPerspective }: {
  task: Task; round: PracticeRound; base: string; onNext: () => void; onRepeat?: () => void; last: boolean;
  guided?: boolean; onResult?: (result: StrategyResult) => void; onEvidence?: () => void; nextLabel?: string;
  boardPerspective?: 'white' | 'black';
}) {
  const [attemptId] = useState(() => crypto.randomUUID());
  const [position, setPosition] = useState<Position>(task);
  const [history, setHistory] = useState<string[]>([]);
  const [played, setPlayed] = useState<VariationStep[]>([]);
  const [selected, setSelected] = useState('');
  const [promotion, setPromotion] = useState('');
  const [submitted, setSubmitted] = useState('');
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [hint, setHint] = useState('');
  const [threats, setThreats] = useState<Threats | null>(null);
  const [reviewPly, setReviewPly] = useState<number | null>(null);
  const reviewing = reviewPly !== null;
  const line = result?.line;
  const currentStep = reviewing && reviewPly ? line?.[reviewPly - 1] : undefined;
  const fen = reviewing ? currentStep?.fen_after ?? task.fen : position.fen;
  const color = fen.split(' ')[1] === 'w' ? 'white' : 'black';
  const flipped = (boardPerspective ?? task.color) === 'black';
  const paired = ['arrow_select', 'move', 'guided_board_sequence', 'sparring'].includes(task.format);
  const interactive = paired || task.format === 'region' || task.format === 'square_select';

  async function submit(selection: string) {
    if (busy || result) return;
    setBusy(true); setError(''); setSubmitted(selection);
    try {
      const next = await api<Response>(base + '/answer', 'POST', { selection, history, attempt_id: attemptId });
      setSelected(''); setPromotion('');
      if (next.steps?.length) {
        setHistory(next.history || []); setPlayed([...played, ...next.steps]); setThreats(null);
      }
      if (next.fen && next.legal_moves) setPosition({ fen: next.fen, legal_moves: next.legal_moves });
      if (next.outcome !== 'continue') {
        setResult(next);
        onEvidence?.();
        onResult?.(next);
      }
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  async function showHint() {
    setBusy(true); setError('');
    try {
      setHint((await api<{ text: string }>(base + '/hint?attempt_id=' + attemptId)).text);
      onEvidence?.();
    }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  async function toggleThreats() {
    if (threats) { setThreats(null); return; }
    setBusy(true); setError('');
    try {
      setThreats(await api<Threats>(base + '/threats', 'POST', {
        attempt_id: attemptId,
        history: reviewing ? line?.slice(0, reviewPly).map(step => step.uci) : history,
      }));
      onEvidence?.();
    } catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  function review(ply: number | null) { setReviewPly(ply); setThreats(null); }
  function canDrag(square: string) {
    return paired && (task.format === 'arrow_select' || position.legal_moves.some(uci => uci.startsWith(square)));
  }
  function choosePair(pair: string) {
    if (task.format === 'arrow_select') { void submit(pair); return; }
    const matches = position.legal_moves.filter(uci => uci.startsWith(pair));
    if (matches.some(uci => uci.length === 5)) setPromotion(pair);
    else if (matches[0]) void submit(matches[0]);
  }
  function chooseSquare(square: string) {
    if (task.format === 'region') { void submit(region(square)); return; }
    if (task.format === 'square_select') { void submit(square); return; }
    if (selected === square) { setSelected(''); return; }
    if (selected && (task.format === 'arrow_select' || position.legal_moves.some(uci => uci.startsWith(selected + square)))) {
      choosePair(selected + square);
    } else setSelected(canDrag(square) ? square : '');
  }

  const needsReview = result?.outcome === 'rejected' || (result?.outcome === 'completed' && !result.goal_reached);
  const defer = guided && needsReview;
  const solutions = defer ? [] : result?.solutions || [];
  const marks: Record<string, string> = {};
  const arrows: BoardArrow[] = [...(threats?.arrows || [])];
  if (result && !reviewing && !defer) {
    if (task.format === 'region' || task.format === 'square_select') {
      for (const cell of boardCells(fen)) {
        const value = task.format === 'region' ? region(cell.square) : cell.square;
        if (solutions.some(solution => solution.value === value)) marks[cell.square] = 'correct';
        else if (value === submitted) marks[cell.square] = 'wrong';
      }
    }
    if (paired && task.format !== 'sparring' && (task.format !== 'guided_board_sequence' || result.outcome === 'rejected')) {
      if (result.outcome === 'rejected') {
        if (task.format === 'arrow_select') arrows.push({ from_square: submitted.slice(0, 2), to_square: submitted.slice(2, 4), kind: 'attempt' });
        else marks[submitted.slice(2, 4)] = 'wrong';
      }
      for (const { value } of solutions) {
        arrows.push({ from_square: value.slice(0, 2), to_square: value.slice(2, 4), kind: 'solution' });
      }
    }
  }
  const analysisMoves = reviewing ? line?.slice(0, reviewPly).map(step => step.uci) : history;
  const analysisQuery = new URLSearchParams({ module: round.versionId, exercise: task.id, attempt: attemptId, moves: (analysisMoves || []).join(',') });
  if (round.preview) analysisQuery.set('preview', '1');
  return <div className="training-layout exercise-layout">
    <div className="exercise-board-column">
      <div className="board-topline"><TurnIndicator color={color} /><span>{reviewing ? 'Zugfolge nachspielen' : 'Aufgabenstellung'}</span></div>
      {(interactive || threats) ? <PracticeBoard fen={fen} flipped={flipped} selected={selected} arrows={arrows}
        locked={busy || !!result || !!promotion || !interactive} canDrag={canDrag} marks={marks}
        onSquare={chooseSquare} onPair={choosePair} /> : <TheoryBoard fen={fen} flipped={flipped} />}
      {played.length > 0 && !reviewing && <p className="strategy-notation" role="status">{played.map(step => step.san).join(' · ')}</p>}
      {line && !defer && <div className="board-controls strategy-review">
        <button type="button" disabled={!reviewPly} onClick={() => review(reviewPly! - 1)} aria-label="Vorheriger Halbzug">‹</button>
        <span>{reviewing ? currentStep?.san ?? 'Ausgangsstellung' : 'Zugfolge ansehen'} {reviewing && `· ${reviewPly}/${line.length}`}</span>
        <button type="button" disabled={reviewPly === line.length} onClick={() => review(reviewPly === null ? 0 : reviewPly + 1)} aria-label="Nächster Halbzug">›</button>
        {reviewing && <button type="button" onClick={() => review(null)}>Zur Übung</button>}
      </div>}
      {task.format === 'comparison' && <div className="strategy-comparisons" aria-label="Vergleichsstellungen">
        {task.comparisons.map((option, index) => <button className="strategy-comparison" key={option.id} type="button"
          disabled={busy || !!result} data-answer={solutions.some(answer => answer.value === option.id) ? 'correct' :
            result && option.id === submitted ? 'wrong' : undefined} onClick={() => void submit(option.id)}>
          <span>Stellung {index + 1}</span><TheoryBoard fen={option.fen} flipped={flipped} />
        </button>)}
      </div>}
    </div>
    <div className="training-feedback exercise-feedback">
      <ExercisePrompt title={task.prompt} color={task.color} kind={kinds[task.kind]} />
      <div className="exercise-response">
        {error && <p role="alert" className="error">{error}</p>}
        {result ? <>
          <h3 className="exercise-outcome" data-outcome={defer ? 'rejected' : result.outcome} role="status">
            {defer ? 'Für die Korrektur vorgemerkt' : result.outcome === 'accepted' ? 'Richtig' :
              result.outcome === 'rejected' ? 'Diese Antwort passt hier nicht' : result.goal_reached ? 'Planzug gespielt' : 'Partieausschnitt beendet'}
          </h3>
          {result.assessment && <small>{evidenceLabel(result.assessment)}</small>}
          {defer ? <p>Am Ende der Etappe kannst du dir die Lösung ansehen und die Aufgabe erneut versuchen.</p> : <>
          {result.feedback && <p>{result.feedback}</p>}
          {result.outcome === 'completed' && !result.goal_reached && <p>Der gesuchte Bauernhebel kam in deiner Zugfolge nicht vor.</p>}
          <p>{result.explanation}</p>
          {solutions.length > 0 && <ul className="strategy-solutions">{solutions.map(solution =>
            <li key={solution.value}><strong>{solution.label}</strong>{solution.feedback && <span> · {solution.feedback}</span>}</li>)}</ul>}
          <details className="course-sources"><summary>Mechanismen und Quellen</summary>
            <p>{result.mechanisms.map(item => item.name).join(' · ')}</p>
            <ul>{result.sources.map((source, index) => <li key={index}>
              {[source.authors.join(', '), source.title, source.anchor, source.book_pages && 'S. ' + source.book_pages,
                source.pdf_pages.length > 0 && 'PDF-S. ' + source.pdf_pages.join(', ')].filter(Boolean).join(' · ')}
            </li>)}</ul>
          </details>
          </>}
          <button type="button" className="primary next-exercise" disabled={busy} onClick={onNext}>
            {nextLabel ?? (last ? guided ? 'Zur Auswertung' : 'Runde abschließen' : 'Nächste Übung →')}
          </button>
          {onRepeat && <button type="button" className="text-button" disabled={busy} onClick={onRepeat}>Übung wiederholen</button>}
        </> : <>
          {paired && <p className="exercise-instruction">{task.format === 'arrow_select' ?
            'Ziehe einen Pfeil vom Start- zum Zielfeld oder wähle beide Felder nacheinander.' :
            'Ziehe die Figur auf das Zielfeld oder wähle beide Felder nacheinander.'}</p>}
          {task.turns && <p className="exercise-instruction">{Math.floor(history.length / 2)} von {task.turns} eigenen Zügen gespielt.</p>}
          {task.format === 'choice' && <div className="strategy-options">{task.options.map(option =>
            <button type="button" className="secondary" key={option.id} disabled={busy} onClick={() => void submit(option.id)}>
              {option.text}
            </button>)}</div>}
          {task.format === 'region' && <div className="strategy-options">{Object.entries(regions).map(([id, name]) =>
            <button type="button" className="secondary" key={id} disabled={busy} onClick={() => void submit(id)}>{name}</button>)}</div>}
          {promotion && <div className="strategy-options" aria-label="Umwandlung">
            {position.legal_moves.filter(uci => uci.startsWith(promotion)).map(uci =>
              <button type="button" className="secondary" key={uci} disabled={busy} onClick={() => void submit(uci)}>{promotions[uci[4]]}</button>)}
            <button type="button" className="text-button" disabled={busy} onClick={() => setPromotion('')}>Umwandlung zurücknehmen</button>
          </div>}
          {busy && <p role="status">{task.kind === 'sparring' && submitted ? 'Stockfish berechnet seinen Zug …' : 'Wird geladen …'}</p>}
          {hint && <ExerciseHint text={hint} />}
        </>}
      </div>
      <footer className="exercise-actions">
        {!result && !hint && <button type="button" className="secondary hint-action" disabled={busy}
          onClick={() => void showHint()}>Hinweis anzeigen</button>}
        {(!guided || (result && !defer) || hint) && <>
        <div className="exercise-tools">
          <button type="button" className="secondary" disabled={busy} aria-pressed={!!threats}
            onClick={() => void toggleThreats()}>{threats ? 'Bedrohungen ausblenden' : 'Bedrohungen anzeigen'}</button>
          <a className="secondary" href={`/#analyse?${analysisQuery}`} target="_blank" rel="noopener noreferrer">Mit Stockfish analysieren ↗</a>
        </div>
        {threats && <small role="status">{threats.arrows.length ? threats.scope : 'Keine unmittelbaren Schläge oder aktuellen Schachgebote gefunden.'}</small>}
        </>}
      </footer>
    </div>
  </div>;
}

export function StrategyPractice({ round, onExit }: { round: PracticeRound; onExit: () => void }) {
  const [tasks, setTasks] = useState<Task[] | null>(null);
  const [error, setError] = useState('');
  const [index, setIndex] = useState(0);
  const [attempt, setAttempt] = useState(0);
  const [showProfile, setShowProfile] = useState(false);
  const [revision, setRevision] = useState(0);
  const heading = useRef<HTMLHeadingElement>(null);
  const base = strategyPracticeBase(round.versionId, round.preview);
  useEffect(() => {
    const abort = new AbortController();
    api<{ items: Task[] }>(base, 'GET', undefined, abort.signal)
      .then(data => {
        const { chapterId, exerciseIds } = round;
        const available = data.items.filter(task => !chapterId || task.chapter_id === chapterId);
        if (!exerciseIds) {
          setTasks(available);
          return;
        }
        const byId = new Map(available.map(task => [task.id, task]));
        setTasks([...new Set(exerciseIds)].flatMap(id => {
          const task = byId.get(id);
          return task ? [task] : [];
        }));
      })
      .catch(e => { if (!abort.signal.aborted) setError(e.message); });
    return () => abort.abort();
  }, [base, round.chapterId, round.exerciseIds]);
  const task = tasks?.[index];
  function goTo(next: number) {
    setIndex(next); heading.current?.focus();
  }
  return <section className="knowledge-space exercise-workspace" aria-label="Strategische Übungen">
    <div className="knowledge-breadcrumb"><button className="text-button" type="button" onClick={onExit}>← Zur Übersicht</button></div>
    <div className="practice-heading"><h2 tabIndex={-1} ref={heading}>Strategische Übungen</h2>
      {tasks && tasks.length > 0 && <span>{task ? `Übung ${index + 1} von ${tasks.length}` : `${tasks.length} Aufgaben bearbeitet`}</span>}
    </div>
    <button className="secondary" type="button" aria-expanded={showProfile} onClick={() => setShowProfile(!showProfile)}>
      {showProfile ? 'Kompetenzprofil ausblenden' : 'Kompetenzprofil ansehen'}
    </button>
    {showProfile && <StrategyCompetencies endpoint={base + '/competencies'} revision={revision} />}
    {round.preview && <p className="sample-note">Redaktionelle Vorschau</p>}
    {error ? <p className="error" role="alert">{error}</p> : !tasks ? <p role="status">Übungen werden geladen …</p> :
      tasks.length === 0 ? <p>Für dieses Kapitel sind keine strategischen Übungen hinterlegt.</p> :
      <>
        <progress className="course-progress" aria-label="Fortschritt der Übungsrunde" max={tasks.length} value={index} />
        {task ? <PracticeExercise key={task.id + '-' + attempt} task={task} round={round} base={base + '/' + encodeURIComponent(task.id)}
          onNext={() => goTo(index + 1)} onEvidence={() => setRevision(value => value + 1)} onRepeat={() => { setAttempt(attempt + 1); heading.current?.focus(); }} last={index === tasks.length - 1} /> :
          <div className="course-complete"><h3>Runde abgeschlossen</h3>
            <button className="primary" type="button" onClick={() => goTo(0)}>Nochmal üben</button>
          </div>}
      </>}
  </section>;
}
