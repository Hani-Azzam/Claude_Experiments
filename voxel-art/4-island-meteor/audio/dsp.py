"""Small DSP toolbox for the island film. Everything is generated, nothing is sampled."""
import zlib
import numpy as np
from numba import njit
from scipy import fft as sfft
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import minimum_filter1d

SR = 48000


# ---------------------------------------------------------------- basics
def rng(name):
    """A private random stream per sound, so editing one sound never changes another."""
    return np.random.default_rng(zlib.crc32(name.encode()) + 207)


def S(sec):
    return int(round(sec * SR))


def db(x):
    return 10.0 ** (np.asarray(x) / 20.0)


def tt(n):
    return np.arange(n) / SR


def norm(x, peak=1.0):
    m = np.max(np.abs(x))
    return x * (peak / m) if m > 0 else x


def rmsnorm(x, r=0.1):
    v = np.sqrt(np.mean(x * x))
    return x * (r / v) if v > 0 else x


def env(n, pts, t0=0.0, curve='lin'):
    """Breakpoint envelope. pts = [(sec, value), ...]. curve 'exp' interpolates in log space,
    'cos' eases every segment."""
    t = t0 + tt(n)
    x = np.array([p[0] for p in pts], float)
    y = np.array([p[1] for p in pts], float)
    if curve == 'exp':
        return np.exp(np.interp(t, x, np.log(np.maximum(y, 1e-5))))
    if curve == 'cos':
        i = np.clip(np.searchsorted(x, t, side='right') - 1, 0, len(x) - 2)
        u = np.clip((t - x[i]) / np.maximum(x[i + 1] - x[i], 1e-9), 0, 1)
        u = u * u * (3 - 2 * u)
        return y[i] + (y[i + 1] - y[i]) * u
    return np.interp(t, x, y)


def fades(x, a=0.003, b=0.01):
    x = x.copy()
    n = x.shape[-1]
    na, nb = min(S(a), n), min(S(b), n)
    if na:
        x[..., :na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nb:
        x[..., n - nb:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(nb) + 1) / nb)
    return x


def noise(n, r, alpha=0.0, lo=None, hi=None):
    """Gaussian noise with a 1/f^alpha spectrum and soft band edges, unit rms."""
    m = sfft.next_fast_len(n + 256, real=True)
    X = sfft.rfft(r.standard_normal(m))
    f = sfft.rfftfreq(m, 1 / SR)
    f[0] = f[1]
    H = f ** (-alpha / 2)
    if lo:
        H *= 1 / np.sqrt(1 + (lo / f) ** 6)
    if hi:
        H *= 1 / np.sqrt(1 + (f / hi) ** 6)
    X *= H
    X[0] = 0
    y = sfft.irfft(X, m)[:n]
    return y / np.std(y)


def slow(n, r, rate, lo=0.0, hi=1.0):
    """Smooth random control curve, about `rate` new values per second, inside lo..hi."""
    k = int(n / SR * rate) + 4
    p = r.random(k)
    x = np.arange(n) * rate / SR + r.random()
    i = x.astype(int)
    u = x - i
    u = u * u * (3 - 2 * u)
    return lo + (hi - lo) * (p[i] + (p[i + 1] - p[i]) * u)


def filt(x, kind, fc, order=2):
    return sosfilt(butter(order, fc, kind, fs=SR, output='sos'), x)


# ---------------------------------------------------------------- time-varying filters
@njit(cache=True)
def _svf(x, fc, q, mode):
    y = np.empty_like(x)
    a = b = 0.0
    for i in range(x.size):
        g = np.tan(np.pi * min(fc[i], 21000.0) / 48000.0)
        k = 1.0 / q[i]
        a1 = 1.0 / (1.0 + g * (g + k))
        a2 = g * a1
        a3 = g * a2
        v3 = x[i] - b
        v1 = a1 * a + a2 * v3
        v2 = b + a2 * a + a3 * v3
        a = 2 * v1 - a
        b = 2 * v2 - b
        if mode == 0:
            y[i] = v2
        elif mode == 1:
            y[i] = k * v1
        else:
            y[i] = x[i] - k * v1 - v2
    return y


def svf(x, fc, q=0.7, mode='lp'):
    n = x.shape[-1]
    fc = np.broadcast_to(np.asarray(fc, float), (n,)).copy()
    q = np.broadcast_to(np.asarray(q, float), (n,)).copy()
    m = {'lp': 0, 'bp': 1, 'hp': 2}[mode]
    if x.ndim == 2:
        return np.stack([_svf(c.astype(np.float64), fc, q, m) for c in x])
    return _svf(x.astype(np.float64), fc, q, m)


@njit(cache=True)
def _klatt(x, F, B):
    """Cascade of formant resonators, F and B are (k, n)."""
    y = x.copy()
    T = 1 / 48000.0
    for k in range(F.shape[0]):
        y1 = y2 = 0.0
        for i in range(y.size):
            C = -np.exp(-2 * np.pi * B[k, i] * T)
            b = 2 * np.exp(-np.pi * B[k, i] * T) * np.cos(2 * np.pi * F[k, i] * T)
            v = (1 - b - C) * y[i] + b * y1 + C * y2
            y2 = y1
            y1 = v
            y[i] = v
    return y


# ---------------------------------------------------------------- grains and modes
@njit(cache=True)
def _grain(out, start, f, d, a, namp, ndec, lp, gL, gR, seed, n):
    """One struck object: damped modes plus a short noise contact, low-passed by distance."""
    N = out.shape[1]
    k = f.size
    y1 = np.zeros(k)
    y2 = np.zeros(k)
    c1 = np.empty(k)
    c2 = np.empty(k)
    for j in range(k):
        r = np.exp(-d[j] / 48000.0)
        w = 2 * np.pi * f[j] / 48000.0
        c1[j] = 2 * r * np.cos(w)
        c2[j] = -r * r
        y1[j] = 0.0
        y2[j] = -a[j] * np.sin(w) / r   # so that the first output is 0 and then rises as a sine
    s = np.uint32(seed | 1)
    z = z2 = 0.0
    ne = namp
    nd = np.exp(-ndec / 48000.0)
    att = 0.0
    for i in range(n):
        v = 0.0
        for j in range(k):
            t = c1[j] * y1[j] + c2[j] * y2[j]
            y2[j] = y1[j]
            y1[j] = t
            v += t
        s ^= np.uint32(s << np.uint32(13))
        s ^= np.uint32(s >> np.uint32(17))
        s ^= np.uint32(s << np.uint32(5))
        att += (1 - att) * 0.12
        v += (s / 2147483648.0 - 1.0) * ne * att
        ne *= nd
        z += lp * (v - z)
        z2 += lp * (z - z2)
        p = start + i
        if i > n - 200:
            e = (n - i) / 200.0
        else:
            e = 1.0
        if 0 <= p < N:
            out[0, p] += z2 * gL * e
            out[1, p] += z2 * gR * e


def pan2(p):
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.cos(a) * 1.0, np.sin(a) * 1.0


def struck(out, t, f, t60, a, amp=1.0, pan=0.0, contact=0.4, cdec=900.0, air=16000.0, r=None):
    f = np.asarray(f, float)
    ok = f < 19000
    f = f[ok]
    d = 6.91 / np.asarray(t60, float)[ok]
    gL, gR = pan2(pan)
    n = int(min(6.0, 6.0 / max(min(d.min(), cdec), 0.8)) * SR) + 400
    lp = 1 - np.exp(-2 * np.pi * min(air, 20000) / SR)
    _grain(out, S(t), f, d, np.asarray(a, float)[ok] * amp, contact * amp, cdec, lp,
           gL, gR, int(r.integers(1, 2**31 - 1)), n)


def rock(out, t, size, amp, pan, r, air=14000.0, hard=1.0, dull=1.0):
    """Stone clack. size 0 = pebble tick, 1 = big boulder."""
    f0 = 3100 * (0.055 ** size) * r.uniform(0.8, 1.25)
    k = int(r.integers(7, 12))
    ratio = np.cumprod(np.r_[1.0, r.uniform(1.13, 1.55, k - 1)])
    f = f0 * ratio
    base = (0.028 + 0.17 * size) * r.uniform(0.7, 1.3) / dull
    t60 = base / (1 + 0.55 * np.arange(k)) + 0.006
    soft = 11000 * (0.22 ** size) * hard               # contact time rolls off the highs
    a = r.uniform(0.25, 1.0, k) * np.exp(-(f / soft) ** 1.2) * 0.6
    struck(out, t, f, t60, a, amp, pan, contact=r.uniform(0.35, 0.8),
           cdec=1100 * (0.22 ** size) * r.uniform(0.7, 1.4), air=min(air, soft * 1.6), r=r)


def wood(out, t, f0, amp, pan, r, air=9000.0, ring=1.0):
    """Wooden knock: free-beam partials, short ring."""
    ratio = np.array([1.0, 2.76, 5.40, 8.93]) * r.uniform(0.96, 1.04, 4)
    f = f0 * ratio
    t60 = np.array([0.13, 0.07, 0.04, 0.025]) * ring * (420 / f0) ** 0.35 * r.uniform(0.8, 1.2)
    struck(out, t, f, t60, np.array([1, 0.55, 0.28, 0.13]) * r.uniform(0.7, 1.2, 4), amp, pan,
           contact=0.22, cdec=700, air=air, r=r)


def glass(out, t, f0, amp, pan, r, ring=1.0, air=15000.0):
    """Crystal: stretched partials in close, beating pairs."""
    ratio = np.array([1, 2.32, 4.25, 6.63, 9.38]) * r.uniform(0.985, 1.015, 5)
    f = np.r_[f0 * ratio, f0 * ratio[:3] * r.uniform(1.002, 1.006)]
    t60 = np.r_[np.array([1.1, 0.7, 0.4, 0.22, 0.12]), np.array([0.9, 0.5, 0.3])] * ring * r.uniform(0.7, 1.3)
    a = np.r_[np.array([0.6, 0.45, 0.35, 0.2, 0.1]), np.array([0.35, 0.25, 0.15])]
    struck(out, t, f, t60, a * r.uniform(0.6, 1.1, 8), amp, pan, contact=0.12, cdec=2500, air=air, r=r)


@njit(cache=True)
def _bubbles(out, st, f, d, sig, a, gL, gR):
    N = out.shape[1]
    for j in range(st.size):
        n = int(6.0 / d[j] * 48000)
        ph = 0.0
        for i in range(n):
            p = st[j] + i
            if p >= N:
                break
            t = i / 48000.0
            ph += 2 * np.pi * f[j] * (1 + sig[j] * t) / 48000.0
            v = a[j] * np.exp(-d[j] * t) * np.sin(ph) * min(1.0, i / 30.0)
            if p >= 0:
                out[0, p] += v * gL[j]
                out[1, p] += v * gR[j]


def bubbles(n, r, dens, fmin=350, fmax=4200, tilt=1.0, pan=0.0, spread=0.5):
    """Water as many ringing air bubbles (radius sets pitch and damping). dens: curve, per second."""
    out = np.zeros((2, n))
    c = np.cumsum(np.broadcast_to(dens, (n,))) / SR
    k = int(c[-1])
    st = np.searchsorted(c, np.sort(r.random(k)) * c[-1])
    f = np.exp(r.uniform(np.log(fmin), np.log(fmax), k))
    rad = 3.0 / f
    d = 0.13 / rad + 0.0072 * rad ** -1.5
    a = r.random(k) ** 3 * (fmin / f) ** (tilt * 0.5)
    sig = np.where(r.random(k) < 0.4, r.uniform(0.02, 0.12, k) * d, 0)
    gL, gR = pan2(pan + spread * r.uniform(-1, 1, k))
    _bubbles(out, st, f, d, sig, a, gL, gR)
    return out


# ---------------------------------------------------------------- oscillators, strings
@njit(cache=True)
def _saw(freq, ph):
    y = np.empty_like(freq)
    for i in range(freq.size):
        dt = freq[i] / 48000.0
        ph += dt
        if ph >= 1:
            ph -= 1
        v = 2 * ph - 1
        if ph < dt:
            t = ph / dt
            v -= t + t - t * t - 1
        elif ph > 1 - dt:
            t = (ph - 1) / dt
            v -= t * t + t + t + 1
        y[i] = v
    return y


def pad(freqs, dur, r, cut=900, att=0.8, rel=1.2, det=0.006, voices=3, cutenv=None, vib=0.0, formant=False):
    """Warm ensemble pad: detuned, slowly drifting saws, different players left and right."""
    n = S(dur + rel)
    out = np.zeros((2, n))
    for f in freqs:
        for ch in range(2):
            for _ in range(voices):
                drift = 1 + det * (r.uniform(-1, 1) + 0.5 * slow(n, r, 0.9, -1, 1))
                if vib:
                    drift = drift + vib * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * tt(n) + r.uniform(0, 6)) \
                        * np.minimum(1, tt(n) / 0.7)
                out[ch] += _saw(f * drift, r.random()) * (220 / max(f, 110)) ** 0.35
    out /= max(1, len(freqs)) * voices ** 0.5
    c = cut if cutenv is None else cutenv(n)
    out = svf(svf(out, c, 0.6), c, 0.6)
    if formant:
        o = 0.35 * out
        for fc, q, g in ((620, 5, 1.0), (1080, 7, 0.7), (2700, 9, 0.35)):
            o = o + g * svf(out, fc, q, 'bp')
        out = o
    e = env(n, [(0, 0), (att, 1), (max(dur, att + .01), 0.85), (dur + rel, 0)], curve='cos')
    return out * e


@njit(cache=True)
def _ks(ex, period, g, s, n):
    L = int(period - s)
    fr = period - s - L
    buf = np.zeros(L + 2)
    y = np.empty(n)
    w = 0
    m = L + 2
    p1 = 0.0
    for i in range(n):
        a = buf[(w - L) % m]
        b = buf[(w - L - 1) % m]
        v = (1 - fr) * a + fr * b
        o = g * ((1 - s) * v + s * p1)
        p1 = v
        if i < ex.size:
            o += ex[i]
        buf[w] = o
        w = (w + 1) % m
        y[i] = o
    return y


def pluck(f, dur, r, bright=2600, t60=2.6, soft=0.28):
    """Nylon string (harp or lute like): filtered noise into a tuned lossy loop."""
    n = S(dur)
    P = SR / f
    ex = r.standard_normal(int(P))
    ex = filt(np.r_[ex, np.zeros(200)], 'low', bright, 2)
    pk = int(P * r.uniform(0.17, 0.24))
    ex2 = ex.copy()
    ex2[pk:] -= 0.8 * ex[:-pk]
    ex2 *= 0.5 - 0.5 * np.cos(2 * np.pi * np.minimum(1, np.arange(ex2.size) / 120) / 2)
    y = _ks(ex2 - ex2.mean(), P, 10 ** (-3 * P / SR / t60), soft, n)
    y = y + 0.5 * filt(y, 'band', [180, 420], 1)       # a small wooden body
    return fades(norm(filt(y, 'high', 60, 1)), 0.001, 0.08)


def mallet(f, dur, r, bright=1.0):
    """Between kalimba and marimba: soft thumb noise, warm fundamental, short upper partials."""
    n = S(dur)
    out = np.zeros((1, n + 10))
    o2 = np.zeros((2, n + 10))
    f = f * r.uniform(0.9996, 1.0004)
    fs = np.array([f, f * 1.0021, 2.004 * f, 3.93 * f, 6.2 * f, 9.6 * f])
    t6 = np.array([2.2, 1.7, 0.9, 0.42, 0.2, 0.09]) * (520 / f) ** 0.45
    a = np.array([0.85, 0.16, 0.12 * bright, 0.22 * bright, 0.12 * bright, 0.05 * bright]) * r.uniform(0.85, 1.15, 6)
    struck(o2, 0, fs, t6, a, 1.0, 0.0, contact=0.10, cdec=420, air=5200, r=r)
    return fades(norm(o2[0, :n]), 0.0, 0.1)


# ---------------------------------------------------------------- time warp, reverb, metering
@njit(cache=True)
def _read(x, pos):
    y = np.zeros(pos.size)
    N = x.size
    for i in range(pos.size):
        p = pos[i]
        k = int(p)
        if k < 1 or k > N - 3:
            continue
        u = p - k
        a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]
        y[i] = b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))
    return y


def warp(x, rate):
    """Play x with a varying speed (Doppler and slow motion): pitch follows speed."""
    pos = np.cumsum(rate) - rate[0] + 1
    if x.ndim == 2:
        return np.stack([_read(c, pos) for c in x])
    return _read(x, pos)


BANDS = [(None, 160), (160, 400), (400, 1000), (1000, 2500), (2500, 6000), (6000, None)]


def make_ir(name, t60, build=0.05, early=12, espan=(0.012, 0.11), egain=0.5, slaps=(), length=None):
    """Outdoor or hall response: scattered early reflections, optional far slaps, and a diffuse tail
    whose six bands decay at their own speed. Left and right tails are independent."""
    r = rng('ir' + name)
    L = length or max(t60) * 1.15
    n = S(L)
    t = tt(n)
    ir = np.zeros((2, n))
    for ch in range(2):
        for (lo, hi), T in zip(BANDS, t60):
            b = noise(n, r)
            if lo:
                b = filt(b, 'high', lo, 2)
            if hi:
                b = filt(b, 'low', hi, 2)
            ir[ch] += b * np.exp(-6.91 * t / T)
        ir[ch] *= np.minimum(1, t / build) ** 1.5
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    e = np.zeros((2, n))
    for i in range(early):
        at = espan[0] + (espan[1] - espan[0]) * ((i + r.random()) / early) ** 1.4
        g = 0.8 ** i * r.choice([-1, 1])
        gl, gr = pan2(r.uniform(-0.9, 0.9))
        w = int(r.integers(6, 40))
        k = np.hanning(w + 2)
        k /= np.sqrt(np.sum(k ** 2))
        p = S(at)
        e[0, p:p + w + 2] += k * g * gl
        e[1, p:p + w + 2] += k * g * gr
    if early:
        ir += egain * e / np.sqrt(np.sum(e ** 2) / 2)
    for at, g, sp in slaps:                             # echo clouds from far away
        m = S(sp)
        w = np.hanning(m)
        for ch in range(2):
            z = filt(noise(m, r), 'low', 1400, 1) * w
            ir[ch, S(at):S(at) + m] += g * z / np.sqrt(np.sum(z ** 2))
    ir *= np.minimum(1, (L - t) / 0.2)
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


def reverb(x, ir):
    n = x.shape[1]
    return np.stack([fftconvolve(x[c], ir[c])[:n] for c in range(2)])


def kweight(x):
    b = [[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, 0.73248077421585],
         [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]]
    return sosfilt(np.array(b), x)


def lufs(x, gate=True):
    p = np.sum(kweight(x) ** 2, axis=0)
    c = np.r_[0, np.cumsum(p)]
    w, h = S(0.4), S(0.1)
    i = np.arange(0, x.shape[1] - w + 1, h)
    z = (c[i + w] - c[i]) / w
    l = -0.691 + 10 * np.log10(z + 1e-12)
    if not gate:
        return l
    a = z[l > -70]
    g = -0.691 + 10 * np.log10(a.mean()) - 10
    return -0.691 + 10 * np.log10(a[-0.691 + 10 * np.log10(a) > g].mean())


def truepeak_env(x):
    """Per-sample maximum of the 4x oversampled signal over both channels."""
    pk = np.zeros(x.shape[1])
    for c in x:
        u = np.abs(resample_poly(c, 4, 1))[:4 * c.size].reshape(-1, 4).max(1)
        pk = np.maximum(pk, u)
    return pk


@njit(cache=True)
def _release(g, k):
    y = np.empty_like(g)
    v = 1.0
    for i in range(g.size):
        v = g[i] if g[i] < v else v + (g[i] - v) * k
        y[i] = v
    return y


def limiter_gain(x, ceil_db=-1.8, look=0.004, rel=0.16):
    need = np.minimum(1, db(ceil_db) / np.maximum(truepeak_env(x), 1e-9))
    w = S(look) | 1
    g = minimum_filter1d(need, 2 * w + 1)
    g = _release(g, 1 - np.exp(-1 / (rel * SR)))
    k = np.hanning(w + 2)[1:-1]
    k /= k.sum()
    g = np.minimum(np.convolve(np.pad(g, w // 2, mode='edge'), k, 'valid'), 1)
    return g
