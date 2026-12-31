import './film.js';
import { END, FPS } from './timeline.js';
// Preview for a person with a graphics card. ?capture leaves everything to the capture script.
if (!location.search.includes('capture')) { let t = +(new URLSearchParams(location.search).get('t') || 0), on = !location.search.includes('t='), last = performance.now(); const show = () => window.renderFilm(t, { width: 540, height: 960, quality: .5 });
  addEventListener('keydown', (e) => { if (e.key === ' ') on = !on; if (e.key === 'ArrowRight') t += e.shiftKey ? 1 : 1 / FPS; if (e.key === 'ArrowLeft') t -= e.shiftKey ? 1 : 1 / FPS; if (!on) show(); }); const tick = (n) => { if (on) { t = (t + Math.min(.1, (n - last) / 1000)) % END; show(); } last = n; requestAnimationFrame(tick); }; show(); requestAnimationFrame(tick); }
