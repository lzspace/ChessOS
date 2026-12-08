import { useEffect, useState } from 'react';
import { api } from './api';
import { Icon } from './Icon';
type Progress = { module: { id: string; title: string; version: string }; percent: number; chapters_completed: number; chapters_total: number; exercises_completed: number; exercises_total: number; session_id: string | null; path_id: string | null; ply: number; basis: string };
export function ContinueLearning() {
  const [items, setItems] = useState<Progress[]>([]), [error, setError] = useState('');
  useEffect(() => { void api<{ items: Progress[] }>('/learning-progress').then(data => setItems(data.items)).catch(e => setError(e.message)); }, []);
  if (error) return <p role="alert" className="error">Lernfortschritt konnte nicht geladen werden: {error}</p>;
  if (!items.length) return null;
  return <section className="continue-learning" aria-label="Weiterlernen"><div className="section-heading"><h2>Hier geht’s weiter</h2><span className="muted">Deine gestarteten Kurse</span></div><div className="continue-grid">{items.map(item => {
    const query = item.session_id ? new URLSearchParams({ session: item.session_id }) : new URLSearchParams({ course: item.module.id, ...(item.path_id ? { path: item.path_id, ply: String(item.ply) } : {}) });
    return <article className="continue-card" key={item.module.id}><span className="eyebrow">IN BEARBEITUNG · VERSION {item.module.version}</span><h3>{item.module.title.split(':')[0]}</h3><div className="continue-count"><span>{item.chapters_completed}/{item.chapters_total} Kapitel · {item.exercises_completed}/{item.exercises_total} Übungen</span><strong>{item.percent} %</strong></div><progress max={100} value={item.percent} aria-label="Bearbeitungsfortschritt" /><p>{item.basis}</p><a className="primary" href={'#wissen?' + query}>Weiterlernen <Icon name="arrow" size={17} /></a></article>;
  })}</div></section>;
}
