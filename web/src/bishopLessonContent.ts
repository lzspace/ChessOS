import type { OpeningCourse } from './coursePath';
import type { StudyAnnotation } from './TheoryBoard';

export type BishopLine = 'declined' | 'slav';
type Frame = { fen: string; ply: number; notation: string; title: string; text: string; cue: string; memory?: string; marks: StudyAnnotation[] };

export const lineTitle: Record<BishopLine, string> = {
  declined: 'Abgelehntes Damengambit', slav: 'Slawische Verteidigung',
};

function mark(id: string, kind: StudyAnnotation['kind'], to: string, from: string | null = null): StudyAnnotation {
  return { id, kind, from_square: from, to_square: to, label: '', mechanism_id: 'M08', promotion: null, steps: [] };
}

export function bishopLesson(course: OpeningCourse) {
  const comparison = course.variant_study?.chapters.CH01?.find(item => item.id === 'AP06-VG10');
  const declined = course.paths.find(path => path.id === 'P01');
  const slav = course.paths.find(path => path.id === 'P03');
  if (!comparison?.check || comparison.positions[0].id !== 'R032' || comparison.positions[1].id !== 'R014' ||
      declined?.steps[3]?.san !== 'e6' || declined.steps[7]?.san !== 'exd5' ||
      slav?.steps[3]?.san !== 'c6' || slav.steps[8]?.san !== 'a4' || slav.steps[9]?.san !== 'Bf5' ||
      !declined.contexts[9] || !slav.contexts[13]) return;

  const lines: Record<BishopLine, [Frame, Frame, Frame]> = {
    declined: [{
      fen: declined.contexts[4].fen, ply: 4, notation: '1. d4 d5 2. c4 e6', title: 'Schwarz stützt d5 mit …e6',
      text: 'Nach 1.d4 d5 2.c4 greift Weiß den Bauern d5 an. Schwarz schlägt auf c4 vorerst nicht und deckt d5 mit dem e-Bauern. Das ist der klassische Einstieg ins abgelehnte Damengambit.',
      cue: 'Verfolge die Diagonale c8–d7–e6. Der eigene Bauer auf e6 versperrt dem schwarzen Läufer den Weg weiter nach f5.',
      memory: 'e6 steht dem Läufer im Weg.',
      marks: [mark('e6-block', 'blocker', 'e6'), mark('e6-support', 'strategic_direction', 'd5', 'e6')],
    }, {
      fen: declined.contexts[8].fen, ply: 8, notation: '3. Sc3 Sf6 4. cxd5 exd5', title: 'Die Abtauschvariante entsteht',
      text: 'Beide Seiten entwickeln zuerst einen Springer. Dann schlägt Weiß mit dem c-Bauern auf d5. Schwarz nimmt mit dem Bauern von e6 zurück. Jetzt ist e6 wieder frei und der Läufer c8 hat mehr Platz.',
      cue: 'Finde den schwarzen Bauern auf d5. Er stand vor dem Abtausch auf e6.',
      marks: [mark('declined-recapture', 'strategic_direction', 'd5', 'e6')],
    }, {
      fen: declined.contexts[9].fen, ply: 9, notation: '5. Lg5', title: 'Weiß bindet den Springer',
      text: 'Weiß entwickelt den Läufer nach g5. Von dort liegt die schwarze Dame auf d8 auf seiner Diagonale.',
      cue: 'Zwischen Läufer und Dame steht der Springer f6. Er darf ziehen, gibt dabei aber die Angriffslinie auf seine Dame frei. Das ist eine relative Fesselung.',
      memory: 'Läufer, Springer, Dame auf einer Linie.',
      marks: [mark('pin', 'concrete_attack', 'f6', 'g5'), mark('queen-behind', 'target', 'd8')],
    }],
    slav: [{
      fen: slav.contexts[4].fen, ply: 4, notation: '1. d4 d5 2. c4 c6', title: 'Schwarz stützt d5 mit …c6',
      text: 'Die Ausgangsfrage ist dieselbe: Wie hält Schwarz d5? In der slawischen Verteidigung deckt der c-Bauer das Zentrum. Der e-Bauer bleibt zunächst auf e7.',
      cue: 'Vergleiche wieder die Diagonale c8–d7–e6–f5. Diesmal bleibt e6 frei, und der Läufer kann in der gezeigten Variante vor die Bauernkette kommen.',
      memory: 'c6 deckt d5 und lässt e6 frei.',
      marks: [mark('c6-support', 'strategic_direction', 'd5', 'c6'), mark('free-e6', 'key_square', 'e6')],
    }, {
      fen: slav.contexts[9].fen, ply: 9, notation: '3. Sf3 Sf6 4. Sc3 dxc4 5. a4', title: 'Schwarz nimmt auf c4, Weiß bremst …b5',
      text: 'In dieser slawischen Hauptvariante nimmt Schwarz den Gambitbauern. Mit a4 kontrolliert Weiß b5 und erschwert es Schwarz, den Bauern auf c4 mit …b5 zu halten.',
      cue: 'Jetzt ist Schwarz am Zug. Schau vom Läufer c8 nach f5: d7 und e6 sind frei.',
      marks: [mark('a4-guard', 'concrete_attack', 'b5', 'a4'), mark('free-diagonal', 'move_candidate', 'f5', 'c8')],
    }, {
      fen: slav.contexts[13].fen, ply: 13, notation: '5…Lf5 6. e3 e6 7. Lxc4',
      title: 'Erst …Lf5, dann …e6',
      text: 'Im Beispiel zieht Schwarz den Läufer zuerst von c8 nach f5. Erst danach zieht der e-Bauer nach e6. Der Läufer steht dann bereits vor der eigenen Bauernkette.',
      cue: 'Hier geht es um die Zugreihenfolge des schwarzen Läufers. Das Beispiel mit Lg5 zeigte dagegen die Aufgabe des weißen Läufers: den Springer an die Dame zu fesseln.',
      memory: 'Erst den Läufer raus, dann die Kette schließen.',
      marks: [mark('slav-bishop', 'piece_target', 'f5'), mark('slav-pawn', 'key_square', 'e6')],
    }],
  };
  return { lines, paths: { declined, slav }, comparison };
}

export const bishopCheck = {
  prompt: 'Welche Aufgabe hat der Läufer in den beiden Beispielen?',
  options: [
    { id: 'A', text: 'Beide Läufer fesseln einen Springer an die Dame.' },
    { id: 'B', text: 'Weiß fesselt mit Lg5 den Springer f6. Schwarz entwickelt in Slawisch den Läufer vor …e6 nach f5.' },
    { id: 'C', text: 'Schwarz spielt in beiden Aufbauten zuerst …e6 und entwickelt erst danach den Damenläufer.' },
  ],
};

export function bishopFeedback(option: string) {
  if (option === 'A') return 'Verfolge in beiden Beispielen die Diagonale des Läufers. Nur hinter dem Springer f6 steht hier die Dame auf derselben Linie.';
  if (option === 'C') return 'Schau in Slawisch auf die Reihenfolge: 5…Lf5 kommt vor 6…e6. So steht der Läufer schon außerhalb der Kette.';
  return 'Die übertragbare Idee ist die Frage nach der Aufgabe der Figur. Farbe, Zielfeld und Zugreihenfolge ergeben sich aus der jeweiligen Stellung.';
}
