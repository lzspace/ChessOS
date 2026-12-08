import { useState, type ComponentType } from 'react';
import type { StudyBoards, TheoryBoardProps } from './TheoryBoard';
import './model-games.css';

const topics = {
  opening: 'Entstehung der Eröffnungsstellung',
  structure: 'Bauernstruktur erkennen',
  plan: 'Plan wählen',
  preparation: 'Plan vorbereiten',
  counterplay: 'Gegenspiel erkennen',
  implementation: 'Mechanismus umsetzen',
  assessment: 'Entstandene Stellung bewerten',
};

type PlayerGame = {
  id: string;
  white: string;
  black: string;
  event: string;
  year: number | null;
  complete: boolean;
  result: string;
  source_scope: string;
  sources: { id: string; title: string; authors: string[]; file_id: string; pdf_pages: number[]; book_pages: string | null; anchor: string | null }[];
  frames: { fen: string; notation: string | null; reference_ids: string[] }[];
  stages: { topic: keyof typeof topics; ply: number; commentary: string; mechanism_ids: string[] }[];
  decisions: { ply: number; note: string }[];
};
export type ModelGameStudies = {
  games: Record<string, PlayerGame>;
  mechanisms: Record<string, string>;
  coverage: Record<string, { full_games: string[]; excerpts: string[] }>;
};
type Board = ComponentType<TheoryBoardProps>;

const gameName = (game: PlayerGame) => `${game.white} – ${game.black}`;

function ModelGamePlayer({ game, mechanisms, annotations, Board, focusOnPlan }: {
  game: PlayerGame;
  mechanisms: ModelGameStudies['mechanisms'];
  annotations?: StudyBoards['references'];
  Board: Board;
  focusOnPlan?: boolean;
}) {
  const [ply, setPly] = useState((focusOnPlan ? game.stages.find(stage => stage.topic === 'plan') : undefined)?.ply ?? game.stages[0].ply);
  const position = game.frames[ply];
  const last = game.frames.length - 1;
  const stage = game.stages.filter(item => item.ply <= ply).at(-1);
  const decisions = game.decisions.filter(decision => decision.ply === ply);
  const marks = position.reference_ids.flatMap(id => annotations?.[id] ?? []);
  return <article className="model-game-player" aria-label="Modellpartie nachspielen">
    <h4>{gameName(game)}</h4>
    <p>{[game.event, game.year, game.complete ? `Ergebnis ${game.result}` : 'Partieausschnitt · Ergebnis offen'].filter(Boolean).join(' · ')}</p>
    <div className="model-game-layout">
      <div>
        <p role="status">{position.notation ?? 'Ausgangsstellung'} · Halbzug {ply} von {last}</p>
        <Board fen={position.fen} flipped={false} annotations={marks} />
        <div className="model-game-controls">
          <button type="button" className="secondary" disabled={ply === 0} onClick={() => setPly(0)}>Partieanfang</button>
          <button type="button" className="secondary" disabled={ply === 0} onClick={() => setPly(ply - 1)}>Vorheriger Halbzug</button>
          <button type="button" className="secondary" disabled={ply === last} onClick={() => setPly(ply + 1)}>Nächster Halbzug</button>
        </div>
        <label className="model-game-slider">Halbzug der Modellpartie
          <input type="range" min={0} max={last} value={ply}
            aria-valuetext={position.notation ?? 'Ausgangsstellung'}
            onChange={event => setPly(Number(event.target.value))} />
        </label>
      </div>
      <div>
        {focusOnPlan ? <details className="guided-more" open={false}><summary>Andere Lernphasen ansehen</summary><nav className="model-game-stages" aria-label="Lernphasen der Modellpartie">
          {game.stages.map(item => <button key={item.topic} type="button" className="secondary"
            aria-current={stage === item ? 'step' : undefined} onClick={() => setPly(item.ply)}>{topics[item.topic]}</button>)}
        </nav></details> : <nav className="model-game-stages" aria-label="Lernphasen der Modellpartie">
          {game.stages.map((item, index) => <button key={item.topic} type="button" className="secondary"
            aria-current={stage === item ? 'step' : undefined} onClick={() => setPly(item.ply)}>
            {index + 1}. {topics[item.topic]}
          </button>)}
        </nav>}
        {stage && <section className="model-game-commentary" aria-label="Kommentar zur Lernphase">
          <h5>{topics[stage.topic]}</h5>
          <p>Lesepunkt {game.frames[stage.ply].notation ?? 'Ausgangsstellung'}</p>
          <p>{stage.commentary}</p>
          <ul>{stage.mechanism_ids.map(id => <li key={id}>{id} · {mechanisms[id]}</li>)}</ul>
        </section>}
        {decisions.length > 0 && <section aria-label="Kritische Entscheidung">
          <h5>Kritische Entscheidung</h5>
          {decisions.map(decision => <p key={decision.note}>{decision.note}</p>)}
        </section>}
      </div>
    </div>
    <details>
      <summary>Quellen zur Modellpartie</summary>
      <p>{game.source_scope}</p>
      <ul className="mechanism-passages">
        {game.sources.map(source => <li key={source.id}>
          {[source.authors.join(', '), source.title, source.book_pages && `S. ${source.book_pages}`,
            source.pdf_pages.length && `PDF-S. ${source.pdf_pages.join(', ')}`, source.anchor, source.file_id]
            .filter(Boolean).join(' · ')}
        </li>)}
      </ul>
    </details>
  </article>;
}

export function ModelGameLibrary({ data, gameIds, annotations, Board, focusOnPlan }: {
  data: ModelGameStudies;
  gameIds?: string[];
  annotations?: StudyBoards['references'];
  Board: Board;
  focusOnPlan?: boolean;
}) {
  const [selectedId, setSelectedId] = useState(focusOnPlan ? gameIds?.[0] ?? '' : '');
  const [mechanism, setMechanism] = useState('');
  const coverage = mechanism ? data.coverage[mechanism] : null;
  const games = gameIds ?? (coverage ? [...coverage.full_games, ...coverage.excerpts] : Object.keys(data.games));
  const selected = games.includes(selectedId) ? data.games[selectedId] : null;
  return <section className="model-game-library" aria-label="Modellpartien">
    {!gameIds && <label>Mechanismus
      <select aria-label="Mechanismus der Modellpartie" value={mechanism}
        onChange={event => { setMechanism(event.target.value); setSelectedId(''); }}>
        <option value="">Alle Mechanismen</option>
        {Object.entries(data.mechanisms).map(([id, name]) => <option key={id} value={id}>{id} · {name}</option>)}
      </select>
    </label>}
    {coverage && <p role="status">
      {games.length === 0 ? 'Für diesen Mechanismus ist noch keine Modellpartie belegt.' :
        `${coverage.full_games.length} vollständig · ${coverage.excerpts.length} als Ausschnitt`}
    </p>}
    {games.length > 0 && <ul className="model-game-list">
      {games.map(id => {
        const game = data.games[id];
        return <li key={id}><button type="button" className="secondary" aria-pressed={selectedId === id}
          onClick={() => setSelectedId(selectedId === id ? '' : id)}>
          {id} · {gameName(game)}{!game.complete && ' · Ausschnitt'}
        </button></li>;
      })}
    </ul>}
    {selected && <ModelGamePlayer key={selected.id} game={selected} mechanisms={data.mechanisms}
      annotations={annotations} Board={Board} focusOnPlan={focusOnPlan} />}
  </section>;
}
