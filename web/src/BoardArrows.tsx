import { useId } from 'react';
export type BoardArrow = { from_square: string; to_square: string; kind: 'threat' | 'solution' };
export function squareCenter(square: string, flipped: boolean) {
  const file = square.charCodeAt(0) - 97;
  const rank = Number(square[1]) - 1;
  return { x: (flipped ? 7 - file : file) * 100 + 50, y: (flipped ? rank : 7 - rank) * 100 + 50 };
}
export function BoardArrows({ arrows, flipped }: { arrows: BoardArrow[]; flipped: boolean }) {
  const id = useId().replace(/:/g, '');
  const center = (square: string) => squareCenter(square, flipped);
  return <svg className="board-arrows" viewBox="0 0 800 800" aria-label="Bedrohungs- und Lösungspfeile"><defs>{['threat', 'solution'].map(kind => <marker key={kind} id={`${id}-${kind}`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="3" markerHeight="3" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill={kind === 'threat' ? '#c45540' : '#6b963b'} /></marker>)}</defs>{arrows.map((arrow, i) => { const a = center(arrow.from_square), b = center(arrow.to_square); return <line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={arrow.kind === 'threat' ? '#c45540' : '#6b963b'} strokeWidth="13" strokeLinecap="round" opacity=".8" markerEnd={`url(#${id}-${arrow.kind})`}><title>{arrow.kind === 'threat' ? 'Bedrohung' : 'Lösung'}: {arrow.from_square} → {arrow.to_square}</title></line>; })}</svg>;
}
