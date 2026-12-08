import { TheoryBoard } from './TheoryBoard';
import './personal-strategy.css';

type Example = {
  status: 'confirmed_gap' | 'applied' | 'alternative' | 'reference' | 'structure';
  kind: 'threat' | 'opportunity' | 'plan' | 'structure';
  game_id: string; white: string; black: string; ply: number; color: string; san: string;
  fen: string; variant: string | null; structure?: string; explanation: string; loss?: number;
  comparisons?: { best: string; san: string }[];
  reference: { title: string; fen: string };
};
type Citation = { title: string; authors: string[]; anchor: string | null; book_pages: string | null; pdf_pages: number[] };
export type StrategyLesson = {
  mechanism_id: string; title: string; goal: string; alternatives: string[];
  chapter: { id: string; title: string; path_id: string; ply: number };
  dimension: { id: string; label: string; level: number };
  sources: Citation[]; games: number; gap_games: number;
  exercises: { id: string; prompt: string }[];
  examples: Example[];
  remeasurement: { previous_level: number; current_level: number; completed: number; independent: number };
};

function findingLabel(example: Example) {
  switch (example.status) {
    case 'confirmed_gap': return {
      threat: 'Bestätigter Fehler bei der Gefahrenabwehr',
      opportunity: 'Bestätigte verpasste Gelegenheit',
      plan: 'Bestätigter Fehler bei der Planwahl',
      structure: 'Bestätigter Fehler',
    }[example.kind];
    case 'applied': return 'Geprüfter Planzug';
    case 'alternative': return 'Geprüfter Alternativzug';
    case 'reference': return 'Gleiche Referenzstellung';
    case 'structure': return 'Gleiche Bauernstellung';
  }
}

function LessonExample({ example }: { example: Example }) {
  const { reference } = example;
  const flipped = example.color === 'black';
  const analysis = new URLSearchParams({ game: example.game_id, ply: String(example.ply - 1) });
  const verified = example.status === 'confirmed_gap' || example.status === 'applied' || example.status === 'alternative';
  const counterpart = example.status === 'structure' || example.status === 'reference' ? null : example.comparisons?.at(-1)?.san;
  return <details className="personal-strategy-example">
    <summary>{findingLabel(example)} · {example.white} – {example.black} · {example.san}</summary>
    {example.variant && <p>Zuletzt erreichter Variantenkontext · {example.variant}</p>}
    {example.structure && <p>{example.structure}</p>}
    {example.status === 'alternative' ? <p>Stockfish bestätigt deinen Zug als spielbare Alternative in dieser Stellung.</p> :
      <p>{example.explanation}</p>}
    {verified && counterpart && typeof example.loss === 'number' && <p>
      Geprüfter Engine-Kandidat {counterpart} · Verlust {example.loss.toLocaleString('de-DE', { maximumFractionDigits: 2 })} Erwartungspunkte.
    </p>}
    <div className="personal-strategy-boards">
      <figure><TheoryBoard fen={example.fen} flipped={flipped} /><figcaption>Eigene Stellung vor {example.san}</figcaption></figure>
      <figure><TheoryBoard fen={reference.fen} flipped={flipped} /><figcaption>{reference.title}</figcaption></figure>
    </div>
    <a className="secondary" href={`/#analyse?${analysis}`} target="_blank" rel="noopener noreferrer">Partiestellung analysieren ↗</a>
  </details>;
}

export function PersonalStrategyLessons({ items, busy, onOpenTheory, onPractice }: {
  items: StrategyLesson[]; busy: boolean;
  onOpenTheory: (item: StrategyLesson) => void; onPractice: (item: StrategyLesson) => void;
}) {
  if (!items.length) return <p className="focus-fallback">In den gefilterten Partien wurde noch keine passende strategische Stellung erreicht.</p>;
  return <div className="personal-strategy-lessons">
    {items.map(item => <article className="personal-strategy-card" key={item.mechanism_id}>
      <h3>{item.title}</h3>
      <p>{item.goal}</p>
      <p className="strategy-lesson-why">{item.gap_games >= 2 && item.dimension.level <= 2 ? 'Wiederkehrender Lernbedarf · ' :
        item.gap_games ? 'Konkreter Entscheidungspunkt · ' : 'Thema aus deinem Repertoire · '}
        {item.games} {item.games === 1 ? 'passende Partie' : 'passende Partien'}
        {item.gap_games > 0 && ` · ${item.gap_games} mit bestätigtem Fehler`}
      </p>
      <div className="personal-strategy-evidence">
        {item.examples.map(example => <LessonExample key={example.game_id} example={example} />)}
      </div>
      <details className="personal-strategy-example">
        <summary>Planvarianten, Quellen und passende Übungen</summary>
        <ul>{item.alternatives.map(alternative => <li key={alternative}>{alternative}</li>)}</ul>
        <ul>{item.sources.map((row, index) => <li key={index}>
          {[row.authors.join(', '), row.title, row.anchor, row.book_pages && 'S. ' + row.book_pages,
            row.pdf_pages.length > 0 && 'PDF-S. ' + row.pdf_pages.join(', ')].filter(Boolean).join(' · ')}
        </li>)}</ul>
        {item.exercises.length > 0 && <ul>{item.exercises.map(task => <li key={task.id}>{task.prompt}</li>)}</ul>}
      </details>
      <div className="strategy-lesson-measurement">
        <strong>{item.dimension.label}</strong>
        <span>Stufe {item.remeasurement.previous_level}/5 beim Erstellen · aktuell {item.remeasurement.current_level}/5</span>
        {item.remeasurement.completed > 0 && <span>{item.remeasurement.completed} {item.remeasurement.completed === 1 ? 'Aufgabe' : 'Aufgaben'} seit Planbeginn bearbeitet · {item.remeasurement.independent} selbstständig neu gelöst</span>}
      </div>
      <div className="strategy-lesson-actions">
        <button className="secondary" type="button" disabled={busy} onClick={() => onOpenTheory(item)}>Theorie öffnen</button>
        {item.exercises.length > 0 && <button className="primary" type="button" disabled={busy} onClick={() => onPractice(item)}>Passende Übungen starten</button>}
      </div>
    </article>)}
  </div>;
}
