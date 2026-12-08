import { useEffect, useState } from 'react';
import { api } from './api';
import './openings.css';

export type OpeningSelection = { id: string; name: string; color: 'white' | 'black' };
type Row = OpeningSelection & { family: string; family_id: string; eco: string | null; games: number; wins: number; draws: number; losses: number; score: number; small_sample: boolean };
type Summary = { games: number; wins: number; draws: number; losses: number; score: number | null; matched: number; unknown: number; parse_errors: number; pending: number; ambiguous: number; small_sample: boolean };
type Repertoire = { catalog: { title: string; version: string; license: string; entry_count: number; coverage: string }; level: string; summary: Summary; items: Row[] };
const percentage = (value: number | null) => value === null ? '—' : new Intl.NumberFormat('de-DE', { style: 'percent', maximumFractionDigits: 1 }).format(value);
const colorName = (color: string) => color === 'white' ? 'Weiß' : 'Schwarz';

export function Openings({ query, refresh, onSelect, onLessons, onKnowledge }: { onKnowledge?: () => void; onLessons?: () => void; query: string; refresh: number; onSelect: (selection: OpeningSelection) => void }) {
  const [level, setLevel] = useState('family');
  const [focused, setFocused] = useState<OpeningSelection | null>(null);
  const [data, setData] = useState<Repertoire | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  useEffect(() => { setFocused(null); }, [query]);
  useEffect(() => {
    const abort = new AbortController();
    const params = new URLSearchParams(query);
    params.set('level', focused ? 'variation' : level);
    if (focused) { params.set('opening_id', focused.id); params.set('color', focused.color); }
    setLoading(true); setData(null); setError('');
    api<Repertoire>('/openings?' + params, 'GET', undefined, abort.signal).then(setData)
      .catch(error => { if (error.name !== 'AbortError') setError(error.message); })
      .finally(() => { if (!abort.signal.aborted) setLoading(false); });
    return () => abort.abort();
  }, [query, level, focused, refresh]);
  function showGames(row: Row) {
    onSelect({ id: row.id, name: row.id === 'unknown' ? row.name : row.family + (data?.level === 'variation' ? ' · ' + row.name : ''), color: row.color });
  }
  return <section className="openings-section" aria-label="Eröffnungsrepertoire">
    {onKnowledge && <button className="secondary" onClick={onKnowledge}>Eröffnungen lernen →</button>}
    {onLessons && <button className="secondary" onClick={onLessons}>Persönliche Eröffnungslektionen →</button>}
    <div className="section-heading"><div><h2>{focused ? focused.name : 'Dein Eröffnungsrepertoire'}</h2><p className="section-description">{focused ? 'Varianten mit ' + colorName(focused.color) + ' · dieselben Partie- und Datumsfilter' : 'Häufigkeit und Ergebnisse deiner importierten Partien, getrennt nach eigener Farbe.'}</p></div>
      {focused ? <button className="secondary" onClick={() => setFocused(null)}>← Alle Eröffnungen</button> : <div className="level-switch" aria-label="Gruppierung"><button aria-pressed={level === 'family'} onClick={() => setLevel('family')}>Familien</button><button aria-pressed={level === 'variation'} onClick={() => setLevel('variation')}>Varianten</button></div>}
    </div>
    {error && <p className="error" role="alert">{error}</p>}
    {loading ? <p className="empty" role="status">Eröffnungen werden geladen …</p> : data && <>
      <div className="repertoire-summary" aria-label="Repertoirekennzahlen"><div><span>Partien im Filter</span><strong data-testid="repertoire-total">{data.summary.games}</strong><small>{data.summary.wins} Siege · {data.summary.draws} Remis · {data.summary.losses} Niederlagen</small></div><div><span>Score</span><strong data-testid="repertoire-score">{percentage(data.summary.score)}</strong><small>Ein Sieg zählt 1, ein Remis ½ Punkt.</small></div><div><span>Zugeordnet</span><strong>{data.summary.matched}</strong><small>Passende Katalogstellung gefunden</small></div><div><span>Nicht zugeordnet</span><strong>{data.summary.unknown}</strong><small>Im Gesamtumfang mitgezählt</small></div></div>
      {data.summary.small_sample && <p className="sample-note">Kleine Stichprobe: weniger als 20 Partien. Der Score beschreibt diese Partien und ist keine Eröffnungsempfehlung.</p>}
      {(data.summary.parse_errors > 0 || data.summary.pending > 0 || data.summary.ambiguous > 0) && <p className="classification-note">{data.summary.parse_errors > 0 && `${data.summary.parse_errors} Partie(n) mit PGN-Fehler ohne Zuordnung. `}{data.summary.pending > 0 && `${data.summary.pending} Partie(n) warten auf die Eröffnungszuordnung. `}{data.summary.ambiguous > 0 && `${data.summary.ambiguous} Zuordnung(en) mit mehreren gleich tiefen Katalogtreffern; eine feste Auswahlregel verhindert Mehrfachzählung.`}</p>}
      {data.items.length === 0 ? <div className="empty"><span className="empty-icon">♘</span><h2>Keine Partien für diese Filter</h2><p>Importiere abgeschlossene Partien oder erweitere den Zeitraum und die Filter.</p></div> : <>
        {focused && <div className="opening-detail-actions"><p>Jede Partie zählt in genau einer Variante.</p><button className="secondary" onClick={() => onSelect(focused)}>Partien dieser Familie ansehen →</button></div>}
        <div className="opening-table-scroll"><table className="opening-table"><caption className="sr-only">{data.level === 'family' ? 'Eröffnungsfamilien' : 'Eröffnungsvarianten'} mit Ergebnissen aus eigener Sicht</caption><thead><tr><th scope="col">{data.level === 'family' ? 'Eröffnungsfamilie' : 'Variante'}</th><th scope="col">Farbe</th><th scope="col">Partien</th><th scope="col">Siege</th><th scope="col">Remis</th><th scope="col">Niederlagen</th><th scope="col">Score</th><th scope="col"><span className="sr-only">Aktion</span></th></tr></thead><tbody>{data.items.map(row => <tr key={row.id + ':' + row.color}>
          <th scope="row"><strong>{row.name}</strong>{data.level === 'variation' && row.id !== 'unknown' && <small>{row.eco} · {row.family}</small>}{row.small_sample && <span className="sample-badge">Kleine Stichprobe</span>}</th><td><span className={'color-token ' + row.color} aria-hidden="true" />{colorName(row.color)}</td><td>{row.games}</td><td>{row.wins}</td><td>{row.draws}</td><td>{row.losses}</td><td className="score-cell"><strong>{percentage(row.score)}</strong><meter min={0} max={1} value={row.score} aria-label={`Score ${row.name}, ${colorName(row.color)}`} /></td><td><button className="table-action" onClick={() => { if (data.level === 'family' && row.id !== 'unknown') setFocused({ id: row.id, name: row.name, color: row.color }); else showGames(row); }}>{data.level === 'family' && row.id !== 'unknown' ? 'Details →' : 'Partien ansehen →'}</button></td>
        </tr>)}</tbody></table></div>
      </>}
      <div className="catalog-note"><strong>{data.catalog.title} · {data.catalog.version} · {data.catalog.license}</strong><span>{data.catalog.entry_count} Katalogstellungen. {data.catalog.coverage}</span><span>Eine Zuordnung beschreibt die tiefste passende Katalogstellung. Sie bewertet weder Buchabweichungen noch die Qualität deiner Züge.</span></div>
    </>}
  </section>;
}
