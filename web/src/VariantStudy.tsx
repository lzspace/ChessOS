import { useState, type ComponentType } from 'react';
import { api } from './api';
import type { StudyBoards, TheoryBoardProps } from './TheoryBoard';
import './variant-study.css';

const relationships: Record<string, string> = {
  characteristic: 'Charakteristisch',
  regularly_occurring: 'Regelmäßig vorkommend',
  situational: 'Kann auftreten',
  not_characteristic: 'Nicht charakteristisch',
  insufficiently_investigated: 'Unzureichend untersucht',
};

type StudyPosition = {
  id: string;
  title: string;
  fen: string;
  variant_id: string;
  variant_name: string;
  side_to_move: 'white' | 'black';
};
type StudyCase = {
  id: string;
  title: string;
  common: string;
  difference: string;
  boundary: string;
  positions: [StudyPosition, StudyPosition];
  same_variant: boolean;
  same_position: boolean;
  mechanism_ids: string[];
  check?: { prompt: string; options: { id: string; text: string }[] };
  sources: { id: string; title: string; authors: string[]; file_id: string; pdf_pages: number[]; book_pages: string | null; anchor: string | null }[];
};
export type VariantStudyData = {
  chapters: Record<string, StudyCase[]>;
  variants: Record<string, string>;
  matrix: Record<string, { name: string; cells: Record<string, string> }>;
};
type Board = ComponentType<TheoryBoardProps>;

function VariantMatrix({ data, start }: { data: VariantStudyData; start: [string, string] }) {
  const [left, setLeft] = useState(start[0]);
  const [right, setRight] = useState(start[1]);
  const options = Object.entries(data.variants).sort(([, a], [, b]) => a.localeCompare(b, 'de'));
  return <details className="variant-matrix">
    <summary>Mechanismenmatrix</summary>
    <div className="variant-matrix-filters">
      <label>Variante A
        <select aria-label="Variante A" value={left} onChange={event => setLeft(event.target.value)}>
          {options.map(([id, name]) => <option key={id} value={id}>{name}</option>)}
        </select>
      </label>
      <label>Variante B
        <select aria-label="Variante B" value={right} onChange={event => setRight(event.target.value)}>
          {options.map(([id, name]) => <option key={id} value={id}>{name}</option>)}
        </select>
      </label>
    </div>
    <div className="variant-matrix-scroll" tabIndex={0} role="region" aria-label="Mechanismenzuordnungen">
      <table>
        <thead><tr><th scope="col">Mechanismus</th><th scope="col">{data.variants[left]}</th><th scope="col">{data.variants[right]}</th></tr></thead>
        <tbody>
          {Object.entries(data.matrix).map(([id, entry]) => <tr key={id}>
            <th scope="row">{id} · {entry.name}</th>
            {[left, right].map((variant, index) => <td key={index} data-relationship={entry.cells[variant]}>
              {relationships[entry.cells[variant]] || 'Nicht erfasst'}
            </td>)}
          </tr>)}
        </tbody>
      </table>
    </div>
  </details>;
}

function SelfCheck({ check, answerPath, onChecked }: {
  check: NonNullable<StudyCase['check']>;
  answerPath: string;
  onChecked: () => void;
}) {
  const [optionId, setOptionId] = useState('');
  const [feedback, setFeedback] = useState<{ correct: boolean; feedback: string } | null>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');

  async function submit() {
    setPending(true);
    setError('');
    try {
      setFeedback(await api(answerPath, 'POST', { option_id: optionId }));
      onChecked();
    } catch (error) {
      setError((error as Error).message);
    } finally {
      setPending(false);
    }
  }

  return <fieldset className="variant-check">
    <legend>Selbstkontrolle zum Vergleich</legend>
    <p>{check.prompt}</p>
    {check.options.map(option => <label key={option.id}>
      <input type="radio" name="transfer-option" checked={option.id === optionId} disabled={pending}
        onChange={() => { setOptionId(option.id); setFeedback(null); setError(''); }} />
      <span>{option.text}</span>
    </label>)}
    <button className="secondary" type="button" disabled={!optionId || pending} onClick={() => void submit()}>Antwort prüfen</button>
    {feedback && <p role="status"><strong>{feedback.correct ? 'Richtig.' : 'Schau noch einmal hin.'}</strong> {feedback.feedback}</p>}
    {error && <p role="alert" className="error">{error}</p>}
  </fieldset>;
}

export function VariantStudy({ data, chapterId, answerBase, annotations, Board }: {
  data: VariantStudyData;
  chapterId: string;
  answerBase: string;
  annotations?: StudyBoards['references'];
  Board: Board;
}) {
  const cases = data.chapters[chapterId];
  const [caseId, setCaseId] = useState(cases[0].id);
  const [checkedCase, setCheckedCase] = useState('');
  const current = cases.find(item => item.id === caseId) ?? cases[0];
  const [first, second] = current.positions;
  const showAnnotations = !current.check || checkedCase === current.id;

  return <section className="variant-study" id="variant-study" tabIndex={-1} aria-labelledby="variant-study-heading">
    <h3 id="variant-study-heading">Ähnliche Stellungen</h3>
    <label className="variant-study-picker">Stellungsvergleich
      <select aria-label="Stellungsvergleich" value={current.id} onChange={event => { setCaseId(event.target.value); setCheckedCase(''); }}>
        {cases.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}
      </select>
    </label>
    <p>{current.same_position ? 'Zugumstellung · gleicher Stellungsschlüssel' : current.same_variant
      ? 'Stellungswechsel innerhalb einer Variante' : 'Vergleich zwischen Varianten'}</p>
    <div className="variant-comparison-boards">
      {current.positions.map((position, index) => <section key={position.id} aria-label={`Stellung ${index === 0 ? 'A' : 'B'}`}>
        <h4>{index === 0 ? 'A' : 'B'} · {position.variant_name}</h4>
        <p>{position.id} · {position.title} · {position.side_to_move === 'white' ? 'Weiß' : 'Schwarz'} am Zug</p>
        <Board fen={position.fen} flipped={false} annotations={showAnnotations ? annotations?.[position.id] : undefined} />
        <ul className="variant-motif-links">{current.mechanism_ids.map(id => <li key={id}>
          {id} · {data.matrix[id].name} · {relationships[data.matrix[id].cells[position.variant_id]] || 'Nicht erfasst'}
        </li>)}</ul>
      </section>)}
    </div>
    {!showAnnotations && current.positions.some(position => annotations?.[position.id]?.length) &&
      <p className="muted">Brettannotation nach der Antwortprüfung verfügbar.</p>}
    {current.check && <SelfCheck key={'check-' + current.id} check={current.check}
      answerPath={`${answerBase}/comparisons/${current.id}/answer`} onChecked={() => setCheckedCase(current.id)} />}
    <details key={'explanation-' + current.id} className="variant-explanation">
      <summary>Gemeinsamkeiten, Unterschiede und Transfergrenze</summary>
      <dl>
        <dt>Gemeinsamkeit</dt><dd>{current.common}</dd>
        <dt>Unterschied</dt><dd>{current.difference}</dd>
        <dt>Transfergrenze</dt><dd>{current.boundary}</dd>
      </dl>
      <h4>Quellen</h4>
      <ul className="mechanism-passages">
        {current.sources.map(source => <li key={source.id}>
          {[source.authors.join(', '), source.title, source.book_pages && `S. ${source.book_pages}`,
            source.pdf_pages.length && `PDF-S. ${source.pdf_pages.join(', ')}`, source.anchor, source.file_id]
            .filter(Boolean).join(' · ')}
        </li>)}
      </ul>
    </details>
    <VariantMatrix key={'matrix-' + current.id} data={data} start={[first.variant_id, second.variant_id]} />
  </section>;
}
