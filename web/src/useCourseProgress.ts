import { useEffect, useRef, useState } from 'react';

type Session = { lastActive: number; seconds: number; answers: Record<string, boolean>; rating?: number };
type Progress = { cursor?: string; positions: Record<string, number>; started: string[]; completed: string[]; sessions: Session[]; feedback: boolean };
const empty = (): Progress => ({ positions: {}, started: [], completed: [], sessions: [], feedback: false });
const sessionGap = 30 * 60 * 1000;

function read(key?: string): Progress {
  if (!key) return empty();
  try {
    const saved = JSON.parse(localStorage.getItem(key) || 'null') as Progress | null;
    return saved && Array.isArray(saved.started) && Array.isArray(saved.completed) && Array.isArray(saved.sessions)
      ? { ...empty(), ...saved } : empty();
  } catch { return empty(); }
}

function updateSession(progress: Progress, change: (session: Session) => Session): Progress {
  const now = Date.now();
  const latest = progress.sessions.at(-1);
  const recent = latest && now - latest.lastActive < sessionGap;
  const session: Session = recent ? latest : { lastActive: now, seconds: 0, answers: {} };
  const sessions = [...(recent ? progress.sessions.slice(0, -1) : progress.sessions), { ...change(session), lastActive: now }];
  return { ...progress, sessions };
}

export function useCourseProgress(key: string | undefined, active: boolean) {
  const [state, setState] = useState(() => read(key));
  const current = useRef(state);
  function update(change: (data: Progress) => Progress) {
    const next = change(current.current);
    current.current = next;
    if (key) {
      try { localStorage.setItem(key, JSON.stringify(next)); } catch { /* Continue in memory. */ }
    }
    setState(next);
  }

  useEffect(() => {
    if (!active || !key) return;
    let lastInput = Date.now(), previous = lastInput;
    let visible = !document.hidden;
    function tick() {
      const now = Date.now();
      const seconds = visible ? Math.max(0, Math.min(now, lastInput + 90_000) - previous) / 1000 : 0;
      previous = now;
      if (seconds > 0) update(progress => updateSession(progress, session => ({ ...session, seconds: session.seconds + seconds })));
    }
    function visibility() { tick(); visible = !document.hidden; }
    function input() { tick(); lastInput = Date.now(); }
    const interval = window.setInterval(tick, 15_000);
    document.addEventListener('visibilitychange', visibility);
    window.addEventListener('pointerdown', input);
    window.addEventListener('keydown', input);
    window.addEventListener('pagehide', tick);
    return () => {
      tick(); window.clearInterval(interval);
      document.removeEventListener('visibilitychange', visibility);
      window.removeEventListener('pointerdown', input);
      window.removeEventListener('keydown', input);
      window.removeEventListener('pagehide', tick);
    };
  }, [active, key]);

  return {
    state,
    start(id: string) {
      update(data => updateSession({ ...data, cursor: id, started: [...new Set([...data.started, id])] }, session => session));
    },
    complete(id: string) {
      update(data => ({ ...data, completed: [...new Set([...data.completed, id])] }));
    },
    position(id: string, ply: number) { update(data => ({ ...data, positions: { ...data.positions, [id]: ply } })); },
    answer(taskId: string, correct: boolean) {
      update(data => updateSession(data, session => taskId in session.answers ? session :
        ({ ...session, answers: { ...session.answers, [taskId]: correct } })));
    },
    rate(rating: number) { update(data => updateSession(data, session => ({ ...session, rating }))); },
    setFeedback(value: boolean) { update(data => ({ ...data, feedback: value })); },
  };
}

export function useCourseFeedback(enabled: boolean) {
  const audio = useRef<AudioContext | null>(null);
  useEffect(() => () => { void audio.current?.close().catch(() => {}); audio.current = null; }, []);
  function prime() {
    if (typeof AudioContext === 'undefined') return;
    try { audio.current ??= new AudioContext(); void audio.current.resume().catch(() => {}); }
    catch { /* Audio availability varies by device. */ }
  }
  function play(correct: boolean) {
    if (!enabled) return;
    if (typeof navigator.vibrate === 'function') navigator.vibrate(correct ? 16 : 25);
    const ctx = audio.current;
    if (ctx?.state !== 'running') return;
    const tone = ctx.createOscillator(), envelope = ctx.createGain();
    tone.connect(envelope); envelope.connect(ctx.destination);
    const now = ctx.currentTime;
    tone.frequency.setValueAtTime(correct ? 520 : 330, now);
    tone.frequency.setValueAtTime(correct ? 660 : 294, now + 0.06);
    envelope.gain.setValueAtTime(0.06, now);
    envelope.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
    tone.start(now); tone.stop(now + 0.18);
  }
  return { prime, play };
}
