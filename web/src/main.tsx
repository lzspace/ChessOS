import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { api } from './api';
import { Openings, type OpeningSelection } from './Openings';
import { Analysis, analysisLabel, type AnalysisSummary, type Variation } from './Analysis';
import './style.css';

type User = { id: string; username: string };
type Job = { id: string; state: string; processed: number; imported: number; parse_errors: number; message: string | null; error_code: string | null; available_at: number };
type Profile = { id: string; username: string; last_sync_at: number | null; latest_job: Job | null };
type OpeningMatch = { status: string; id: string; family: string; name: string; eco: string | null; matched_ply: number | null; catalog_version: string };
type Game = { id: string; profile_id: string; white: string; black: string; color: 'white' | 'black'; result: string; ended_at: number; time_class: string; time_control: string; rating: number | null; parse_status: string; parse_error: string | null; url: string | null; analysis_status: string; opening: OpeningMatch };
type Move = { ply: number; san: string; uci: string; fen_before: string; fen_after: string; clock: number | null };
type Detail = Game & { initial_fen: string | null; moves: Move[]; analysis: AnalysisSummary | null };
type Page = { items: Game[]; next_cursor: string | null };
const active = (job: Job | null) => !!job && ['queued', 'running', 'retry_wait'].includes(job.state);
const day = (date: Date) => date.toISOString().slice(0, 10);
const dateLabel = (timestamp: number) => new Date(timestamp * 1000).toLocaleDateString('de-DE');

function Auth({ onLogin }: { onLogin: (user: User) => void }) {
  const [register, setRegister] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError('');
    const values = new FormData(event.currentTarget);
    try { onLogin(await api<User>('/auth/' + (register ? 'register' : 'login'), 'POST', Object.fromEntries(values))); }
    catch (error) { setError(String((error as Error).message)); }
    finally { setBusy(false); }
  }
  return <main className="auth-layout">
    <div className="auth-story"><a className="brand" href="/">♞ <span>chess<span className="brand-dot">.</span></span></a><p className="eyebrow">DEIN PERSÖNLICHER SCHACHTRAINER</p><h1>Jede Partie<br />ein neuer Blick.</h1><p>Hole deine abgeschlossenen Partien an ein Brett. Gehe Zug für Zug zurück und entdecke deine Entscheidungen neu.</p><div className="auth-pieces" aria-hidden="true">♜ ♞ ♝ ♛ ♚</div><small>Unabhängige Anwendung. Nicht mit Chess.com verbunden.</small></div>
    <section className="auth-card"><p className="eyebrow">DEIN ARBEITSPLATZ</p><h2>{register ? 'Konto erstellen' : 'Willkommen zurück'}</h2><p>Eigenes Konto für diesen Trainer. Dein Chess.com-Profil importierst du anschließend über den öffentlichen Nutzernamen.</p>
      <form onSubmit={submit}><label>Nutzername<input name="username" autoComplete="username" required minLength={3} maxLength={32} pattern="[a-zA-Z0-9_-]+" /></label><label>Passwort<input name="password" type="password" autoComplete={register ? 'new-password' : 'current-password'} required minLength={12} maxLength={128} /></label><small>Mindestens 12 Zeichen. Verwende ein eigenes Passwort für diesen Trainer.</small>{error && <p role="alert" className="error">{error}</p>}<button className="primary" disabled={busy}>{busy ? 'Bitte warten …' : register ? 'Konto erstellen' : 'Anmelden'} <span>→</span></button></form>
      <button className="text-button" onClick={() => { setRegister(!register); setError(''); }}>{register ? 'Bereits registriert? Anmelden' : 'Noch kein Konto? Registrieren'}</button>
    </section>
  </main>;
}

const pieceSymbols: Record<string, string> = { K: '♚', Q: '♛', R: '♜', B: '♝', N: '♞', P: '♟', k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };
const pieceNames: Record<string, string> = { k: 'König', q: 'Dame', r: 'Turm', b: 'Läufer', n: 'Springer', p: 'Bauer' };

function Replay({ game, onStatus }: { game: Detail; onStatus: (status: string) => void }) {
  const [ply, setPly] = useState(0);
  const [flipped, setFlipped] = useState(game.color === 'black');
  const [playing, setPlaying] = useState(false);
  const [branch, setBranch] = useState<Variation | null>(null);
  const selectedMove = useRef<HTMLButtonElement>(null);
  useEffect(() => { selectedMove.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, [ply]);
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => setPly(value => {
      if (value >= game.moves.length) { setPlaying(false); return value; }
      return value + 1;
    }), 900);
    return () => window.clearInterval(timer);
  }, [playing, game.moves.length]);
  const goto = (value: number) => { setPlaying(false); setBranch(null); setPly(Math.max(0, Math.min(game.moves.length, value))); };
  const stepTo = (value: number) => { if (!branch) { goto(value); return; } setPlaying(false); setBranch({ ...branch, index: Math.max(0, Math.min(branch.steps.length, value)) }); };
  if (game.parse_status !== 'ok' || !game.initial_fen) return <section className="empty parse-error"><span className="empty-icon">!</span><h2>Diese Partie braucht einen zweiten Blick</h2><p>{game.parse_error}</p><a className="secondary" href={'/v1/games/' + game.id + '/pgn'}>Original-PGN herunterladen</a></section>;
  const index = branch ? branch.index : ply;
  const count = branch ? branch.steps.length : game.moves.length;
  const rootFen = branch ? branch.rootPly === 0 ? game.initial_fen : game.moves[branch.rootPly - 1].fen_after : null;
  const fen = branch ? branch.index === 0 ? rootFen! : branch.steps[branch.index - 1].fen_after : ply === 0 ? game.initial_fen : game.moves[ply - 1].fen_after;
  const cells: { square: string; piece: string | null; dark: boolean }[] = [];
  fen.split(' ')[0].split('/').forEach((rank, row) => {
    let file = 0;
    for (const token of rank) {
      const count = /\d/.test(token) ? Number(token) : 1;
      for (let i = 0; i < count; i++, file++) cells.push({ square: 'abcdefgh'[file] + (8 - row), piece: /\d/.test(token) ? null : token, dark: (row + file) % 2 === 1 });
    }
  });
  const oriented = flipped ? [...cells].reverse() : cells;
  const last = branch ? branch.index > 0 ? branch.steps[branch.index - 1] : null : ply > 0 ? game.moves[ply - 1] : null;
  const top = flipped ? game.white : game.black;
  const bottom = flipped ? game.black : game.white;
  const startNumber = Number(game.initial_fen.split(' ')[5]);
  const firstBlack = game.initial_fen.split(' ')[1] === 'b';
  return <div className="replay-layout">
    <section className="board-panel" aria-label="Partie nachspielen">
      {branch && <div className="variation-banner"><strong>Enginevariante: {branch.label}</strong><button onClick={() => goto(branch.rootPly)}>Zur Partie zurück</button></div>}
      <div className="player-line"><span className="avatar">{top.slice(0, 1).toUpperCase()}</span><strong>{top}</strong><span>{flipped ? 'Weiß' : 'Schwarz'}</span></div>
      <div className="board" role="img" tabIndex={0} aria-label={`Schachbrett${branch ? ', Variante' : ''}, Halbzug ${branch ? branch.rootPly + index : ply}, ${fen.split(' ')[1] === 'w' ? 'Weiß' : 'Schwarz'} am Zug`} onKeyDown={event => {
        if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) event.preventDefault();
        if (event.key === 'ArrowLeft') stepTo(index - 1); if (event.key === 'ArrowRight') stepTo(index + 1);
        if (event.key === 'Home') stepTo(0); if (event.key === 'End') stepTo(count);
      }}>
        {oriented.map((cell, index) => <div key={cell.square} className={'square ' + (cell.dark ? 'dark' : 'light') + (last && [last.uci.slice(0, 2), last.uci.slice(2, 4)].includes(cell.square) ? ' last-move' : '')}>
          {index % 8 === 0 && <small className="rank">{cell.square[1]}</small>}{index >= 56 && <small className="file">{cell.square[0]}</small>}
          {cell.piece && <span className={'piece ' + (cell.piece === cell.piece.toUpperCase() ? 'white-piece' : 'black-piece')} aria-label={cell.square + ': ' + (cell.piece === cell.piece.toUpperCase() ? 'Weiß ' : 'Schwarz ') + pieceNames[cell.piece.toLowerCase()]}>{pieceSymbols[cell.piece]}</span>}
        </div>)}
      </div>
      <div className="player-line"><span className="avatar own">{bottom.slice(0, 1).toUpperCase()}</span><strong>{bottom}</strong><span>{flipped ? 'Schwarz' : 'Weiß'}</span></div>
      <div className="board-controls"><button aria-label="Zur Anfangsstellung" onClick={() => stepTo(0)} disabled={index === 0}>|‹</button><button aria-label="Vorheriger Halbzug" onClick={() => stepTo(index - 1)} disabled={index === 0}>‹</button><button className="play" disabled={!!branch} aria-label={playing ? 'Wiedergabe pausieren' : 'Automatisch nachspielen'} onClick={() => { if (ply === game.moves.length) setPly(0); setPlaying(!playing); }}>{playing ? 'Ⅱ' : '▶'}</button><button aria-label="Nächster Halbzug" onClick={() => stepTo(index + 1)} disabled={index === count}>›</button><button aria-label="Zur Schlussstellung" onClick={() => stepTo(count)} disabled={index === count}>›|</button><button aria-label="Brett drehen" className="flip" onClick={() => setFlipped(!flipped)}>↻</button></div>
      <div className="board-caption"><span>{branch ? 'Variante' : 'Halbzug'} {index} / {count}</span><span>← → zum Navigieren</span></div>
    </section>
    <aside className="notation-panel"><div className="notation-head"><p className="eyebrow">PARTIENOTATION</p><strong>{game.result}</strong></div><p className="muted">{dateLabel(game.ended_at)} · {game.time_class === 'rapid' ? 'Rapid' : 'Blitz'} · {game.time_control}</p><div className="opening-match"><strong>{game.opening.family}</strong>{game.opening.eco && <span>{game.opening.eco} · {game.opening.name}</span>}{game.opening.matched_ply !== null && <button className="text-button" onClick={() => goto(game.opening.matched_ply!)}>Eröffnungsstellung · Halbzug {game.opening.matched_ply} →</button>}{game.opening.status === 'pending' && <span>Zuordnung wird vorbereitet.</span>}<small>Katalog: {game.opening.catalog_version}</small></div><div className="analysis-note"><span className="status-dot" /> Analyse und Abdeckung unter dem Brett<span>Ungeprüfte Züge bleiben ausdrücklich ungeprüft.</span></div>
      <div className="move-list" aria-label="Zugfolge"><button className={'initial-move ' + (ply === 0 ? 'selected' : '')} onClick={() => goto(0)}>Anfangsstellung</button><div className="moves-grid">{firstBlack && <><span className="move-number">{startNumber}.</span><span /></>}{game.moves.map((move, index) => {
        const absolute = index + (firstBlack ? 1 : 0);
        return <React.Fragment key={move.ply}>{absolute % 2 === 0 && <span className="move-number">{startNumber + Math.floor(absolute / 2)}.</span>}<button ref={ply === move.ply ? selectedMove : undefined} aria-label={`Halbzug ${move.ply}: ${move.san}`} aria-current={ply === move.ply ? 'step' : undefined} className={ply === move.ply ? 'selected' : ''} onClick={() => goto(move.ply)}>{move.san}</button></React.Fragment>;
      })}</div></div><div className="notation-footer"><a href={'/v1/games/' + game.id + '/pgn'}>↓ PGN herunterladen</a>{game.url && <a href={game.url} target="_blank" rel="noreferrer">Auf Chess.com ↗</a>}</div>
    </aside>
    <Analysis gameId={game.id} initialRun={game.analysis} maxPly={game.moves.length} ply={ply} previewing={!!branch} onJump={goto} onLine={line => { setPlaying(false); setPly(line.rootPly); setBranch(line); }} onStatus={onStatus} />
  </div>;
}

function Workspace({ user, onLogout }: { user: User; onLogout: () => void }) {
  const [view, setView] = useState<'games' | 'openings'>(window.location.hash === '#eroeffnungen' ? 'openings' : 'games');
  const [openingFilter, setOpeningFilter] = useState<OpeningSelection | null>(null);
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [profileId, setProfileId] = useState('');
  const [job, setJob] = useState<Job | null>(null);
  const [page, setPage] = useState<Page>({ items: [], next_cursor: null });
  const [gameId, setGameId] = useState('');
  const [detail, setDetail] = useState<Detail | null>(null);
  const analysisChanged = useCallback((id: string, status: string) => {
    setPage(previous => ({ ...previous, items: previous.items.map(game => game.id === id ? { ...game, analysis_status: status } : game) }));
  }, []);
  const [color, setColor] = useState('');
  const [format, setFormat] = useState('');
  const [fromDate, setFromDate] = useState('');
  const [toDate, setToDate] = useState('');
  const [refresh, setRefresh] = useState(0);
  const [loading, setLoading] = useState(false);
  const [loadingGame, setLoadingGame] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [adding, setAdding] = useState(false);
  const [start, setStart] = useState(day(new Date(Date.now() - 90 * 86400000)));
  const [end, setEnd] = useState(day(new Date()));
  const profile = profiles.find(value => value.id === profileId);
  const filterQuery = (includeOpening = true) => '?' + new URLSearchParams({ ...(profileId ? { profile_id: profileId } : {}), ...(color ? { color } : {}), ...(format ? { time_class: format } : {}), ...(fromDate ? { start_date: fromDate } : {}), ...(toDate ? { end_date: toDate } : {}), ...(includeOpening && openingFilter ? { opening_id: openingFilter.id } : {}) });
  function navigate(next: 'games' | 'openings') {
    setOpeningFilter(null); setView(next); window.location.hash = next === 'games' ? 'partien' : 'eroeffnungen';
  }
  useEffect(() => {
    const changed = () => setView(window.location.hash === '#eroeffnungen' ? 'openings' : 'games');
    window.addEventListener('hashchange', changed);
    return () => window.removeEventListener('hashchange', changed);
  }, []);
  useEffect(() => {
    const abort = new AbortController();
    api<Profile[]>('/profiles', 'GET', undefined, abort.signal).then(result => {
      setProfiles(result); setProfileId(old => result.some(item => item.id === old) ? old : result[0]?.id || '');
    }).catch(error => { if (error.name !== 'AbortError') setError(error.message); });
    return () => abort.abort();
  }, [refresh]);
  useEffect(() => { setJob(profile?.latest_job || null); }, [profile]);
  useEffect(() => {
    if (!active(job)) return;
    const abort = new AbortController();
    const timer = window.setInterval(() => {
      api<Job>('/jobs/' + job!.id, 'GET', undefined, abort.signal).then(result => {
        setJob(result);
        if (!active(result)) setRefresh(value => value + 1);
      }).catch(error => { if (error.name !== 'AbortError') setError(error.message); });
    }, 1000);
    return () => { abort.abort(); window.clearInterval(timer); };
  }, [job?.id, job?.state]);
  useEffect(() => {
    const abort = new AbortController(); setLoading(true);
    api<Page>('/games' + filterQuery(), 'GET', undefined, abort.signal).then(result => {
      setPage(result); setGameId(old => result.items.some(item => item.id === old) ? old : result.items[0]?.id || '');
    }).catch(error => { if (error.name !== 'AbortError') setError(error.message); }).finally(() => { if (!abort.signal.aborted) setLoading(false); });
    return () => abort.abort();
  }, [profileId, color, format, fromDate, toDate, openingFilter, refresh]);
  useEffect(() => {
    const abort = new AbortController(); setDetail(null);
    if (gameId) {
      setLoadingGame(true);
      api<Detail>('/games/' + gameId, 'GET', undefined, abort.signal).then(setDetail)
        .catch(error => { if (error.name !== 'AbortError') setError(error.message); })
        .finally(() => { if (!abort.signal.aborted) setLoadingGame(false); });
    } else setLoadingGame(false);
    return () => abort.abort();
  }, [gameId]);
  async function doSync(id = profileId) {
    const result = await api<{ job_id: string }>('/profiles/' + id + '/sync', 'POST', { start_date: start, end_date: end });
    setJob(await api<Job>('/jobs/' + result.job_id));
  }
  async function addProfile(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError('');
    const username = new FormData(event.currentTarget).get('username');
    try {
      const result = await api<{ id: string }>('/profiles', 'POST', { username });
      setProfiles(await api<Profile[]>('/profiles')); setProfileId(result.id); setAdding(false);
      await doSync(result.id);
    } catch (error) { setError((error as Error).message); }
    finally { setBusy(false); }
  }
  async function removeProfile() {
    if (!profile || !window.confirm(`Profil „${profile.username}“ und alle dazu importierten Partien löschen?`)) return;
    setBusy(true); setError('');
    try { await api('/profiles/' + profile.id, 'DELETE'); setJob(null); setRefresh(value => value + 1); }
    catch (error) { setError((error as Error).message); } finally { setBusy(false); }
  }
  return <div className="app-shell"><aside className="sidebar"><a href="/" className="brand">♞ <span>chess<span className="brand-dot">.</span></span></a><p className="sidebar-section">DEIN SCHACH</p><nav className="main-nav" aria-label="Hauptnavigation"><button className={'nav-item ' + (view === 'games' ? 'current' : '')} aria-current={view === 'games' ? 'page' : undefined} onClick={() => navigate('games')}><span>▦</span> Meine Partien <span className="nav-arrow">↗</span></button><button className={'nav-item ' + (view === 'openings' ? 'current' : '')} aria-current={view === 'openings' ? 'page' : undefined} onClick={() => navigate('openings')}><span>♘</span> Eröffnungen <span className="nav-arrow">↗</span></button></nav><div className="sidebar-bottom"><span className="account-avatar">{user.username.slice(0, 1).toUpperCase()}</span><div><strong>{user.username}</strong><small>Persönlicher Arbeitsplatz</small></div><button aria-label="Abmelden" onClick={async () => { try { await api('/auth/logout', 'POST'); onLogout(); } catch (error) { setError((error as Error).message); } }}>↪</button></div></aside>
    <main id={view === 'games' ? 'partien' : 'eroeffnungen'} className="workspace"><header className="page-header"><div><p className="eyebrow">DEINE PARTIEN IM ÜBERBLICK</p><h1>{view === 'games' ? 'Meine Partien' : 'Mein Repertoire'}<span className="heading-dot">.</span></h1><p>{view === 'games' ? 'Zurück ans Brett. Zug für Zug.' : 'Welche Eröffnungen spielst du — und mit welchem Ergebnis?'}</p></div><span className="header-tag">PERSÖNLICHER SCHACHTRAINER</span></header>
      {error && <div role="alert" className="error banner">{error}<button aria-label="Fehlermeldung schließen" onClick={() => setError('')}>×</button></div>}
      <section className="import-panel" aria-label="Profilimport"><div className="import-title"><span className="import-icon">↙</span><div><h2>Partien von Chess.com</h2><p>Öffentlicher Profilimport · kein Chess.com-Passwort erforderlich</p></div>{profiles.length > 0 && <button className="text-button" onClick={() => setAdding(!adding)}>{adding ? 'Schließen' : '+ Profil'}</button>}</div>
        {(!profiles.length || adding) && <form className="profile-form" onSubmit={addProfile}><label>Chess.com-Nutzername<input name="username" placeholder="z. B. dein_nutzername" autoComplete="off" required minLength={2} maxLength={25} /></label><button className="primary" disabled={busy || active(job)}>{busy ? 'Wird vorbereitet …' : 'Profil importieren'} <span>→</span></button></form>}
        <div className="import-options">{profiles.length > 0 && <label>Profil<select aria-label="Importiertes Profil" value={profileId} onChange={event => setProfileId(event.target.value)}>{profiles.map(item => <option key={item.id} value={item.id}>{item.username}</option>)}</select></label>}<label>Von (UTC)<input type="date" aria-label="Import von" value={start} onChange={event => setStart(event.target.value)} /></label><label>Bis (UTC)<input type="date" aria-label="Import bis" value={end} onChange={event => setEnd(event.target.value)} /></label>{profile && <><button className="secondary" disabled={busy || active(job) || !start || !end} onClick={async () => { setBusy(true); setError(''); try { await doSync(); } catch (error) { setError((error as Error).message); } finally { setBusy(false); } }}>↻ {active(job) ? 'Import läuft …' : 'Synchronisieren'}</button><button className="text-button danger" disabled={busy} onClick={removeProfile}>Profil löschen</button></>}</div>
        <div className="import-meta"><span>Die jüngsten 50 verfügbaren Standardpartien · Blitz & Rapid · maximal 366 Tage</span>{profile?.last_sync_at && <span>Letzter erfolgreicher Import: {dateLabel(profile.last_sync_at)}</span>}</div>
        {job && <div role="status" className={'job-status ' + (job.state === 'failed' ? 'job-failed' : '')}><span className={'status-dot ' + (active(job) ? 'pulsing' : '')} /><div><strong>{{ queued: 'Import wartet auf den Worker', running: 'Partien werden importiert', retry_wait: 'Import wird erneut versucht', succeeded: 'Import abgeschlossen', failed: 'Import fehlgeschlagen', cancelled: 'Import abgebrochen' }[job.state] || job.state}</strong><span>{job.message || `${job.processed} Partien bisher geprüft.`}{job.parse_errors > 0 && ` ${job.parse_errors} Partie(n) mit PGN-Fehler; die übrigen Partien sind verfügbar.`}</span></div></div>}
      </section>
      <section className="shared-filters" aria-label="Partiefilter"><div className="filters"><label>Eigene Farbe<select aria-label="Eigene Farbe" value={color} onChange={event => setColor(event.target.value)}><option value="">Alle Farben</option><option value="white">Weiß</option><option value="black">Schwarz</option></select></label><label>Zeitformat<select aria-label="Zeitformat" value={format} onChange={event => setFormat(event.target.value)}><option value="">Alle Zeitformate</option><option value="blitz">Blitz</option><option value="rapid">Rapid</option></select></label><label>Partien von (UTC)<input type="date" aria-label="Partien von" value={fromDate} onChange={event => setFromDate(event.target.value)} /></label><label>Partien bis (UTC)<input type="date" aria-label="Partien bis" value={toDate} onChange={event => setToDate(event.target.value)} /></label><button className="text-button" onClick={() => { setColor(''); setFormat(''); setFromDate(''); setToDate(''); setOpeningFilter(null); }}>Filter zurücksetzen</button></div></section>
      {view === 'openings' ? <Openings query={filterQuery(false)} refresh={refresh} onSelect={selection => { setOpeningFilter(selection); setColor(selection.color); setView('games'); window.location.hash = 'partien'; }} /> : <section className="games-section"><div className="section-heading"><h2>Deine Partien <span>{page.items.length}{page.next_cursor ? '+' : ''}</span></h2>{openingFilter && <button className="opening-filter-chip" onClick={() => setOpeningFilter(null)} aria-label="Eröffnungsfilter entfernen">{openingFilter.name} ×</button>}</div>
        {loading ? <p className="empty">Partien werden geladen …</p> : page.items.length === 0 ? <div className="empty"><span className="empty-icon">♙</span><h2>{profiles.length ? 'Noch keine passenden Partien' : 'Dein Brett wartet auf dich'}</h2><p>{profiles.length ? 'Importiere einen Zeitraum mit abgeschlossenen Blitz- oder Rapidpartien oder passe die Filter an.' : 'Importiere dein öffentliches Chess.com-Profil, um deine Partien hier nachzuspielen.'}</p></div> : <div className="games-workspace"><div className="game-list" aria-label="Partienliste">{page.items.map(game => {
          const ownResult = game.result === '1/2-1/2' ? 'Remis' : (game.result === '1-0') === (game.color === 'white') ? 'Sieg' : 'Niederlage';
          return <button key={game.id} aria-pressed={gameId === game.id} className={'game-row ' + (gameId === game.id ? 'chosen' : '')} onClick={() => setGameId(game.id)}><span className={'result-mark ' + (ownResult === 'Sieg' ? 'win' : ownResult === 'Remis' ? 'draw' : 'loss')}>{ownResult === 'Sieg' ? '+' : ownResult === 'Remis' ? '=' : '−'}</span><span className="game-row-main"><strong>{game.color === 'white' ? game.black : game.white}</strong><small>{dateLabel(game.ended_at)} · {game.time_class === 'rapid' ? 'Rapid' : 'Blitz'} · {game.color === 'white' ? 'Weiß' : 'Schwarz'}</small><small>{game.parse_status === 'error' ? '⚠ PGN-Fehler' : analysisLabel(game.analysis_status)}</small></span><span className="game-result">{ownResult}<small>{game.result}</small></span></button>;
        })}{page.next_cursor && <button className="load-more secondary" disabled={busy} onClick={async () => { setBusy(true); try { const result = await api<Page>('/games' + filterQuery() + '&cursor=' + encodeURIComponent(page.next_cursor!)); setPage(old => ({ items: [...old.items, ...result.items], next_cursor: result.next_cursor })); } catch (error) { setError((error as Error).message); } finally { setBusy(false); } }}>Weitere Partien laden</button>}</div><div className="game-detail">{loadingGame ? <p className="empty">Partie wird geladen …</p> : detail ? <Replay key={detail.id} game={detail} onStatus={status => analysisChanged(detail.id, status)} /> : <p className="empty">Wähle eine Partie aus.</p>}</div></div>}
      </section>}<footer className="page-footer"><span>Deine Partien. Deine Entscheidungen.</span><span>Unabhängig von Chess.com · Öffentliche API-Daten können verzögert sein.</span></footer>
    </main>
  </div>;
}

function App() {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    api<User>('/auth/session').then(setUser).catch(() => setUser(null)).finally(() => setReady(true));
    const expired = () => setUser(null);
    window.addEventListener('session-expired', expired);
    return () => window.removeEventListener('session-expired', expired);
  }, []);
  if (!ready) return <main className="empty">Schachtrainer wird geladen …</main>;
  return user ? <Workspace key={user.id} user={user} onLogout={() => setUser(null)} /> : <Auth onLogin={setUser} />;
}

createRoot(document.getElementById('root')!).render(<App />);
