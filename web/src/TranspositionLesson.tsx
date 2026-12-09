import { useState } from 'react';
import type { OpeningCourse, TheoryPath } from './coursePath';
import { Icon } from './Icon';
import { TheoryBoard } from './TheoryBoard';
import { useBoardPlayback } from './useBoardPlayback';

const end = 6;
const boardKey = (fen: string) => fen.split(' ').slice(0, 4).join(' ');
export const germanSan = (san: string) => san.replace(/^[NBRQ]/, letter => ({ N: 'S', B: 'L', R: 'T', Q: 'D' }[letter] ?? letter));

export function transpositionPaths(course: OpeningCourse) {
  if (!course.variant_study?.chapters.CH02?.some(item => item.id === 'VG01' && item.same_position)) return;
  const [direct, indirect, slav] = ['P01', 'P11', 'P03'].map(id => course.paths.find(path => path.id === id));
  if (!direct?.contexts[end] || !indirect?.contexts[end] || !slav?.contexts[end]) return;
  const key = boardKey(direct.contexts[end].fen);
  if (key !== boardKey(indirect.contexts[end].fen) || key === boardKey(slav.contexts[end].fen)) return;
  return { direct, indirect, slav };
}

function notation(path: TheoryPath, ply = end) {
  return path.steps.slice(0, ply).map((move, index) => `${index % 2 === 0 ? `${index / 2 + 1}. ` : ''}${germanSan(move.san)}`).join(' ');
}

type Paths = NonNullable<ReturnType<typeof transpositionPaths>>;

export function TranspositionWalkthrough({ paths, onFinish }: { paths: Paths; onFinish: () => void }) {
  const [second, setSecond] = useState(false);
  const playback = useBoardPlayback(0);
  const { ply, moving, playing } = playback;
  const path = second ? paths.indirect : paths.direct;
  const atGoal = ply === end;
  return <section className="bishop-stage" aria-label="Zwei Zugfolgen nachspielen">
    <figure className="bishop-board">
      <figcaption className="bishop-board-caption"><span>Weg {second ? 'B' : 'A'}</span><span>{ply} / {end} Halbzüge</span></figcaption>
      <TheoryBoard fen={path.contexts[ply].fen} flipped={false} movingUci={moving ? path.steps[ply].uci : undefined}
        label={`Weg ${second ? 'B' : 'A'} nach ${notation(path, ply) || 'der Ausgangsstellung'}`} />
      <p className="bishop-notation">{notation(path, ply) || 'Ausgangsstellung'}</p>
    </figure>
    <div className="bishop-copy">
      <h3>{second ? 'Schwarz entwickelt zuerst den Springer' : 'Schwarz besetzt zuerst d5'}</h3>
      <p>{second ? 'Schwarz beginnt mit …Sf6. Erst im dritten Zug folgt …d5. Beobachte, wie der zweite Weg dieselbe Stellung erreicht.'
        : 'Im ersten Weg antwortet Schwarz mit …d5. Spiele die ersten drei Züge nach und achte darauf, wo die Bauern und Springer am Ende stehen.'}</p>
      {atGoal && <aside className="bishop-cue"><strong>Am Brett</strong><p>{second
        ? 'Die Figuren stehen wie nach Weg A, Weiß ist am Zug und die Zugrechte stimmen überein. Das ist eine Zugumstellung.'
        : 'Weiß hat Bauern auf c4 und d4 und einen Springer auf c3. Schwarz hat Bauern auf d5 und e6 und einen Springer auf f6. Weiß ist am Zug.'}</p></aside>}
      <div className="bishop-actions">
        {atGoal && second ? <button type="button" className="primary" onClick={onFinish}>Etappe abschließen <Icon name="check" size={17} /></button>
          : atGoal ? <button type="button" className="primary" onClick={() => { setSecond(true); playback.jump(0); }}>Weg B nachspielen <Icon name="arrow" size={17} /></button>
          : <button type="button" className="primary" disabled={playing} onClick={() => playback.play(ply, ply + 1)}>Nächsten Halbzug zeigen <Icon name="arrow" size={17} /></button>}
        {ply > 0 && <button type="button" className="text-button" disabled={playing} onClick={() => playback.jump(ply - 1)}>Halbzug zurück</button>}
      </div>
    </div>
  </section>;
}

export function TranspositionQuiz({ paths, onAnswer, onFinish }: {
  paths: Paths; onAnswer: (id: string, correct: boolean) => void; onFinish: () => void;
}) {
  const [selected, setSelected] = useState<string[]>([]);
  const [checked, setChecked] = useState(false);
  const correctIds = [paths.direct.id, paths.indirect.id];
  const correct = correctIds.every(id => selected.includes(id));
  return <section className="bishop-stage" aria-label="Zugfolgen zuordnen">
    <figure className="bishop-board">
      <figcaption className="bishop-board-caption">Zielstellung · Weiß am Zug</figcaption>
      <TheoryBoard fen={paths.direct.contexts[end].fen} flipped={false} label="Zielstellung der Zugumstellung" />
    </figure>
    <div className="bishop-copy">
      <fieldset className="variant-check">
        <legend>Welche zwei Zugfolgen führen zu dieser Stellung?</legend>
        <p>Wähle genau zwei Wege aus.</p>
        {[paths.direct, paths.slav, paths.indirect].map(path => <label key={path.id} className="comparison-option"
          data-result={checked && (correctIds.includes(path.id) ? 'correct' : selected.includes(path.id) ? 'incorrect' : undefined)}>
          <input type="checkbox" checked={selected.includes(path.id)} disabled={checked || (selected.length === 2 && !selected.includes(path.id))}
            onChange={event => setSelected(event.target.checked ? [...selected, path.id] : selected.filter(id => id !== path.id))} />
          <span>{notation(path)}</span>
        </label>)}
        {!checked && <button type="button" className="secondary" disabled={selected.length !== 2} onClick={() => {
          setChecked(true); onAnswer('CH02:transposition:quiz', correct);
        }}>Antwort prüfen</button>}
      </fieldset>
      {checked && <p className="comparison-feedback" role="status" data-correct={correct}>
        <strong>{correct ? 'Richtig.' : 'Die beiden passenden Wege sind markiert.'}</strong> In beiden Fällen steht der schwarze Bauer am Ende auf e6.
        Im slawischen Weg steht der Bauer auf c6. Auch der weiße Springer steht dort anders.
      </p>}
      {checked && <div className="bishop-actions"><button type="button" className="primary" onClick={onFinish}>
        Etappe abschließen <Icon name="check" size={17} /></button></div>}
    </div>
  </section>;
}
