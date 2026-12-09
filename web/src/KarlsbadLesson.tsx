import { useState } from 'react';
import type { OpeningCourse } from './coursePath';
import { Icon } from './Icon';
import { TheoryBoard, type StudyAnnotation } from './TheoryBoard';
import { useBoardPlayback } from './useBoardPlayback';

type Move = { uci: string; notation: string; fen: string };
type Frame = {
  fen: string; title: string; text: string; cue: string; next?: string; caption?: string;
  marks: StudyAnnotation[]; moves?: Move[];
};

const startFen = 'r1bqr1k1/pp1nbppp/2p2n2/3p2B1/3P4/2NBPN2/PPQ2PPP/R4RK1 b - - 7 10';
// Illustrative continuation from R002. Every move is replayed from its legal predecessor.
const advance: Move[] = [
  { uci: 'd7f8', notation: '10…Sf8', fen: 'r1bqrnk1/pp2bppp/2p2n2/3p2B1/3P4/2NBPN2/PPQ2PPP/R4RK1 w - - 8 11' },
  { uci: 'b2b4', notation: '11.b4', fen: 'r1bqrnk1/pp2bppp/2p2n2/3p2B1/1P1P4/2NBPN2/P1Q2PPP/R4RK1 b - - 0 11' },
  { uci: 'f8g6', notation: '11…Sg6', fen: 'r1bqr1k1/pp2bppp/2p2nn1/3p2B1/1P1P4/2NBPN2/P1Q2PPP/R4RK1 w - - 1 12' },
  { uci: 'b4b5', notation: '12.b5', fen: 'r1bqr1k1/pp2bppp/2p2nn1/1P1p2B1/3P4/2NBPN2/P1Q2PPP/R4RK1 b - - 0 12' },
];
const exchange: Move[] = [
  { uci: 'c8d7', notation: '12…Ld7', fen: 'r2qr1k1/pp1bbppp/2p2nn1/1P1p2B1/3P4/2NBPN2/P1Q2PPP/R4RK1 w - - 1 13' },
  { uci: 'b5c6', notation: '13.bxc6', fen: 'r2qr1k1/pp1bbppp/2P2nn1/3p2B1/3P4/2NBPN2/P1Q2PPP/R4RK1 b - - 0 13' },
  { uci: 'b7c6', notation: '13…bxc6', fen: 'r2qr1k1/p2bbppp/2p2nn1/3p2B1/3P4/2NBPN2/P1Q2PPP/R4RK1 w - - 0 14' },
];

function mark(kind: StudyAnnotation['kind'], to: string, from: string | null = null): StudyAnnotation {
  return { id: `karlsbad-${kind}-${to}`, kind, from_square: from, to_square: to,
    label: '', mechanism_id: 'M01', promotion: null, steps: [] };
}

export function karlsbadLesson(course: OpeningCourse) {
  if (course.module.module_id !== 'damengambit-basis-both') return;
  const guide = course.chapter_guides?.CH02;
  const line = course.paths.find(path => path.id === 'P01');
  const position = guide?.references.R002;
  const central = guide?.references.R004;
  const blocked = guide?.references.R028;
  if (!guide || position?.fen !== startFen || !central || !blocked ||
      line?.contexts[19]?.fen !== position.fen || line.steps[6]?.uci !== 'c4d5' || line.steps[7]?.uci !== 'e6d5') return;

  const frames: Frame[] = [{
    fen: line.contexts[6].fen, title: 'Der Abtausch beginnt auf d5',
    text: 'Im abgelehnten Damengambit entscheidet sich Weiß für den Abtausch. Der weiße c-Bauer schlägt auf d5. Schwarz nimmt mit dem e-Bauern zurück.',
    cue: 'Verfolge beide Bauern. Nach dem Rückschlag fehlt Weiß der c-Bauer und Schwarz der Bauer auf der e-Linie.',
    marks: [mark('concrete_attack', 'd5', 'c4'), mark('key_square', 'e6')],
    next: 'Abtausch zeigen',
  }, {
    fen: line.contexts[8].fen, title: 'Die Bauern stehen auf unterschiedlichen Linien',
    text: 'Die beiden d-Bauern blockieren einander. Auf der c-Linie hat nur Schwarz noch einen Bauern. Deshalb heißt die c-Linie für Weiß halboffen. Hier können die weißen Schwerfiguren später Druck aufbauen.',
    cue: 'Schau erst auf die c-Linie und dann auf die e-Linie. Für Schwarz ist entsprechend die e-Linie halboffen.',
    marks: [mark('key_square', 'c7'), mark('key_square', 'd4'), mark('key_square', 'd5')],
    moves: line.steps.slice(6, 8).map((move, index) => ({
      uci: move.uci, notation: index === 0 ? '4.cxd5' : '4…exd5', fen: line.contexts[7 + index].fen,
    })),
    next: 'Entwickelte Stellung ansehen',
  }, {
    fen: position.fen, title: 'Zwei Bauern gegen drei am Damenflügel',
    text: 'Nach der Entwicklung und den Rochaden steht der schwarze c-Bauer auf c6. Auf den a-, b- und c-Linien hat Weiß zwei Bauern, Schwarz drei. Weiß kann mit der kleineren Gruppe angreifen. Daher heißt der Plan Minderheitsangriff.',
    cue: 'Zähle die markierten Bauern. Der weiße b-Bauer kann über b4 nach b5 ziehen. Von b5 aus greift ein weißer Bauer c6 diagonal an.',
    marks: ['a2', 'b2', 'a7', 'b7', 'c6'].map(square => mark('key_square', square)),
    next: 'b4–b5 nachspielen',
  }, {
    fen: advance[advance.length - 1].fen, title: 'Von b5 aus gerät c6 unter Druck',
    text: 'Weiß ist am Ziel des Vorstoßes: Der b-Bauer greift c6 an. Dieser Bauer stützt Schwarz auf d5. Wenn Schwarz …cxb5 spielt, verliert der d5-Bauer seine Stütze und bleibt ohne Bauern auf den Nachbarlinien zurück.',
    cue: 'Folge dem Pfeil von b5 nach c6. Gleich siehst du die andere Möglichkeit: Weiß schlägt zuerst auf c6.',
    caption: 'Lehrvariante ab der entwickelten Stellung',
    marks: [mark('concrete_attack', 'c6', 'b5'), mark('strategic_direction', 'd5', 'c6')],
    moves: advance,
    next: 'Abtausch auf c6 zeigen',
  }, {
    fen: exchange[exchange.length - 1].fen, title: 'Auf c6 bleibt ein angreifbarer Bauer',
    text: 'Schwarz nimmt mit dem b-Bauern auf c6 zurück. Der neue Bauer c6 hat keinen Nachbarbauern, der ihn decken kann, und steht auf der für Weiß halboffenen Linie. Hat Weiß Zugriff auf diese Linie, können die Schwerfiguren ihn angreifen.',
    cue: 'Finde c6. Der Springer auf c3 steht noch in der Linie. Überlege, wie Weiß die c-Linie nach seiner Umgruppierung mit einem Turm auf c1 nutzen kann.',
    caption: 'Lehrvariante nach dem Abtausch',
    marks: [mark('target', 'c6'), mark('key_square', 'c1')],
    moves: exchange,
    next: 'Schwarzes Gegenspiel ansehen',
  }, {
    fen: blocked.fen, title: 'Schwarz kann den Vormarsch bremsen',
    text: 'In dieser zweiten Stellung antwortete Schwarz auf b4 mit …b5. Nach a4 und …a5 stehen sich beide Bauernpaare direkt gegenüber. Weiß kann b4 nicht gerade nach b5 ziehen. Der weiße Bauer könnte den schwarzen a5-Bauern diagonal schlagen, doch damit entsteht eine andere Struktur.',
    cue: 'Prüfe vor dem Flügelangriff, ob Schwarz blockieren, mit …c5 das Zentrum öffnen oder gegen den König spielen kann. Droht dort etwas Konkretes, hat diese Entscheidung Vorrang.',
    caption: 'Stellungsbeispiel nach 12.b4 b5 13.a4 a5',
    marks: [mark('blocker', 'b5'), mark('blocker', 'a5')],
    next: 'Zentrumsplan mit Se2 ansehen',
  }, {
    fen: central.fen, title: 'Gleiche Bauernstruktur, anderer Aufbau',
    text: 'In der ersten Stellung steht der weiße Springer auf f3, hier auf e2. Die Bauern stehen gleich. Mit Se2 bleibt f3 für den f-Bauern frei. Spielt Weiß später f3, kann der Bauer von dort den Zentralvorstoß e4 stützen.',
    cue: 'Finde den Springer e2 und verfolge den Weg f2–f3. Ob Weiß Zeit für f3 und e4 hat, hängt vom schwarzen Gegenspiel ab.',
    caption: 'Aufbau mit Se2',
    marks: [mark('piece_target', 'e2'), mark('move_candidate', 'f3', 'f2'), mark('key_square', 'e4')],
  }];
  const sources = [...new Map(guide.sections.filter(section => ['plan', 'counterplay', 'development'].includes(section.topic))
    .flatMap(section => section.sources.map(source => [source.id, source] as const))).values()];
  return { frames, sources };
}

export type KarlsbadLessonData = NonNullable<ReturnType<typeof karlsbadLesson>>;

export function KarlsbadLesson({ lesson, onFinish }: { lesson: KarlsbadLessonData; onFinish: () => void }) {
  const [index, setIndex] = useState(0);
  const playback = useBoardPlayback(0);
  const { ply, moving, playing } = playback;
  const frame = lesson.frames[index];
  const moves = frame.moves;
  const shownMove = moves?.[moving ? ply : ply - 1];
  const fen = playing ? moves?.[ply - 1]?.fen ?? lesson.frames[index - 1].fen : frame.fen;

  function show(next: number) {
    setIndex(next);
    const moves = lesson.frames[next].moves;
    if (next > index && moves) playback.play(0, moves.length);
    else playback.jump(0);
  }

  return <section className="bishop-stage" aria-label="Karlsbader Struktur und Minderheitsangriff">
    <figure className="bishop-board">
      <figcaption className="bishop-board-caption"><span>{frame.caption ?? 'Karlsbad am Brett'}</span>
        <span>{index + 1} / {lesson.frames.length}</span></figcaption>
      <TheoryBoard fen={fen} flipped={false} teachingMarks={playing ? undefined : frame.marks}
        movingUci={moving ? shownMove?.uci : undefined} label={playing ? shownMove?.notation : frame.title} />
      {moves && <p className="bishop-notation">{playing ? shownMove?.notation : moves.map(move => move.notation).join(' · ')}</p>}
    </figure>
    <div className="bishop-copy">
      {playing ? <div><h3>Die Zugfolge am Brett</h3><p>Beobachte, wie sich die Bauernstellung verändert.</p></div>
        : <div aria-live="polite"><h3>{frame.title}</h3><p>{frame.text}</p>
          <aside className="bishop-cue"><strong>Am Brett</strong><p>{frame.cue}</p></aside>
        </div>}
      <div className="bishop-actions">
        {playing ? <button type="button" className="secondary" onClick={() => playback.jump(0)}>Zur Endstellung</button>
          : <>
            <button type="button" className="primary" onClick={frame.next ? () => show(index + 1) : onFinish}>
              {frame.next ?? 'Etappe abschließen'} <Icon name={frame.next ? 'arrow' : 'check'} size={17} />
            </button>
            {moves && <button type="button" className="text-button" onClick={() => playback.play(0, moves.length)}>Übergang wiederholen</button>}
            {index > 0 && <button type="button" className="text-button" onClick={() => show(index - 1)}>Zurück</button>}
          </>}
      </div>
      <details className="guided-more bishop-sources"><summary>Fundstellen</summary><ul>
        {lesson.sources.map(source => <li key={source.id}>{[source.title, source.authors.join(', '),
          source.book_pages && `S. ${source.book_pages}`, source.anchor].filter(Boolean).join(' · ')}</li>)}
      </ul></details>
    </div>
  </section>;
}
