import { useId } from 'react';

const arrowStyles = {
  threat: { color: '#c45540', label: 'Bedrohung' },
  solution: { color: '#6b963b', label: 'Lösung' },
  attempt: { color: '#9c3d31', label: 'Deine Auswahl' },
};
export type BoardArrow = { from_square: string; to_square: string; kind: keyof typeof arrowStyles };

export function squareCenter(square: string, flipped: boolean) {
  const file = square.charCodeAt(0) - 97;
  const rank = Number(square[1]) - 1;
  return { x: (flipped ? 7 - file : file) * 100 + 50, y: (flipped ? rank : 7 - rank) * 100 + 50 };
}

export function BoardArrows({ arrows, flipped }: { arrows: BoardArrow[]; flipped: boolean }) {
  const id = useId().replace(/:/g, '');
  return <svg className="board-arrows" viewBox="0 0 800 800" aria-label="Brettmarkierungen">
    <defs>{Object.entries(arrowStyles).map(([kind, style]) =>
      <marker key={kind} id={`${id}-${kind}`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="3" markerHeight="3" orient="auto-start-reverse">
        <path d="M 0 0 L 10 5 L 0 10 z" fill={style.color} />
      </marker>)}</defs>
    {arrows.map((arrow, i) => {
      const start = squareCenter(arrow.from_square, flipped);
      const end = squareCenter(arrow.to_square, flipped);
      const style = arrowStyles[arrow.kind];
      return <line key={i} x1={start.x} y1={start.y} x2={end.x} y2={end.y} stroke={style.color}
        strokeWidth="13" strokeLinecap="round" opacity=".8" markerEnd={`url(#${id}-${arrow.kind})`}>
        <title>{style.label}: {arrow.from_square} → {arrow.to_square}</title>
      </line>;
    })}
  </svg>;
}
