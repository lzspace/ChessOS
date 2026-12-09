import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { api } from './api';
import { BishopRecognition, BishopTransfer, BishopWalkthrough } from './BishopLesson';
import { bishopLesson } from './bishopLessonContent';
import { ChapterStudyGuide } from './ChapterStudyGuide';
import { planCourse, type CourseUnit, type OpeningCourse } from './coursePath';
import { TurnIndicator } from './ExerciseUI';
import { Icon, type IconName } from './Icon';
import { KarlsbadLesson } from './KarlsbadLesson';
import { ModelGameLibrary } from './ModelGameLibrary';
import { gambitReplies, openingIntro } from './openingIntro';
import { PersonalLearningFocus } from './PersonalLearningFocus';
import { StrategyCompetencies } from './StrategyCompetencies';
import { PracticeExercise, type StrategyResult, type StrategyTask } from './StrategyPractice';
import { strategyPracticeBase } from './strategyPracticeRoute';
import { TheoryBoard } from './TheoryBoard';
import { useCourseFeedback, useCourseProgress } from './useCourseProgress';
import { useBoardPlayback } from './useBoardPlayback';
import { transpositionPaths, TranspositionQuiz, TranspositionWalkthrough } from './TranspositionLesson';
import { VariantMatrix, VariantStudy } from './VariantStudy';
import './guided-course.css';

const kinds: Record<CourseUnit['kind'], { label: string; icon: IconName }> = {
  idea: { label: 'Einstieg', icon: 'bulb' }, theory: { label: 'Zug für Zug', icon: 'book' },
  practice: { label: 'Anwenden', icon: 'target' }, comparison: { label: 'Vergleichen', icon: 'layers' },
  model: { label: 'Modellpartie', icon: 'play' },
  bishopLesson: { label: 'Brettlektion', icon: 'book' }, bishopCheck: { label: 'Transfer', icon: 'layers' },
  karlsbadLesson: { label: 'Brettlektion', icon: 'book' },
  bishopRecognition: { label: 'Pop-Quiz', icon: 'target' },
  transpositionLesson: { label: 'Brettlektion', icon: 'book' }, transpositionCheck: { label: 'Pop-Quiz', icon: 'target' },
};
const moveDetails = [
  ['change', 'Was verändert sich?'], ['counterplay', 'Was plant die Gegenseite?'],
  ['alternatives', 'Welche Alternativen gibt es?'], ['why_now', 'Warum diese Zugreihenfolge?'],
  ['typical_error', 'Typischer Fehler'], ['rule', 'Deine Prüfroutine'],
] as const;

function UnitTheory({ course, unit, initialPly, onPly, onFinish, heading }: {
  course: OpeningCourse; unit: Extract<CourseUnit, { kind: 'theory' }>; initialPly?: number;
  onPly: (path: string, ply: number) => void; onFinish: () => void;
  heading: ReactNode;
}) {
  const { path, from, to } = unit;
  const playback = useBoardPlayback(initialPly ?? from);
  const { ply, playing, moving } = playback;
  const [furthest, setFurthest] = useState(initialPly ?? from);
  const saved = useRef(ply);
  const edge = ply > 0 ? path.steps[ply - 1] : undefined;
  const intro = unit.openingIntro ? openingIntro[ply] : undefined;
  const fen = path.contexts[ply].fen;
  const marks = course.study_boards?.paths[path.id]?.[String(ply)]
    ?.flatMap(ref => course.study_boards?.references[ref] ?? []);
  function show(next: number) {
    if (playing) return;
    if (next === ply + 1) playback.play(ply, next);
    else playback.jump(next);
  }
  useEffect(() => {
    if (saved.current === ply) return;
    saved.current = ply; setFurthest(value => Math.max(value, ply)); onPly(path.id, ply);
  }, [path.id, ply, onPly]);
  return <div onKeyDown={event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
        (event.target instanceof Element && event.target.closest('input,textarea,select,[contenteditable]'))) return;
    if (event.key === 'ArrowLeft' && ply > from) { event.preventDefault(); show(ply - 1); }
    if (event.key === 'ArrowRight' && ply < to) { event.preventDefault(); show(ply + 1); }
  }}>{heading}<section className="guided-theory" aria-label="Zug-für-Zug-Erklärung">
    <div className="guided-board-panel">
      <div className="board-topline"><TurnIndicator color={fen.split(' ')[1] === 'w' ? 'white' : 'black'} />
        <span>{ply - from}/{to - from} Halbzüge</span></div>
      <TheoryBoard fen={fen} flipped={course.module.perspective === 'black'} annotations={marks}
        teachingMarks={intro?.marks} movingUci={moving ? path.steps[ply].uci : undefined} />
      <div className="module-notation" aria-label="Züge dieser Etappe">
        <button type="button" disabled={playing} aria-current={ply === from ? 'step' : undefined} onClick={() => show(from)}>Start</button>
        {path.steps.slice(from, to).map((move, index) => {
          const target = from + index + 1;
          return <button key={move.id} type="button" disabled={playing || target > furthest}
            aria-current={ply === target ? 'step' : undefined} onClick={() => show(target)}>{move.san}</button>;
        })}
      </div>
    </div>
    <div className="guided-theory-text">
      <div aria-live="polite">
        <h3>{intro?.title ?? (edge ? edge.san : 'Schau auf die Ausgangsstellung')}</h3>
        {edge?.role === 'example_error' && <span className="badge badge-error">Fehlzug im Lehrbeispiel</span>}
        {edge?.role === 'illustration' && <span className="badge">Beispielantwort</span>}
        <p className="move-purpose">{intro?.text ?? (edge?.purpose || 'Welche Bauern prägen das Zentrum? Schau dir dann an, was der erste Zug verändert.')}</p>
      </div>
      {(intro || edge) && <div className="attention-callout"><Icon name="target" size={18} /><div><strong>Worauf achten?</strong><p>{intro?.cue ?? edge?.attention}</p></div></div>}
      {intro && ply === to && <dl className="intro-replies">{gambitReplies.map(([name, text]) => <div key={name}><dt>{name}</dt><dd>{text}</dd></div>)}</dl>}
      <div className="guided-theory-actions">
        {ply < to ? <button className="primary" type="button" disabled={playing} onClick={() => show(ply + 1)}>Nächsten Zug zeigen <Icon name="arrow" size={16} /></button>
          : <button className="primary" type="button" onClick={onFinish}>Etappe abschließen <Icon name="check" size={16} /></button>}
        {ply > from && <button className="text-button" type="button" disabled={playing} onClick={() => show(ply - 1)}>Zug zurück</button>}
      </div>
      {edge && <details className="guided-more" key={edge.id}><summary>Zug vertiefen</summary>
        <dl>{moveDetails.map(([field, label]) => <div key={field}><dt>{label}</dt><dd>{edge[field]}</dd></div>)}</dl>
        {!course.preview && <a className="text-button analysis-link" href={`/#analyse?${new URLSearchParams({ module: course.module.id, path: path.id, ply: String(ply) })}`} target="_blank" rel="noopener noreferrer">Mit Stockfish analysieren ↗</a>}
      </details>}
    </div>
  </section></div>;
}

const correct = (result: StrategyResult) => result.outcome === 'accepted' || (result.outcome === 'completed' && !!result.goal_reached);

function UnitPractice({ unit, course, onAnswer, onFinish }: {
  unit: Extract<CourseUnit, { kind: 'practice' }>; course: OpeningCourse;
  onAnswer: (task: string, correct: boolean) => void; onFinish: () => void;
}) {
  const [index, setIndex] = useState(0);
  const [results, setResults] = useState<Record<string, StrategyResult>>({});
  const [retry, setRetry] = useState<StrategyTask | null>(null);
  const [retryCount, setRetryCount] = useState(0);
  const focus = useRef<HTMLHeadingElement>(null);
  const task = retry ?? unit.tasks[index];
  const round = { versionId: course.module.id, preview: course.preview, chapterId: unit.chapterId };
  const base = strategyPracticeBase(round.versionId, round.preview);
  function advance() {
    if (retry) setRetry(null);
    else setIndex(index + 1);
    requestAnimationFrame(() => focus.current?.focus());
  }
  return <div className="guided-practice exercise-workspace">
    <h3 className="guided-practice-count" tabIndex={-1} ref={focus}>
      {retry ? 'Aufgabe erneut versuchen' : task ? `Aufgabe ${index + 1} von ${unit.tasks.length}` : 'Auswertung der Etappe'}
    </h3>
    {task ? <PracticeExercise key={`${task.id}:${retryCount}`} task={task} round={round}
      base={`${base}/${encodeURIComponent(task.id)}`} guided={!retry} last={!!retry || index === unit.tasks.length - 1} onNext={advance}
      nextLabel={retry ? 'Zurück zur Auswertung' : undefined} boardPerspective={unit.boardPerspective}
      onResult={result => {
        setResults(previous => ({ ...previous, [task.id]: result }));
        onAnswer(task.id, correct(result));
      }} /> : <div className="guided-recap">
      <ul>{unit.tasks.map(item => {
        const result = results[item.id];
        return <li key={item.id}>
          <strong><Icon name={correct(result) ? 'check' : 'bulb'} size={18} /> {item.prompt}</strong>
          <p>{result.explanation}</p>
          {!correct(result) && <>
            {result.feedback && <p>{result.feedback}</p>}
            {!!result.solutions?.length && <ul>{result.solutions.map(solution =>
              <li key={solution.value}>{solution.label}{solution.feedback && ` · ${solution.feedback}`}</li>)}</ul>}
            <button type="button" className="secondary" onClick={() => {
              setRetry(item); setRetryCount(value => value + 1); requestAnimationFrame(() => focus.current?.focus());
            }}>Aufgabe wiederholen</button>
          </>}
          <details className="guided-more"><summary>Fundstellen</summary><ul>
            {result.sources.map((source, i) => <li key={i}>{[source.title, source.book_pages && `S. ${source.book_pages}`,
              source.pdf_pages.length > 0 && `PDF-S. ${source.pdf_pages.join(', ')}`, source.anchor].filter(Boolean).join(' · ')}</li>)}
          </ul></details>
        </li>;
      })}</ul>
      <button type="button" className="primary" onClick={onFinish}>Etappe abschließen <Icon name="check" size={16} /></button>
    </div>}
  </div>;
}

type Entry = { pathId: string; ply: number };

export function GuidedCourse({ course, accountId, entry, onModulePractice, onStrategyPractice }: {
  course: OpeningCourse; accountId: string; entry?: Entry;
  onModulePractice: () => void; onStrategyPractice: (exerciseIds?: string[]) => void;
}) {
  const { module } = course;
  const [tasks, setTasks] = useState<StrategyTask[] | null>(module.has_strategy_practice ? null : []);
  const [loadError, setLoadError] = useState('');
  const [loadAttempt, setLoadAttempt] = useState(0);
  const [activeId, setActiveId] = useState('');
  const [selectedChapter, setSelectedChapter] = useState('');
  const [initialPly, setInitialPly] = useState<number>();
  const [done, setDone] = useState('');
  const [saveError, setSaveError] = useState('');
  const [profileOpen, setProfileOpen] = useState(false);
  const anchor = useRef<HTMLDivElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const saves = useRef<Promise<unknown>>(Promise.resolve());
  const openedEntry = useRef('');
  const progress = useCourseProgress(course.preview ? undefined : `chessos:guided:v1:${accountId}:${module.id}`, !!activeId && !done);
  const { state } = progress;
  const feedback = useCourseFeedback(state.feedback);
  const units = useMemo(() => planCourse(course, tasks || []), [course, tasks]);
  const unfinished = units.find(unit => !state.completed.includes(unit.id));
  const resume = units.find(unit => unit.id === state.cursor && !state.completed.includes(unit.id)) ?? unfinished;
  const active = units.find(unit => unit.id === activeId);
  const chapter = course.chapters.find(ch => ch.id === (active?.chapterId || selectedChapter || resume?.chapterId)) ?? course.chapters[0];
  const chapterUnits = units.filter(unit => unit.chapterId === chapter?.id);
  const suggested = chapterUnits.find(unit => unit.id === resume?.id) ?? chapterUnits.find(unit => !state.completed.includes(unit.id));
  const primaryUnit = selectedChapter ? suggested ?? resume : resume;
  const completion = units.filter(unit => state.completed.includes(unit.id)).length;
  const chapterCompletion = chapterUnits.filter(unit => state.completed.includes(unit.id)).length;
  const guide = course.chapter_guides?.[chapter?.id];
  const strategicFocus = module.module_id === 'damengambit-basis-both' && !!module.has_strategy_practice;
  const bishop = useMemo(() => bishopLesson(course), [course]);
  const transpositions = useMemo(() => transpositionPaths(course), [course]);
  const matrixExample = course.variant_study?.chapters[chapter?.id]?.[0];
  const answerBase = `/${course.preview ? 'admin/opening-module-imports' : 'opening-modules'}/${encodeURIComponent(module.id)}`;

  function prerequisite(unit: CourseUnit, completed = new Set(state.completed)): CourseUnit | undefined {
    const required = unit.requires?.find(id => !completed.has(id));
    if (required) return units.find(candidate => candidate.id === required);
    if (unit.kind !== 'practice' || !unit.tasks.some(task => task.kind === 'transfer' ||
        task.format === 'sparring' || task.format === 'guided_board_sequence')) return;
    const preceding = units.slice(0, units.indexOf(unit)).filter(item => item.chapterId === unit.chapterId);
    const prior = preceding.reverse().find(item => item.kind === 'practice') ?? preceding.find(item => item.kind === 'theory');
    return prior && !completed.has(prior.id) ? prior : undefined;
  }

  useEffect(() => {
    if (!module.has_strategy_practice) return;
    const request = new AbortController();
    setLoadError('');
    api<{ items: StrategyTask[] }>(strategyPracticeBase(module.id, course.preview), 'GET', undefined, request.signal)
      .then(data => setTasks(data.items)).catch(error => { if (!request.signal.aborted) setLoadError(error.message); });
    return () => request.abort();
  }, [module.id, module.has_strategy_practice, course.preview, loadAttempt]);

  function focusHeading() {
    requestAnimationFrame(() => {
      anchor.current?.scrollIntoView({ block: 'start', behavior: 'instant' });
      heading.current?.focus({ preventScroll: true });
    });
  }
  function start(unit: CourseUnit, ply?: number) {
    const prior = prerequisite(unit);
    if (prior && !state.completed.includes(unit.id)) { start(prior); return; }
    enter(unit, ply);
  }
  function enter(unit: CourseUnit, ply?: number) {
    const savedPly = !state.completed.includes(unit.id) ? state.positions[unit.id] : undefined;
    const initial = ply ?? savedPly;
    setSelectedChapter(unit.chapterId); setDone('');
    setInitialPly(unit.kind === 'theory' && Number.isInteger(initial) ? Math.min(unit.to, Math.max(unit.from, initial!)) : undefined);
    setActiveId(unit.id); progress.start(unit.id);
    if (state.feedback) feedback.prime();
    focusHeading();
  }
  function jumpTo(pathId: string, ply: number) {
    const matches = units.filter(unit => unit.kind === 'theory' && unit.path.id === pathId);
    const unit = matches.find(item => item.kind === 'theory' && item.from <= ply && ply <= item.to) ?? matches[0];
    if (unit?.kind === 'theory') start(unit, Math.max(unit.from, Math.min(ply, unit.to)));
  }
  useEffect(() => {
    if (!entry || !tasks) return;
    const key = `${entry.pathId}:${entry.ply}`;
    if (openedEntry.current !== key) { openedEntry.current = key; jumpTo(entry.pathId, entry.ply); }
  }, [entry?.pathId, entry?.ply, tasks]);

  function overview() { setActiveId(''); setDone(''); focusHeading(); }
  function savePly(pathId: string, ply: number) {
    if (active) progress.position(active.id, ply);
    if (course.preview) return;
    saves.current = saves.current.catch(() => {}).then(async () => {
      await api(`${answerBase}/progress`, 'PUT', { path_id: pathId, ply }); setSaveError('');
    }).catch(() => setSaveError('Der Zugstand fürs Dashboard konnte nicht gespeichert werden.'));
  }
  function finish() {
    if (!active) return;
    if (active.kind === 'theory') savePly(active.path.id, active.to);
    progress.complete(active.id);
    const index = units.findIndex(unit => unit.id === active.id);
    const finished = new Set([...state.completed, active.id]);
    const next = units.slice(index + 1).find(unit => {
      return !finished.has(unit.id) && !prerequisite(unit, finished);
    });
    if (next?.chapterId === active.chapterId) enter(next);
    else { setDone(active.chapterId); focusHeading(); }
  }
  function recordAnswer(taskId: string, accepted: boolean) {
    progress.answer(taskId, accepted); feedback.play(accepted);
  }

  const title = module.title.split(':')[0];
  const nextAfterChapter = units.find(unit => !state.completed.includes(unit.id));
  const firstAnswers = state.sessions.slice(0, 3).flatMap(session => Object.values(session.answers));
  const rated = state.sessions.filter(session => session.rating !== undefined);
  const avgMinutes = state.sessions.length ? state.sessions.reduce((sum, session) => sum + session.seconds, 0) / state.sessions.length / 60 : 0;
  const started = units.filter(unit => state.started.includes(unit.id)).length;
  const chapterNumber = course.chapters.indexOf(chapter) + 1;
  const unitHeader = active && <header className="guided-unit-heading"><span className="guided-unit-icon"><Icon name={kinds[active.kind].icon} size={24} /></span><div>
    <p className="guided-kicker">Kapitel {chapterNumber} · {chapter?.title}</p>
    <h2 ref={heading} tabIndex={-1}>{active.title}</h2>
    <p>{kinds[active.kind].label} · ca. {active.minutes} Min.</p>
  </div></header>;

  return <div className={`guided-course${active ? ' guided-course-active' : ''}`} ref={anchor}>
    {course.preview && <p className="sample-note">Redaktionelle Vorschau · Version {module.version}</p>}
    <header className="guided-header">
      <div className="guided-header-row"><span>Kapitel {chapterNumber} von {course.chapters.length}</span>{active && <button type="button" className="text-button" onClick={overview}>Zur Pfadübersicht</button>}
        <span className="guided-counter">{chapterCompletion} / {chapterUnits.length} Etappen</span></div>
      <progress className="course-progress" max={chapterUnits.length || 1} value={chapterCompletion} aria-label="Fortschritt im Kapitel" />
    </header>
    {saveError && <p className="error" role="alert">{saveError}</p>}
    {loadError ? <div role="alert" className="guided-panel"><p>{loadError}</p>
      <button type="button" className="secondary" onClick={() => setLoadAttempt(value => value + 1)}>Übungen erneut laden</button></div>
      : !tasks ? <p role="status">Lernpfad wird vorbereitet …</p>
      : !active ? <>
        <section className="guided-overview">
          <div className="guided-lead">
            <div className="guided-lead-decoration" aria-hidden="true"><Icon name="board" size={120} /></div>
            <p className="guided-kicker">{course.chapters.length} Kapitel · 2–5 Min. pro Etappe</p>
            <h2 tabIndex={-1} ref={heading}>{title}</h2>
            <p>{module.scope}</p>
            {primaryUnit ? <button type="button" className="primary" onClick={() => start(primaryUnit)}>
              {selectedChapter && primaryUnit.chapterId !== resume?.chapterId ? 'Kapitel starten' : started ? 'Weiterlernen' : 'Lernpfad starten'} <Icon name="arrow" size={18} />
            </button> : <p className="guided-all-done"><Icon name="check" size={18} /> Alle Etappen abgeschlossen</p>}
            {primaryUnit && <p className="guided-next-label">Als Nächstes · {primaryUnit.title}</p>}
          </div>
          <div className="guided-map">
            <label className="guided-chapter-select">Kapitel
              <select value={chapter?.id || ''} onChange={event => setSelectedChapter(event.target.value)}>
                {course.chapters.map((item, index) => <option key={item.id} value={item.id}>{index + 1}. {item.title}</option>)}
              </select>
            </label>
            <p className="guided-map-status">{chapterCompletion} von {chapterUnits.length} Etappen abgeschlossen</p>
            <ol className="guided-track" aria-label="Etappen im Kapitel">{chapterUnits.map(unit => {
              const complete = state.completed.includes(unit.id);
              const prior = prerequisite(unit);
              const locked = !complete && !!prior && !state.completed.includes(prior.id);
              return <li key={unit.id}><button type="button" className="guided-node" disabled={locked} aria-current={suggested?.id === unit.id ? 'step' : undefined} onClick={() => start(unit)}>
                <span className="guided-node-icon"><Icon name={complete ? 'check' : kinds[unit.kind].icon} size={19} /></span>
                <span className="guided-node-text"><strong>{unit.title}</strong><small>{complete ? 'Abgeschlossen' : locked ? `Zuerst: ${prior.title}` : kinds[unit.kind].label}</small></span>
                <span className="guided-node-time">{unit.minutes} Min.</span>
              </button></li>;
            })}</ol>
          </div>
        </section>
        <details className="course-sources guided-library"><summary>Kursmaterial und weitere Übungen</summary><div>
          <div className="guided-tools">{!course.preview && <button type="button" className="secondary" onClick={onModulePractice}>Modulübungen starten</button>}
            {module.has_strategy_practice && <button type="button" className="secondary" onClick={() => onStrategyPractice()}>Strategische Übungen frei starten</button>}</div>
          {guide && <details className="guided-more"><summary>Leitfaden zu diesem Kapitel</summary>
            <ChapterStudyGuide key={chapter.id} guide={guide} annotations={course.study_boards?.references} modelGames={course.model_game_studies} Board={TheoryBoard} /></details>}
          {course.model_game_studies && <details className="guided-more"><summary>Modellpartien nach Mechanismus</summary>
            <ModelGameLibrary data={course.model_game_studies} annotations={course.study_boards?.references} Board={TheoryBoard} /></details>}
          {course.variant_study && matrixExample && <VariantMatrix key={chapter.id} data={course.variant_study}
            start={[matrixExample.positions[0].variant_id, matrixExample.positions[1].variant_id]} />}
          {(!course.preview || strategicFocus) && <details className="guided-more"><summary>Dein persönlicher Lernfokus</summary>
            <PersonalLearningFocus versionId={module.id} perspective={module.perspective}
              strategic={strategicFocus} preview={course.preview}
              onOpenPath={(id, ply = 0) => jumpTo(id, ply)} onPractice={onStrategyPractice} /></details>}
          {module.has_strategy_practice && <details className="guided-more" open={profileOpen}
            onToggle={event => setProfileOpen(event.currentTarget.open)}>
            <summary>Kompetenzprofil ansehen</summary>
            {profileOpen && <StrategyCompetencies endpoint={strategyPracticeBase(module.id, course.preview) + '/competencies'} />}
          </details>}
          <details className="guided-more"><summary>Quellen, Prüfstand und Kursumfang</summary>
            {module.review_kind === 'ai_assisted_editorial_pilot' && <p>Pilotkurs · redaktionell mit KI geprüft. Ein unabhängiges menschliches Fachreview steht aus.</p>}
            <ul>{module.exclusions.map(text => <li key={text}>{text}</li>)}</ul>
            {course.sources.map(source => <p key={source.id}><strong>{[source.author, source.title].filter(Boolean).join(' · ')}</strong><br />{source.locator}
              {/^https?:\/\//.test(source.uri) && <> · <a href={source.uri} target="_blank" rel="noopener noreferrer">Quelle öffnen ↗</a></>}</p>)}
          </details>
        </div></details>
        {!course.preview && <details className="course-sources guided-library"><summary>Fortschritt und Feedback-Einstellungen</summary><div>
          <label className="guided-toggle"><input type="checkbox" checked={state.feedback} onChange={event => {
            progress.setFeedback(event.target.checked); if (event.target.checked) feedback.prime();
          }} /> Ton und Vibration bei Antworten</label>
          <dl className="guided-metrics">
            <div><dt>Etappen im Kurs</dt><dd>{completion} / {units.length}</dd></div>
            <div><dt>Abschlussquote</dt><dd>{started ? `${Math.round(completion / started * 100)} % (${completion}/${started})` : '–'}</dd></div>
            <div><dt>Fehlerquote · erste 3 Sitzungen</dt><dd>{firstAnswers.length ? `${Math.round(firstAnswers.filter(value => !value).length / firstAnswers.length * 100)} %` : '–'}</dd></div>
            <div><dt>Ø aktive Lernzeit je Sitzung</dt><dd>{avgMinutes ? `${avgMinutes.toFixed(1).replace('.', ',')} Min.` : '–'}</dd></div>
            <div><dt>Ø Bewertung</dt><dd>{rated.length ? `${(rated.reduce((sum, session) => sum + (session.rating || 0), 0) / rated.length).toFixed(1).replace('.', ',')} / 5` : '–'}</dd></div>
          </dl>
          <p>Der Lernpfad und diese Werte werden in diesem Browser gespeichert. Für die Fehlerquote zählt die erste Antwort pro Aufgabe und Sitzung. Nach 30 Minuten Pause beginnt eine neue Sitzung.</p>
        </div></details>}
      </> : done ? <section className="guided-panel guided-chapter-complete">
        <span className="guided-unit-icon"><Icon name="check" size={26} /></span>
        <h2 ref={heading} tabIndex={-1}>{chapterCompletion === chapterUnits.length ? 'Kapitel abgeschlossen' : 'Etappe abgeschlossen'}</h2>
        <p>{chapter?.title}</p>
        {!course.preview && <fieldset className="guided-rating"><legend>Wie hilfreich war diese Lerneinheit?</legend>
          {[1, 2, 3, 4, 5].map(value => <button key={value} type="button" className="secondary" aria-label={`${value} von 5`}
            aria-pressed={state.sessions.at(-1)?.rating === value} onClick={() => progress.rate(value)}>{value}</button>)}
        </fieldset>}
        <div className="guided-tools">{nextAfterChapter && <button type="button" className="primary" onClick={() => start(nextAfterChapter)}>Weiterlernen <Icon name="arrow" size={16} /></button>}
          <button type="button" className="secondary" onClick={overview}>Zur Pfadübersicht</button></div>
      </section> : <section className="guided-unit" key={active.id}>
        {active.kind !== 'theory' && unitHeader}
        {active.kind === 'theory' ? <UnitTheory course={course} unit={active} initialPly={initialPly} onPly={savePly} onFinish={finish} heading={unitHeader} />
          : active.kind === 'practice' ? <UnitPractice course={course} unit={active} onAnswer={recordAnswer} onFinish={finish} />
          : active.kind === 'bishopLesson' && bishop ? <BishopWalkthrough lesson={bishop} line={active.line} onFinish={finish} />
          : active.kind === 'karlsbadLesson' ? <KarlsbadLesson lesson={active.lesson} onFinish={finish} />
          : active.kind === 'bishopRecognition' && bishop ? <BishopRecognition lesson={bishop} onAnswer={recordAnswer} onFinish={finish} />
          : active.kind === 'bishopCheck' && bishop ? <BishopTransfer lesson={bishop} answerBase={answerBase} onAnswer={recordAnswer} onFinish={finish} />
          : active.kind === 'transpositionLesson' && transpositions ? <TranspositionWalkthrough paths={transpositions} onFinish={finish} />
          : active.kind === 'transpositionCheck' && transpositions ? <TranspositionQuiz paths={transpositions} onAnswer={recordAnswer} onFinish={finish} />
          : <div className="guided-panel">
            {active.kind === 'idea' && <><p className="guided-idea">{chapter?.introduction}</p>
              {guide?.sections.find(section => section.topic === 'idea')?.text && <details className="guided-more"><summary>Grundidee vertiefen</summary>
                <p>{guide.sections.find(section => section.topic === 'idea')?.text}</p></details>}</>}
            {active.kind === 'comparison' && course.variant_study && <VariantStudy data={course.variant_study} chapterId={active.chapterId}
              guided answerBase={answerBase} annotations={course.study_boards?.references} Board={TheoryBoard} onAnswer={recordAnswer} />}
            {active.kind === 'model' && course.model_game_studies && <ModelGameLibrary data={course.model_game_studies}
              gameIds={guide?.model_games.map(game => game.id).filter(id => course.model_game_studies?.games[id])}
              focusOnPlan annotations={course.study_boards?.references} Board={TheoryBoard} />}
            <button type="button" className="primary guided-finish" onClick={finish}>
              {active.kind === 'idea' ? 'Kapitel beginnen' : 'Etappe abschließen'} <Icon name={active.kind === 'idea' ? 'arrow' : 'check'} size={16} />
            </button>
          </div>}
      </section>}
  </div>;
}
