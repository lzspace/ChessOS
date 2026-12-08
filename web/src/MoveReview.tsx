export type MoveClassification = {
  ply: number; status: 'pending' | 'provisional' | 'confirmed' | 'uncertain';
  base_class: string | null; display_class: string | null;
  expected_best?: number | null; expected_played?: number | null; expected_loss_raw?: number | null; expected_loss?: number | null;
  cp_loss?: number | null; best_move_uci?: string | null; reason_codes: string[];
  classification_policy_version?: string;
  features: { forced?: boolean; book?: boolean; great?: boolean; missed_chance?: boolean | null; allows_mate?: boolean; missed_mate?: boolean; brilliant?: boolean | null };
  comparisons?: { best_phase?: string; played_phase?: string };
};
export const moveLabels: Record<string, string> = { best: 'Bester Zug', excellent: 'Ausgezeichneter Zug', good: 'Guter Zug', inaccuracy: 'Ungenauigkeit', mistake: 'Fehler', blunder: 'Grober Fehler', great: 'Großartiger Zug', book: 'Buchzug' };
const symbols: Record<string, string> = { best: '★', excellent: '✓+', good: '✓', inaccuracy: '?!', mistake: '?', blunder: '??', great: '!', book: 'B' };
const statusNames = { pending: 'Noch nicht bewertet', provisional: 'Vorläufig', confirmed: 'Bestätigt', uncertain: 'Unsicher' };
const reasonLabels: Record<string, string> = {
  missing_wdl: 'Die Engine liefert noch keine gültigen WDL-Werte.', incomplete_or_bound: 'Die Suche ist unvollständig oder liefert nur eine Bewertungsgrenze.',
  contradictory_searches: 'Die Suchergebnisse widersprechen sich.', classification_not_stable: 'Klasse oder Erwartungsverlust bleiben bei höherem Budget nicht stabil.',
  mate_not_stable: 'Mattstatus oder Mattdistanz ändern sich bei der Vertiefung.', best_move_not_stable: 'Der Bestzug ist noch nicht ausreichend bestätigt.',
  contradictory_mate_searches: 'Die Mattbewertungen desselben Zuges widersprechen sich.', not_classified: 'Für diesen Zug liegt noch keine Zugklassifikation vor.',
};
export function classificationName(value: MoveClassification | undefined) {
  if (!value || value.status === 'pending') return statusNames.pending;
  if (value.status === 'uncertain') return 'Bewertung unsicher';
  const label = moveLabels[value.display_class || value.base_class || ''] || statusNames.pending;
  return value.status === 'provisional' ? `${label} · vorläufig` : label;
}
export function MoveBadge({ value }: { value?: MoveClassification }) {
  const definitive = value?.status === 'confirmed';
  const kind = definitive ? value.display_class || value.base_class || 'pending' : value?.status || 'pending';
  return <span className={'move-badge grade-' + kind} title={classificationName(value)} aria-label={classificationName(value)}>{definitive ? symbols[kind] || '·' : kind === 'provisional' ? '~' : kind === 'uncertain' ? '…' : '·'}</span>;
}
const decimal = (value: number) => value.toLocaleString('de-DE', { minimumFractionDigits: 3, maximumFractionDigits: 4 });

export function MoveReview({ value, san, actor, variation, onBest }: { value?: MoveClassification; san: string | null; actor: string; variation: boolean; onBest?: () => void }) {
  if (!san) return <section className="move-review initial-review" aria-label="Zugbewertung"><strong>Anfangsstellung</strong><span>Gehe einen Halbzug weiter, um die Bewertung des gespielten Zuges zu sehen.</span></section>;
  const kind = value?.status === 'confirmed' ? value.display_class || value.base_class : value?.status || 'pending';
  return <section className={'move-review grade-card-' + kind} aria-label="Zugbewertung" aria-live="polite"><div className="move-review-heading"><MoveBadge value={value} /><div><small>{variation ? 'Originalzug an dieser Stellung' : 'Zuletzt gespielter Zug'} · {actor}</small><strong>{san}: {classificationName(value)}</strong></div><span className="review-status">{statusNames[value?.status || 'pending']}</span></div>
    {value?.base_class && value.status === 'confirmed' && value.display_class !== value.base_class && <p>Basisklasse: {moveLabels[value.base_class]}.</p>}
    {value?.expected_best != null && value.expected_played != null && <p className="expected-points">Enginebasierter Erwartungswert aus Sicht von {actor}: <strong>{decimal(value.expected_best)} → {decimal(value.expected_played)}</strong>{value.expected_loss != null && <> · Verlust <strong>{decimal(value.expected_loss)}</strong></>}</p>}
    {value?.status === 'confirmed' && value.base_class === 'best' && <p>Der Zug entspricht dem bestätigten Spitzenzug oder einer bestätigten gleichwertigen Alternative.</p>}
    {value?.features.great && value.status === 'confirmed' && <p>Die beste Alternative ohne diesen Zug liegt bei zwei vergleichbaren Suchbudgets mindestens 0,15 Erwartungspunkte zurück.</p>}
    <div className="review-features">{value?.features.book && <span>Im Eröffnungskatalog belegt</span>}{value?.features.forced && <span>Einziger legaler Zug</span>}{value?.features.missed_chance && <span>Verpasste Chance</span>}{value?.features.allows_mate && <span>Matt zugelassen</span>}{value?.features.missed_mate && <span>Erzwungenes Matt aufgegeben</span>}</div>
    {value && ['pending', 'uncertain'].includes(value.status) && <p>{value.reason_codes.map(reason => reasonLabels[reason]).filter(Boolean).join(' ') || 'Die Bewertung ist noch nicht ausreichend bestätigt.'}</p>}
    {value?.status === 'provisional' && <p>Erste Einschätzung. Die Prüfung mit höherem Budget steht noch aus.</p>}
    {value?.expected_loss_raw != null && value.expected_loss_raw < 0 && <small>Rohe Suchdifferenz: {decimal(value.expected_loss_raw)}. Kleine negative Differenzen werden protokolliert.</small>}
    {onBest && <button className="text-button" onClick={onBest}>Beste geprüfte Fortsetzung ansehen →</button>}
    {value?.expected_best != null && <small className="expected-explainer">Erwartete Punkte sind keine persönliche Gewinnwahrscheinlichkeit. Sieg = 1, Remis = 0,5, Niederlage = 0.</small>}
  </section>;
}
