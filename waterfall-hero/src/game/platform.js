/* The only place that knows the machine the game runs on. For a real app only this file is written anew; main.js calls nothing else of the browser for these things.
   Built into level-two.html and people.html only: the four older pages keep their own lines (the [two] marks in main.js).
     options            how the game starts, an object and never a browser address: { at: x or [x, y], demo: true or the name of a part, mute: true }. Whoever shows the page sets window.gameStart before it runs
     save(key, text)  load(key)      a short text that outlives the page as long as the machine allows it; load gives null when there is nothing
     startSound()       an AudioContext that plays although the phone is switched to silent, or null. Only from inside a touch or a key
     touch()            is this a machine for fingers?          sharp()   pixels of the screen for one pixel of the page
     safeEdges(el)      { t, r, b, l }: how much of each side notch, corners and bars take
     fullScreen(on)     asks for the whole screen; gives false where that cannot be had (iPhone)
     onSleep(sleep, wake, leave)    put away or locked; back again; another window has the keys
     onShape(el, turned, changed)   the window got another size or was turned
     pads()             the game pads that are plugged in */
const platform = (() => {
  const keep = {}, NAME = 'thief-of-the-city-', store = () => { try { return window.sessionStorage; } catch (e) { return null; } };
  return {
    options: Object.assign({}, typeof window !== 'undefined' && window.gameStart || {}),
    save(k, v) { keep[k] = String(v); try { store().setItem(NAME + k, v); } catch (e) { /* kept in memory only */ } },
    load(k) { try { const v = store().getItem(NAME + k); if (v !== null) return v; } catch (e) { /* no storage here */ } return k in keep ? keep[k] : null; },
    startSound() { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; if (navigator.audioSession) try { navigator.audioSession.type = 'playback'; } catch (e) { /* older system */ } return new C(); },
    touch: () => matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window,
    sharp: () => window.devicePixelRatio || 1,
    safeEdges(el) { const c = getComputedStyle(el), n = v => parseFloat(v) || 0; return { t: n(c.paddingTop), r: n(c.paddingRight), b: n(c.paddingBottom), l: n(c.paddingLeft) }; },
    fullScreen(on) { const d = document, e = d.documentElement; try { if (on === false) { if (d.exitFullscreen) d.exitFullscreen(); return true; } if (!e.requestFullscreen) return false; e.requestFullscreen().catch(() => {}); return true; } catch (x) { return false; } },
    onSleep(sleep, wake, leave) { document.addEventListener('visibilitychange', () => document.hidden ? sleep() : wake()); addEventListener('pagehide', sleep); addEventListener('blur', leave); },
    onShape(el, turned, changed) { addEventListener('resize', turned); addEventListener('orientationchange', turned); if (window.ResizeObserver) new ResizeObserver(changed).observe(el); },
    pads: () => navigator.getGamepads ? navigator.getGamepads() : []
  };
})();
if (typeof module !== 'undefined') module.exports = { platform };
