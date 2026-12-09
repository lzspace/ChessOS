type Position = { fen: string };
type Path = { id: string; role: string; contexts: Position[] };
type Unit = { kind: string; path?: { id: string } };

/** Number of pending theory stages needed before the first guided task. */
export function precedingTheoryCount(paths: Path[], pending: Unit[], tasks: Position[]): number {
  const key = (fen: string) => fen.split(' ').slice(0, 4).join(' ');
  const keys = new Set(tasks.map(task => key(task.fen)));
  const taughtPaths = new Set(paths.filter(path => path.role !== 'exercise' &&
    path.contexts.some(context => keys.has(key(context.fen)))).map(path => path.id));
  let count = 0;
  pending.forEach((unit, index) => {
    if (unit.kind === 'theory' && unit.path && taughtPaths.has(unit.path.id)) count = index + 1;
  });
  return count;
}
