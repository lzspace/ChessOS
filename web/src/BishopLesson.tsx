import { useState } from 'react';
import { bishopCheck, bishopFeedback, lineTitle, type bishopLesson, type BishopLine } from './bishopLessonContent';
import { Icon } from './Icon';
import { TheoryBoard } from './TheoryBoard';
import { germanSan } from './TranspositionLesson';
import { useBoardPlayback } from './useBoardPlayback';
import { ComparisonCheck } from './VariantStudy';

type Lesson = NonNullable<ReturnType<typeof bishopLesson>>;

function Sources({ lesson }: { lesson: Lesson }) {
  return <details className="guided-more bishop-sources"><summary>Fundstellen</summary><ul>
    {lesson.comparison.sources.map(source => <li key={source.id}>{[source.title, source.authors.join(', '),
      source.book_pages && `S. ${source.book_pages}`, source.anchor].filter(Boolean).join(' · ')}</li>)}
  </ul></details>;
}

export function BishopWalkthrough({ lesson, line, onFinish }: { lesson: Lesson; line: BishopLine; onFinish: () => void }) {
  const [index, setIndex] = useState(0);
  const frames = lesson.lines[line];
  const frame = frames[index];
  const path = lesson.paths[line];
  const playback = useBoardPlayback(frames[0].ply);
  const { ply, moving, playing } = playback;
  const last = index === frames.length - 1;
  const shownMove = moving ? ply : ply - 1;
  const notation = playing
    ? `${Math.floor(shownMove / 2) + 1}${shownMove % 2 ? '…' : '.'}${germanSan(path.steps[shownMove].san)}`
    : frame.notation;
  return <section className="bishop-stage" aria-label="Brettlektion zum Läufer">
    <figure className="bishop-board">
      <figcaption className="bishop-board-caption"><span>{['Der Aufbau', 'Die Variante', 'Die Läuferidee'][index]}</span><span>{index + 1} / {frames.length}</span></figcaption>
      <TheoryBoard fen={path.contexts[ply].fen} flipped={false} teachingMarks={playing ? undefined : frame.marks}
        movingUci={moving ? path.steps[ply].uci : undefined} label={`${lineTitle[line]} ${moving ? 'beim Zug' : 'nach'} ${notation}`} />
      <p className="bishop-notation">{notation}</p>
    </figure>
    <div className="bishop-copy">
      {playing ? <div><h3>Die Zugfolge am Brett</h3><p>Beobachte, wie die neue Stellung Zug für Zug entsteht.</p></div>
        : <div aria-live="polite"><h3>{frame.title}</h3><p>{frame.text}</p>
        <aside className="bishop-cue"><strong>Am Brett</strong><p>{frame.cue}</p></aside>
        {frame.memory && <p className="bishop-memory"><Icon name="bulb" size={17} /> <span><strong>Merksatz</strong> {frame.memory}</span></p>}</div>}
      <div className="bishop-actions">
        {playing ? <button type="button" className="secondary" onClick={() => playback.jump(frame.ply)}>Zur Endstellung</button>
          : <>
            {last ? <button type="button" className="primary" onClick={onFinish}>Etappe abschließen <Icon name="check" size={17} /></button>
              : <button type="button" className="primary" onClick={() => {
                playback.play(ply, frames[index + 1].ply);
                setIndex(index + 1);
              }}>{index === 0 ? 'Variante ansehen' : 'Läuferidee ansehen'} <Icon name="arrow" size={17} /></button>}
            {index > 0 && <>
              <button type="button" className="text-button" onClick={() => playback.play(frames[index - 1].ply, frame.ply)}>Übergang wiederholen</button>
              <button type="button" className="text-button" onClick={() => {
                playback.jump(frames[index - 1].ply);
                setIndex(index - 1);
              }}>Zurück</button>
            </>}
          </>}
      </div>
      <Sources lesson={lesson} />
    </div>
  </section>;
}

export function BishopRecognition({ lesson, onAnswer, onFinish }: {
  lesson: Lesson; onAnswer: (id: string, correct: boolean) => void; onFinish: () => void;
}) {
  const [index, setIndex] = useState(0);
  const [picked, setPicked] = useState<BishopLine>();
  const line: BishopLine = index === 0 ? 'slav' : 'declined';
  const frame = lesson.lines[line][0];
  const correct = picked === line;
  return <section className="bishop-stage" aria-label="Variante erkennen">
    <figure className="bishop-board">
      <figcaption className="bishop-board-caption"><span>Stellung {index + 1} von 2</span></figcaption>
      <TheoryBoard fen={frame.fen} flipped={false} teachingMarks={picked ? frame.marks : []} label="Aufgabenstellung" />
    </figure>
    <div className="bishop-copy">
      <h3>Welche Variante siehst du?</h3><p>Schau, welcher schwarze Bauer d5 deckt.</p>
      <div className="board-choice-list" role="group" aria-label="Variante zuordnen">
        {(['declined', 'slav'] as const).map(choice => <button key={choice} type="button" className="board-choice"
          disabled={!!picked} data-result={picked && (choice === line ? 'correct' : choice === picked ? 'incorrect' : undefined)}
          onClick={() => { setPicked(choice); onAnswer(`recognition:${line}`, choice === line); }}>{lineTitle[choice]}</button>)}
      </div>
      {picked && <><p className="comparison-feedback" data-correct={correct} role="status">
        <strong>{correct ? 'Richtig.' : `Das ist ${lineTitle[line]}.`}</strong> {frame.memory}</p>
        <div className="bishop-actions"><button type="button" className="primary" onClick={() => {
          if (index === 1) onFinish();
          else { setPicked(undefined); setIndex(1); }
        }}>{index === 0 ? 'Nächste Stellung' : 'Etappe abschließen'} <Icon name={index === 0 ? 'arrow' : 'check'} size={17} /></button></div></>}
    </div>
  </section>;
}

export function BishopTransfer({ lesson, answerBase, onAnswer, onFinish }: {
  lesson: Lesson; answerBase: string; onAnswer: (id: string, correct: boolean) => void; onFinish: () => void;
}) {
  const [line, setLine] = useState<BishopLine>('declined');
  const [answered, setAnswered] = useState(false);
  const frame = lesson.lines[line][2];
  return <section className="bishop-stage bishop-transfer" aria-label="Läuferideen am Brett vergleichen">
    <figure className="bishop-board">
      <figcaption className="bishop-board-caption">Stellung wechseln</figcaption>
      <div className="bishop-position-switch" role="group" aria-label="Vergleichsstellung wählen">
        <button type="button" aria-pressed={line === 'declined'} onClick={() => setLine('declined')}>Abgelehnt · Lg5</button>
        <button type="button" aria-pressed={line === 'slav'} onClick={() => setLine('slav')}>Slawisch · …Lf5</button>
      </div>
      <TheoryBoard fen={frame.fen} flipped={false} label={lineTitle[line]} />
      {answered && <p className="bishop-notation">{frame.notation}</p>}
    </figure>
    <div className="bishop-copy">
      <p className="bishop-compare-instruction">Wechsle die Stellung und schau jeweils auf den Läufer. Vergleiche seine Aufgabe und die Zugreihenfolge.</p>
      <ComparisonCheck check={bishopCheck} answerPath={`${answerBase}/comparisons/${lesson.comparison.id}/answer`}
        explain={bishopFeedback} onChecked={correct => { setAnswered(true); onAnswer(lesson.comparison.id, correct); }} />
      {answered && <div className="bishop-actions"><button type="button" className="primary" onClick={onFinish}>
        Etappe abschließen <Icon name="check" size={17} /></button></div>}
      <Sources lesson={lesson} />
    </div>
  </section>;
}
