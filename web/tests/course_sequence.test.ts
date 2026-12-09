import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { precedingTheoryCount } from '../src/courseSequence.ts';

test('all Italian first tasks follow the demonstration of their source variant', () => {
  const raw = JSON.parse(readFileSync(new URL('../../backend/data/knowledge/italian-0.1.1.json', import.meta.url), 'utf8'));
  const nodes = new Map(raw.positions.map((row: { id: string; fen: string }) => [row.id, row.fen]));
  const moves = new Map(raw.moves.map((row: { id: string; to_node: string }) => [row.id, row.to_node]));
  const paths = raw.paths.filter((path: { role: string }) => path.role !== 'exercise').map((path: { id: string; role: string; start_node: string; move_ids: string[] }) => ({
    id: path.id, role: path.role,
    contexts: [path.start_node, ...path.move_ids.map(id => moves.get(id))].map(id => ({ fen: nodes.get(id) as string })),
  }));
  const references = new Map(raw.strategy.references.map((row: { id: string; fen: string }) => [row.id, row]));
  for (const chapter of raw.chapters) {
    const pending = paths.filter((path: { id: string }) => chapter.path_ids.includes(path.id)).flatMap((path: { id: string; contexts: { fen: string }[] }) =>
      Array.from({ length: Math.ceil((path.contexts.length - 1) / 6) }, (_, index) => ({ kind: 'theory', path, from: index * 6, to: Math.min((index + 1) * 6, path.contexts.length - 1) })));
    const guide = raw.strategy.chapter_guides.find((guide: { chapter_id: string }) => guide.chapter_id === chapter.id);
    const candidate = raw.strategy.candidates.find((row: { id: string }) => row.id === guide.practice_candidate_id);
    const task = references.get(candidate.reference_position_id) as { fen: string };
    const count = precedingTheoryCount(paths, pending, [task]);
    assert.ok(count > 0, chapter.id);
    const key = task.fen.split(' ').slice(0, 4).join(' ');
    assert.ok(pending.slice(0, count).some((unit: { path: { contexts: { fen: string }[] }; from: number; to: number }) =>
      unit.path.contexts.slice(unit.from, unit.to + 1).some(context => context.fen.split(' ').slice(0, 4).join(' ') === key)), chapter.id);
  }
});

test('private exercise paths cannot count as a public demonstration', () => {
  const fen = '8/8/8/8/8/8/8/K6k w - - 0 1';
  assert.equal(precedingTheoryCount([{ id: 'hidden', role: 'exercise', contexts: [{ fen }] }],
    [{ kind: 'theory', path: { id: 'hidden' } }], [{ fen }]), 0);
});
