import { useEffect, useState } from 'react';
import { api } from './api';
import './strategy-competencies.css';

export type StrategyAssessment = {
  outcome: 'introduced' | 'accepted' | 'rejected' | 'completed';
  level: number;
  independent: boolean;
  prior_exposure: boolean;
  assistance: string[];
  practical: boolean;
  goal_reached: boolean | null;
};
type Evidence = StrategyAssessment & { attempt_id: string; exercise_id: string; prompt: string };
type Skill = {
  id: string; label: string; level: number; level_label: string;
  exercises: number; practical_positions: number; evidence: Evidence[];
};
type Profile = {
  module: { id: string; title: string; version: string };
  preview: boolean; dimensions: Skill[];
};
const assistanceLabels: Record<string, string> = {
  hint: 'Hinweis', threats: 'Bedrohungspfeile', analysis: 'Stockfish-Analyse', legacy: 'bisheriger Übungsmodus',
};

function attemptDescription(assessment: StrategyAssessment) {
  if (assessment.outcome === 'introduced') return 'Konzept kennengelernt';
  if (assessment.outcome === 'rejected') return 'Antwort verfehlt';
  if (assessment.outcome === 'completed') return assessment.goal_reached ? 'Planzug gespielt' : 'Partieausschnitt beendet';
  return assessment.level === 4 ? 'Transferaufgabe gelöst' : 'Richtig gelöst';
}

export function evidenceLabel(assessment: StrategyAssessment) {
  const qualifications = assessment.assistance.map(kind => assistanceLabels[kind] || kind);
  if (assessment.prior_exposure) qualifications.push('bereits geübt');
  if (assessment.independent) qualifications.push('ohne Hilfe');
  return [attemptDescription(assessment), ...qualifications].join(' · ');
}

function SkillCard({ skill }: { skill: Skill }) {
  return <article className="competency-skill">
    <h4>{skill.label}</h4>
    <div className="competency-level">
      <span>{skill.level_label}</span><strong aria-label={`Stufe ${skill.level} von 5`}>{skill.level}/5</strong>
    </div>
    <meter min={0} max={5} value={skill.level} aria-label={skill.label} />
    {skill.evidence.length > 0 && <details>
      <summary>{skill.exercises ? `${skill.exercises} ${skill.exercises === 1 ? 'Aufgabe' : 'Aufgaben'} bearbeitet` : 'Lernnachweis ansehen'}</summary>
      {skill.level === 5 && <p>{skill.practical_positions} verschiedene Startstellungen gegen Stockfish</p>}
      <ul>{skill.evidence.map(item => <li key={item.attempt_id}>
        <strong>{item.prompt}</strong>
        <span>{evidenceLabel(item)}</span>
      </li>)}</ul>
    </details>}
  </article>;
}

export function StrategyCompetencies({ endpoint, revision = 0 }: { endpoint?: string; revision?: number }) {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    const abort = new AbortController();
    const request = endpoint
      ? api<Profile>(endpoint, 'GET', undefined, abort.signal).then(data => [data])
      : api<{ items: Profile[] }>('/strategy-competencies', 'GET', undefined, abort.signal).then(data => data.items);
    void request.then(data => { setProfiles(data); setError(''); })
      .catch(e => { if (!abort.signal.aborted) setError(e.message); })
      .finally(() => { if (!abort.signal.aborted) setLoading(false); });
    return () => abort.abort();
  }, [endpoint, revision]);

  if (error) return <p className="error" role="alert">Das Kompetenzprofil konnte nicht geladen werden. {error}</p>;
  if (loading) return endpoint ? <p role="status">Kompetenzprofil wird geladen …</p> : null;
  if (!profiles.length) return null;
  return <section className="competency-panel" aria-label="Strategisches Kompetenzprofil">
    <h2>Strategisches Kompetenzprofil</h2>
    {profiles.map(({ module, preview, dimensions }) => {
      const query = new URLSearchParams({strategy: module.id, ...(preview ? {preview: '1'} : {})});
      return <div className="competency-version" key={module.id + '-' + preview}>
        <div className="competency-heading">
          <div>
            <h3>{module.title.split(':')[0]}</h3>
            <p>Version {module.version}{preview && ' · Redaktionelle Vorschau'}</p>
          </div>
          {!endpoint && <a className="secondary" href={'#wissen?' + query}>Strategische Übungen öffnen</a>}
        </div>
        <div className="competency-grid">{dimensions.map(skill => <SkillCard key={skill.id} skill={skill} />)}</div>
      </div>;
    })}
  </section>;
}
