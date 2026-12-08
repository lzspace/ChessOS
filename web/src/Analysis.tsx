import { useEffect, useId, useState } from 'react';
import { api } from './api';
import './analysis.css';
import type { MoveClassification } from './MoveReview';

export type VariationStep = { uci: string; san: string; fen_after: string };
export type Variation = { rootPly: number; steps: VariationStep[]; label: string; index: number };
type Score = { type: 'cp'; value: number } | { type: 'mate'; value: number; winner: 'white' | 'black' };
type Evaluation = { id: string; ply: number; phase: string; score_white: Score | null; bound: string; complete: boolean; depth: number; nodes: number; budget: number; pv: VariationStep[] };
type Decision = { ply: number; state: string; reason: string; loss_cp: number | null; own_move: boolean };
type Mistake = { id: string; ply: number; category: string; priority: string; loss_cp: number | null };
export type AnalysisSummary = { id: string; status: string; source_hash: string; source_current: boolean; lease_expired?: boolean; queue_position?: number | null; processed: number; total: number; coverage: number; coverage_unit: string; message: string | null; error_code: string | null; policy_version: string; policy: { scan_nodes: number; confirm_nodes: number; classify_moves?: boolean }; expected_engine: string; engine: { name: string; networks: Record<string, string>; binary_sha256: string } | null; cpu_seconds: number; wall_seconds: number };
type Run = AnalysisSummary & { decisions: Decision[]; evaluations: Evaluation[]; mistakes: Mistake[]; uncertain: number; classifications: MoveClassification[]; classification_counts: Record<string, number> };
const pending = (status: string) => ['queued', 'running', 'retry_wait'].includes(status);
export const analysisLabel = (status: string) => ({ not_analyzed: 'Nicht analysiert', queued: 'Analyse wartet', running: 'Analyse läuft', partial: 'Teilweise analysiert', analyzed: 'Analysiert', failed: 'Analyse fehlgeschlagen', unavailable: 'Analyse nicht verfügbar' }[status] || status);
export function scoreLabel(score: Score | null) {
  if (!score) return 'Keine Bewertung';
  if (score.type === 'mate') return score.value === 0 ? `Matt für ${score.winner === 'white' ? 'Weiß' : 'Schwarz'}` : `Matt in ${Math.abs(score.value)} für ${score.winner === 'white' ? 'Weiß' : 'Schwarz'}`;
  return new Intl.NumberFormat('de-DE', { minimumFractionDigits: 2, maximumFractionDigits: 2, signDisplay: 'always' }).format(score.value / 100);
}
const reasons: Record<string, string> = { incomplete_or_bound: 'Unvollständige Suche oder nur Bewertungsgrenze', contradictory_searches: 'Widersprüchliche Bewertungen', candidate_not_stable: 'Kandidat bei höherem Budget nicht stabil', already_lost: 'Bereits klar verlorene Stellung', still_decisive_advantage: 'Weiterhin klarer Vorteil' };

export function Analysis({ gameId, sourceHash, initialRun, maxPly, ply, positionLabel, previewing, onJump, onLine, onStatus, onReview }: { gameId: string; sourceHash: string; initialRun: AnalysisSummary | null; maxPly: number; ply: number; positionLabel: string; previewing: boolean; onJump: (ply: number) => void; onLine: (line: Variation) => void; onStatus: (status: string) => void; onReview: (rows: MoveClassification[], lines: Record<number, Variation>) => void }) {
  const chartId = useId().replace(/:/g, '');
  const [runId, setRunId] = useState(initialRun?.id || '');
  const [run, setRun] = useState<Run | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  function publishReview(next: Run) {
    if (!next.source_current || next.source_hash !== sourceHash) { onReview([], {}); return; }
    const lines: Record<number, Variation> = {};
    for (const row of next.classifications || []) {
      const evaluation = next.evaluations.find(value => value.ply === row.ply && value.phase === row.comparisons?.best_phase)
        || ['refine_best', 'confirm_best', 'scan_best'].map(phase => next.evaluations.find(value => value.ply === row.ply && value.phase === phase)).find(Boolean);
      if (evaluation?.pv.length) lines[row.ply] = { rootPly: row.ply - 1, index: 0, label: 'Beste geprüfte Fortsetzung', steps: evaluation.pv };
    }
    onReview(next.classifications || [], lines);
  }
  useEffect(() => {
    if (!runId) return;
    const abort = new AbortController(); let timer: number | undefined;
    async function refresh() {
      try {
        const next = await api<Run>('/analyses/' + runId, 'GET', undefined, abort.signal);
        if (abort.signal.aborted) return;
        setRun(next); publishReview(next); setError('');
        onStatus(!next.source_current || next.status === 'cancelled' ? 'not_analyzed' : next.status === 'succeeded' ? next.uncertain ? 'partial' : 'analyzed' : next.status === 'failed' ? next.processed ? 'partial' : 'failed' : next.status === 'running' && !next.lease_expired ? 'running' : 'queued');
        if (pending(next.status)) timer = window.setTimeout(refresh, 1200);
      } catch (error) {
        if ((error as Error).name !== 'AbortError') { setError((error as Error).message); timer = window.setTimeout(refresh, 3000); }
      }
    }
    void refresh();
    return () => { abort.abort(); window.clearTimeout(timer); };
  }, [runId]);
  async function start() {
    setBusy(true); setError('');
    try { const result = await api<{ run_id: string }>('/games/' + gameId + '/analysis', 'POST'); const next = await api<Run>('/analyses/' + result.run_id); setRun(next); publishReview(next); setRunId(result.run_id); }
    catch (error) { setError((error as Error).message); }
    finally { setBusy(false); }
  }
  const current = run || initialRun;
  const evaluations = run?.evaluations || [];
  const at = (move: number, role: 'best' | 'played') => evaluations.find(row => row.ply === move && row.phase === 'refine_' + role) || evaluations.find(row => row.ply === move && row.phase === 'confirm_' + role) || evaluations.find(row => row.ply === move && row.phase === 'scan_' + role);
  const selected = at(ply + 1, 'best');
  const points = (run?.decisions || []).map(decision => ({ decision, evaluation: at(decision.ply, 'best') })).filter(value => value.evaluation?.score_white);
  const coordinate = (value: { decision: Decision; evaluation: Evaluation | undefined }) => {
    const score = value.evaluation!.score_white!;
    const scalar = score.type === 'cp' ? Math.max(-500, Math.min(500, score.value)) / 100 : score.winner === 'white' ? 5.5 : -5.5;
    return { x: 20 + (value.decision.ply - 1) / Math.max(1, maxPly) * 560, y: 65 - scalar * 9 };
  };
  const positionX = 20 + Math.max(0, Math.min(maxPly, ply)) / Math.max(1, maxPly) * 560;
  const selectedPoint = points.find(point => point.decision.ply === ply + 1);
  const chart = current && run && current.source_current && current.source_hash === sourceHash && points.length > 0 ? (
    <div className="evaluation-chart"><svg viewBox="0 0 600 130" role="img" aria-label="Enginebewertungen vor den geprüften Zügen, aus Weißsicht"><defs><clipPath id={chartId + '-white'}><rect x="0" y="0" width="600" height="65" /></clipPath><clipPath id={chartId + '-black'}><rect x="0" y="65" width="600" height="65" /></clipPath></defs>{points.map((point, index) => {
          const previous = index > 0 ? points[index - 1] : null;
          if (!previous || point.decision.ply - previous.decision.ply !== (current.coverage_unit === 'halfmoves' ? 1 : 2)
              || !point.evaluation?.complete || !previous.evaluation?.complete || point.evaluation.bound !== 'exact' || previous.evaluation.bound !== 'exact') return null;
          const a = coordinate(previous), b = coordinate(point);
          const area = `${a.x},65 ${a.x},${a.y} ${b.x},${b.y} ${b.x},65`;
          return <g key={'area-' + point.decision.ply} aria-hidden="true"><polygon points={area} clipPath={`url(#${chartId}-white)`} className="advantage-white" /><polygon points={area} clipPath={`url(#${chartId}-black)`} className="advantage-black" /></g>;
        })}<line x1="20" x2="580" y1="65" y2="65" className="zero-line" />{points.map((point, index) => {
          const here = coordinate(point), previous = index > 0 ? points[index - 1] : null;
          const before = previous ? coordinate(previous) : null;
          return <g key={point.decision.ply}>{previous && before && point.decision.ply - previous.decision.ply === (current.coverage_unit === 'halfmoves' ? 1 : 2) && point.evaluation?.complete && previous.evaluation?.complete && point.evaluation.bound === 'exact' && previous.evaluation.bound === 'exact' && <line x1={before.x} y1={before.y} x2={here.x} y2={here.y} className="evaluation-line" />}<circle cx={here.x} cy={here.y} r={point.decision.ply === ply + 1 ? 5 : 3.5} className={point.decision.state === 'confirmed' ? 'critical-point' : point.decision.state === 'uncertain' ? 'uncertain-point' : 'evaluation-point'}><title>Vor Halbzug {point.decision.ply}: {scoreLabel(point.evaluation!.score_white)}</title></circle></g>;
        })}<g className="chart-current-position" aria-label={`${previewing ? 'Variantenausgang: ' : 'Aktuelle Stellung: '}${positionLabel}`}><line x1={positionX} x2={positionX} y1="8" y2="122" />{selectedPoint && <circle cx={positionX} cy={coordinate(selectedPoint).y} r="6" />}</g></svg><div className="chart-position-label" role="status">{previewing ? 'Variantenausgang' : 'Aktuelle Stellung'}: <strong>{positionLabel}</strong>{!selectedPoint && <span> · noch nicht bewertet</span>}</div><div className="chart-legend"><span><i className="legend-white" />Weißvorteil</span><span><i className="legend-black" />Schwarzvorteil</span></div><small>Werte vor geprüften Zügen · Lücken sind ungeprüft · Darstellung auf ±5 Bauern begrenzt, Matt separat.</small></div>
  ) : null;
  function preview(evaluation: Evaluation, label: string) {
    onLine({ rootPly: evaluation.ply - 1, steps: evaluation.pv, index: 0, label });
  }
  return <section className="analysis-panel" aria-label="Partieanalyse"><div className="section-heading"><div><h2>Analyse</h2><p className="section-description">Brettbewertung in Weißsicht · Zugqualität aus Sicht der ziehenden Farbe</p></div><button className="secondary" disabled={busy || current?.status === 'running' && !current.lease_expired || current?.status === 'retry_wait'} onClick={start}>{busy ? 'Wird vorbereitet …' : current?.lease_expired ? 'Analyse fortsetzen' : current?.status === 'queued' ? 'Diese Partie zuerst analysieren' : current?.status === 'failed' || current?.status === 'cancelled' ? 'Analyse erneut starten' : !current?.policy.classify_moves ? 'Zugbewertungen berechnen' : current?.status === 'succeeded' ? 'Bewertungen aktualisieren' : 'Analyse angefordert'}</button></div>
    {chart}
    {error && <p className="error" role="alert">{error}</p>}
    {!current ? <p className="analysis-empty">Noch keine Analyse. Ungeprüfte Züge gelten nicht als fehlerfrei.</p> : <>
      <div className="analysis-progress" role="status"><strong>{current.lease_expired ? 'Analyse unterbrochen · wartet auf Wiederaufnahme' : { queued: 'Wartet auf Analyseworker', running: 'Analyse läuft', retry_wait: 'Analyse wird fortgesetzt', succeeded: 'Analyse abgeschlossen', failed: 'Analyse fehlgeschlagen', cancelled: 'Analyse abgebrochen' }[current.status] || current.status}</strong><span>{current.processed} / {current.total} {current.coverage_unit === 'halfmoves' ? 'Halbzüge beider Farben' : 'eigene Entscheidungen'} geprüft</span><progress value={current.processed} max={Math.max(1, current.total)} /><small>{current.status === 'queued' ? `Warteplatz ${current.queue_position || '…'} · Partien werden nacheinander berechnet. Die ausgewählte Partie kann vorgezogen werden.` : current.lease_expired ? 'Der vorherige Worker meldet sich nicht mehr. Ein laufender Worker übernimmt den gespeicherten Fortschritt.' : current.status === 'running' ? 'Stockfish prüft die Partie. Der Fortschritt steigt nach jedem vollständig geprüften Halbzug.' : current.message}</small></div>
      {!current.source_current || current.source_hash !== sourceHash ? <p className="sample-note">Die Quellpartie wurde verändert. Bitte öffne die Partie erneut, um die aktuellen Zugbewertungen zu sehen.</p> : run && <>
        {run.classification_counts && <div className="classification-coverage" aria-label="Abdeckung der Zugbewertungen"><span>{run.classification_counts.confirmed} bestätigt</span><span>{run.classification_counts.provisional} vorläufig</span><span>{run.classification_counts.uncertain} unsicher</span><span>{run.classification_counts.pending} ungeprüft / offen</span></div>}
        {(run.classification_counts?.uncertain || 0) > 0 && <p className="sample-note">Unsichere Zugbewertungen erhalten keine endgültige Qualitätsklasse.</p>}

        <details className="analysis-insights"><summary>Kritische Entscheidungen und Stellungsdetails</summary><div className="current-evaluation"><strong>{previewing ? 'Ausgangsstellung der Variante' : 'Aktuelle Stellung'}: {selected ? (selected.bound === 'lower' ? '≥ ' : selected.bound === 'upper' ? '≤ ' : '') + scoreLabel(selected.score_white) : 'Nicht bewertet'}</strong>{selected && <span>{selected.bound === 'exact' && selected.complete ? 'Enginebewertung' : 'Vorläufige Bewertung / Grenze'} · Tiefe {selected.depth} · {selected.nodes.toLocaleString('de-DE')} Knoten</span>}{selected && selected.pv.length > 0 && <button className="text-button" onClick={() => preview(selected, 'Beste geprüfte Fortsetzung')}>Fortsetzung am Brett ansehen →</button>}</div>
        <div className="mistakes-heading"><h3>Bestätigte kritische Entscheidungen <span>{run.mistakes.length}</span></h3>{run.status === 'succeeded' && run.mistakes.length === 0 && <p>Keine bestätigten Trainingskandidaten innerhalb dieser Analysepolicy. Das ist keine Garantie für fehlerfreies Spiel.</p>}</div>
        <div className="mistake-list">{run.mistakes.map(event => {
          const best = at(event.ply, 'best'), played = at(event.ply, 'played');
          return <article key={event.id} className="mistake"><div><strong>Halbzug {event.ply}</strong><span>{event.category === 'allows_mate' ? 'Matt zugelassen' : event.category === 'loses_forced_mate' ? 'Erzwungenes Matt aufgegeben' : `${(event.loss_cp! / 100).toLocaleString('de-DE', { minimumFractionDigits: 2 })} Bauern Bewertungsverlust`}</span><small>{event.priority === 'high' ? 'Hohe Trainingspriorität' : 'Trainingskandidat'} · mit höherem Budget bestätigt</small></div><div className="mistake-actions"><button className="text-button" onClick={() => onJump(event.ply - 1)}>Ausgangsstellung</button>{best && best.pv.length > 0 && <button className="secondary" onClick={() => preview(best, 'Bessere geprüfte Fortsetzung')}>Bessere Fortsetzung</button>}{played && played.pv.length > 0 && <button className="text-button" onClick={() => preview(played, 'Gespielter Zug und geprüfte Antwort')}>Gespielten Zug prüfen</button>}</div></article>;
        })}</div>
        {run.decisions.some(row => row.own_move && row.state === 'uncertain') && <details className="uncertain-decisions"><summary>Unsichere Trainingsbewertungen anzeigen</summary>{run.decisions.filter(row => row.own_move && row.state === 'uncertain').map(row => <button key={row.ply} onClick={() => onJump(row.ply - 1)}>Halbzug {row.ply}: {reasons[row.reason] || 'Nicht ausreichend bestätigt'}</button>)}</details>}
      </details></>}
      <details className="analysis-metadata"><summary>{current.engine?.name || current.expected_engine} · Policy {current.policy_version} · Analysedetails</summary><p>Durchlauf: {current.policy.scan_nodes.toLocaleString('de-DE')} Knoten je Suche. Bestätigung: {current.policy.confirm_nodes.toLocaleString('de-DE')} Knoten je Suche. Vergleich aus derselben Ausgangsstellung mit gleichem Budget.</p><p>CPU: {current.cpu_seconds.toFixed(2)} s · Laufzeit: {current.wall_seconds.toFixed(2)} s</p>{current.engine && <><p>NNUE: {Object.keys(current.engine.networks).join(', ')}</p><p className="engine-hash">Engine-SHA256: {current.engine.binary_sha256}</p></>}</details>
    </>}
  </section>;
}
