import { useState, type ComponentType } from 'react';
import type { StudyBoards, TheoryBoardProps } from './TheoryBoard';
import { ModelGameLibrary, type ModelGameStudies } from './ModelGameLibrary';

const labels = {
  idea: 'Grundidee',
  structure: 'Bauernstruktur',
  plan: 'Strategischer Spielplan',
  counterplay: 'Bedrohungen und Gegenspiel',
  development: 'Figurenentwicklung',
  pawn_breaks: 'Bauernhebel',
  theory: 'Konkrete Theorie',
  mistakes: 'Typische Fehler',
  model_games: 'Modellpartien',
  mechanisms: 'Gemeinsame Mechanismen',
  practice: 'Übungen',
};

type Topic = keyof typeof labels;
type Source = {
  id: string;
  title: string;
  authors: string[];
  file_id: string;
  pdf_pages: number[];
  book_pages: string | null;
  anchor: string | null;
};

export type StudyGuide = {
  sections: { topic: Topic; text: string; reference_ids: string[]; sources: Source[] }[];
  references: Record<string, { title: string; fen: string; description: string }>;
  mechanisms: { id: string; name: string; goal: string }[];
  model_games: { id: string; white: string; black: string; event: string; year: number | null; complete: boolean; reference_ids: string[] }[];
  practice: { prompt: string; reference_id: string };
};

export function ChapterStudyGuide({ guide, annotations, modelGames, Board }: {
  guide: StudyGuide;
  annotations?: StudyBoards['references'];
  modelGames?: ModelGameStudies;
  Board: ComponentType<TheoryBoardProps>;
}) {
  const [picked, setPicked] = useState<{ topic: Topic; id: string } | null>(null);
  return <section className="chapter-study-guide" aria-label="Kapitel-Leitfaden">
    <h3>Kapitel-Leitfaden</h3>
    <div className="explanation-details">
      {guide.sections.map(section => {
        const reference = picked?.topic === section.topic ? guide.references[picked.id] : null;
        return <details key={section.topic} open={section.topic === 'idea'}>
          <summary>{labels[section.topic]}</summary>
          <p>{section.text}</p>
          {section.topic === 'mechanisms' && <ul>
            {guide.mechanisms.map(item => <li key={item.id}><strong>{item.id} · {item.name}</strong> · {item.goal}</li>)}
          </ul>}
          {section.topic === 'model_games' && guide.model_games.length > 0 && (modelGames
            ? <ModelGameLibrary data={modelGames} gameIds={guide.model_games.map(game => game.id)} annotations={annotations} Board={Board} />
            : <ul>
            {guide.model_games.map(game => <li key={game.id}>{game.white} – {game.black} · {game.event} {game.year}
              {!game.complete && ' · Ausschnitt'} · {game.reference_ids.join(', ')}</li>)}
          </ul>)}
          {section.topic === 'practice' && <p><strong>{guide.practice.prompt}</strong></p>}
          <div className="mechanism-reference-links" aria-label="Referenzstellungen">
            {section.reference_ids.map(id => <button key={id} type="button" className="text-button"
              aria-pressed={picked?.topic === section.topic && picked.id === id}
              onClick={() => setPicked(picked?.topic === section.topic && picked.id === id ? null : { topic: section.topic, id })}>
              {id} am Brett
            </button>)}
          </div>
          {reference && <div className="mechanism-reference">
            <div><h4>{reference.title}</h4><p>{reference.description}</p></div>
            <Board fen={reference.fen} flipped={false} annotations={picked ? annotations?.[picked.id] : undefined} />
          </div>}
          <ul className="mechanism-passages">
            {section.sources.map(source => <li key={source.id}>
              {[source.authors.join(', '), source.title, source.book_pages && `S. ${source.book_pages}`,
                source.pdf_pages.length && `PDF-S. ${source.pdf_pages.join(', ')}`, source.anchor, source.file_id]
                .filter(Boolean).join(' · ')}
            </li>)}
          </ul>
        </details>;
      })}
    </div>
  </section>;
}
