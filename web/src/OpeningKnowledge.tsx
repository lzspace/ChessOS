import { useEffect, useRef, useState } from 'react';
import { api } from './api';
import { Icon } from './Icon';
import { MechanismLibrary } from './MechanismLibrary';
import { ModelGameLibrary, type ModelGameStudies } from './ModelGameLibrary';
import { ChapterStudyGuide, type StudyGuide } from './ChapterStudyGuide';
import { VariantStudy, type VariantStudyData } from './VariantStudy';
import { PersonalLearningFocus } from './PersonalLearningFocus';
import { EditorialProposals } from './EditorialProposals';
import { ExerciseHint, ExercisePrompt, TurnIndicator } from './ExerciseUI';
import { useArrowNavigation } from './useArrowNavigation';
import { TheoryBoard, type StudyBoards } from './TheoryBoard';
import { Training, type Task } from './Training';
import { StrategyPractice } from './StrategyPractice';
import { readPracticeRound } from './strategyPracticeRoute';
import './patterns.css';
import './knowledge.css';
type Module = { id: string; module_id: string; version: string; title: string; status: string; scope: string; perspective: string; exclusions: string[]; content_hash: string; review_kind?: string; has_strategy?: boolean; has_chapter_guides?: boolean; has_strategy_practice?: boolean; gaps?: string[]; job?: { status: string; message: string | null } };
type Step = { id: string; san: string; role: 'repertoire' | 'example_error' | 'illustration'; fen_after: string; purpose: string; change: string; attention: string; counterplay: string; alternatives: string; why_now: string; typical_error: string; rule: string; claim_ids: string[] };
type Path = { id: string; role: string; steps: Step[]; contexts: { fen: string; node_id: string }[] };
type Course = { module: Module; preview?: boolean; chapter_guides?: Record<string, StudyGuide>; variant_study?: VariantStudyData; study_boards?: StudyBoards; model_game_studies?: ModelGameStudies; chapters: { id: string; title: string; introduction: string; path_ids: string[] }[]; paths: Path[]; sources: { id: string; title: string; uri: string; locator: string }[] };
type Session = { id: string; version_id: string; content_status: string; completed: number; total: number; items: { exercise_id: string; status: string; task?: Task; result?: unknown }[] };
type Suggestion = { id: string; module: Module; reason: string; n_opening: number; denominator: number; analyzed: number; parsed: number; color: string; errors: { game_id: string; objective_id: string | null }[] };
function ChoicePractice({ task, sessionId, onResult, onNext }: { task: Task; sessionId: string; onResult: () => void; onNext: () => void }) {
  const [selected, setSelected] = useState<string[]>([]), [hint, setHint] = useState(''), [error, setError] = useState('');
  const [busy, setBusy] = useState(false), [requestId, setRequestId] = useState(crypto.randomUUID());
  const [result, setResult] = useState<{ outcome: string; independent: boolean; correct_option_ids: string[]; explanation: Record<string, string> } | null>(null);
  const [practiceSession, setPracticeSession] = useState<string | null>(null);
  const multiple = task.exercise_type === 'multiple_choice';
  async function retryChoice() {
    setBusy(true); setError('');
    try {
      const next = await api<{ session_id: string }>(`/learning-sessions/${practiceSession || sessionId}/exercises/${task.id}/retry`, 'POST');
      setPracticeSession(next.session_id); setResult(null); setSelected([]); setHint('Wiederholung nach Rückmeldung – kein selbstständiger Erstversuch.'); setRequestId(crypto.randomUUID());
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function submit() {
    setBusy(true); setError('');
    try { setResult(await api(`/learning-sessions/${practiceSession || sessionId}/attempts`, 'POST', { exercise_id: task.id, request_id: requestId, selected_options: selected })); onResult(); }
    catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function nextHint() {
    setBusy(true); setError('');
    try { const next = await api<{ level: number; text: string }>(`/learning-sessions/${sessionId}/exercises/${task.id}/hint`, 'POST'); setHint(`Hinweis ${next.level}/3: ${next.text}`); }
    catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  return <section className="training-section exercise-workspace" aria-label="Auswahlfrage">
    <div className="training-layout exercise-layout">
      <div className="exercise-board-column"><div className="board-topline"><TurnIndicator color={task.color} /><span>Die Stellung zur Frage</span></div><TheoryBoard fen={task.fen} flipped={task.color === 'black'} /></div>
      <div className="training-feedback exercise-feedback">
        <ExercisePrompt title={task.goal} color={task.color} kind="Frage zur Stellung" />
        <div className="exercise-response">
          <fieldset className="choice-options" disabled={busy || !!result}>
            <legend className="sr-only">{task.goal}</legend>
            <p>{multiple ? 'Wähle alle zutreffenden Antworten.' : 'Wähle eine Antwort.'}</p>
            {task.options?.map((option, index) => <label key={option.id} className={result ? result.correct_option_ids.includes(option.id) ? 'option-correct' : selected.includes(option.id) ? 'option-incorrect' : '' : ''}>
              <input type={multiple ? 'checkbox' : 'radio'} name={task.id} checked={selected.includes(option.id)} onChange={() => { setSelected(multiple ? selected.includes(option.id) ? selected.filter(value => value !== option.id) : [...selected, option.id] : [option.id]); setRequestId(crypto.randomUUID()); }} />
              <span><span className="choice-option-number" aria-hidden="true">{String.fromCharCode(65 + index)}</span>{option.text}</span>
            </label>)}
          </fieldset>
          {error && <p role="alert" className="error">{error}</p>}
          {result ? <>
            <h3 className="exercise-outcome" role="status" data-outcome={result.outcome}>{result.outcome === 'accepted' ? result.independent ? 'Selbstständig gelöst' : 'Richtig beantwortet' : 'Diese Auswahl trifft noch nicht zu'}</h3>
            {Object.entries(result.explanation).map(([key, text]) => <p key={key}>{text}</p>)}
            <p className="choice-correction">Richtige Antworten: {task.options?.filter(option => result.correct_option_ids.includes(option.id)).map(option => option.text).join(' · ')}</p>
            <button className="secondary" disabled={busy} onClick={() => void retryChoice()}>Noch einmal versuchen</button>
            <small>Versuch gespeichert.</small>
            <button className="primary next-exercise" disabled={busy} onClick={onNext}>Nächste Übung →</button>
          </> : <>
            {hint && <ExerciseHint text={hint} />}
            <button className="primary choice-submit" disabled={busy || !selected.length} onClick={() => void submit()}>{busy ? 'Antwort wird geprüft …' : 'Antwort prüfen'} <Icon name="arrow" size={17} /></button>
          </>}
        </div>
        <footer className="exercise-actions">
          {!result && <><button className="secondary hint-action" disabled={busy} onClick={() => void nextHint()}><Icon name="bulb" size={20} /> Nächster Hinweis</button><small className="exercise-help-note">Mit Hinweisen gelöst zählt als unterstützter Versuch.</small></>}
          <div className="exercise-tools"><a className="secondary" href={`/#analyse?module=${encodeURIComponent(task.version_id || '')}&path=${encodeURIComponent(task.context?.path_id || '')}&ply=${task.context?.ply || 0}&session=${encodeURIComponent(sessionId)}`} target="_blank" rel="noopener noreferrer">Mit Stockfish analysieren ↗</a></div>
        </footer>
      </div>
    </div>
  </section>;
}
function OpeningArt({ compact = false }: { compact?: boolean }) {
  return <div className={'opening-art' + (compact ? ' compact' : '')} aria-hidden="true"><div className="art-board" /><span className="art-orbit" /><span className="art-piece">♛</span><span className="art-coordinate">ZUG FÜR ZUG</span></div>;
}
const perspectiveLabel = (value: string) => value === 'both' ? 'Weiß & Schwarz' : value === 'white' ? 'Für Weiß' : 'Für Schwarz';
const shortTitle = (module: Module) => module.title.split(':')[0];
const reasons: Record<string, string> = { recurring_error: 'Wiederkehrender Lernzielbedarf', severe_error: 'Schwerer bestätigter Einzelfehler', frequent_repertoire: 'Teil deines Repertoires', single_confirmed_error: 'Ein belegter Fehler', repertoire_and_error: 'Repertoire und Lernzielbedarf' };
const explanationFields: [keyof Step, string][] = [['change', 'Was verändert sich?'], ['counterplay', 'Was plant die Gegenseite?'], ['alternatives', 'Welche Alternativen gibt es?'], ['why_now', 'Warum diese Zugreihenfolge?'], ['typical_error', 'Beispielhafte Fehlentscheidung'], ['rule', 'Deine Prüfroutine']];

export function OpeningKnowledge() {
  const [modules, setModules] = useState<Module[]>([]), [suggestions, setSuggestions] = useState<Suggestion[]>([]), [needs, setNeeds] = useState<{ family: string; count: number; denominator: number }[]>([]);
  const [editor, setEditor] = useState(false), [drafts, setDrafts] = useState<Module[]>([]), [raw, setRaw] = useState(''), [note, setNote] = useState(''), [attest, setAttest] = useState(false);
  const [strategyRound, setStrategyRound] = useState(readPracticeRound);
  const [editorialVersion, setEditorialVersion] = useState<string | null>(null);
  const [course, setCourse] = useState<Course | null>(null), [pathId, setPathId] = useState(''), [ply, setPly] = useState(0), [reading, setReading] = useState(false);
  const [session, setSession] = useState<Session | null>(null), [justCompleted, setJustCompleted] = useState(false);
  const [error, setError] = useState(''), [busy, setBusy] = useState(false), [loading, setLoading] = useState(true);
  const [mechanismVersion, setMechanismVersion] = useState<string | null>(null);
  const [search, setSearch] = useState(''), [perspective, setPerspective] = useState('all');
  const reader = useRef<HTMLDivElement>(null);

  async function load() {
    try {
      const [catalog, recommendation, permission] = await Promise.all([
        api<{ items: Module[] }>('/opening-modules'),
        api<{ items: Suggestion[]; research_needs: typeof needs }>('/learning-recommendations'),
        api<{ editor: boolean }>('/opening-modules/editor-access'),
      ]);
      setModules(catalog.items); setSuggestions(recommendation.items); setNeeds(recommendation.research_needs); setEditor(permission.editor);
      if (permission.editor) setDrafts((await api<{ items: Module[] }>('/admin/opening-module-imports')).items);
    } finally { setLoading(false); }
  }
  useEffect(() => {
    const changePracticeRound = () => setStrategyRound(readPracticeRound());
    window.addEventListener('hashchange', changePracticeRound);
    return () => window.removeEventListener('hashchange', changePracticeRound);
  }, []);
  useEffect(() => {
    void load().catch(e => setError(e.message));
    const id = new URLSearchParams(window.location.hash.split('?')[1] || '').get('session');
    const query = new URLSearchParams(window.location.hash.split('?')[1] || '');
    if (!id && query.get('course')) void api<Course>(`/opening-modules/${encodeURIComponent(query.get('course')!)}/chapters`).then(next => { const path = next.paths.find(row => row.id === query.get('path')) || next.paths[0]; setCourse(next); setPathId(path?.id || ''); setPly(Math.max(0, Math.min(Number(query.get('ply')) || 0, path?.steps.length || 0))); setReading(true); }).catch(e => setError(e.message));
    if (id) void api<Session>('/learning-sessions/' + encodeURIComponent(id)).then(setSession).catch(e => setError(e.message));
  }, []);
  async function open(module: Module) {
    setBusy(true); setError('');
    try {
      const next = await api<Course>(`/opening-modules/${module.id}/chapters`);
      setCourse(next); setPathId(next.paths[0]?.id || ''); setPly(0); setSession(null); setReading(false);
      history.replaceState(null, '', '#wissen');
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function previewLessons(module: Module) {
    setBusy(true); setError('');
    try {
      const next = await api<Course>(`/admin/opening-module-imports/${module.id}/lesson-preview`);
      setCourse({ ...next, preview: true }); setPathId(next.paths[0]?.id || ''); setPly(0); setSession(null); setReading(false);
      history.replaceState(null, '', '#wissen');
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  function startStrategy(versionId: string, preview?: boolean, chapterId?: string, exerciseIds?: string[]) {
    const query = new URLSearchParams({ strategy: versionId });
    if (preview) query.set('preview', '1');
    if (chapterId) query.set('chapter', chapterId);
    if (exerciseIds) query.set('exercises', exerciseIds.join(','));
    setStrategyRound({ versionId, preview, chapterId, exerciseIds });
    history.replaceState(null, '', '#wissen?' + query);
  }
  async function start(versionId: string) {
    setBusy(true); setError('');
    try {
      const next = await api<Session>('/learning-sessions', 'POST', { version_id: versionId, mode: 'test' });
      setSession(next); setJustCompleted(false); history.replaceState(null, '', '#wissen?session=' + next.id);
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function next() {
    if (!session) return;
    setBusy(true);
    try { setSession(await api<Session>('/learning-sessions/' + session.id)); setJustCompleted(false); }
    catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  function overview() {
    setCourse(null); setSession(null); setReading(false); history.replaceState(null, '', '#wissen');
    void load().catch(e => setError(e.message));
  }
  function selectPath(id: string, startPly = 0) {
    setPathId(id); setPly(startPly); setReading(true);
    requestAnimationFrame(() => { reader.current?.scrollIntoView({ block: 'start', behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' }); reader.current?.focus({ preventScroll: true }); });
  }
  const path = course?.paths.find(path => path.id === pathId), edge = path && ply > 0 ? path.steps[ply - 1] : null;
  const saves = useRef<Promise<unknown>>(Promise.resolve());
  useEffect(() => {
    if (!reading || session || !course || course.preview || !path) return;
    saves.current = saves.current.catch(() => {}).then(() => api(`/opening-modules/${course.module.id}/progress`, 'PUT', { path_id: path.id, ply })).catch(e => setError('Fortschritt konnte nicht gespeichert werden: ' + e.message));
  }, [reading, session?.id, course?.module.id, course?.preview, pathId, ply]);
  useArrowNavigation(reading && !session && !strategyRound && !!path, () => setPly(value => Math.max(0, value - 1)), () => setPly(value => Math.min(path?.steps.length || 0, value + 1)));
  const activeChapter = course?.chapters.find(chapter => chapter.path_ids.includes(pathId));
  const chapterGuide = activeChapter && course?.chapter_guides?.[activeChapter.id];
  const pathAnnotations = course?.study_boards?.paths[pathId]?.[String(ply)]
    ?.flatMap(ref => course.study_boards?.references[ref] ?? []);
  const variantStudy = activeChapter && course?.variant_study?.chapters[activeChapter.id]?.length ? course.variant_study : null;
  const item = session?.items.find(row => row.status === 'pending');
  const completed = session ? Math.min(session.total, session.completed + (justCompleted ? 1 : 0)) : 0;
  const filtered = modules.filter(module =>
    (perspective === 'all' || module.perspective === 'both' || module.perspective === perspective) &&
    (module.title + ' ' + module.scope).toLocaleLowerCase('de-DE').includes(search.trim().toLocaleLowerCase('de-DE')));
  async function editorial(version: Module, action: string) {
    setBusy(true); setError('');
    try { await api(`/admin/opening-module-imports/${version.id}/actions`, 'POST', { action, note, attest }); await load(); }
    catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }

  const strategyFocus = course?.module.module_id === 'damengambit-basis-both'
    && !!course.module.has_strategy_practice && !!course.chapter_guides;
  if (strategyRound) return <StrategyPractice key={JSON.stringify(strategyRound)}
    round={strategyRound} onExit={() => {
    setStrategyRound(null); history.replaceState(null, '', '#wissen');
  }} />;

  return <section className="knowledge-space" aria-label="Eröffnungswissen" aria-busy={loading || busy}>
    {(session || course) && <div className="knowledge-breadcrumb"><button className="text-button" disabled={busy} onClick={overview}>← Alle Kurse</button><span>/</span><span>{session ? 'Modulübungen' : shortTitle(course!.module)}</span></div>}
    {error && <p className="error" role="alert">{error}</p>}
    {session ? <>
      <div className="practice-heading"><div><p className="eyebrow">DEIN WISSEN AM BRETT</p><h2>Ein Zug. Ein neuer Gedanke.</h2><p>Löse die Aufgaben in deinem Tempo. Jede Antwort bringt dich weiter.</p></div><div className="practice-count"><strong>{completed}<span> / {session.total}</span></strong><span>Aufgaben bearbeitet</span></div></div>
      <progress className="course-progress" max={session.total || 1} value={completed} aria-label="Bearbeitete Modulaufgaben" />
      {item?.task ? (['single_choice', 'multiple_choice'].includes(item.task.exercise_type || '')
        ? <ChoicePractice key={item.exercise_id} task={item.task} sessionId={session.id} onResult={() => setJustCompleted(true)} onNext={next} />
        : <Training key={item.exercise_id} moduleSessionId={session.id} moduleTask={item.task} onStudyResult={() => setJustCompleted(true)} onStudyNext={next} />)
        : <div className="course-complete"><span className="complete-icon"><Icon name="check" size={32} /></span><p className="eyebrow">RUNDE ABGESCHLOSSEN</p><h2>Gut, dass du drangeblieben bist.</h2><p>Keine weiteren aktiven Aufgaben. Deine bisherigen Versuche bleiben dieser Inhaltsversion zugeordnet.</p><button className="primary" onClick={overview}>Zur Kursübersicht <Icon name="arrow" size={17} /></button></div>}
    </> : course ? <>
      {course.preview && <p role="status" className="sample-note">Redaktionelle Vorschau · Version {course.module.version}</p>}
      {!reading && <header className="course-hero"><OpeningArt /><div><div className="course-tags"><span className="badge badge-accent">Eröffnungskurs</span><span className="badge">{perspectiveLabel(course.module.perspective)}</span></div><h2>{shortTitle(course.module)}</h2><p>{course.module.scope}</p><div className="course-facts"><span><Icon name="book" size={16} /> {course.chapters.length} Kapitel</span><span><Icon name="layers" size={16} /> {course.paths.length} Lernpfade</span><span>Version {course.module.version}</span></div></div></header>}
      {reading && <nav className="chapter-stepper" aria-label="Kapitelnavigation"><button className="text-button" onClick={() => setReading(false)}>← Kapitelübersicht</button>{course.chapters.map((chapter, index) => <button key={chapter.id} className="chapter-step" aria-label={`Kapitel ${index + 1}: ${chapter.title}`} aria-current={activeChapter?.id === chapter.id ? 'step' : undefined} disabled={!chapter.path_ids.length} onClick={() => selectPath(chapter.path_ids[0])}>{index + 1}</button>)}</nav>}
      {!reading && (!course.preview || strategyFocus) && <PersonalLearningFocus key={course.module.id + ':' + course.preview}
        versionId={course.module.id} perspective={course.module.perspective} strategic={strategyFocus} preview={course.preview}
        onOpenPath={selectPath} onPractice={ids => startStrategy(course.module.id, course.preview, undefined, ids)} />}
      {!reading && <div className="course-layout"><div className="chapter-section"><div className="section-heading"><h2>Dein Lernpfad</h2><span className="muted">Verstehen. Anwenden. Vertiefen.</span></div><div className="chapter-list">{course.chapters.map((chapter, index) => {
        const selected = reading && activeChapter?.id === chapter.id;
        return <div className={'chapter-row' + (selected ? ' active' : '')} key={chapter.id}><button className="chapter-trigger" aria-expanded={selected} aria-controls={'chapter-' + chapter.id} disabled={!chapter.path_ids.length} onClick={() => selectPath(chapter.path_ids[0])}><span className="chapter-number">{String(index + 1).padStart(2, '0')}</span><span className="chapter-title"><small>KAPITEL {index + 1}</small><strong>{chapter.title}</strong><span>{chapter.path_ids.length} {chapter.path_ids.length === 1 ? 'Lernpfad' : 'Lernpfade'}</span></span><span className="chapter-open"><Icon name="chevron" size={18} /></span></button><div className="chapter-expanded" hidden={!selected} id={'chapter-' + chapter.id}><p>{chapter.introduction}</p><div className="path-options" aria-label="Varianten auswählen">{chapter.path_ids.map((id, i) => <button key={id} aria-pressed={id === pathId} onClick={() => selectPath(id)}>Variante {i + 1}<span>{course.paths.find(row => row.id === id)?.steps.length} Halbzüge</span></button>)}</div></div></div>;
      })}</div></div><aside className="course-sidebar">{!course.preview && <article className="practice-card"><span className="feature-icon"><Icon name="target" size={27} /></span><p className="eyebrow">VOM WISSEN ZUM KÖNNEN</p><h3>Jetzt bist du am Zug.</h3><p>Triff eigene Entscheidungen, prüfe deine Ideen und lerne aus der Rückmeldung.</p><button className="primary" disabled={busy} onClick={() => start(course.module.id)}>Modulübungen starten <Icon name="arrow" size={17} /></button></article>}<article className="course-note"><Icon name="spark" size={20} /><div><strong>Verstehe das Warum.</strong><p>Beide Seiten. Jeder Halbzug. Mit Plänen, Alternativen und konkreten Prüfroutinen.</p></div></article>{course.module.review_kind === 'ai_assisted_editorial_pilot' && <p className="pilot-note">Pilotkurs · redaktionell mit KI geprüft. Ein unabhängiges menschliches Fachreview steht aus.</p>}</aside></div>}
      {reading && path && <div className="course-reader" ref={reader} tabIndex={-1} aria-label="Zug-für-Zug-Erklärung"><div className="reader-heading"><div><p className="eyebrow">AM BRETT VERSTEHEN</p><h2>{activeChapter?.title || 'Zug für Zug'}</h2></div>{!course.preview && <button className="primary" disabled={busy} onClick={() => start(course.module.id)}>Modulübungen starten</button>}{course.module.has_strategy_practice && activeChapter && <button className="secondary" type="button"
        onClick={() => startStrategy(course.module.id, course.preview, activeChapter.id)}>Strategische Kapitelübungen</button>}{variantStudy && <button className="secondary" type="button" onClick={() => document.getElementById('variant-study')?.focus()}>Ähnliche Stellungen</button>}</div><div className="reader-navigation"><button className="secondary" disabled={!ply} onClick={() => setPly(ply - 1)}>← Vorherigen Zug</button><button className="primary" disabled={ply === path.steps.length} onClick={() => setPly(ply + 1)}>Nächsten Zug zeigen →</button><small>Auch mit ← und → bedienbar</small></div><p className="chapter-introduction">{activeChapter?.introduction}</p><div className="path-options">{activeChapter?.path_ids.map((id, index) => <button key={id} aria-pressed={pathId === id} onClick={() => selectPath(id)}>Variante {index + 1}</button>)}</div><div className="training-layout"><div className="theory-board-column"><div className="board-topline"><span><i className={'side-dot ' + (path.contexts[ply].fen.split(' ')[1] === 'w' ? 'white' : 'black')} /> {path.contexts[ply].fen.split(' ')[1] === 'w' ? 'Weiß' : 'Schwarz'} am Zug</span><span>{ply} / {path.steps.length} Halbzüge</span></div><TheoryBoard fen={path.contexts[ply].fen} flipped={course.module.perspective === 'black'} annotations={pathAnnotations} /><div className="board-controls"><button disabled={!ply} onClick={() => setPly(ply - 1)} aria-label="Erklärzug zurück">‹</button><span>{ply === 0 ? 'Ausgangsstellung' : 'Zug ' + Math.ceil(ply / 2)}</span><button disabled={ply === path.steps.length} onClick={() => setPly(ply + 1)} aria-label="Erklärzug weiter">›</button></div><div className="module-notation" aria-label="Züge des Lernpfads">{path.steps.map((step, index) => <button key={step.id} aria-current={ply === index + 1 ? 'step' : undefined} onClick={() => setPly(index + 1)}><small>{index % 2 === 0 ? Math.floor(index / 2) + 1 + '.' : '…'}</small>{step.san}</button>)}</div>{!course.preview && <a className="text-button analysis-link" href={`/#analyse?module=${course.module.id}&path=${path.id}&ply=${ply}`} target="_blank" rel="noopener noreferrer">Mit Stockfish analysieren ↗</a>}</div><article className="training-feedback move-explanation"><p className="eyebrow">{edge ? 'DIE IDEE HINTER DEM ZUG' : 'DEIN AUSGANGSPUNKT'}</p><h3>{edge ? edge.san : 'Schau zuerst auf die Stellung.'}</h3>{edge?.role === 'example_error' && <span className="badge badge-error">Fehlzug im Lehrbeispiel</span>}{edge?.role === 'illustration' && <span className="badge">Beispielantwort · keine Bestzugempfehlung</span>}{edge ? <><p className="move-purpose">{edge.purpose}</p><div className="attention-callout"><Icon name="target" size={19} /><div><strong>Worauf achten?</strong><p>{edge.attention}</p></div></div><div className="explanation-details">{explanationFields.map(([field, label]) => <details key={field}><summary>{label}<Icon name="chevron" size={15} /></summary><p>{String(edge[field])}</p></details>)}</div></> : <><p>Was hat die Gegenseite vor? Welche Figuren möchtest du entwickeln? Gehe einen Halbzug weiter und entdecke die Ideen beider Seiten.</p><button className="primary" onClick={() => setPly(1)}>Ersten Zug ansehen <Icon name="arrow" size={16} /></button></>}</article></div>{chapterGuide && <ChapterStudyGuide key={'guide-' + activeChapter.id} guide={chapterGuide} annotations={course.study_boards?.references} modelGames={course.model_game_studies} Board={TheoryBoard} />}{variantStudy && activeChapter && <VariantStudy key={'comparison-' + activeChapter.id} data={variantStudy} chapterId={activeChapter.id} answerBase={course.preview ? '/admin/opening-module-imports/' + course.module.id : '/opening-modules/' + course.module.id} annotations={course.study_boards?.references} Board={TheoryBoard} />}</div>}
      {course.module.has_strategy_practice && !reading && <button className="primary" type="button"
        onClick={() => startStrategy(course.module.id, course.preview)}>Strategische Übungen starten</button>}
      {!reading && course.model_game_studies && <details className="course-sources">
        <summary>Modellpartien nach Mechanismus</summary>
        <ModelGameLibrary key={course.module.id} data={course.model_game_studies} annotations={course.study_boards?.references} Board={TheoryBoard} />
      </details>}
      <details className="course-sources"><summary><Icon name="book" size={18} /> Quellen, Prüfstand und Kursumfang <Icon name="chevron" size={16} /></summary><div><p>{course.module.scope}</p><ul>{course.module.exclusions.map(text => <li key={text}>{text}</li>)}</ul>{course.sources.map(source => <p key={source.id}><strong>{source.title}</strong><br />{source.locator}<br />{source.uri.startsWith('https://') || source.uri.startsWith('http://') ? <a href={source.uri} target="_blank" rel="noopener noreferrer">Quelle öffnen ↗</a> : <span className="muted">{source.uri}</span>}</p>)}</div></details>
    </> : <>
      <div className="catalog-hero"><div><span className="badge badge-accent"><Icon name="spark" size={14} /> Zug für Zug besser verstehen</span><h2>Gute Eröffnungen.<br /><span>Klare Entscheidungen.</span></h2><p>Lerne die Ideen hinter den Zügen. Entdecke passende Pläne und bring dein Wissen ans Brett.</p>{modules[0] && <button className="primary" disabled={busy} onClick={() => void open(modules[0])}>Kurs entdecken <Icon name="arrow" size={18} /></button>}</div><OpeningArt /></div>
      {suggestions.length > 0 && <section className="recommendation-section" aria-label="Persönliche Kursempfehlungen"><div className="section-heading"><h2>Passt zu deinem Spiel</h2><span className="muted">Aus deinem Repertoire</span></div><div className="recommendation-grid">{suggestions.map(row => <article className="recommendation-card" key={row.id}><div className="recommendation-label"><Icon name="spark" size={16} /> {reasons[row.reason]}</div><h3>{shortTitle(row.module)}</h3><p>{row.n_opening} von {row.denominator} {row.color === 'white' ? 'Weißpartien' : 'Schwarzpartien'} erreichen die Modulstellung.</p><small>{row.errors.length} bestätigte passende Fehler · {row.analyzed} analysierte von {row.parsed} lesbaren Partien · 90 Tage</small><div><button className="text-button" disabled={busy} onClick={() => void open(row.module)}>Passendes Modul öffnen →</button><button className="text-button muted" onClick={async () => { try { await api(`/learning-recommendations/${row.module.module_id}/snooze`, 'POST'); await load(); } catch (e) { setError((e as Error).message); } }}>14 Tage pausieren</button></div></article>)}</div></section>}
      <section className="catalog-section" aria-label="Kurskatalog"><div className="section-heading"><div><p className="eyebrow">DEINE KURSBIBLIOTHEK</p><h2>Entdecke die Eröffnungen</h2></div><span className="catalog-count">{loading ? 'Wird geladen …' : modules.length + (modules.length === 1 ? ' Kurs verfügbar' : ' Kurse verfügbar')}</span></div><div className="catalog-toolbar"><div className="catalog-search"><Icon name="search" size={18} /><input type="search" aria-label="Kurse durchsuchen" placeholder="Nach einer Eröffnung suchen …" value={search} onChange={event => setSearch(event.target.value)} /></div><div className="catalog-filters" aria-label="Kurse nach Farbe filtern">{[['all', 'Alle Kurse'], ['white', 'Für Weiß'], ['black', 'Für Schwarz']].map(([value, label]) => <button key={value} aria-pressed={perspective === value} onClick={() => setPerspective(value)}>{label}</button>)}</div></div>
      {loading ? <div className="catalog-loading" role="status">Deine Kursbibliothek wird geladen …</div> : !modules.length ? <div className="empty"><Icon name="book" size={36} /><h3>Hier wächst dein Eröffnungswissen.</h3><p>Noch keine Wissensmodule veröffentlicht. Entwürfe müssen Quellen-, Schach- und Fachprüfung durchlaufen. Deine persönlichen Quellaufgaben bleiben unabhängig davon nutzbar.</p></div> : !filtered.length ? <div className="empty"><Icon name="search" size={30} /><h3>Keine passenden Kurse gefunden.</h3><p>Versuche einen anderen Suchbegriff oder setze die Filter zurück.</p><button className="text-button" onClick={() => { setSearch(''); setPerspective('all'); }}>Suche zurücksetzen</button></div> : <div className="course-cards">{filtered.map(module => <article key={module.id} className="course-card"><button className="course-cover" aria-label={shortTitle(module) + ' – Lernpfad öffnen'} disabled={busy} onClick={() => void open(module)}><OpeningArt compact /><span className="cover-label">ERÖFFNUNGEN VERSTEHEN</span><span className="cover-title">{shortTitle(module)}</span><span className="cover-arrow"><Icon name="arrow" size={23} /></span></button><div className="course-card-content"><div className="course-tags"><span className="badge">{perspectiveLabel(module.perspective)}</span>{module.review_kind === 'ai_assisted_editorial_pilot' && <span className="badge badge-subtle">Pilotkurs</span>}</div><h3>{shortTitle(module)}</h3><p>{module.scope}</p><div className="course-card-footer"><button className="primary" disabled={busy} onClick={() => void open(module)}>Lernpfad öffnen <Icon name="arrow" size={16} /></button><button className="text-button" disabled={busy} onClick={() => void start(module.id)}>Direkt zu den Übungen</button>{module.has_strategy_practice && <button className="text-button"
       onClick={() => startStrategy(module.id)}>Strategische Übungen</button>}</div>{module.review_kind === 'ai_assisted_editorial_pilot' && <small className="course-review-label">Redaktionell mit KI geprüft</small>}</div></article>)}</div>}</section>
      {needs.map((need, i) => <p className="sample-note" key={i}>Recherchebedarf: {need.family} in {need.count} von {need.denominator} Partien. Noch kein passendes veröffentlichtes Modul.</p>)}
      <div className="learning-principles"><div><Icon name="book" /><span><strong>Verstehen statt auswendig lernen</strong><small>Die Idee hinter jedem Halbzug</small></span></div><div><Icon name="target" /><span><strong>Wissen direkt anwenden</strong><small>Entscheidungen mit Rückmeldung</small></span></div><div><Icon name="layers" /><span><strong>An deinem Spiel anknüpfen</strong><small>Empfehlungen aus deinem Repertoire</small></span></div></div>
    </>}
    {editor && <details className="editor-workbench"><summary>Redaktion: Entwürfe, Prüfung und Freigabe</summary><p>Nur versionierte JSON-Pakete. Dieser Import veröffentlicht nichts automatisch. <a href="/v1/opening-module-schema" target="_blank" rel="noreferrer">JSON Schema öffnen ↗</a></p><label>Entwurf laden<input type="file" accept="application/json,.json" onChange={async event => { const file = event.target.files?.[0]; if (file && file.size <= 2000000) setRaw(await file.text()); else setError('JSON-Datei bis 2 MB wählen.'); }} /></label><textarea aria-label="Modul-JSON" rows={12} value={raw} onChange={event => setRaw(event.target.value)} /><button className="primary" disabled={busy || !raw} onClick={async () => { setBusy(true); try { await api('/admin/opening-module-imports', 'POST', JSON.parse(raw)); await load(); } catch (e) { setError((e as Error).message); } finally { setBusy(false); } }}>Als Entwurf importieren</button><label>Prüfvermerk<textarea value={note} onChange={event => setNote(event.target.value)} /></label><label><input type="checkbox" checked={attest} onChange={event => setAttest(event.target.checked)} />Ich bestätige die tatsächlich vorgenommene Quellenprüfung bzw. das fachliche und didaktische Review.</label><button className="secondary" onClick={() => void load().catch(e => setError(e.message))}>Prüfstatus aktualisieren</button>{drafts.map(draft => <article className="pattern-card" key={draft.id}><h3>{draft.title} · {draft.version}</h3><p>Status: {draft.status}</p>{draft.job && <p>Engineauftrag: {draft.job.status} · {draft.job.message || 'Prüfung steht aus oder läuft.'}</p>}<button className="text-button" onClick={async () => { try { const detail = await api<{ package: unknown }>(`/admin/opening-module-imports/${draft.id}`); setRaw(JSON.stringify(detail.package, null, 2)); } catch (e) { setError((e as Error).message); } }}>Arbeitskopie laden (für Korrekturen neue Inhaltsversion setzen)</button>{draft.has_chapter_guides && <button className="secondary" disabled={busy} onClick={() => void previewLessons(draft)}>Lektionen ansehen</button>}{draft.has_strategy_practice && draft.status !== 'withdrawn' && <button className="secondary"
      onClick={() => startStrategy(draft.id, true)}>Strategische Übungen testen</button>}{draft.has_strategy && <button className="secondary" aria-expanded={mechanismVersion === draft.id} onClick={() => setMechanismVersion(mechanismVersion === draft.id ? null : draft.id)}>Mechanismenbibliothek</button>}{draft.gaps?.map(gap => <p key={gap}>{gap}</p>)}{(draft.status === 'draft' ? ['researched'] : draft.status === 'researched' || draft.status === 'needs_revision' ? ['validate'] : draft.status === 'validated' ? ['reviewed'] : draft.status === 'reviewed' ? ['published'] : []).map(action => <button key={action} className="secondary" disabled={busy || !note} onClick={() => void editorial(draft, action)}>{({ researched: 'Recherche bestätigen', validate: 'Engineprüfung einreihen', reviewed: 'Review bestätigen', published: 'Veröffentlichen' } as Record<string, string>)[action]}</button>)}{draft.status !== 'withdrawn' && <button className="text-button danger" disabled={busy || !note} onClick={() => void editorial(draft, 'withdrawn')}>Version zurücknehmen</button>}{draft.id === mechanismVersion && <MechanismLibrary key={draft.id} versionId={draft.id} Board={TheoryBoard} />}{draft.module_id === 'damengambit-basis-both' && draft.has_strategy_practice && draft.has_chapter_guides && <>
      <button className="secondary" type="button" aria-expanded={editorialVersion === draft.id}
        onClick={() => setEditorialVersion(editorialVersion === draft.id ? null : draft.id)}>Kursverbesserungen</button>
      {editorialVersion === draft.id && <EditorialProposals key={draft.id} versionId={draft.id}
        onVersionCreated={() => void load().catch(e => setError(e.message))} />}
    </>}</article>)}</details>}
  </section>;
}
