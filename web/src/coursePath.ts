import type { StudyGuide } from './ChapterStudyGuide';
import type { ModelGameStudies } from './ModelGameLibrary';
import type { StrategyTask } from './StrategyPractice';
import type { StudyBoards } from './TheoryBoard';
import type { VariantStudyData } from './VariantStudy';
import { bishopLesson, lineTitle, type BishopLine } from './bishopLessonContent';
import { karlsbadLesson, type KarlsbadLessonData } from './KarlsbadLesson';
import { transpositionPaths } from './TranspositionLesson';
import { isDamengambitIntro } from './openingIntro';
import { precedingTheoryCount } from './courseSequence';

export type CourseModule = {
  id: string; module_id: string; version: string; title: string; status: string; scope: string;
  perspective: string; exclusions: string[]; content_hash: string; review_kind?: string;
  has_strategy?: boolean; has_chapter_guides?: boolean; has_strategy_practice?: boolean;
  gaps?: string[]; job?: { status: string; message: string | null };
};
export type CourseStep = {
  id: string; uci: string; san: string; role: 'repertoire' | 'example_error' | 'illustration'; fen_after: string;
  purpose: string; change: string; attention: string; counterplay: string; alternatives: string;
  why_now: string; typical_error: string; rule: string; claim_ids: string[];
};
export type TheoryPath = { id: string; role: string; steps: CourseStep[]; contexts: { fen: string; node_id: string }[] };
export type CourseChapter = { id: string; title: string; introduction: string; path_ids: string[] };
export type OpeningCourse = {
  module: CourseModule; preview?: boolean; chapter_guides?: Record<string, StudyGuide>;
  variant_study?: VariantStudyData; study_boards?: StudyBoards; model_game_studies?: ModelGameStudies;
  chapters: CourseChapter[]; paths: TheoryPath[];
  sources: { id: string; title: string; author?: string | null; uri: string; locator: string }[];
};

type UnitBase = { id: string; chapterId: string; title: string; minutes: number; requires?: string[] };
export type CourseUnit = UnitBase & (
  { kind: 'idea' | 'comparison' | 'model' } |
  { kind: 'bishopLesson'; line: BishopLine } |
  { kind: 'karlsbadLesson'; lesson: KarlsbadLessonData } |
  { kind: 'bishopCheck' | 'bishopRecognition' | 'transpositionLesson' | 'transpositionCheck' } |
  { kind: 'theory'; path: TheoryPath; from: number; to: number; openingIntro?: boolean } |
  { kind: 'practice'; tasks: StrategyTask[]; boardPerspective?: 'white' | 'black' }
);

const practiceLevel: Record<StrategyTask['format'], number> = {
  region: 0, choice: 1, square_select: 1, comparison: 1, arrow_select: 2, move: 2,
  guided_board_sequence: 3, sparring: 4,
};
const theoryChunk = 6;

export function planCourse(course: OpeningCourse, tasks: StrategyTask[]): CourseUnit[] {
  const paths = new Map(course.paths.map(path => [path.id, path]));
  const withBishopLesson = !!bishopLesson(course);
  const karlsbad = karlsbadLesson(course);
  return course.chapters.flatMap(chapter => {
    const openingIntro = isDamengambitIntro(course.module.module_id, chapter, paths.get(chapter.path_ids[0]));
    const isKarlsbad = chapter.id === 'CH02' && !!karlsbad;
    const units: CourseUnit[] = openingIntro ? [] : [{ id: `${chapter.id}:idea`, chapterId: chapter.id, kind: 'idea', title: 'Die Idee verstehen', minutes: 2 }];
    const theory: CourseUnit[] = [];
    chapter.path_ids.forEach((id, index) => {
      const path = paths.get(id);
      if (!path) return;
      const lineTitle = isKarlsbad ? (index === 0 ? 'Abtauschvariante im Detail' : 'Zugumstellung im Detail')
        : index === 0 ? 'Hauptlinie' : `Variante ${index + 1}`;
      for (let from = 0; from < path.steps.length; from += theoryChunk) {
        const to = Math.min(path.steps.length, from + theoryChunk);
        const intro = openingIntro && index === 0;
        theory.push({ id: `${chapter.id}:${path.id}:${from}`, chapterId: chapter.id, kind: 'theory', openingIntro: intro,
          title: intro ? 'Die Grundidee des Damengambits' : `${lineTitle} · ${path.steps[from].san} bis ${path.steps[to - 1].san}`,
          minutes: intro ? 4 : 3, path, from, to });
      }
    });
    const ordered = tasks.filter(task => task.chapter_id === chapter.id).sort((a, b) =>
      (a.kind === 'transfer' ? 3 : practiceLevel[a.format]) - (b.kind === 'transfer' ? 3 : practiceLevel[b.format]));
    const practice: CourseUnit[] = [];
    for (let i = 0; i < ordered.length;) {
      const first = ordered[i++];
      const advanced = first.kind === 'transfer' || practiceLevel[first.format] >= 3;
      const next = ordered[i];
      const group = !advanced && next && next.kind !== 'transfer' && practiceLevel[next.format] === practiceLevel[first.format]
        ? [first, ordered[i++]] : [first];
      const title = first.format === 'sparring' ? 'Gegen Stockfish spielen' : first.kind === 'transfer'
        ? 'Auf eine neue Stellung übertragen' : first.format === 'guided_board_sequence'
          ? 'Ein Manöver ausführen' : practice.length === 0 ? 'Erste Stellung prüfen' : 'Die Idee am Brett anwenden';
      practice.push({ id: `${chapter.id}:practice:${first.id}`, chapterId: chapter.id, kind: 'practice',
        title, minutes: first.format === 'sparring' ? 5 : group.length * 2, tasks: group,
        boardPerspective: course.module.perspective === 'black' ? 'black' : 'white' });
    }
    if (isKarlsbad) {
      const lessonId = 'CH02:karlsbad:lesson';
      units.push({ id: lessonId, chapterId: chapter.id, kind: 'karlsbadLesson', lesson: karlsbad,
        title: 'Karlsbad verstehen und den Minderheitsangriff vorbereiten', minutes: 5 });
      let required = lessonId;
      for (const [taskId, title] of [['SE01', 'Den Minderheitsangriff erkennen'], ['SE02', 'Zeitpunkt und Angriffsziel prüfen']]) {
        const index = practice.findIndex(unit => unit.kind === 'practice' && unit.tasks[0].id === taskId);
        if (index === -1) continue;
        const [unit] = practice.splice(index, 1);
        if (unit.kind !== 'practice') continue;
        units.push({ ...unit, title, requires: [required], boardPerspective: 'white' });
        required = unit.id;
      }
    } else if (theory.length) units.push(theory.shift()!);
    if (chapter.id === 'CH01' && withBishopLesson) {
      const declined = `${chapter.id}:bishop:declined`, slav = `${chapter.id}:bishop:slav`;
      units.push({ id: declined, chapterId: chapter.id, kind: 'bishopLesson', line: 'declined',
        title: `${lineTitle.declined} mit …e6`, minutes: 2 });
      const pin = practice.findIndex(unit => unit.kind === 'practice' && unit.tasks.some(task => task.id === 'SE09'));
      if (pin !== -1) units.push({ ...practice.splice(pin, 1)[0], requires: [declined] });
      units.push({ id: slav, chapterId: chapter.id, kind: 'bishopLesson', line: 'slav',
        title: `${lineTitle.slav} mit …c6`, minutes: 2, requires: [declined] });
      const recognition = `${chapter.id}:bishop:recognition`;
      units.push({ id: recognition, chapterId: chapter.id, kind: 'bishopRecognition',
        title: 'Pop-Quiz: Die Variante erkennen', minutes: 2, requires: [declined, slav] });
      units.push({ id: `${chapter.id}:bishop:check`, chapterId: chapter.id, kind: 'bishopCheck',
        title: 'Die Aufgaben der Läufer vergleichen', minutes: 2, requires: [declined, slav, recognition] });
    }
    if (practice.length && practice[0].kind === 'practice' && practiceLevel[practice[0].tasks[0].format] < 2) {
      // Demonstrate the task's actual position before its first guided answer,
      // even when that position occurs beyond the first six plies.
      if (!withBishopLesson && !isKarlsbad) {
        units.push(...theory.splice(0, precedingTheoryCount(course.paths, theory, practice[0].tasks)));
      }
      units.push(practice.shift()!);
    }
    if (course.variant_study?.chapters[chapter.id]?.some(item => !withBishopLesson || item.id !== 'AP06-VG10')) {
      units.push({ id: `${chapter.id}:comparison`, chapterId: chapter.id, kind: 'comparison', title: 'Zwei Stellungen vergleichen', minutes: 3 });
    }
    if (course.chapter_guides?.[chapter.id]?.model_games.some(game => course.model_game_studies?.games[game.id])) {
      units.push({ id: `${chapter.id}:model`, chapterId: chapter.id, kind: 'model', title: 'Einen Plan in der Modellpartie sehen', minutes: 4 });
    }
    const firstAdvanced = practice.findIndex(unit => unit.kind === 'practice' &&
      (unit.tasks[0].kind === 'transfer' || practiceLevel[unit.tasks[0].format] >= 3));
    const advanced = firstAdvanced === -1 ? [] : practice.splice(firstAdvanced);
    while (theory.length || practice.length) {
      if (theory.length) units.push(theory.shift()!);
      if (practice.length) units.push(practice.shift()!);
    }
    units.push(...advanced);
    if (chapter.id === 'CH02' && transpositionPaths(course)) {
      const demo = `${chapter.id}:transpose:lesson`;
      units.push({ id: demo, chapterId: chapter.id, kind: 'transpositionLesson', title: 'Zwei Wege in dieselbe Stellung', minutes: 3 });
      units.push({ id: `${chapter.id}:transpose:check`, chapterId: chapter.id, kind: 'transpositionCheck',
        title: 'Pop-Quiz: Zwei Zugfolgen zuordnen', minutes: 2, requires: [demo] });
    }
    return units;
  });
}
