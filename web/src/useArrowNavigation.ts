import { useEffect } from 'react';
export function useArrowNavigation(enabled: boolean, previous: () => void, next: () => void) {
  useEffect(() => {
    if (!enabled) return;
    function key(event: KeyboardEvent) {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
          (event.target instanceof Element && event.target.closest('input,textarea,select,[contenteditable=true]'))) return;
      if (event.key === 'ArrowLeft') { event.preventDefault(); previous(); }
      if (event.key === 'ArrowRight') { event.preventDefault(); next(); }
    }
    window.addEventListener('keydown', key);
    return () => window.removeEventListener('keydown', key);
  }, [enabled, previous, next]);
}
