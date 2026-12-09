import { useEffect, useState } from 'react';

export const pieceTravelMs = 280;
const positionHoldMs = 390;

type Playback = { ply: number; target: number | null; moving: boolean };

export function useBoardPlayback(initialPly: number) {
  const [state, setState] = useState<Playback>({ ply: initialPly, target: null, moving: false });
  const { ply, target, moving } = state;
  useEffect(() => {
    if (target === null) return;
    const timer = window.setTimeout(() => {
      const next = moving ? ply + 1 : ply;
      setState({ ply: next, target: next === target ? null : target, moving: !moving });
    }, moving ? pieceTravelMs : positionHoldMs);
    return () => window.clearTimeout(timer);
  }, [ply, target, moving]);

  return {
    ply, moving, playing: target !== null,
    play(from: number, to: number) {
      if (target === null && to > from) setState({ ply: from, target: to, moving: true });
    },
    jump(next: number) { setState({ ply: next, target: null, moving: false }); },
  };
}
