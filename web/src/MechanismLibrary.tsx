import { useEffect, useState, type ComponentType } from 'react';
import { api } from './api';
import './mechanisms.css';

type Relationship = 'characteristic' | 'regularly_occurring' | 'situational' | 'not_characteristic' | 'insufficiently_investigated';
type Assignment = {
  variant_id: string;
  relationship: Relationship;
  reference_position_ids: string[];
  passage_ids: string[];
  limitation: string;
};
type Profile = {
  id: string;
  name: string;
  description: string;
  strategic_goal: string;
  executing_side: 'white' | 'black' | 'both';
  typical_direction: string;
  relevant_pawn_structure: string;
  attack_target: string;
  application_prerequisites: string[];
  supporting_pieces: string[];
  typical_sequences_and_maneuvers: string[];
  opponent_counterplay: string[];
  risks: string[];
  alternative_plans: string[];
  transfer_limits: string[];
  passage_ids: string[];
  reference_ids: string[];
  comparison_ids: string[];
  model_game_ids: string[];
  supported_variants: number;
  editorial_gaps: string[];
  coverage: Assignment[];
};
type Citation = {
  work: { title: string; authors: string[]; edition: string | null };
  file: { id: string };
  pdf_pages: number[];
  book_pages: string | null;
  anchor: string | null;
};
type Library = {
  version: { version: string; status: string };
  profiles: Profile[];
  variants: Record<string, { name: string }>;
  references: Record<string, { title: string; variant_id: string; fen: string; side_to_move: string; description: string; passage_ids: string[] }>;
  comparisons: Record<string, { references: string[]; same_position: boolean; conclusion: string }>;
  model_games: Record<string, { white: string; black: string; event: string; year: number | null; complete: boolean; passage_ids: string[] }>;
  citations: Record<string, Citation>;
};
type Board = ComponentType<{ fen: string; flipped: boolean }>;

const relationships: Record<Relationship, string> = {
  characteristic: 'Charakteristisch',
  regularly_occurring: 'Regelmäßig vorkommend',
  situational: 'Situationsabhängig',
  not_characteristic: 'Gegenbeispiel',
  insufficiently_investigated: 'Unzureichend untersucht',
};
const supported = (relationship: Relationship) =>
  relationship === 'characteristic' || relationship === 'regularly_occurring' || relationship === 'situational';
const sides = { white: 'Weiß', black: 'Schwarz', both: 'Beide Farben' };

function PassageList({ ids, citations }: { ids: string[]; citations: Library['citations'] }) {
  if (!ids.length) return null;
  return <ul className="mechanism-passages">
    {ids.map(id => {
      const { work, file, pdf_pages, book_pages, anchor } = citations[id];
      return <li key={id}>
        {[work.authors.join(', '), work.title, work.edition].filter(Boolean).join(' · ')}
        {' · '}{[book_pages && `S. ${book_pages}`, pdf_pages.length && `PDF-S. ${pdf_pages.join(', ')}`, anchor, file.id].filter(Boolean).join(' · ')}
      </li>;
    })}
  </ul>;
}

const profileSections: [keyof Pick<Profile,
  'application_prerequisites' | 'supporting_pieces' | 'typical_sequences_and_maneuvers' |
  'opponent_counterplay' | 'risks' | 'alternative_plans' | 'transfer_limits'>, string][] = [
  ['application_prerequisites', 'Voraussetzungen'],
  ['supporting_pieces', 'Unterstützende Figuren'],
  ['typical_sequences_and_maneuvers', 'Typische Umsetzung'],
  ['opponent_counterplay', 'Gegenspiel'],
  ['risks', 'Risiken'],
  ['alternative_plans', 'Alternative Pläne'],
  ['transfer_limits', 'Grenzen der Übertragung'],
];

function MechanismProfile({ profile, library, variant, showOpen, Board }: {
  profile: Profile;
  library: Library;
  variant: string;
  showOpen: boolean;
  Board: Board;
}) {
  const [referenceId, setReferenceId] = useState('');
  const assignments = profile.coverage.filter(row => (!variant || row.variant_id === variant)
    && (showOpen || supported(row.relationship)));
  const referenceIds = profile.reference_ids.filter(id => !variant || library.references[id].variant_id === variant);
  const selectedReference = referenceIds.includes(referenceId) ? referenceId : referenceIds[0];
  const reference = selectedReference ? library.references[selectedReference] : null;
  return <article className="mechanism-profile">
    <h3>{profile.id} · {profile.name}</h3>
    <p>{profile.description}</p>
    {profile.editorial_gaps.length > 0 && <p role="status">{profile.editorial_gaps.join(' ')}</p>}
    <dl className="mechanism-basics">
      <div><dt>Ziel</dt><dd>{profile.strategic_goal}</dd></div>
      <div><dt>Ausführende Seite</dt><dd>{sides[profile.executing_side]}</dd></div>
      <div><dt>Spielrichtung</dt><dd>{profile.typical_direction}</dd></div>
      <div><dt>Angriffsziel</dt><dd>{profile.attack_target}</dd></div>
      <div><dt>Bauernstruktur</dt><dd>{profile.relevant_pawn_structure}</dd></div>
    </dl>
    <div className="mechanism-profile-grid">
      {profileSections.map(([field, label]) => profile[field].length > 0 && <section key={field}>
        <h4>{label}</h4>
        <ul>{profile[field].map((item, index) => <li key={index}>{item}</li>)}</ul>
      </section>)}
    </div>
    <h4>Variantenabdeckung</h4>
    <p>{profile.supported_variants} Varianten mit belegter Anwendung.</p>
    {assignments.length > 0 ? <ul className="mechanism-assignments">
      {assignments.map(row => <li key={row.variant_id}>
        <strong>{library.variants[row.variant_id].name}</strong> · {relationships[row.relationship]}
        <p>{row.limitation}</p>
        <div className="mechanism-reference-links">
          {row.reference_position_ids.map(id => <button key={id} type="button" className="text-button"
            aria-pressed={id === selectedReference} onClick={() => setReferenceId(id)}>{id} am Brett</button>)}
        </div>
        <PassageList ids={row.passage_ids} citations={library.citations} />
      </li>)}
    </ul> : <p>Für die gewählte Variante liegt keine Bewertung in dieser Auswahl vor.</p>}
    {reference && <section className="mechanism-reference">
      <div>
        <label>Referenzstellung
          <select aria-label="Referenzstellung" value={selectedReference} onChange={event => setReferenceId(event.target.value)}>
            {referenceIds.map(id => <option key={id} value={id}>{id} · {library.references[id].title}</option>)}
          </select>
        </label>
        <p><strong>{library.variants[reference.variant_id].name}</strong> · {reference.side_to_move === 'white' ? 'Weiß' : 'Schwarz'} am Zug</p>
        <p>{reference.description}</p>
        <PassageList ids={reference.passage_ids} citations={library.citations} />
      </div>
      <Board fen={reference.fen} flipped={false} />
    </section>}
    {profile.comparison_ids.length > 0 && <section>
      <h4>Stellungsvergleiche</h4>
      <ul>{profile.comparison_ids.map(id => {
        const comparison = library.comparisons[id];
        return <li key={id}><strong>{comparison.references.join(' / ')}</strong> · {comparison.same_position ? 'Zugumstellung' : 'Unterschiedliche Stellungen'}<p>{comparison.conclusion}</p></li>;
      })}</ul>
    </section>}
    {profile.model_game_ids.length > 0 && <section>
      <h4>Verknüpfte Modellpartien</h4>
      <ul>{profile.model_game_ids.map(id => {
        const game = library.model_games[id];
        return <li key={id}>{game.white} – {game.black} · {game.event} {game.year}{!game.complete && ' · Ausschnitt'}</li>;
      })}</ul>
    </section>}
    <h4>Quellen zum Mechanismus</h4>
    <PassageList ids={profile.passage_ids} citations={library.citations} />
  </article>;
}

export function MechanismLibrary({ versionId, Board }: { versionId: string; Board: Board }) {
  const [library, setLibrary] = useState<Library | null>(null);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [variant, setVariant] = useState('');
  const [showOpen, setShowOpen] = useState(false);
  const [selectedId, setSelectedId] = useState('');
  useEffect(() => {
    let active = true;
    api<Library>(`/admin/opening-module-imports/${encodeURIComponent(versionId)}/mechanisms`)
      .then(data => { if (active) setLibrary(data); })
      .catch(error => { if (active) setError(error.message); });
    return () => { active = false; };
  }, [versionId]);

  if (error) return <p role="alert" className="error">{error}</p>;
  if (!library) return <p role="status">Mechanismenbibliothek wird geladen …</p>;
  const term = search.trim().toLocaleLowerCase('de');
  const results = library.profiles.filter(profile =>
    (!variant || profile.coverage.some(row => row.variant_id === variant && (showOpen || supported(row.relationship)))) &&
    [profile.id, profile.name, profile.description].some(text => text.toLocaleLowerCase('de').includes(term)));
  const profile = results.find(item => item.id === selectedId) ?? results[0];
  return <section className="mechanism-library" aria-label="Mechanismenbibliothek">
    <p>{library.version.status === 'withdrawn' ? 'Zurückgezogener Redaktionsstand' : 'Redaktioneller Stand'} · Version {library.version.version}</p>
    <div className="mechanism-filters">
      <label>Mechanismus suchen
        <input type="search" value={search} onChange={event => setSearch(event.target.value)} />
      </label>
      <label>Variante
        <select aria-label="Variante" value={variant} onChange={event => setVariant(event.target.value)}>
          <option value="">Alle Varianten</option>
          {Object.entries(library.variants).sort(([, first], [, second]) => first.name.localeCompare(second.name, 'de')).map(([id, row]) =>
            <option key={id} value={id}>{row.name}</option>)}
        </select>
      </label>
    </div>
    <label className="mechanism-checkbox">
      <input type="checkbox" checked={showOpen} onChange={event => setShowOpen(event.target.checked)} />
      Offene Zuordnungen und Gegenbeispiele anzeigen
    </label>
    <p role="status">{results.length} {results.length === 1 ? 'Mechanismus' : 'Mechanismen'}</p>
    {profile ? <>
      <label>Mechanismus
        <select aria-label="Mechanismus" value={profile.id} onChange={event => setSelectedId(event.target.value)}>
          {results.map(item => <option key={item.id} value={item.id}>{item.id} · {item.name}</option>)}
        </select>
      </label>
      <MechanismProfile key={profile.id} profile={profile} library={library} variant={variant} showOpen={showOpen} Board={Board} />
    </> : <p>Für diesen Filter sind keine Mechanismen vorhanden.</p>}
  </section>;
}
