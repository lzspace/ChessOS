export type PracticeRound = { versionId: string; preview?: boolean; chapterId?: string; exerciseIds?: string[] };

export function readPracticeRound(): PracticeRound | null {
  const query = new URLSearchParams(window.location.hash.split('?')[1] || '');
  const versionId = query.get('strategy');
  const exerciseIds = query.get('exercises')?.split(',').filter(Boolean);
  return versionId ? { versionId, preview: query.get('preview') === '1', chapterId: query.get('chapter') || undefined, exerciseIds } : null;
}

export function strategyPracticeBase(versionId: string, preview?: boolean) {
  const section = preview ? 'admin/opening-module-imports' : 'opening-modules';
  return `/${section}/${encodeURIComponent(versionId)}/strategy-practice`;
}
