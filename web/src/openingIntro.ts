import type { CourseChapter, TheoryPath } from './coursePath';
import type { StudyAnnotation } from './TheoryBoard';

export function isDamengambitIntro(moduleId: string, chapter: CourseChapter, path: TheoryPath | undefined) {
  return moduleId === 'damengambit-basis-both' && chapter.id === 'CH01' && path?.id === 'P15'
    && path.steps.map(step => step.uci).join(' ') === 'd2d4 d7d5 c2c4';
}

function mark(square: string, from: string | null = null): StudyAnnotation {
  return { id: `intro-${from ?? ''}-${square}`, kind: from ? 'concrete_attack' : 'key_square', label: '',
    mechanism_id: 'M01', from_square: from, to_square: square, promotion: null, steps: [] };
}

export const openingIntro = [
  {
    title: 'Was bietet Weiß an?',
    text: 'Ein Gambit ist ein Materialangebot für einen anderen Vorteil. Im Damengambit bietet Weiß den c-Bauern an, um den schwarzen Bauern von d5 wegzulocken oder Schwarz zu zwingen, ihn zu verteidigen. So kann Weiß mehr Einfluss auf das Zentrum gewinnen.',
    cue: 'Die vier markierten Felder d4, e4, d5 und e5 bilden das Zentrum. Von dort aus erreichen viele Figuren beide Flügel.',
    marks: ['d4', 'e4', 'd5', 'e5'].map(square => mark(square)),
  },
  {
    title: '1.d4 · Weiß nimmt Einfluss auf das Zentrum',
    text: 'Der weiße d-Bauer besetzt d4 und kontrolliert c5 und e5. Weil d2 jetzt frei ist, erhält auch der Läufer auf c1 eine offene Diagonale.',
    cue: 'Ein Bauer greift schräg an. Von d4 aus kontrolliert er c5 und e5, auch wenn dort gerade keine Figur steht.',
    marks: [mark('c5'), mark('e5')],
  },
  {
    title: '1…d5 · Schwarz hält dagegen',
    text: 'Schwarz besetzt d5 und kontrolliert c4 und e4. Die beiden d-Bauern stehen sich gegenüber. Sie blockieren sich beim Geradeausziehen und können einander aus dieser Stellung nicht schlagen.',
    cue: 'Weiß braucht einen weiteren Bauern, um d5 direkt anzugreifen. Dafür kommt gleich der c-Bauer ins Spiel.',
    marks: [mark('c4'), mark('e4')],
  },
  {
    title: '2.c4 · Weiß greift d5 an',
    text: 'Jetzt greift der c-Bauer d5 an. Nimmt Schwarz mit …dxc4, verlässt der schwarze Bauer das Zentrum. Weiß kann dann etwa e3 spielen, um Lxc4 vorzubereiten. Ob der Rückgewinn gelingt und wann er sinnvoll ist, hängt von der konkreten Stellung ab.',
    cue: 'Merkregel: 2.c4 stellt Schwarz vor die Wahl, den Druck auf d5 auszuhalten, den Bauern zu decken oder auf c4 zu schlagen.',
    marks: [mark('d5', 'c4')],
  },
];

export const gambitReplies = [
  ['…dxc4 · Angenommen', 'Schwarz nimmt den angebotenen Bauern und räumt d5.'],
  ['…e6 · Abgelehnt', 'Der e-Bauer stützt d5. Er macht dem Läufer f8 Platz und versperrt dem Läufer c8 den Weg nach f5.'],
  ['…c6 · Slawisch', 'Der c-Bauer stützt d5. Der Weg des Läufers von c8 nach f5 bleibt zunächst frei.'],
  ['…e5 · Albins Gegengambit', 'Schwarz greift seinerseits den weißen Bauern d4 an und bietet den e-Bauern an.'],
] as const;
