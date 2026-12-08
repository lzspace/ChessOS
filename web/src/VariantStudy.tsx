import { useId, useState, type ComponentType } from 'react';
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

export function VariantMatrix({ data, start }: { data: VariantStudyData; start: [string, string] }) {
  const [left, setLeft] = useState(start[0]);
  const [right, setRight] = useState(start[1]);
  const [documentedOnly, setDocumentedOnly] = useState(true);
  const options = Object.entries(data.variants).sort(([, a], [, b]) => a.localeCompare(b, 'de'));
  const rows = Object.entries(data.matrix).filter(([, entry]) => !documentedOnly || [left, right].some(variant =>
    entry.cells[variant] && entry.cells[variant] !== 'insufficiently_investigated'));
  const columns = [left, right].map(variant => ({ id: variant, name: data.variants[variant] }));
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
    <label className="variant-matrix-toggle"><input type="checkbox" checked={documentedOnly}
      onChange={event => setDocumentedOnly(event.target.checked)} /> Nur Mechanismen mit einem Befund anzeigen</label>
    {!rows.length && <p>Für diese Kombination sind noch keine Befunde erfasst.</p>}
    <div className="variant-matrix-scroll" tabIndex={0} role="region" aria-label="Mechanismenzuordnungen">
      <table className="variant-matrix-table">
        <thead><tr><th scope="col">Mechanismus</th><th scope="col">{data.variants[left]}</th><th scope="col">{data.variants[right]}</th></tr></thead>
        <tbody>
          {rows.map(([id, entry]) => <tr key={id}>
            <th scope="row">{entry.name}</th>
            {[left, right].map((variant, index) => <td key={index} data-relationship={entry.cells[variant]}>
              {relationships[entry.cells[variant]] || 'Nicht erfasst'}
            </td>)}
          </tr>)}
        </tbody>
      </table>
      <div className="variant-matrix-cards">{rows.map(([id, entry]) => <section key={id}>
        <h4>{entry.name}</h4><dl>{columns.map((column, index) => <div key={index}>
          <dt>{column.name}</dt>
          <dd data-relationship={entry.cells[column.id]}>{relationships[entry.cells[column.id]] || 'Nicht erfasst'}</dd>
        </div>)}</dl>
      </section>)}</div>
    </div>
  </details>;
}

export function ComparisonCheck({ check, answerPath, onChecked, explain }: {
  check: NonNullable<StudyCase['check']>;
  answerPath: string;
  onChecked: (correct: boolean) => void;
  explain?: (optionId: string) => string;
}) {
  const group = useId();
  const [optionId, setOptionId] = useState('');
  const [feedback, setFeedback] = useState<{ correct: boolean; feedback: string } | null>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');

  async function submit() {
    setPending(true);
    setError('');
    try {
      const answer = await api<NonNullable<typeof feedback>>(answerPath, 'POST', { option_id: optionId });
      setFeedback(explain ? { ...answer, feedback: explain(optionId) } : answer);
      onChecked(answer.correct);
    } catch (error) {
      setError((error as Error).message);
    } finally {
      setPending(false);
    }
  }

  return <fieldset className="variant-check">
    <legend>{check.prompt}</legend>
    {check.options.map(option => <label className="comparison-option" key={option.id}>
      <input type="radio" name={group} checked={option.id === optionId} disabled={pending}
        onChange={() => { setOptionId(option.id); setFeedback(null); setError(''); }} />
      <span>{option.text}</span>
    </label>)}
    <button className="secondary" type="button" disabled={!optionId || pending} onClick={() => void submit()}>Antwort prüfen</button>
    {feedback && <p role="status" className="comparison-feedback" data-correct={feedback.correct}><strong>{feedback.correct ? 'Richtig.' : 'Schau noch einmal hin.'}</strong> {feedback.feedback}</p>}
    {error && <p role="alert" className="error">{error}</p>}
  </fieldset>;
}

export function VariantStudy({ data, chapterId, answerBase, annotations, Board, onAnswer, guided }: {
  data: VariantStudyData;
  chapterId: string;
  answerBase: string;
  annotations?: StudyBoards['references'];
  Board: Board;
  onAnswer?: (id: string, correct: boolean) => void;
  guided?: boolean;
}) {
  const cases = data.chapters[chapterId];
  const [caseId, setCaseId] = useState(cases[0].id);
  const [checkedCase, setCheckedCase] = useState('');
  const [step, setStep] = useState(0);
  const current = cases.find(item => item.id === caseId) ?? cases[0];
  const [first, second] = current.positions;
  const showAnnotations = !current.check || checkedCase === current.id || (!!guided && step < 2);
  const positioned = current.positions.map((position, index) => ({ position, index }));
  const visible = guided ? [positioned[step === 0 ? 0 : 1]] : positioned;

  return <section className="variant-study" id="variant-study" tabIndex={-1} aria-labelledby="variant-study-heading">
    <h3 id="variant-study-heading">Ähnliche Stellungen</h3>
    {cases.length > 1 && <label className="variant-study-picker">Stellungsvergleich
      <select aria-label="Stellungsvergleich" value={current.id} onChange={event => { setCaseId(event.target.value); setCheckedCase(''); setStep(0); }}>
        {cases.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}
      </select>
    </label>}
    <p className="variant-study-intro">{guided ? (step === 0 ? current.common : current.difference) : current.title}</p>
    <div className={`variant-comparison-boards${guided ? ' variant-one-board' : ''}`}>
      {visible.map(({ position, index }) => <section key={position.id} aria-label={`Stellung ${index === 0 ? 'A' : 'B'}`}>
        <h4>{index === 0 ? 'A' : 'B'} · {position.variant_name}</h4>
        <p>{position.title} · {position.side_to_move === 'white' ? 'Weiß' : 'Schwarz'} am Zug</p>
        <Board fen={position.fen} flipped={false} annotations={showAnnotations ? annotations?.[position.id] : undefined} />
      </section>)}
    </div>
    {guided && <div className="bishop-actions">
      {step === 0 && <button type="button" className="secondary" onClick={() => setStep(1)}>Stellung B ansehen</button>}
      {step === 1 && current.check && <button type="button" className="primary" onClick={() => setStep(2)}>Jetzt selbst prüfen</button>}
      {step > 0 && <button type="button" className="text-button" onClick={() => setStep(step - 1)}>Zurück</button>}
    </div>}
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
    {current.check && (!guided || step === 2) && <ComparisonCheck key={'check-' + current.id} check={current.check}
      answerPath={`${answerBase}/comparisons/${current.id}/answer`} onChecked={correct => {
        setCheckedCase(current.id); onAnswer?.(current.id, correct);
      }} />}
    {!guided && <VariantMatrix key={'matrix-' + current.id} data={data} start={[first.variant_id, second.variant_id]} />}
  </section>;
}
