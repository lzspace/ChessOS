import { useEffect, useState } from 'react';
import { api } from './api';
import { Icon } from './Icon';
import { PersonalStrategyLessons, type StrategyLesson } from './PersonalStrategyLessons';

type Reason = { code: string; error_games: number; recurring_objective_games: number; repertoire_games: number; review_attempts: number; precursor: boolean };
type Item = { chapter_id: string; title: string; path_ids: string[]; reason: Reason };
type Plan = {
  id: string; created_at: number; can_open: boolean; evidence_status: string; notice?: string;
  policy: string; items: Item[]; strategy_items?: StrategyLesson[]; fallback?: boolean; scope?: string; unresolved_events?: number;
  evidence?: { captured_at: number; since: number; until: number;
    filters: { color: string | null; time_class: string | null; window_days: number; limit: number };
    coverage: { total_games: number; parsed_games: number; analyzed_games: number; opening_games: number; opening_analyzed_games: number; truncated: boolean; analysis_status: string } };
};
function explanation(reason: Reason) {
  const reasons: Record<string, string> = {
    recurring_error: `Dasselbe Lernziel betrifft bestätigte Fehler in ${reason.recurring_objective_games} verschiedenen Partien.`,
    severe_error: `Ein besonders schwerer bestätigter Fehler; insgesamt ${reason.error_games} passende Belegpartien.`,
    confirmed_error: `Ein bestätigter passender Fehler; insgesamt ${reason.error_games} Belegpartien.`,
    practice_review: `${reason.review_attempts} bisherige Modulversuche waren falsch oder wurden mit Unterstützung gelöst.`,
    repertoire_branch: `In ${reason.repertoire_games} deiner zugeordneten Partien wurde ein eindeutig diesem Kapitel zugeordneter Ast erreicht.`,
    foundation: 'Grundlagen-Einstieg. Für einen konkreteren persönlichen Schwerpunkt fehlen belastbare Belege.',
    prerequisite: 'Als notwendige Grundlage vor den ausgewählten Schwerpunkten eingefügt.',
  };
  return reasons[reason.code] || 'Passendes veröffentlichtes Kapitel.';
}
export function PersonalLearningFocus({ versionId, perspective, strategic, preview, onOpenPath, onPractice }: {
  versionId: string; perspective: string; strategic?: boolean; preview?: boolean;
  onOpenPath: (pathId: string, ply?: number) => void; onPractice?: (exerciseIds: string[]) => void;
}) {
  const [plan, setPlan] = useState<Plan | null>(null), [busy, setBusy] = useState(true), [error, setError] = useState('');
  const [color, setColor] = useState(perspective === 'both' ? '' : perspective), [timeClass, setTimeClass] = useState('');
  const endpoint = strategic ? '/personal-strategy-plans' : '/personal-lesson-plans';
  useEffect(() => {
    const abort = new AbortController(); setPlan(null); setBusy(true); setError('');
    void api<{ items: { id: string }[] }>(endpoint + '?' + new URLSearchParams({
      version_id: versionId, ...(preview ? { preview: 'true' } : {}),
    }), 'GET', undefined, abort.signal)
      .then(async data => {
        if (!data.items.length) return;
        const saved = await api<Plan>('/personal-lesson-plans/' + data.items[0].id, 'GET', undefined, abort.signal);
        setPlan(saved);
        if (saved.evidence) { setColor(saved.evidence.filters.color || ''); setTimeClass(saved.evidence.filters.time_class || ''); }
      }).catch(e => { if (e.name !== 'AbortError') setError(e.message); })
      .finally(() => { if (!abort.signal.aborted) setBusy(false); });
    return () => abort.abort();
  }, [endpoint, versionId, preview]);
  async function generate() {
    setBusy(true); setError('');
    try {
      const created = await api<{ id: string }>(endpoint, 'POST', {
        version_id: versionId, color: color || null, time_class: timeClass || null, ...(strategic ? { preview: !!preview } : {}),
      });
      setPlan(await api<Plan>('/personal-lesson-plans/' + created.id));
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function useCurrentPlan(action: (current: Plan) => void) {
    if (!plan) return;
    setBusy(true); setError('');
    try {
      const current = await api<Plan>('/personal-lesson-plans/' + plan.id);
      setPlan(current);
      if (current.can_open) action(current);
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  function openItem(item: Item) {
    return useCurrentPlan(current => {
      const chapter = current.items.find(row => row.chapter_id === item.chapter_id);
      if (chapter) onOpenPath(chapter.path_ids[0]);
    });
  }
  function openStrategyItem(item: StrategyLesson, practice: boolean) {
    return useCurrentPlan(current => {
      const lesson = current.strategy_items?.find(row => row.mechanism_id === item.mechanism_id);
      if (!lesson) return;
      if (practice) onPractice?.(lesson.exercises.map(exercise => exercise.id));
      else onOpenPath(lesson.chapter.path_id, lesson.chapter.ply);
    });
  }
  const evidence = plan?.evidence, coverage = evidence?.coverage;
  return <section className="personal-focus" aria-label="Dein persönlicher Lernfokus" aria-busy={busy}>
    <header className="section-heading"><div><p className="eyebrow">AUS DEINEN PARTIEN</p><h2>Dein persönlicher Lernfokus</h2></div><Icon name="target" size={24} /></header>
    <p>{strategic ? 'Strategische Entscheidungen aus deinen Partien, passende Theorie und Übungen für dein Kompetenzprofil.' :
      'Passende Kapitel aus deinen Partien und bisherigen Modulversuchen. Der vollständige Kurs bleibt darunter verfügbar.'}</p>
    <div className="focus-controls"><label>Eigene Farbe<select value={color} disabled={busy || perspective !== 'both'} onChange={event => setColor(event.target.value)}>{perspective === 'both' && <option value="">Beide Farben</option>}{perspective !== 'black' && <option value="white">Weiß</option>}{perspective !== 'white' && <option value="black">Schwarz</option>}</select></label><label>Zeitformat<select value={timeClass} disabled={busy} onChange={event => setTimeClass(event.target.value)}><option value="">Blitz und Rapid</option><option value="blitz">Blitz</option><option value="rapid">Rapid</option></select></label><button className="secondary" disabled={busy} onClick={() => void generate()}>{busy ? 'Daten werden geprüft …' : plan ? 'Neu berechnen' : 'Lernplan erstellen'}</button></div>
    {error && <p className="error" role="alert">{error}</p>}
    {plan?.notice && <p className="sample-note" role="status">{plan.notice}</p>}
    {plan?.evidence_status === 'updates_available' && <p className="sample-note">Neuere Daten sind verfügbar. Dieser gespeicherte Plan bleibt unverändert; mit „Neu berechnen“ erhältst du eine neue Fassung.</p>}
    {coverage && evidence && <div className="focus-basis"><span>{coverage.opening_games} von {coverage.total_games} Partien erreichen die Modulstellung.</span><span>{coverage.analyzed_games} analysiert / {coverage.parsed_games} lesbar · letzte {evidence.filters.window_days} Tage · {evidence.filters.color === 'white' ? 'Weiß' : evidence.filters.color === 'black' ? 'Schwarz' : 'beide Farben'} · {evidence.filters.time_class || 'Blitz und Rapid'}</span><small>Gespeicherter Datenstand: {new Date(evidence.captured_at * 1000).toLocaleString('de-DE')}. {coverage.analysis_status === 'unknown' ? 'Fehlende Analyse ist unbekannt, nicht fehlerfrei.' : 'Analyseabdeckung für diesen gefilterten Bestand vollständig.'}{coverage.truncated && ` Auf ${evidence.filters.limit} Partien begrenzt; weitere Partien sind nicht ausgewertet.`}</small></div>}
    {plan?.can_open && plan.strategy_items && <PersonalStrategyLessons items={plan.strategy_items} busy={busy}
      onOpenTheory={item => void openStrategyItem(item, false)} onPractice={item => void openStrategyItem(item, true)} />}
    {plan?.fallback && !plan.strategy_items?.length && <p className="focus-fallback">Noch kein belastbarer individueller Schwerpunkt: Du erhältst einen Grundlagen-Einstieg.</p>}
    {plan && <ol className="focus-items">{plan.items.map(item => <li key={item.chapter_id}><div><strong>{item.title}</strong><p>{explanation(item.reason)}</p>{item.reason.precursor && <small>Der Beleg betrifft eine gemeinsame Vorläuferstellung; daraus wird kein spezifischer Variantenbedarf abgeleitet.</small>}</div><button className="secondary" disabled={!plan.can_open || busy} onClick={() => void openItem(item)}>Kapitel öffnen <Icon name="arrow" size={16} /></button></li>)}</ol>}
    {!!plan?.unresolved_events && <p className="focus-fallback">{plan.unresolved_events} bestätigte Ereignisse sind noch keinem freigegebenen Fehlermuster zugeordnet. Sie begründen keine erfundene Kapiteldiagnose.</p>}
    {plan && <small className="focus-scope">{plan.scope || 'Historische Fassung. Bitte neu berechnen, um aktuelle Belege zu erhalten.'}</small>}
  </section>;
}
