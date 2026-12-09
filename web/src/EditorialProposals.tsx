import { useState, useEffect, type FormEvent } from 'react';
import { api } from './api';
import { TheoryBoard } from './TheoryBoard';
import './editorial-proposals.css';

const topics: Record<string, string> = {
  idea: 'Grundidee', structure: 'Bauernstruktur', plan: 'Spielplan', counterplay: 'Gegenspiel',
  development: 'Figurenentwicklung', pawn_breaks: 'Bauernhebel', theory: 'Theorie',
  mistakes: 'Typische Fehler', model_games: 'Modellpartien', mechanisms: 'Mechanismen', practice: 'Übungen',
};
const states: Record<string, string> = { pending: 'Offen', approved: 'Freigegeben', rejected: 'Abgelehnt' };
const events: Record<string, string> = {
  created: 'Angelegt', edited: 'Bearbeitet', validated: 'Geprüft', proposal_approved: 'Freigegeben',
  rejected: 'Abgelehnt', content_restored: 'Wiederhergestellt',
};
type Version = { id: string; version: string; content_hash: string; status: string };
type Mechanism = { id: string; name: string };
type Chapter = { id: string; title: string; sections: { topic: string; mechanisms: Mechanism[] }[] };
type Origin = { provider: string; model?: string };
type SourceNote = { title: string; author: string; locator: string; anchor: string; observation: string };
type Source = { id: string; work?: { title: string; authors: string[] }; locator?: string; anchor?: string; book_pages?: string; pdf_pages?: number[]; scope?: string; note?: SourceNote };
type Brief = {
  before_text: string; sources: Source[]; chapter_title: string; mechanism: Mechanism;
  target: { chapter_id: string; topic: string; mechanism_id: string; source_note: SourceNote | null };
  objectives: string[]; references: { id: string; title: string; fen: string }[];
  exercises: { id: string; prompt: string }[]; model_games: { id: string; white: string; black: string }[];
  gaps: string[];
  signals: { window_days: number; minimum_learners: number; ap10: {
    praktiziert: number; fehler_oder_hilfe: number | null; bis_stufe_2: number | null;
  } | null; ap11: number | null };
};
type Exercise = {
  reference_id: string; objective_id: string; kind: string; prompt: string; hint: string; explanation: string; answer: object;
};
type Change = { rationale: string; text: string; passage_ids: string[]; exercises: Exercise[]; source_comparison: string | null };
type Validation = {
  status: string; engine_required?: boolean; engine?: { name: string };
  checks?: { exercise_id: string; san: string; uci: string; budget: number; passed: boolean;
    best: string | null; expected_loss: number | null; cp_loss: number | null; reason_codes?: string[] }[];
};
type Revision = { action: string; revision: number; actor: string; note: string; at: number;
  change?: Change; result_content_hash?: string; attested?: boolean; validation?: Validation };
type Proposal = {
  id: string; status: string; revision: number; context: Brief & { origin: Origin }; change: Change;
  result: Version | null; history: Revision[]; validation: Validation; review_ready: boolean;
};
type Overview = {
  chapters: Chapter[]; model_available: boolean;
  proposals: { id: string; status: string; revision: number; rationale: string | null; origin: Origin }[];
  can_restore: boolean; successor: Version | null; previous: Version | null; previous_event: Revision | null;
};

const emptySource: SourceNote = { title: '', author: '', locator: '', anchor: '', observation: '' };
const sourceLabels: Record<keyof SourceNote, string> = {
  title: 'Werktitel', author: 'Autor', locator: 'Ausgabe oder Link', anchor: 'Seite oder Kapitel',
  observation: 'Eigene Zusammenfassung der Fundstelle',
};

function sourceLabel(source: Source) {
  return source.note
    ? [source.note.author, source.note.title, source.note.locator, source.note.anchor].join(' · ')
    : [source.work?.authors.join(', '), source.work?.title, source.anchor, source.book_pages,
        source.pdf_pages?.length && 'PDF-S. ' + source.pdf_pages.join(', ')].filter(Boolean).join(' · ');
}

function originLabel(origin: Origin) {
  return origin.provider === 'openai' ? 'KI · ' + (origin.model || 'OpenAI') :
    origin.provider === 'restore' ? 'Wiederherstellung' : 'Redaktion';
}

function ReviewEvidence({ validation, revision }: { validation?: Validation; revision: number }) {
  const checks = validation?.checks || [];
  return <section className="editorial-validation" aria-label="Prüfstatus">
    <strong>Revision {revision} · {
      validation?.status === 'passed' ? 'Strukturprüfung bestanden' + (validation.engine ? ' · Zugprüfung bestanden' : '') :
        validation?.status === 'failed' ? 'Zugprüfung fehlgeschlagen' :
          validation?.status === 'engine_required' ? 'Stockfish-Zugprüfung erforderlich' : 'Kein Prüfbeleg hinterlegt'
    }</strong>
    {validation?.engine && <p>{validation.engine.name}</p>}
    {checks.length > 0 && <ul>{checks.map(check => <li key={check.exercise_id + check.uci + check.budget}>
      {check.san} · {check.budget.toLocaleString('de-DE')} Knoten · {check.passed ? 'bestanden' : 'fehlgeschlagen'}
      {check.best && ` · bester Zug ${check.best}`}
      {check.cp_loss != null && ` · ${check.cp_loss.toLocaleString('de-DE')} cp Verlust`}
      {check.expected_loss != null && ` · ${check.expected_loss.toLocaleString('de-DE')} Erwartungspunkte Verlust`}
      {check.reason_codes?.includes('missed_mate') && ' · verpasst ein erzwungenes Matt'}
      {check.reason_codes?.includes('allows_mate') && ' · erlaubt ein gegnerisches Matt'}
    </li>)}</ul>}
  </section>;
}

function ChangeForm({ value, brief, busy, requiresNote, onCancel, onSave }: {
  value: Change; brief: Brief; busy: boolean; requiresNote?: boolean; onCancel: () => void; onSave: (change: Change, note: string) => void;
}) {
  const [change, setChange] = useState(value);
  const [exerciseJson, setExerciseJson] = useState(JSON.stringify(value.exercises, null, 2));
  const [note, setNote] = useState('');
  const [invalid, setInvalid] = useState('');
  function submit(event: FormEvent) {
    event.preventDefault();
    try {
      const exercises: unknown = JSON.parse(exerciseJson);
      if (!Array.isArray(exercises)) throw new Error();
      setInvalid('');
      onSave({ ...change, exercises }, note);
    } catch { setInvalid('Die Übungen müssen als JSON-Liste vorliegen.'); }
  }
  return <form className="editorial-form" onSubmit={submit}>
    <label>Begründung<textarea required maxLength={4000} rows={3} value={change.rationale}
      onChange={event => setChange({ ...change, rationale: event.target.value })} /></label>
    <label>Vorgeschlagener Abschnitt<textarea required maxLength={4000} rows={6} value={change.text}
      onChange={event => setChange({ ...change, text: event.target.value })} /></label>
    <fieldset><legend>Fundstellen für den Abschnitt</legend>{brief.sources.map(source => <label key={source.id}>
      <input type="checkbox" checked={change.passage_ids.includes(source.id)} onChange={event =>
        setChange({ ...change, passage_ids: event.target.checked
          ? [...change.passage_ids, source.id] : change.passage_ids.filter(id => id !== source.id) })} />
      {sourceLabel(source)}
    </label>)}</fieldset>
    {(brief.target.source_note || change.source_comparison !== null) && <label>Quellenabgleich
      <textarea required={!!brief.target.source_note} maxLength={4000} rows={3} value={change.source_comparison || ''}
        onChange={event => setChange({ ...change, source_comparison: event.target.value || null })} />
    </label>}
    <details><summary>Übungsdaten bearbeiten</summary>
      <p>Referenzen {brief.references.map(ref => ref.id).join(', ')} · Lernziele {brief.objectives.join(', ')}</p>
      <p>Bis zu zwei Aufgaben mit Lernziel, Referenz, Frage, Hinweis, Erklärung und Lösung.</p>
      <label>Übungen als JSON<textarea rows={10} value={exerciseJson} onChange={event => setExerciseJson(event.target.value)} /></label>
    </details>
    {requiresNote && <label>Änderungsvermerk<input required maxLength={4000} value={note} onChange={event => setNote(event.target.value)} /></label>}
    {invalid && <p className="error" role="alert">{invalid}</p>}
    <div className="editorial-actions">
      <button className="primary" type="submit" disabled={busy || change.passage_ids.length === 0 || requiresNote && !note.trim()}>Vorschlag speichern</button>
      <button className="secondary" type="button" disabled={busy} onClick={onCancel}>Abbrechen</button>
    </div>
  </form>;
}

function ProposalReview({ proposal, busy, onEdit, onValidate, onDecision }: {
  proposal: Proposal; busy: boolean; onEdit: (change: Change, note: string) => void;
  onValidate: () => void; onDecision: (action: 'approve' | 'reject', note: string, attest: boolean) => void;
}) {
  const [editing, setEditing] = useState(false);
  const [revision, setRevision] = useState<number | null>(null);
  const [note, setNote] = useState('');
  const [attest, setAttest] = useState(false);
  const restored = proposal.context.origin.provider === 'restore';
  const viewed = proposal.history.find(event => event.revision === revision && event.change)?.change ?? proposal.change;
  const viewedRevision = revision ?? proposal.revision;
  const validation = viewedRevision === proposal.revision ? proposal.validation :
    [...proposal.history].reverse().find(event => event.revision === viewedRevision && event.validation)?.validation;
  return <article className="editorial-review">
    <h4>{restored ? 'Wiederherstellung' : proposal.context.chapter_title} · {states[proposal.status]}</h4>
    <p>{originLabel(proposal.context.origin)} · Revision {viewedRevision}</p>
    {!restored && <>
      <p>{viewed.rationale}</p>
      <div className="editorial-diff">
        <section><h5>Bisheriger Abschnitt</h5><p>{proposal.context.before_text}</p></section>
        <section><h5>Vorgeschlagener Abschnitt</h5><p>{viewed.text}</p></section>
      </div>
      <details>
        <summary>Fundstellen und Datengrundlage</summary>
        {proposal.context.gaps.length > 0 && <ul>{proposal.context.gaps.map(gap => <li key={gap}>{gap}</li>)}</ul>}
        <ul>{proposal.context.sources.filter(source => viewed.passage_ids.includes(source.id))
          .map(source => <li key={source.id}>{sourceLabel(source)}
            {(source.note?.observation || source.scope) && <p>{source.note?.observation || source.scope}</p>}
          </li>)}</ul>
        {viewed.source_comparison && <p>{viewed.source_comparison}</p>}
        {proposal.context.signals.ap10 ? <p>AP10 · {proposal.context.signals.ap10.praktiziert} Lernende haben den Mechanismus geübt.
          {proposal.context.signals.ap10.fehler_oder_hilfe !== null && ` Bei ${proposal.context.signals.ap10.fehler_oder_hilfe} wurden Fehler oder Hilfen erfasst.`}
          {proposal.context.signals.ap10.bis_stufe_2 !== null && ` ${proposal.context.signals.ap10.bis_stufe_2} erreichten bei diesen Aufgaben bisher höchstens Stufe 2.`}</p> :
          <p>AP10 · Für diesen Mechanismus liegt kein auswertbares Gruppenaggregat vor.</p>}
        {proposal.context.signals.ap11 !== null ? <p>AP11 · {proposal.context.signals.ap11} Lernende mit bestätigtem Fehlerbefund.</p> :
          <p>AP11 · Für diesen Mechanismus liegt kein auswertbares Gruppenaggregat vor.</p>}
        <p>Datengrundlage · {proposal.context.signals.window_days} Tage · Gruppen ab {proposal.context.signals.minimum_learners} Lernenden.</p>
      </details>
      {viewed.exercises.length > 0 && <details open><summary>Neue Übungen · {viewed.exercises.length}</summary>
        {viewed.exercises.map((exercise, index) => {
          const reference = proposal.context.references.find(ref => ref.id === exercise.reference_id);
          return <div key={index} className="editorial-exercise">
            <strong>{exercise.prompt}</strong><p>{exercise.reference_id} · {exercise.objective_id} · {exercise.kind}</p>
            {reference?.fen && <div className="editorial-board"><TheoryBoard fen={reference.fen} flipped={false} label={reference.title} /></div>}
            <p>{exercise.explanation}</p><pre>{JSON.stringify(exercise.answer, null, 2)}</pre>
          </div>;
        })}
      </details>}
      <ReviewEvidence validation={validation} revision={viewedRevision} />
    </>}
    {proposal.result && <p role="status">Neue Entwurfsfassung {proposal.result.version} · {proposal.result.content_hash.slice(0, 12)}</p>}
    {proposal.status === 'pending' && revision === null && (editing ? <ChangeForm key={proposal.revision} value={proposal.change}
      brief={proposal.context} busy={busy} requiresNote onCancel={() => setEditing(false)}
      onSave={onEdit} /> :
      <div className="editorial-form">
        <div className="editorial-actions">
          <button type="button" className="secondary" disabled={busy} onClick={() => setEditing(true)}>Vorschlag bearbeiten</button>
          {proposal.validation.engine_required && !proposal.review_ready && <button type="button" className="secondary"
            disabled={busy} onClick={onValidate}>Stockfish-Prüfung starten</button>}
        </div>
        <label>Entscheidungsvermerk<input maxLength={4000} value={note} onChange={event => setNote(event.target.value)} /></label>
        <label className="editorial-checkbox"><input type="checkbox" checked={attest} onChange={event => setAttest(event.target.checked)} />
          Ich habe Fundstellen, Erklärungen und Antworten fachlich geprüft.</label>
        <div className="editorial-actions">
          <button type="button" className="primary" disabled={busy || !note.trim() || !attest || !proposal.review_ready}
            onClick={() => onDecision('approve', note, attest)}>Als Entwurf freigeben</button>
          <button type="button" className="secondary" disabled={busy || !note.trim()}
            onClick={() => onDecision('reject', note, false)}>Vorschlag ablehnen</button>
        </div>
      </div>)}
    <details><summary>Versionshistorie</summary>
      <ol>{proposal.history.map((entry, index) => <li key={index}>
        <strong>{events[entry.action] || entry.action} · Revision {entry.revision}</strong>
        <p>{entry.note} · {new Date(entry.at * 1000).toLocaleString('de-DE')}</p>
        {entry.attested && <p>Fachprüfung durch die Redaktion bestätigt.</p>}
        {entry.result_content_hash && <code>{entry.result_content_hash.slice(0, 12)}</code>}
        {entry.change && !restored && <button className="text-button" type="button"
          onClick={() => setRevision(revision === entry.revision ? null : entry.revision)}>
          {revision === entry.revision ? 'Aktuelle Fassung anzeigen' : 'Diese Revision vergleichen'}
        </button>}
      </li>)}</ol>
    </details>
  </article>;
}

export function EditorialProposals({ versionId, onVersionCreated }: { versionId: string; onVersionCreated: () => void }) {
  const [overview, setOverview] = useState<Overview | null>(null);
  const [selected, setSelected] = useState<Proposal | null>(null);
  const [manual, setManual] = useState<Brief | null>(null);
  const [chapterId, setChapterId] = useState('');
  const [topic, setTopic] = useState('');
  const [mechanismId, setMechanismId] = useState('');
  const [sourceEnabled, setSourceEnabled] = useState(false);
  const [sourceNote, setSourceNote] = useState(emptySource);
  const [restoreNote, setRestoreNote] = useState('');
  const [created, setCreated] = useState<Version | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const base = `/admin/opening-module-imports/${encodeURIComponent(versionId)}/editorial-proposals`;
  useEffect(() => {
    const abort = new AbortController();
    api<Overview>(base, 'GET', undefined, abort.signal).then(setOverview)
      .catch(e => { if (!abort.signal.aborted) setError(e.message); });
    return () => abort.abort();
  }, [base]);

  const chapter = overview?.chapters.find(item => item.id === chapterId) || overview?.chapters[0];
  const sections = chapter?.sections.filter(section => section.mechanisms.length);
  const section = sections?.find(item => item.topic === topic) || sections?.[0];
  const mechanism = section?.mechanisms.find(item => item.id === mechanismId) || section?.mechanisms[0];
  const target = chapter && section && mechanism ? {
    chapter_id: chapter.id, topic: section.topic, mechanism_id: mechanism.id,
    source_note: sourceEnabled ? sourceNote : null,
  } : null;
  const ready = !!target && (!sourceEnabled || Object.values(sourceNote).every(value => value.trim()));

  async function perform(action: () => Promise<void>) {
    setBusy(true); setError('');
    try { await action(); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  }
  async function update(proposal: Proposal) {
    setSelected(proposal);
    setOverview(await api<Overview>(base));
    if (proposal.result) { setCreated(proposal.result); onVersionCreated(); }
  }
  function loadManual() {
    return perform(async () => {
      if (!target) return;
      const query = new URLSearchParams({ chapter_id: target.chapter_id, topic: target.topic, mechanism_id: target.mechanism_id });
      const brief = await api<Brief>(base + '/brief?' + query);
      setManual({ ...brief, target,
        sources: target.source_note ? [...brief.sources, { id: 'ADDITIONAL', note: target.source_note }] : brief.sources });
      setSelected(null);
    });
  }

  return <section className="editorial-proposals" aria-label="Kursverbesserungen" aria-busy={busy}>
    <h3>Kursverbesserungen</h3>
    {error && <p className="error" role="alert">{error}</p>}
    {created && <p role="status">Entwurfsfassung {created.version} angelegt.</p>}
    {overview && <>
      {overview.previous && <p>Vorgängerfassung {overview.previous.version} · {overview.previous.content_hash.slice(0, 12)}</p>}
      {overview.previous_event && <p>{events[overview.previous_event.action]} · {overview.previous_event.note}</p>}
      {overview.successor && <p>Nachfolgerfassung {overview.successor.version} · {overview.successor.content_hash.slice(0, 12)}</p>}
      {overview.can_restore && <details>
        <summary>Vorgängerinhalt wiederherstellen</summary>
        <label>Begründung<input maxLength={4000} value={restoreNote} onChange={event => setRestoreNote(event.target.value)} /></label>
        <button type="button" className="secondary" disabled={busy || !restoreNote.trim()}
          onClick={() => void perform(async () => {
            const restored = await api<Version>(base + '/restore', 'POST', { note: restoreNote });
            setCreated(restored); setOverview(await api<Overview>(base)); onVersionCreated();
          })}>Als neuen Entwurf wiederherstellen</button>
      </details>}
      <div className="editorial-form">
        <div className="editorial-target">
          <label>Kapitel<select disabled={busy} value={chapter?.id || ''} onChange={event => {
            setChapterId(event.target.value); setTopic(''); setMechanismId(''); setManual(null);
          }}>{overview.chapters.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}</select></label>
          <label>Abschnitt<select disabled={busy} value={section?.topic || ''} onChange={event => {
            setTopic(event.target.value); setMechanismId(''); setManual(null);
          }}>{sections?.map(item => <option key={item.topic} value={item.topic}>{topics[item.topic]}</option>)}</select></label>
          <label>Mechanismus<select disabled={busy} value={mechanism?.id || ''} onChange={event => {
            setMechanismId(event.target.value); setManual(null);
          }}>{section?.mechanisms.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
        </div>
        <label className="editorial-checkbox"><input type="checkbox" checked={sourceEnabled} disabled={busy}
          onChange={event => { setSourceEnabled(event.target.checked); setManual(null); }} />
          Zusätzliche Fachquelle vergleichen</label>
        {sourceEnabled && <div className="editorial-target">
          {(Object.keys(sourceLabels) as (keyof SourceNote)[]).map(key => <label key={key}>{sourceLabels[key]}
            {key === 'observation' ? <textarea maxLength={4000} rows={3} value={sourceNote[key]} onChange={event => {
              setSourceNote({ ...sourceNote, [key]: event.target.value }); setManual(null);
            }} /> : <input maxLength={4000} value={sourceNote[key]} onChange={event => {
              setSourceNote({ ...sourceNote, [key]: event.target.value }); setManual(null);
            }} />}
          </label>)}
        </div>}
        <div className="editorial-actions">
          <button type="button" className="primary" disabled={!ready || busy || !overview.model_available}
            onClick={() => void perform(async () => {
              setManual(null);
              await update(await api<Proposal>(base + '/generate', 'POST', target));
            })}>KI-Vorschlag erzeugen</button>
          <button type="button" className="secondary" disabled={!ready || busy}
            onClick={() => void loadManual()}>Manuellen Vorschlag anlegen</button>
        </div>
        {!overview.model_available && <small>Für KI-Vorschläge fehlt die serverseitige Modellkonfiguration.</small>}
      </div>
      {manual && <ChangeForm value={{ rationale: '', text: manual.before_text, exercises: [],
        passage_ids: manual.target.source_note ? [manual.sources[0].id, 'ADDITIONAL'] : [manual.sources[0].id], source_comparison: null }}
        brief={manual} busy={busy} onCancel={() => setManual(null)} onSave={change => void perform(async () => {
          await update(await api<Proposal>(base, 'POST', { ...manual.target, change })); setManual(null);
        })} />}
      {overview.proposals.length > 0 && <ul className="editorial-list">{overview.proposals.map(row => <li key={row.id}>
        <button type="button" className="text-button" disabled={busy} aria-pressed={selected?.id === row.id}
          onClick={() => void perform(async () => {
            setManual(null); setSelected(await api<Proposal>(base + '/' + row.id));
          })}>{states[row.status]} · {row.rationale || 'Wiederherstellung'} · {originLabel(row.origin)}</button>
      </li>)}</ul>}
      {selected && <ProposalReview key={`${selected.id}-${selected.revision}-${selected.status}`} proposal={selected} busy={busy}
        onEdit={(change, note) => void perform(async () => update(await api<Proposal>(base + '/' + selected.id, 'PUT',
          { revision: selected.revision, change, note })))}
        onValidate={() => void perform(async () => update(await api<Proposal>(base + '/' + selected.id + '/validate', 'POST',
          { revision: selected.revision })))}
        onDecision={(action, note, attest) => void perform(async () =>
          update(await api<Proposal>(base + '/' + selected.id + '/decision', 'POST', {
            revision: selected.revision, action, note, attest,
          })))} />}
    </>}
  </section>;
}
