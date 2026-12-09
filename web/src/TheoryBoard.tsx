import { useEffect, useId, useState } from 'react';
import { squareCenter } from './BoardArrows';
import { boardCells, pieceSymbols as pieces } from './boardPosition';
import { pieceTravelMs } from './useBoardPlayback';
import './study-board.css';
const kinds = {
  strategic_direction: { group: 'plans', label: 'Spielplan', color: '#28623d' },
  concrete_attack: { group: 'threats', label: 'Konkreter Angriff', color: '#952d27' },
  potential_threat: { group: 'threats', label: 'Mögliche Drohung', color: '#a34311' },
  pawn_break: { group: 'breaks', label: 'Bauernhebel', color: '#17598f' },
  key_square: { group: 'squares', label: 'Schlüsselfeld', color: '#326f63' },
  weak_pawn: { group: 'squares', label: 'Schwacher Bauer', color: '#942f67' },
  blocker: { group: 'squares', label: 'Blockadefeld', color: '#942f67' },
  passed_pawn: { group: 'squares', label: 'Freibauer', color: '#326f63' },
  target: { group: 'targets', label: 'Angriffsziel', color: '#6e4b83' },
  piece_target: { group: 'targets', label: 'Figurenfeld', color: '#6e4b83' },
  move_candidate: { group: 'moves', label: 'Zugkandidat', color: '#365080' },
  numbered_sequence: { group: 'moves', label: 'Zugfolge', color: '#365080' },
} as const;
const groups = {
  plans: 'Spielpläne',
  threats: 'Angriffe und Drohungen',
  breaks: 'Bauernhebel',
  squares: 'Schlüsselfelder und Schwächen',
  targets: 'Ziele und Figurenfelder',
  moves: 'Zugkandidaten und Zugfolgen',
};
type Group = keyof typeof groups;
type SequenceStep = { uci: string; fen_before: string; fen_after: string };
export type StudyAnnotation = {
  id: string;
  kind: keyof typeof kinds;
  label: string;
  mechanism_id: string;
  from_square: string | null;
  to_square: string | null;
  promotion: string | null;
  steps: SequenceStep[];
};
export type StudyBoards = {
  references: Record<string, StudyAnnotation[]>;
  paths: Record<string, Record<string, string[]>>;
};
export type TheoryBoardProps = {
  fen: string; flipped: boolean; annotations?: StudyAnnotation[]; teachingMarks?: StudyAnnotation[]; label?: string;
  movingUci?: string;
};

function Overlay({ marks, flipped, sequenceStep }: {
  marks: StudyAnnotation[];
  flipped: boolean;
  sequenceStep: { move: SequenceStep; number: number } | null;
}) {
  const markerId = useId().replace(/:/g, '');
  const drawn = sequenceStep ? [{
    id: 'step', kind: 'numbered_sequence' as const,
    from_square: sequenceStep.move.uci.slice(0, 2), to_square: sequenceStep.move.uci.slice(2, 4),
  }] : marks.filter(mark => mark.to_square);
  return <svg className="board-arrows" viewBox="0 0 800 800" aria-hidden="true">
    <defs>{drawn.filter(mark => mark.from_square).map(mark => <marker key={mark.id} id={`${markerId}-${mark.id}`}
      viewBox="0 0 10 10" refX="8" refY="5" markerWidth="29" markerHeight="29" markerUnits="userSpaceOnUse" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill={kinds[mark.kind].color} />
    </marker>)}</defs>
    {drawn.map(mark => {
      const color = kinds[mark.kind].color;
      if (!mark.to_square) return null;
      const end = squareCenter(mark.to_square, flipped);
      if (!mark.from_square) {
        const filled = mark.kind === 'key_square' || mark.kind === 'passed_pawn';
        return <rect key={mark.id} data-annotation={mark.id} x={end.x - 42} y={end.y - 42}
          width="84" height="84" rx="8" fill={filled ? color : 'none'} fillOpacity=".42"
          stroke={color} strokeWidth={filled ? 5 : 8} />;
      }
      const start = squareCenter(mark.from_square, flipped);
      const distance = Math.hypot(end.x - start.x, end.y - start.y);
      const dx = (end.x - start.x) / distance;
      const dy = (end.y - start.y) / distance;
      return <g key={mark.id} data-annotation={mark.id}>
        <line x1={start.x + dx * 23} y1={start.y + dy * 23} x2={end.x - dx * 23} y2={end.y - dy * 23}
          stroke={color} strokeWidth={mark.kind === 'pawn_break' ? 16 : 12}
          strokeLinecap="round" strokeDasharray={mark.kind === 'potential_threat' ? '22 14' : undefined}
          markerEnd={`url(#${markerId}-${mark.id})`} />
        {sequenceStep && <g>
          <circle cx={start.x + 29} cy={start.y - 29} r="17" fill={color} />
          <text x={start.x + 29} y={start.y - 29} dy=".35em" textAnchor="middle" fill="white" fontSize="22" fontWeight="bold">
            {sequenceStep.number}
          </text>
        </g>}
      </g>;
    })}
  </svg>;
}

export function TheoryBoard({ fen, flipped, annotations = [], teachingMarks = [], label = 'Erklärte Modulstellung', movingUci }: TheoryBoardProps) {
  const [shown, setShown] = useState(false);
  const [hidden, setHidden] = useState<Group[]>([]);
  const [sequence, setSequence] = useState<{ fen: string; id: string; step: number } | null>(null);
  const markIds = annotations.map(mark => mark.id).join(' ');
  useEffect(() => setSequence(null), [fen, markIds, movingUci]);
  const marks = shown ? annotations.filter(mark => !hidden.includes(kinds[mark.kind].group)) : [];
  const active = !movingUci && sequence?.fen === fen && marks.find(mark => mark.id === sequence.id && mark.steps.length);
  const step = active && sequence ? sequence.step : 0;
  const move = active ? active.steps[step] : undefined;
  const currentFen = active ? move?.fen_before ?? active.steps[step - 1].fen_after : fen;
  const visibleMarks = active ? marks : [...teachingMarks, ...marks];
  const availableGroups = (Object.keys(groups) as Group[]).filter(group =>
    annotations.some(mark => kinds[mark.kind].group === group));
  const cells = boardCells(currentFen);
  const from = movingUci?.slice(0, 2), to = movingUci?.slice(2, 4);
  const piece = cells.find(cell => cell.square === from)?.piece;
  const movingSquares: Record<string, string> = from && to && piece ? { [from]: to } : {};
  if (piece?.toLowerCase() === 'k' && (from === 'e1' || from === 'e8') && (to?.[0] === 'g' || to?.[0] === 'c')) {
    const short = to[0] === 'g', rank = from[1];
    movingSquares[`${short ? 'h' : 'a'}${rank}`] = `${short ? 'f' : 'd'}${rank}`;
  }
  return <>
    <div className="board theory-board" role="img" aria-label={label}>
      {(flipped ? [...cells].reverse() : cells).map((cell, index) => {
        const destination = movingSquares[cell.square];
        let travel;
        if (destination) {
          const start = squareCenter(cell.square, flipped);
          const end = squareCenter(destination, flipped);
          travel = { animationDuration: `${pieceTravelMs}ms`, translate: `${(end.x - start.x) / 8}cqw ${(end.y - start.y) / 8}cqw` };
        }
        return <div key={cell.square} data-square={cell.square} className={'square ' + (cell.dark ? 'dark' : 'light')}>
        {index % 8 === 0 && <small className="rank">{cell.square[1]}</small>}
        {index >= 56 && <small className="file">{cell.square[0]}</small>}
        {cell.piece && <span key={destination ?? 'still'} data-moving-to={destination}
          className={'piece ' + (cell.piece === cell.piece.toUpperCase() ? 'white-piece' : 'black-piece') + (destination ? ' theory-piece-moving' : '')}
          style={travel}>
          {pieces[cell.piece.toLowerCase()]}
        </span>}
      </div>;
      })}
      {!movingUci && (active ? !!move : visibleMarks.length > 0) && <Overlay marks={visibleMarks} flipped={flipped}
        sequenceStep={active && move ? { move, number: step + 1 } : null} />}
    </div>
    {annotations.length > 0 && <div className="study-board-controls">
      <button type="button" className="secondary" aria-expanded={shown} onClick={() => { setShown(!shown); setSequence(null); }}>
        {shown ? 'Annotationen ausblenden' : 'Annotationen einblenden'}
      </button>
      {shown && <>
        <fieldset><legend>Sichtbare Annotationen</legend>
          {availableGroups.map(group => <label key={group}>
            <input type="checkbox" checked={!hidden.includes(group)}
              onChange={() => { setSequence(null); setHidden(previous => previous.includes(group)
                ? previous.filter(item => item !== group) : [...previous, group]); }} />
            {groups[group]}
          </label>)}
        </fieldset>
        {active && <div className="study-sequence">
          <p role="status">{move ? `Zug ${step + 1} von ${active.steps.length} · ${move.uci.slice(0, 2)} → ${move.uci.slice(2, 4)}${move.uci[4] ? ` (${pieces[move.uci[4]]})` : ''}` : 'Endstellung der Zugfolge'}</p>
          <button type="button" className="secondary" disabled={step === 0}
            onClick={() => setSequence({ fen, id: active.id, step: step - 1 })}>Schritt zurück</button>
          <button type="button" className="secondary" disabled={step === active.steps.length}
            onClick={() => setSequence({ fen, id: active.id, step: step + 1 })}>Schritt vor</button>
          <button type="button" className="text-button" onClick={() => setSequence(null)}>Zur Referenzstellung</button>
        </div>}
        {marks.length > 0 && <ul>
          {(active ? [active] : marks).map(mark => <li key={mark.id}>
            <strong>{kinds[mark.kind].label}</strong>
            {mark.to_square && ` · ${mark.from_square ? mark.from_square + ' → ' : ''}${mark.to_square}${mark.promotion ? ` (${pieces[mark.promotion]})` : ''}`}
            {' · '}{mark.label}
            {!active && mark.steps.length > 0 && <button type="button" className="text-button"
              onClick={() => setSequence({ fen, id: mark.id, step: 0 })}>Zugfolge ansehen</button>}
          </li>)}
        </ul>}
      </>}
    </div>}
  </>;
}
