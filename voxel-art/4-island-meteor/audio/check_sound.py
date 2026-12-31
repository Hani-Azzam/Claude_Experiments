"""Measures mix.wav and the stems: loudness over time, phone band, onsets against the cues, mono loss,
DC, clicks, and how much the hits differ. Run after make_sound.py.  python3 check_sound.py [folder]"""
import os, sys, wave
import numpy as np
from dsp import *
from make_sound import Cues, Film, HERE


def read(p):
    with wave.open(p) as w:
        b = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, 3)
        assert w.getframerate() == SR and w.getnchannels() == 2
    v = (b[:, 0].astype(np.int32) | b[:, 1].astype(np.int32) << 8 | b[:, 2].astype(np.int32) << 16) << 8
    return (v / 2147483648.0).reshape(-1, 2).T


def rdb(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


def onset(x, t, w=.05, lo=300):
    """Start of the strongest log-energy jump within +-w of t, in ms from the cue (1 ms steps).
    Compares the energy of the 6 ms after a moment with the 6 ms before it, then walks back to where
    the level first leaves the floor."""
    pre = .08
    y = filt(x[..., max(0, S(t - w - pre - .3)):S(t + w + .05)], 'high', lo)
    y = y[..., -S(2 * w + pre + .05):]
    h = 48
    e = (y[..., :y.shape[-1] // h * h] ** 2).sum(0).reshape(-1, h).sum(1)
    c = np.r_[0, np.cumsum(e)]
    k = 6
    i = np.arange(int(pre * 1000), int((pre + 2 * w) * 1000))
    aft, bef = c[i + k] - c[i], c[i] - c[i - k]
    d = np.log((aft + e.max() * 1e-3) / (bef + e.max() * 1e-3))
    j = int(np.argmax(d))
    return float(i[j] - pre * 1000 - w * 1000), float(10 * d[j] / np.log(10))


def spec(x):
    X = np.abs(np.fft.rfft(x.mean(0) * np.hanning(x.shape[1]))) ** 2 + 1e-20
    f = np.fft.rfftfreq(x.shape[1], 1 / SR)
    m = (f > 40) & (f < 16000)
    return (X[m] * f[m]).sum() / X[m].sum(), np.exp(np.log(X[m]).mean()) / X[m].mean()


if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else HERE
    C = Cues(os.path.join(HERE, '..', 'cues.json'))
    names = ['ambience', 'effects', 'music']
    x = {k: read(os.path.join(d, k + '.wav')) for k in names + ['mix']}
    m = x['mix']
    print(f'samples {m.shape[1]}  integrated {lufs(m):.2f} LUFS  true peak {20 * np.log10(truepeak_env(m).max()):.2f} dBTP  '
          f'DC {np.abs(m.mean(1)).max():.1e}  stems minus mix {np.abs(sum(x[k] for k in names) - m).max():.1e}')
    print(f'first 50 ms rms {rdb(m[:, :S(.05)]):.1f} dB, last 50 ms {rdb(m[:, -S(.05):]):.1f} dB')
    hp = {k: filt(v, 'high', 200, 4) for k, v in x.items()}
    print('\n sec   LUFS | mix  >200Hz  mono-loss | ambience effects music (rms above 200 Hz) | centroid flatness')
    for s in range(0, int(C.dur)):
        q = slice(S(s), S(s + 1))
        y = m[:, q]
        mono = rdb(np.stack([y.mean(0)] * 2)) - rdb(y)
        c, fl = spec(y)
        l = -0.691 + 10 * np.log10(np.sum(np.mean(kweight(y) ** 2, axis=1)) + 1e-12)
        print(f'{s:4d}  {l:6.1f} | {rdb(y):6.1f} {rdb(hp["mix"][:, q]):6.1f} {mono:6.1f} | ' + ' '.join(f'{rdb(hp[k][:, q]):7.1f}' for k in names) + f' | {c:6.0f} {fl:.3f}')
    ml = lufs(m, False)
    print('\nloudest 0.4 s and median, LUFS, per act: ' + '  '.join(f"{k} {ml[int(a['from'] * 10):int(a['to'] * 10) - 3].max():.1f}/{np.median(ml[int(a['from'] * 10):int(a['to'] * 10) - 3]):.1f}" for k, a in C.act.items()))
    ph = filt(filt(m.mean(0), 'high', 300, 4), 'low', 9000, 4)
    c = np.r_[0, np.cumsum(ph ** 2)]
    w = lambda a, b: max(10 * np.log10((c[S(t + .4)] - c[S(t)]) / S(.4) + 1e-12) for t in np.arange(a, b - .4 + 1e-6, .02))
    lo = lambda a, b: min(10 * np.log10((c[S(t + .4)] - c[S(t)]) / S(.4) + 1e-12) for t in np.arange(a, b - .4 + 1e-6, .02))
    print('phone band 300 Hz to 9 kHz, mono, loudest 0.4 s: ' + '  '.join(f'{k} {w(a, b):.1f}' for k, a, b in (('calm', 0, 8), ('omen', 8, 15), ('fall', 15, 18.9), ('blast', C.blast, 20.6), ('slow motion', 21, 23.6),
          ('blast2', C.blast2, 25.5), ('aftermath', 28, 38), ('reform', 38, 49.9), ('slam', C.slam, 51), ('rebirth', 51.5, 60))) + f'   quietest 0.4 s in slow motion {lo(21, 23.6):.1f}')
    print(f'held breath: rms {rdb(m[:, S(C.hush[0] + .02):S(C.hush[1] - .06)]):.1f} dB, 0.1 s after the blast {rdb(m[:, S(C.blast):S(C.blast + .1)]):.1f} dB')
    print('\nonsets in the mix, ms from the cue')
    pts = [('clouds', C.clouds), ('contact', C.contact), ('blast', C.blast), ('blast2', C.blast2)]
    pts += [(f'pulse{i + 1}', p) for i, p in enumerate(C.pulses)] + [(f'hit {h} p{p}', h) for h, p in C.hits]
    pts += [('water', C.water), ('trees', C.trees), ('sheep', C.sheep)]
    fmt = lambda o: f'{o[0]:+5.0f} ms (jump {o[1]:4.1f} dB)'
    for n, t in pts:
        src = 'effects' if n not in ('water',) else 'ambience'
        lo = 95 if n.startswith('pulse') else 300
        print(f'  {n:14s} {t:6.2f}  mix {fmt(onset(m, t, lo=lo))}   {src} {fmt(onset(x[src], t, lo=lo))}')
    F = Film(os.path.join(HERE, '..', 'events.json'), C)
    print('\nonsets of what the picture reports (../events.json), in the stem')
    for e in F.closes + F.nervous + [dict(e, t=e['t'] ) for e in F.trees] + F.pops + F.lands:
        t = e['t'] + (.36 if 'nervous' in e['what'] else 0)
        y = x['effects'][:, S(t):S(t + .08)]
        l, r_ = np.sqrt((y ** 2).mean(1))
        print(f"  {t:6.2f} {e['what']:32s} pan {e.get('pan', 0):+.2f}  effects {fmt(onset(x['effects'], t, w=.03, lo=200))}  louder on the {'right' if r_ > l else 'left'} by {abs(20 * np.log10((r_ + 1e-9) / (l + 1e-9))):.1f} dB")
    print('\nhits compared: loudness, centroid, correlation of 0.4 s with the others (max), log-spectrum distance to the nearest other hit')
    cut = [filt(x['effects'], 'high', 40)[:, S(h):S(h + .28)] for h, _ in C.hits]
    P = []
    for c in cut:
        X = np.abs(np.fft.rfft(c.mean(0), 16384)) ** 2
        fr = np.fft.rfftfreq(16384, 1 / SR)
        e = np.array([10 * np.log10(X[(fr >= a) & (fr < a * 1.26)].mean() + 1e-12) for a in 50 * 1.26 ** np.arange(24)])
        P.append(e - e.mean())
    for i, (h, p) in enumerate(C.hits):
        cc = [np.max(np.abs(fftconvolve(cut[i].mean(0), cut[j].mean(0)[::-1]))) / np.sqrt((cut[i].mean(0) ** 2).sum() * (cut[j].mean(0) ** 2).sum()) for j in range(len(cut)) if j != i]
        ds = [np.sqrt(np.mean((P[i] - P[j]) ** 2)) for j in range(len(cut)) if j != i]
        print(f'  {h:5.1f} p{p:.2f}  rms {rdb(cut[i]):6.1f}  >200Hz {rdb(filt(x["effects"], "high", 200, 4)[:, S(h):S(h + .28)]):6.1f}  centroid {spec(cut[i])[0]:6.0f}  corr {max(cc):.2f}  spectral distance {min(ds):.1f} dB')
    # clicks: second difference far above its neighbourhood, where nothing is supposed to hit
    dd = np.abs(np.diff(m, 2, axis=1)).max(0)
    b = dd[:dd.size // 240 * 240].reshape(-1, 240).max(1)
    med = np.array([np.median(b[max(0, i - 12):i + 13]) for i in range(b.size)])
    print('\nsharpest edges against their surroundings (time, ratio, size):', [(round(i * .005, 2), int(b[i] / (med[i] + 1e-6)), round(float(b[i]), 3)) for i in np.argsort(-b / (med + 1e-4))[:10]])
