"""Sound track of the island film. Reads ../cues.json (and ../events.json when it exists), writes
mix.wav and the stems ambience.wav, effects.wav, music.wav. Run:  python3 make_sound.py
Shift levels:  python3 make_sound.py --set music=-2 impacts=+1.5 calm=-1     (names: see LEVELS and ACTS)
Solo:          python3 make_sound.py --solo birds,sheep --out /tmp/x.wav   (no loudness matching)"""
import argparse, json, os, re, sys, time, wave
import numpy as np
from scipy.signal import butter, sosfiltfilt
from dsp import *

HERE = os.path.dirname(os.path.abspath(__file__))

# Level of every element in dB. These are the faders.
LEVELS = {
    # groups
    'ambience': 0.0, 'effects': 0.0, 'music': 0.0,
    # ambience
    'wind': -37.0, 'water': -37.5, 'birds': -18.0, 'gulls': -25.5, 'mill': -17.0, 'embers': -23.0,
    'rustle': -36.0,
    # effects
    'sheep': -14.0, 'glint': -29.0, 'tremble': -26.5, 'pebbles': -7.0, 'meteor': -13.0, 'riser': -20.5,
    'contact': -3.5, 'suck': -20.0, 'blast': -13.0, 'debris': -7.5, 'hiss': -31.0, 'crystal': -23.0,
    'heart': -8.0, 'ringing': -40.0, 'blast2': -13.0, 'pulses': -16.5, 'ticks': -25.0, 'pull': -28.0,
    'whoosh': -8.5, 'impacts': -2.5, 'gravel': -22.0, 'slam': -9.0, 'cooling': -31.0, 'pops': -11.0,
    'tear': -2.0, 'passes': -18.0, 'bubbles': -20.0, 'swarm': -38.0, 'crown': -25.0, 'waves': -30.0,
    # music
    'motif': -14.0, 'accomp': -21.0, 'pads': -39.0, 'dark': -34.0, 'build': -17.0, 'bloom': -14.5,
}
# One fader per act, riding the whole mix (dB). The last slam still belongs to 'reform'.
ACTS = {'calm': -5.5, 'omen': -3.5, 'fall': -8.5, 'impact': 0.0, 'aftermath': -1.5, 'reform': 0.0, 'rebirth': -6.5}
TARGET_LUFS = -15.8
CEILING = -2.4            # dB true peak


# ---------------------------------------------------------------- timing sheet
class Cues:
    """All times come from cues.json. Moments inside an act are read out of its description."""

    def __init__(self, path):
        d = json.load(open(path))
        self.dur = float(d['duration'])
        self.act = {a['id']: a for a in d['acts']}
        self.hits = [(float(h['t']), float(h['power'])) for h in d['hits']]
        num = r'(\d+(?:\.\d+)?)'
        self.used = {}

        def g(name, act, pat, default):
            m = re.search(pat.replace('#', num), self.act[act]['what'])
            if not m:
                print(f'  cue "{name}" not found in the text of act {act}, using {default}')
            v = [float(x) for x in m.groups()] if m else default
            self.used[name] = v[0] if len(v) == 1 else v
            setattr(self, name, self.used[name])

        g('glint', 'omen', '# a glint', [8.0])
        g('quiet', 'omen', '# the birds go quiet', [9.0])
        g('look', 'omen', '# the sheep look', [10.5])
        g('tremble', 'omen', 'trembles from #', [12.5])
        g('clouds', 'fall', 'clouds at #', [15.6])
        g('slow', 'fall', 'slows from #', [18.0])
        g('hang', 'fall', 'mill # to', [18.6])
        g('contact', 'impact', '# contact', [19.0])
        g('hush', 'impact', '# to # near silence', [19.12, 19.35])
        g('blast', 'impact', '# the main blast', [19.35])
        g('slowmo', 'impact', 'motion # to #', [20.6, 23.6])
        g('blast2', 'impact', '# speed returns', [24.0])
        g('pulses', 'aftermath', 'pulses at #, #,? (?:and )?#', [33.0, 35.0, 36.6])
        g('grass', 'rebirth', '# grass', [51.5])
        g('water', 'rebirth', '# water', [52.5])
        g('trees', 'rebirth', '# trees', [53.5])
        g('sunrise', 'rebirth', '# sunrise', [55.0])
        g('sheep', 'rebirth', '# a sheep', [57.0])
        self.t28, self.t38 = float(self.act['aftermath']['from']), float(self.act['reform']['from'])
        self.slam = self.hits[-1][0]


def read_events(path):
    """Optional ../events.json written by the animator: pop times of trees and buildings.
    Accepts a list, or a dict of lists, of {t, type|kind|name|id...}."""
    ev = []
    if not os.path.exists(path):
        return ev

    def walk(o, tag=''):
        if isinstance(o, dict):
            if 't' in o and isinstance(o['t'], (int, float)):
                name = ' '.join(str(o.get(k, '')) for k in ('type', 'kind', 'name', 'id', 'what', 'label'))
                ev.append(dict(o, t=float(o['t']), tag=(tag + ' ' + name).lower()))
            else:
                for k, v in o.items():
                    walk(v, (tag + ' ' + k).strip())
        elif isinstance(o, list):
            for v in o:
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    ev.append({'t': float(v), 'tag': tag.lower()})
                else:
                    walk(v, tag)
    walk(json.load(open(path)))
    return ev


class Film:
    """What the picture reports about itself (../events.json), with answers from cues.json where it says nothing."""

    def __init__(self, path, C):
        d = json.load(open(path)) if os.path.exists(path) else {}
        d = d if isinstance(d, dict) else {}
        get = lambda k: [e for e in d.get(k, []) if isinstance(e, dict) and 't' in e]
        self.path = (d.get('meteor') or {}).get('path') or [{'t': C.clouds - .6, 'pan': -.9}, {'t': C.clouds, 'pan': -.2}, {'t': C.contact, 'pan': 0}]
        self.closes = get('bubbles')
        sh = get('sheep')
        self.nervous = [e for e in sh if e['t'] < C.contact]
        after = [e for e in sh if e['t'] > C.slam] or [{'t': C.sheep, 'what': 'bubble pops', 'sheep': 0, 'pan': .3}, {'t': C.sheep + .38, 'what': 'lands', 'sheep': 0, 'pan': .3}]
        self.pops = [e for e in after if 'pop' in e['what']]
        self.lands = [e for e in after if 'land' in e['what']]
        self.passes = get('closePasses')
        w = [e for e in get('water') if e['t'] > C.water + .2]
        self.falls = (w[0]['t'], w[0].get('pan', 0)) if w else (C.water + 1.1, 0)
        p = {round(e['t'], 2): e.get('pan', 0) for e in get('hits')}
        self.hit_pan = [p.get(round(h, 2), 0) for h, _ in C.hits]
        b = get('rebirth')
        self.trees = [e for e in b if 'tree' in e['what']]
        self.house = next(((e['t'], e.get('until', e['t'] + .5), e.get('pan', 0)) for e in b if 'cottage' in e['what'] or 'house' in e['what']), None)
        self.crown = next(((e['t'], e.get('until', e['t'] + 2), e.get('pan', 0)) for e in b if 'crystal' in e['what']), (C.slam + .4, C.water, 0))
        self.waves = get('pull')


# ---------------------------------------------------------------- mixer
class Bus:
    def __init__(self, n, gate=None, lowpass=None):
        self.n, self.gate, self.lowpass = n, gate, lowpass
        self.dry = np.zeros((2, n))
        self.send = {}

    def put(self, x, t, level=0.0, pan=0.0, **sends):
        """Add x (mono or stereo) at time t. Keyword sends are reverb levels in dB: air, big, hall."""
        if x.ndim == 1:
            l, r = pan2(pan)
            x = np.stack([x * l, x * r])
        elif pan:
            l, r = pan2(pan)
            x = np.stack([x[0] * l, x[1] * r]) * 1.41
        a = S(t)
        i0, i1 = max(0, -a), min(x.shape[1], self.n - a)
        if i1 <= i0:
            return
        g = db(level)
        self.dry[:, a + i0:a + i1] += x[:, i0:i1] * g
        for k, v in sends.items():
            if k not in self.send:
                self.send[k] = np.zeros((2, self.n))
            self.send[k][:, a + i0:a + i1] += x[:, i0:i1] * (g * db(v))

    def render(self, irs):
        y = self.dry
        for k, x in self.send.items():
            y = y + reverb(x, irs[k])
        if self.lowpass is not None:
            y = svf(svf(y, self.lowpass, 0.6), self.lowpass, 0.6)
        if self.gate is not None:
            y = y * self.gate
        return y


# ---------------------------------------------------------------- voices of animals
def chirp(pts, dur, r, trem=0.0, h2=0.10, sharp=0.25):
    """One bird syllable. pts are kHz along the syllable; pitch glides smoothly between them."""
    n = S(dur)
    u = np.linspace(0, 1, n)
    x = np.linspace(0, 1, len(pts))
    f = np.interp(u, x, pts)
    k = max(3, n // (2 * len(pts)) | 1)
    f = np.convolve(np.pad(f, k // 2, mode='edge'), np.hanning(k + 2)[1:-1] / np.hanning(k + 2).sum(), 'valid')[:n]
    f = f * 1000 * (1 + 0.006 * slow(n, r, 70, -1, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = np.minimum(1, u / sharp) * np.minimum(1, (1 - u) / 0.45)
    a = np.sin(a * np.pi / 2) ** 1.4
    if trem:
        a = a * (1 - 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * trem * tt(n))))
    a = a * slow(n, r, 45, 0.75, 1)
    y = np.sin(ph) + h2 * np.sin(2 * ph + 1) + 0.03 * np.sin(3 * ph)
    y += 0.05 * svf(r.standard_normal(n), f, 6, 'bp')
    return y * a


def seq(items):
    """[(gap before, level, sound), ...] -> one phrase"""
    n = sum(S(g) + x.size for g, _, x in items)
    out = np.zeros(n + 10)
    p = 0
    for g, l, x in items:
        p += S(g)
        out[p:p + x.size] += l * x
        p += x.size
    return out


def bird(kind, r):
    U = r.uniform
    if kind == 'blackbird':
        it, f = [], U(1.9, 2.4)
        for i in range(int(r.integers(3, 6))):
            f2 = np.clip(f * r.choice([0.79, 0.86, 1.13, 1.26, 1.33]), 1.6, 3.1)
            shape = [[f, f2], [f, f2, f2 * U(.96, 1.04)], [f2, f, f2], [f, f * 1.03, f2]][int(r.integers(4))]
            it.append((U(0.03, 0.10), U(.7, 1), chirp(shape, U(0.11, 0.26), r, h2=0.13)))
            f = f2
        for i in range(int(r.integers(2, 6))):
            a = U(4.2, 6.0)
            it.append((U(0.008, 0.03), U(.15, .35), chirp([a, a * U(.7, 1.3), a * U(.7, 1.1)], U(.03, .06), r)))
        return seq(it)
    if kind == 'tit':
        a, b = U(4.6, 5.2), U(3.4, 3.9)
        it = []
        for i in range(int(r.integers(2, 5))):
            it.append((0.07, U(.8, 1), chirp([a * 1.04, a, a * .98], U(.075, .09), r)))
            it.append((0.035, U(.6, .8), chirp([b * 1.05, b, b], U(.10, .12), r)))
        return seq(it)
    if kind == 'finch':
        it, f, g = [], U(4.8, 5.6), 0.085
        k = int(r.integers(7, 12))
        for i in range(k):
            it.append((g * .5, .45 + .55 * i / k, chirp([f * 1.25, f, f * .8], g * .62, r)))
            f *= U(.92, .965)
            g *= .955
        it.append((.03, 1, chirp([f * .9, f * 1.55, f * 1.1, f * .8], .17, r)))
        return seq(it)
    if kind == 'wren':
        it = [(.0, .6, chirp([U(5, 6), U(4, 5)], .06, r)), (.04, .7, chirp([U(4, 5), U(5.5, 6.5)], .05, r))]
        a = U(5.6, 6.4)
        for i in range(int(r.integers(9, 15))):
            it.append((.018, .4 + .05 * i, chirp([a, a * .66], .036, r)))
        return seq(it)
    if kind == 'robin':
        it = []
        for i in range(int(r.integers(4, 8))):
            a = U(2.8, 5.8)
            it.append((U(.015, .09), U(.35, 1), chirp([a, a * U(.75, 1.35), a * U(.7, 1.3)][:int(r.integers(2, 4))],
                                                     U(.05, .19), r, trem=r.choice([0, 0, 28, 40]))))
        return seq(it)
    # sparrow: dry little cheeps
    it = []
    for i in range(int(r.integers(1, 4))):
        a = U(3.4, 4.2)
        it.append((U(.06, .16), U(.6, 1), chirp([a * .85, a * 1.3, a, a * .9], U(.05, .08), r, h2=.3)))
    return seq(it)


def gull(r, dur=0.5, top=1180):
    n = S(dur)
    f = top * np.interp(np.linspace(0, 1, n), [0, .12, .4, 1], [.72, 1, .9, .66]) * (1 + .012 * slow(n, r, 60, -1, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for k in range(1, 10):
        fk = f * k
        w = np.exp(-((fk - 1500) / 900) ** 2) + .55 * np.exp(-((fk - 3000) / 700) ** 2) + .05
        y += w * np.sin(k * ph + k * k * .7) / k ** .3
    y *= 1 - .35 * slow(n, r, 90)
    return norm(y * env(n, [(0, 0), (.05, .8), (dur * .4, 1), (dur, 0)], curve='cos'))


def bleat(r, dur=0.85, f0=205, happy=0.0, size=1.0):
    """Sheep: glottal pulses with a bleating flutter through moving formants, a closed 'm' first."""
    n = S(dur)
    t, u = tt(n), np.linspace(0, 1, n)
    rate = r.uniform(8.0, 9.5) * (1 + .12 * slow(n, r, 5, -1, 1))
    grow = np.clip((t - .10) / .16, 0, 1)
    fl = np.sin(2 * np.pi * np.cumsum(rate) / SR + r.uniform(0, 6))
    con = np.interp(u, [0, .18, .55, 1], [.86, 1.0 + .10 * happy, 1.0 + .14 * happy, .82 + .22 * happy])
    f = f0 * con * (1 + .045 * fl * grow + .014 * slow(n, r, 40, -1, 1) + .010 * slow(n, r, 130, -1, 1))
    ph = np.cumsum(f) / SR
    p = ph % 1.0
    op = .62
    g = np.where(p < op * .7, .5 - .5 * np.cos(np.pi * p / (op * .7)),
                 np.where(p < op, np.cos(np.pi / 2 * (p - op * .7) / (op * .3)), 0))
    src = np.diff(g, prepend=0) * SR / 2500
    src *= 1 + .22 * slow(n, r, 160, -1, 1) + .16 * np.sin(np.pi * ph)       # shimmer, rough half-pitch
    src += .11 * r.standard_normal(n) * (.25 + g)
    o = np.clip((t - .05) / .07, 0, 1)
    o = o * o * (3 - 2 * o) * np.clip((dur - t) / .10 + .35, 0, 1)
    F = np.stack([(260 + 470 * o + 45 * fl * grow), (1150 + 640 * o), (2450 + 200 * o), 3600 + 0 * o, 4700 + 0 * o]) / size
    B = np.stack([70 + 60 * o, 160 - 40 * o, 190 + 0 * o, 280 + 0 * o, 420 + 0 * o])
    y = _kl(src, F, B)
    y = y - filt(y, 'low', 130, 1)
    a = (.22 + .78 * o) * (1 - .42 * grow * (.5 + .5 * fl)) * env(n, [(0, 0), (.03, .8), (dur * .7, .9), (dur, 0)], curve='cos')
    return norm(np.tanh(1.6 * norm(y * a)))


from dsp import _klatt as _kl


# ---------------------------------------------------------------- big things
def blast(dur, r, f_hi=95, f_lo=27, dark=1.0, tear=1.0, fire=1.0):
    """Layered explosion, stereo. Pressure wave, drive body, sub drop with harmonics, tearing rock, fire."""
    n = S(dur)
    t = tt(n)
    out = np.zeros((2, n))
    # pressure wave: several Friedlander pulses on top of each other
    pw = sum(g * (1 - t / k) * np.exp(-1.3 * t / k) for k, g in ((.0005, .8), (.003, .9), (.013, .9), (.045, .7)))
    # body: noise whose brightness collapses, pushed into saturation, boiling at 10 to 30 Hz
    cut = env(n, [(0, 15000), (.06, 6500 * dark), (.25, 2300 * dark), (.9, 760 * dark), (2.6, 300), (dur, 150)], curve='exp')
    be = env(n, [(0, 1.3), (.10, 1.1), (.30, .50), (.42, .62), (.9, .30), (1.9, .12), (3.6, .035), (dur, 1e-4)], curve='exp')
    mid = noise(n, r, .7, 35)
    for ch in range(2):
        b = .72 * mid + .7 * noise(n, r, .7, 35)
        b = svf(b, cut, .7) * (.62 + .75 * slow(n, r, 24) * slow(n, r, 9, .5, 1.3))
        out[ch] += np.tanh(2.4 * be * b) * (be ** .25) * .62
    # sub drop, and its own overtones so that a phone can play it
    f = f_lo + (f_hi - f_lo) * np.exp(-t / .55)
    ph = 2 * np.pi * np.cumsum(f) / SR
    se = env(n, [(0, 0), (.008, 1.1), (.35, .85), (1.1, .42), (2.6, .12), (dur, 1e-4)], curve='lin')
    sub = np.sin(ph) * se
    ov = np.tanh(5 * se * (np.sin(ph) + .35 * np.sin(2 * ph + .6)) + .5 * filt(mid, 'low', 90))
    ov = filt(filt(ov, 'high', 95), 'low', 520) * se * (.8 + .4 * slow(n, r, 14))
    out += .42 * sub + .62 * ov + .75 * pw
    # tearing rock: irregular stick and slip bursts through stone resonances
    if tear:
        te = env(n, [(0, .1), (.05, 1), (.5, .8), (1.4, .35), (2.6, .05), (dur, 1e-4)], curve='exp')
        gaps = np.cumsum(r.exponential(1, 900) / np.linspace(75, 22, 900))
        for ch in range(2):
            pul = np.zeros(n)
            idx = S(gaps[gaps < dur - .1] if ch == 0 else gaps[gaps < dur - .1] + .0011) if False else \
                (gaps[gaps < dur - .1] * SR).astype(int) + 40 * ch
            pul[idx] = r.uniform(.3, 1, idx.size) * r.choice([-1, 1], idx.size)
            k = np.exp(-np.arange(900) / 160.0) * r.standard_normal(900)
            z = fftconvolve(pul, k)[:n]
            y = sum(g * svf(z, fc * slow(n, r, 6, .8, 1.25), 4, 'bp') for fc, g in ((210, 1.2), (430, 1), (870, .8), (1700, .5)))
            out[ch] += tear * .5 * np.tanh(1.2 * norm(y) * 2) * te
    # fire: a low roar breathing at flame speed
    if fire:
        fe = env(n, [(0, .05), (.35, .9), (1.4, .55), (3.5, .16), (dur, 1e-3)], curve='exp')
        for ch in range(2):
            y = svf(noise(n, r, .9, 90), 700 * slow(n, r, 5, .6, 1.8), .8) * slow(n, r, 13, .15, 1) * slow(n, r, 4, .4, 1)
            out[ch] += fire * .55 * fe * y
    return out


def shower(n, r, dens, size=(0, .75), spread=1.0, woodiness=.25, far=(0.15, 1.0), amp=None, shape=2.0):
    """Many separate rock and wood clacks, each with its own size, place, distance and few bounces."""
    out = np.zeros((2, n))
    dens = np.broadcast_to(dens, (n,))
    c = np.cumsum(dens) / SR
    k = int(c[-1])
    st = np.searchsorted(c, np.sort(r.random(k)) * c[-1]) / SR
    for t in st:
        s = size[0] + (size[1] - size[0]) * r.random() ** shape
        d = r.uniform(*far)
        a = (.25 + .9 * s) * (1.05 - .8 * d) * (.12 + r.random() ** 2.2)
        if amp is not None:
            a *= amp[min(n - 1, S(t))]
        p = spread * r.uniform(-1, 1)
        air = 15000 * (.16 ** d)
        isw = r.random() < woodiness
        f0 = r.uniform(230, 950)
        for b in range(1 + int(r.random() < .45) * int(r.integers(1, 5))):
            if isw:
                wood(out, t, f0 * r.uniform(.97, 1.03), a * .9, p, r, air=air)
            else:
                rock(out, t, s, a, p, r, air=air)
            t += r.uniform(.045, .16) * (.72 ** b) * (1 + s)
            a *= r.uniform(.35, .7)
            p = np.clip(p + r.uniform(-.08, .08), -1, 1)
            if t > n / SR - .01:
                break
    return out


def whoosh(r, lead, power, side, tail=.05):
    """Something heavy flying in. Loudest exactly `lead` seconds after the start, then it is gone."""
    n = S(lead + tail)
    t = tt(n)
    u = np.clip(t / lead, 0, 1)
    e = (u ** r.uniform(2.6, 3.8)) * np.where(t > lead, np.exp(-(t - lead) / .012), 1)
    top = r.uniform(900, 1700) * (1.25 - .45 * power)
    fc = top * (.16 + .84 * u ** 2.2)
    out = np.zeros((2, n))
    ms = noise(n, r, .55, 70)
    flut = 1 - .55 * slow(n, r, r.uniform(9, 17)) * (1 - u ** 3)
    for ch in range(2):
        x = .75 * ms + .65 * noise(n, r, .55, 70)
        y = 1.0 * svf(x, fc, 1.1, 'bp') + .55 * svf(x, fc * 2.9, 1.6, 'bp') * u + .9 * svf(x, 90 + 170 * u, .9, 'bp')
        pos = side * (1 - u) ** .8
        g = pan2(pos)[ch]
        out[ch] = y * g
    # take the chance ups and downs out of the noise near the end, so the top is really on the hit
    lv = np.sqrt(np.convolve((out ** 2).sum(0), np.hanning(1201) / 600, 'same')) + 1e-6
    k = u ** 6
    out *= e * flut * (1 + .8 * np.exp(-(lead - np.minimum(t, lead)) / .025)) * ((1 - k) + k * .5 * np.mean(lv) / lv)
    return fades(norm(out), .01, .004)


def tearing(r, dur=1.1):
    """The island rips: splitting rock and timber between 400 and 4000 Hz, the part of a blast a phone can play."""
    n = S(dur)
    t = tt(n)
    out = np.zeros((2, n))
    te = env(n, [(0, 1.0), (.06, 1.0), (.30, .75), (.6, .30), (dur, .001)], curve='exp')
    for ch in range(2):
        gaps = np.cumsum(r.exponential(1, 3000) / np.linspace(900, 160, 3000))
        i = (gaps[gaps < dur - .05] * SR).astype(int)
        p = np.zeros(n)
        p[i] = r.exponential(1, i.size) ** 1.3 * r.choice([-1, 1], i.size)
        z = fftconvolve(p, np.exp(-np.arange(420) / 60.) * r.standard_normal(420))[:n]
        y = sum(g * svf(z, np.clip(fc * slow(n, r, 14, .7, 1.4) * (1 - .35 * t / dur), 60, 15000), q, 'bp') for fc, q, g in ((520, 2.5, 1), (980, 3, 1), (1750, 3, .9), (3100, 2.5, .6)))
        rip = svf(noise(n, r, .4), env(n, [(0, 5200), (.12, 2600), (.6, 900), (dur, 500)], curve='exp'), 1.1, 'bp') * slow(n, r, 45, .15, 1.2)
        out[ch] = (rmsnorm(y, .2) + rmsnorm(rip, .16)) * te
    for i in range(34):
        at = r.exponential(.13)
        if at < dur - .1:
            if i % 2:
                wood(out, at, r.uniform(420, 1500), .8 * np.exp(-at / .5), r.uniform(-.9, .9), r, air=15000, ring=.8)
            else:
                rock(out, at, r.uniform(.05, .5), 1.1 * np.exp(-at / .5), r.uniform(-.9, .9), r, air=15000, hard=1.6)
    return fades(norm(np.tanh(1.8 * out)), 0, .1)


def passby(r, dur, p0, p1, what):
    """One thing sailing past the lens in slow motion. Loudest at 70 percent of the way, then it is behind us."""
    tail = .30
    n = S(dur + tail)
    t = tt(n)
    pk = .70 * dur
    e = np.where(t < pk, np.exp(-((t - pk) / (.40 * pk)) ** 2), np.exp(-((t - pk) / (.55 * (dur + tail - pk))) ** 2)) * np.minimum(1, t / .03) * np.minimum(1, (n / SR - t) / .05)
    bend = env(n, [(0, 1.18), (pk * .8, 1.1), (pk + .12, .80), (n / SR, .72)], curve='cos')
    f0 = {'tree': 1150, 'cap': 620, 'sails': 760, 'sheep in a bubble': 900}.get(what, 820) * r.uniform(.92, 1.08)
    x = noise(n, r, .5, 90)
    y = svf(x, f0 * bend, 1.5, 'bp') + .8 * svf(x, f0 * .46 * bend, 1.8, 'bp') + .35 * svf(x, 2.3 * f0 * bend, 1.6, 'bp')
    y = y / np.sqrt(np.mean(y ** 2)) * .22 * (1 - .4 * slow(n, r, 11))
    if what == 'tree':                                       # leaves
        y += .16 * svf(r.standard_normal(n), 3300 * bend, 1.2, 'bp') * slow(n, r, 38, 0, 1.3)
    if what in ('cap', 'sails'):                             # hollow timber, slowly turning
        w = np.zeros((2, n))
        for k in range(5):
            wood(w, max(0, pk - .22 + .11 * k), r.uniform(230, 330) * (1.3 if what == 'sails' else 1), .8, 0, r, ring=3.0)
        y += .55 * w.mean(0) + .25 * svf(x, 340 * bend, 14, 'bp') * slow(n, r, 6, .3, 1)
    if what.startswith('sheep'):                             # a slow, astonished baa inside a singing bubble
        b = warp(np.stack([bleat(r, .62, 235, happy=.4, size=.9)] * 2), np.full(n, .56))[0][:n]
        m = np.zeros(n)
        i = S(max(0, pk - .45))
        m[i:] = b[:n - i]
        ph = 2 * np.pi * np.cumsum(640 * bend * (1 + .03 * np.sin(2 * np.pi * 5 * t))) / SR
        y = .5 * y + .50 * svf(m, 1500, .7) + .13 * (np.sin(ph) + .4 * np.sin(2.01 * ph))
        e = np.maximum(e, .55 * e ** .3)
    gl, gr = pan2(p0 + (p1 - p0) * np.clip(t / dur, 0, 1))
    return np.stack([y * e * gl, y * e * gr])


def bloop(r, f=620, up=1.9, dur=.22):
    """A soap bubble closing: a wet, rising tone."""
    n = S(dur)
    t = tt(n)
    ph = 2 * np.pi * np.cumsum(f * (1 + (up - 1) * (t / dur) ** 1.6)) / SR
    y = (np.sin(ph) + .35 * np.sin(2 * ph + .5) + .12 * np.sin(3 * ph)) * np.minimum(1, t / .012) * np.exp(-t / (.45 * dur))
    return fades(norm(y + .10 * svf(r.standard_normal(n), 2600, 3, 'bp') * np.exp(-t / .02)), 0, .03)


def bubble_pop(r):
    n = S(.16)
    t = tt(n)
    ph = 2 * np.pi * np.cumsum(900 + 1500 * np.exp(-t / .007)) / SR
    y = np.sin(ph) * np.exp(-t / .016) + .5 * svf(r.standard_normal(n), 3800, 1, 'bp') * np.exp(-t / .006)
    for i in range(5):                                       # little drops
        a = S(.02 + r.exponential(.03))
        m = min(n - a, S(.03))
        if m > 50:
            y[a:a + m] += .22 * np.sin(2 * np.pi * r.uniform(1600, 4200) * tt(m) * (1 + 4 * tt(m))) * np.exp(-tt(m) / .007)
    return fades(norm(y), 0, .02)


KINDS = ['boulder', 'slab', 'clay', 'gravel', 'wood', 'crystal']


def heavy_hit(r, power, kind, dur=2.4):
    """Stone and clay landing on stone and clay, built new every time. Onset at sample 0."""
    n = S(dur)
    t = tt(n)
    P = power
    out = np.zeros((2, n))
    pan = r.uniform(-.35, .35)
    big = .55 + .45 * P
    # crack of the contact faces, a few faces touch within some milliseconds
    m = int(3 + 6 * P + (3 if kind in ('slab', 'boulder') else 0))
    bite = {'clay': .7, 'slab': 1.7, 'crystal': 1.5, 'gravel': 1.4}.get(kind, 1.25)
    sz = {'clay': (.5, .95), 'slab': (.15, .6), 'crystal': (.1, .5), 'gravel': (.05, .6), 'wood': (.3, .7)}.get(kind, (.35, .95))
    for i in range(m):
        rock(out, 0 if i == 0 else r.exponential(.009), r.uniform(*sz), bite * r.uniform(.6, 1.1) * (1 if i else 1.3),
             pan + r.uniform(-.4, .4), r, air=r.uniform(5000, 14000), hard=1.4 if kind in ('slab', 'crystal') else 1)
    # stone body
    f0 = r.uniform(88, 112) / big ** .7 * {'slab': 1.9, 'clay': .85, 'crystal': 2.5, 'gravel': 1.4, 'wood': 1.6}.get(kind, 1)
    k = int(r.integers(9, 14))
    f = f0 * np.cumprod(np.r_[1, r.uniform(1.16, 1.42, k - 1)])
    T = (.16 + .30 * P) * {'clay': .55, 'gravel': .7, 'slab': 1.3}.get(kind, 1) / (1 + .28 * np.arange(k))
    struck(out, 0, f, T, r.uniform(.35, 1, k) * np.exp(-f / 1900) * .62, 1.5, pan * .5, contact=1.1, cdec=75, air=2600, r=r)
    # clay: a soft wet smack with falling pitch
    c = {'clay': 1.7, 'gravel': .55}.get(kind, .35)
    sm = svf(noise(n, r, .3, 60), env(n, [(0, r.uniform(1300, 2600)), (.05, r.uniform(450, 800)), (.2, r.uniform(190, 330)), (dur, 120)], curve='exp'), r.uniform(1.6, 2.8))
    out += c * .5 * sm * np.exp(-t / (.045 + .05 * P)) * np.minimum(1, t / .0006)
    # weight: falling thump with overtones for small speakers
    fd = r.uniform(34, 44) + r.uniform(60, 95) * np.exp(-t / .05)
    ph = 2 * np.pi * np.cumsum(fd) / SR
    e = np.exp(-t / (.10 + .22 * P)) * np.minimum(1, t / .002)
    th = np.sin(ph) * e
    ov = filt(filt(np.tanh(4.5 * th * (1 + .3 * np.sin(2 * ph))), 'high', 100), 'low', 480) * e ** .3
    w = {'clay': 1.0, 'boulder': 1.0, 'slab': .6, 'crystal': .5, 'gravel': .65}.get(kind, .7)
    out += w * (.35 + .35 * P) * th + w * (.45 + .3 * P) * ov
    # dust and low body noise
    nb = np.stack([noise(n, r, .9, 50) for _ in range(2)])
    out += .34 * P * svf(nb, env(n, [(0, 5000), (.08, 1500), (.5, 420), (dur, 200)], curve='exp'), .7) \
        * np.exp(-t / (.07 + .17 * P)) * np.minimum(1, t / .001) * (.6 + .6 * slow(n, r, 30))
    # crumble: loose pieces settle
    q = int((14 + 45 * P) * {'gravel': 2.2, 'clay': .5}.get(kind, 1))
    for i in range(q):
        at = .03 + r.exponential(.16 + .25 * P)
        a = .30 * np.exp(-at / .55) * r.uniform(.2, 1) ** 1.5
        if at < dur - .2:
            if kind == 'wood' and r.random() < .5:
                wood(out, at, r.uniform(180, 640), a * 1.2, r.uniform(-.8, .8), r)
            elif kind == 'crystal' and r.random() < .3:
                glass(out, at, r.uniform(1300, 3400), a * .45, r.uniform(-.8, .8), r, ring=.6)
            else:
                rock(out, at, r.random() ** 1.6 * .6, a, r.uniform(-.8, .8), r, air=9000)
    if kind == 'wood':
        for i in range(4):
            wood(out, r.uniform(0, .05), r.uniform(120, 330), .55, pan + r.uniform(-.3, .3), r, ring=1.7)
    if kind == 'crystal':
        for i in range(3):
            glass(out, r.uniform(0, .03), r.uniform(900, 2200), .16, r.uniform(-.6, .6), r)
    return fades(np.tanh(1.15 * out / np.abs(out).max() * (1 + .9 * P)) / np.tanh(1.15 * (1 + .9 * P)), 0, .3)


def heartbeat(r, f=52, soft=1.0):
    """Lub dub, with chest overtones that survive a phone."""
    n = S(.9)
    t = tt(n)
    out = np.zeros(n)
    for at, g, k in ((0, 1, 1.0), (.27, .62, 1.18)):
        m = n - S(at)
        tm = tt(m)
        ph = 2 * np.pi * np.cumsum(k * (f + 42 * np.exp(-tm / .035))) / SR
        e = np.minimum(1, tm / .006) * np.exp(-tm / .11)
        y = np.sin(ph) * e
        o = filt(filt(np.tanh(5 * y + .25 * np.sin(2 * ph) * e), 'high', 95), 'low', 380 * soft) * e ** .4
        out[S(at):] += g * (.8 * y + .75 * o)
    return fades(norm(out), 0, .1)


# ---------------------------------------------------------------- the film
def build(C, events, L, solo=None, film=None):
    N = S(C.dur)
    T = tt(N)
    on = lambda k: solo is None or k in solo
    lv = lambda k: L[k]
    h0, h1 = C.hush
    # everything from before the blast is cut hard into the held breath
    cutA = env(N, [(0, 1), (h0 - .045, 1), (h0 - .004, .0035), (h1 - .03, .0025), (h1, 0), (C.dur, 0)])
    s0, s1 = C.slowmo
    muffle = env(N, [(0, 20000), (s0 - .1, 20000), (s0 + .22, 1900), (s0 + .8, 1350), (s1, 1400), (s1 + .15, 2000),
                     (C.blast2 - .01, 6000), (C.blast2, 20000), (C.dur, 20000)], curve='exp')
    B = {'ambA': Bus(N, cutA), 'ambB': Bus(N), 'fxA': Bus(N, cutA), 'fxB': Bus(N, lowpass=muffle), 'fxC': Bus(N),
         'musA': Bus(N, cutA), 'musB': Bus(N), 'fxH': Bus(N), 'musH': Bus(N)}
    ambA, ambB, fxA, fxB, fxC, musA, musB, fxH, musH = (B[k] for k in ('ambA', 'ambB', 'fxA', 'fxB', 'fxC', 'musA', 'musB', 'fxH', 'musH'))
    # everything else steps back for each hit of the reform act, and holds its breath before the last one
    duck = np.zeros(N)
    for h, p in C.hits:
        end = p >= C.hits[-1][1]
        d = -26 if end else -(3 + 5 * p)
        pre, rec = (.13, .10) if end else (.012, .22)
        i = S(h - pre - .03)
        c = env(N - i, [(0, 0), (.03, d), (.03 + pre + (.002 if end else .07), d), (.03 + pre + .07 + rec, 0), (C.dur, 0)], curve='cos')
        duck[i:] = np.minimum(duck[i:], c)
    for b in (ambB, fxC, musB):
        b.gate = db(duck)
    # the slow motion is not only darker, it is further away
    s0, s1 = C.slowmo
    fxB.gate = db(env(N, [(0, 0), (s0 - .05, 0), (s0 + .45, -6), (s1, -6), (C.blast2 - .02, -3), (C.blast2 + .3, -3), (C.dur, 0)], curve='cos'))

    # ============================================================ AMBIENCE
    if on('wind'):
        r = rng('wind')
        g1 = slow(N, r, .45, .5, 1) * slow(N, r, 1.7, .75, 1.1)
        # calm, a chill before the fall, thin and hollow in space, soft again at the end
        lvl = env(N, [(0, 0), (.5, .8), (C.glint, .8), (C.quiet + .6, .5), (C.tremble, .85), (C.clouds, 1.5), (C.contact, 1.6),
                      (h1, 0), (C.t28 - 3, 0), (C.t28 + 1.5, .95), (C.t38 - 1.5, 1.0), (C.t38 + 2, .7), (C.slam - .4, .5), (C.slam, 0),
                      (C.slam + 2.0, .3), (C.sunrise, .75), (C.dur - 1.2, .7), (C.dur - .05, 0)], curve='cos')
        w = np.zeros((2, N))
        cen = env(N, [(0, 430), (C.glint, 430), (C.clouds, 700), (C.t28, 520), (C.t38, 640), (C.slam, 430), (C.dur, 430)])
        for ch in range(2):
            x = noise(N, r, 1.0, 80, 6000)
            sway = slow(N, r, .6, .72, 1.4) * (.9 + .25 * g1)
            w[ch] = svf(x, cen * sway, 1.1, 'bp') + .5 * svf(x, cen * 2.3 * slow(N, r, .8, .8, 1.3), 2.4, 'bp') * g1 ** 2 \
                + .35 * svf(x, 190, .8, 'bp')
        w = rmsnorm(w * g1) * lvl
        ambA.put(w[:, :S(h1)], 0, lv('wind') + 20)
        ambB.put(w[:, S(h1):], h1, lv('wind') + 20, big=-14)

    def fall_of_water(n, r, burst=False):
        """Stream (bubbles) and waterfall (breathing bands of noise plus dense low bubbles)."""
        s = bubbles(n, r, 320 * slow(n, r, 2.5, .5, 1.4), 650, 5200, .35, pan=-.1, spread=.5)
        d = bubbles(n, r, 950 * slow(n, r, 5, .7, 1.2), 380, 2600, .5, pan=.25, spread=.3)
        f = np.zeros((2, n))
        for ch in range(2):
            for lo, hi, g, q in ((350, 900, .7, 5), (900, 2400, .9, 9), (2400, 7000, .8, 14)):
                f[ch] += g * filt(noise(n, r, .5), 'band', [lo, hi], 1) * slow(n, r, q, .45, 1.1) * slow(n, r, q * 2.7, .6, 1.1)
        f *= np.array([[.8], [1.1]])
        return rmsnorm(s) * .75 + rmsnorm(d) * .75 + rmsnorm(f) * .62

    if on('water'):
        r = rng('water')
        n = S(h1 + .1)
        w = fall_of_water(n, r) * env(n, [(0, 0), (.6, 1), (C.quiet, .95), (C.tremble, .7), (C.clouds, .45), (C.contact, .25)], curve='cos')
        ambA.put(w, 0, lv('water') + 20, air=-10)
        # the spring breaks out: single fat drops and a low bubbling
        wt, wp = film.falls
        r = rng('spring')
        m = S(wt - C.water + .8)
        d = wt - C.water
        g = rmsnorm(bubbles(m, r, env(m, [(0, 1500), (.18, 700), (d, 420), (m / SR, 60)]), 300, 3000, .7, .1, .4))
        splash = np.stack([svf(noise(m, r, .4), env(m, [(0, 900), (.05, 2600), (.5, 1500), (m / SR, 900)]), .9, 'bp') * slow(m, r, 26, .2, 1) for _ in range(2)])
        g = g + .8 * rmsnorm(splash) * env(m, [(0, 1), (.12, .8), (.5, .12), (m / SR, .05)])
        ambB.put(g * env(m, [(0, 0), (.006, 1), (.15, .75), (.45, .38), (d, .45), (m / SR, 0)]), C.water, lv('water') + 27.5, air=-8)
        # then it reaches the edge and falls, more and more of it
        r = rng('water2')
        n = S(C.dur - wt)
        w = fall_of_water(n, r)
        e = env(n, [(0, .0), (.02, .5), (.35, 1.0), (.95, 1.7), (1.6, 1.25), (2.6, .95), (n / SR - 1.3, .85), (n / SR - .05, 0)], curve='cos')
        ambB.put(w * e, wt, lv('water') + 20, wp * .6, air=-10)
        m = S(1.6)
        g = rmsnorm(bubbles(m, r, env(m, [(0, 2200), (.5, 2400), (1.5, 100)]), 240, 3600, .7, .15, .6)) \
            + .7 * rmsnorm(np.stack([svf(noise(m, r, .4), env(m, [(0, 700), (.3, 3200), (1.5, 900)]), .8) * slow(m, r, 22, .3, 1) for _ in range(2)]))
        ambB.put(g * env(m, [(0, 0), (.02, .55), (.45, 1), (1.0, .4), (1.58, 0)]), wt, lv('water') + 24, wp * .6, air=-8)

    def birdset(bus, sched, r, base):
        for t, kind, g, p, dist in sched:
            y = norm(bird(kind, r))
            y = filt(y, 'low', 9500 * (.45 ** dist), 1)
            bus.put(y, t, base + g - 7 * dist, p, air=-13 + 10 * dist, big=-24 + 6 * dist)

    if on('birds'):
        r = rng('birds')
        birdset(ambA, [(.35, 'blackbird', 0, -.45, .2), (1.55, 'tit', -5, .6, .4), (2.35, 'robin', -3, .2, .5), (3.25, 'blackbird', -1, -.5, .2),
                       (4.0, 'sparrow', -4, .35, .1), (4.55, 'finch', -4, .7, .3), (5.45, 'wren', -8, -.15, .6), (5.75, 'sparrow', -6, .4, .1),
                       (6.25, 'blackbird', 0, -.4, .2), (6.95, 'tit', -6, .65, .4), (7.55, 'robin', -3, .15, .4)], r, lv('birds'))
        # a few worried ticks, then nothing: the last one ends right on the cue
        for i, t in enumerate((.62, .44, .30, .19, .09)):
            ambA.put(chirp([5.6, 3.6], .035, r), C.quiet - t, lv('birds') - 5 + i, -.4 if i % 2 else .3, air=-10)
        # wings: soft, quick flaps going away
        for w in range(3):
            t, p, rate = C.quiet + .02 + .16 * w, r.uniform(-.5, .5), r.uniform(9, 12)
            for i in range(9):
                m = S(.06)
                y = svf(noise(m, r, .5), 900 + 250 * r.random(), 1.0, 'bp') * np.hanning(m) ** 1.5
                ambA.put(norm(y), t, lv('birds') - 9 - 1.9 * i, np.clip(p * (1 + .15 * i), -1, 1), air=-10)
                t += 1 / rate * r.uniform(.9, 1.15)
        r = rng('dawnbirds')
        b0 = C.trees + 1.0
        birdset(ambB, [(b0, 'sparrow', -6, .4, .3), (b0 + .45, 'tit', -5, -.55, .4), (b0 + .95, 'blackbird', 0, .45, .2), (b0 + 1.75, 'finch', -4, -.65, .3),
                       (b0 + 2.15, 'robin', -3, .1, .4), (b0 + 3.35, 'blackbird', -1, -.45, .2), (b0 + 3.75, 'wren', -9, .6, .5),
                       (b0 + 4.25, 'tit', -7, .65, .5), (b0 + 4.75, 'blackbird', -4, .35, .5)], r, lv('birds'))
    if on('gulls'):
        r = rng('gulls')
        for t, d, f, p, g in ((2.75, .5, 1150, .5, 0), (3.2, .42, 1080, .55, -3), (5.0, .55, 1200, -.6, -4), (C.quiet - .85, .3, 1420, -.2, 1),
                              (C.quiet - .55, .28, 1460, -.4, 2), (C.quiet - .30, .27, 1500, -.6, 2)):
            ambA.put(gull(r, d, f), t, lv('gulls') + g, p, air=-6, big=-14)
        for t, d, f, p, g in ((C.sunrise + 2.4, .5, 1130, -.4, 0), (C.sunrise + 2.85, .4, 1080, -.3, -3)):
            ambB.put(gull(r, d, f), t, lv('gulls') + g, p, air=-6, big=-12)
    if on('mill'):
        r = rng('mill')

        def creak(dur, f1, f2):
            """Stick and slip in a wooden axle: clicks at 20 to 60 Hz ring the timber."""
            n = S(dur)
            u = np.linspace(0, 1, n)
            rate = 2.6 * (f1 + (f2 - f1) * np.sin(np.pi * u ** .8) + 3 * slow(n, r, 12, -1, 1))
            ph = np.cumsum(rate) / SR
            i = np.flatnonzero(np.diff(np.floor(ph)) > 0)
            i = np.clip(i + r.integers(-60, 60, i.size), 0, n - 1)
            x = np.zeros(n)
            x[i] = r.uniform(.5, 1, i.size)
            y = sum(g * svf(x, fc * (.86 + .28 * (rate / 2.6 - f1) / (f2 - f1)), q, 'bp') for fc, q, g in ((370, 14, 1), (690, 18, .9), (1180, 20, .6), (2150, 16, .3)))
            return norm(y * np.sin(np.pi * u) ** .7)
        for t, d, a, b, g in ((.9, .5, 24, 46, 0), (1.75, .33, 30, 58, -5), (3.7, .55, 22, 44, -1), (4.55, .3, 32, 55, -6), (6.5, .5, 24, 48, 0), (7.35, .35, 28, 56, -5),
                              (C.quiet + .5, .7, 17, 34, 0), (C.look + 1.3, .8, 14, 28, 0)):
            ambA.put(creak(d, a, b), t, lv('mill') + g, -.35, air=-8)
        for i in range(12):                                 # cloth sails pass by
            m = S(.42)
            y = svf(noise(m, r, 1.0, 60), 330, .9, 'bp') * np.hanning(m) ** 2
            ambA.put(norm(y), .5 + .93 * i, lv('mill') - 3 - (4 if i % 2 else 0), -.35, air=-12)

    if on('embers'):
        r = rng('embers')
        n = S(C.t38 + 3 - C.t28 + 2)
        t0 = C.t28 - 2
        out = np.zeros((2, n))
        t = .2
        while t < n / SR - .3:                              # crackle comes in little families
            p = r.uniform(-.9, .9)
            for i in range(int(r.integers(1, 9))):
                f = r.uniform(1100, 4200)
                struck(out, t, [f, f * 1.7, f * 2.6], [.012, .007, .004], [.5, .4, .3], r.random() ** 2.5 * .9 + .08, p, contact=.8, cdec=1500,
                       air=r.uniform(4000, 13000), r=r)
                t += r.exponential(.018)
            if r.random() < .22:                            # a deeper pop now and then
                struck(out, t, [r.uniform(260, 480), 900], [.05, .02], [.8, .3], .9, p, contact=.5, cdec=500, air=6000, r=r)
            t += r.exponential(.11)
        glow = np.stack([svf(noise(n, r, 1.0, 60), 420, .8, 'bp') * slow(n, r, 11, .05, 1) * slow(n, r, 3, .3, 1) for _ in range(2)])
        out = norm(out) + .3 * rmsnorm(glow, .05)
        ambB.put(out * env(n, [(0, 0), (2.5, 1), (n / SR - 4, 1), (n / SR, 0)], curve='cos'), t0, lv('embers') + 6, air=-10, big=-12)

    if on('rustle'):
        r = rng('rustle')
        # grass runs over the island: thousands of tiny leaf brushes sweeping across the picture
        n = S(2.6)
        out = np.zeros((2, n))
        for i in range(1500):
            t = r.beta(1.6, 2.6) * 2.4
            m = S(r.uniform(.006, .028))
            y = np.hanning(m) * svf(r.standard_normal(m), r.uniform(1700, 6500), 2.2, 'bp') * r.random() ** 1.6
            p = np.clip(-.9 + 1.8 * t / 2.2 + r.uniform(-.35, .35), -1, 1)
            a = S(t)
            gl, gr = pan2(p)
            out[0, a:a + m] += gl * y
            out[1, a:a + m] += gr * y
        ambB.put(rmsnorm(out), C.grass, lv('rustle') + 20, air=-10)

    # ============================================================ EFFECTS before the blast
    if on('sheep'):
        r = rng('sheep')
        fxA.put(bleat(r, .82, 200), 2.05, lv('sheep') - 5, -.3, air=-9)
        fxA.put(bleat(r, .7, 262, size=.88), 5.15, lv('sheep') - 8, .5, air=-5)
        fxA.put(bleat(r, .5, 232, happy=.7), C.look, lv('sheep') - 6, -.25, air=-7)     # a short question
        # small, nervous hops while the ground shakes
        def thud(size=1.0):
            q = np.zeros((2, S(.4)))
            for i, at in enumerate((.0, .03)):
                struck(q, at, np.array([112, 205, 350, 610]) / size ** .5, [.09, .06, .03, .015], [1, .55, .3, .2], .8 - .3 * i, 0, contact=.7, cdec=190, air=1900, r=r)
            m = S(.09)
            q[:, :m] += .16 * svf(noise(m, r, .2), 2300, 1.0, 'bp') * np.exp(-tt(m) / .022)          # grass
            return norm(q)
        for i, e in enumerate(film.nervous):
            fxA.put(thud(.9), e['t'] + .36, lv('sheep') - 9, e.get('pan', 0), air=-10)
            if i in (1, 3):
                fxA.put(bleat(r, .34, (262, 215)[i // 2], happy=.9, size=.9), e['t'] + .05, lv('sheep') - 6, e.get('pan', 0), air=-7)
        # home: each one lands, hops twice for joy, and says so
        for e in film.lands:
            soft = {'lands': 0, 'lands after a hop': -4}.get(e['what'], -8)
            fxC.put(thud(1.1 - .1 * e.get('sheep', 0)), e['t'], lv('sheep') - 3 + soft, e.get('pan', 0), air=-12)
        first = {e.get('sheep', 0): e for e in reversed(film.lands) if e['what'] == 'lands'}
        for k, (f0, sz, dl, d, g) in enumerate(((285, .86, .10, .60, -2), (215, 1.0, .22, .62, -5), (318, .8, .40, .50, -4))):
            if k in first:
                e = first[k]
                fxC.put(bleat(r, d, f0, happy=1.0, size=sz), min(e['t'] + dl, C.dur - .85), lv('sheep') + g, e.get('pan', 0), air=-9)

    if on('bubbles'):
        r = rng('soap')
        for i, e in enumerate(film.closes):
            fxA.put(bloop(r, 700 * (1, 1.19, 1.42)[i % 3]), e['t'], lv('bubbles') + 9, e.get('pan', 0) * 1.5, air=-8)
        for i, e in enumerate(film.pops):
            fxC.put(bubble_pop(r), e['t'], lv('bubbles') + 9, e.get('pan', 0), air=-10)

    if on('glint'):
        r = rng('glint')
        o = np.zeros((2, S(4)))
        for i, (f, a) in enumerate(((2637, .5), (3951, .4), (5274, .3), (7040, .2))):
            glass(o, .0 + .035 * i, f, a, .3 - .1 * i, r, ring=1.6)
        fxA.put(norm(o), C.glint, lv('glint') + 14, big=-8)
        # thin shimmer: bowed-glass bands, each wandering in pitch and strength
        n = S(C.contact - C.glint)
        sh = np.zeros((2, n))
        for f in (2217, 2349, 3322, 3520, 4699, 5274, 6645):
            for ch in range(2):
                x = r.standard_normal(n)
                sh[ch] += svf(x, f * (1 + .014 * slow(n, r, 5, -1, 1)), 70, 'bp') * slow(n, r, r.uniform(2, 6), .1, 1) * (2300 / f) ** .5
        d = C.contact - C.glint
        e = env(n, [(0, 0), (1.5, .25), (C.tremble - C.glint, .55), (C.slow - C.glint, 1), (C.hang - C.glint, .75), (d - .02, .5), (d, 0)], curve='cos')
        fxA.put(rmsnorm(sh) * e, C.glint, lv('glint') + 16, big=-12)

    if on('tremble'):
        r = rng('tremble')
        a, b = C.tremble - 3.0, C.contact
        n = S(b - a)
        x = np.stack([noise(n, r, 1.1, 28) for _ in range(2)])
        x[:] = .7 * x[:1] + .55 * x
        lumps = slow(n, r, 11, .1, 1) * slow(n, r, 3.2, .4, 1)
        low = svf(x, 62, 1.1, 'lp') * lumps
        ov = np.stack([filt(np.tanh(2.2 * norm(c) * 2), 'band', [110, 420], 1) for c in low])
        e = env(n, [(0, 0), (2.6, .12), (3.2, .45), (C.clouds - a, .8), (C.slow - a, 1), (C.hang - a, .3), (n / SR, .12)], curve='cos')
        fxA.put((.6 * rmsnorm(low) + 1.5 * rmsnorm(ov)) * e, a, lv('tremble') + 20)

    if on('pebbles'):
        r = rng('pebbles')
        n = S(C.hang - C.tremble)
        T_ = n / SR
        trem = .55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(slow(n, r, 3, 8, 15)) / SR))       # they jump with the shaking
        den = env(n, [(0, 14), (1.2, 26), (T_ - 1.2, 85), (T_ - .6, 60), (T_, 2)]) * (.4 + trem) * slow(n, r, 1.6, .4, 1.3)
        o = shower(n, r, den, (0, .42), .9, .16, (.1, .8), amp=env(n, [(0, .5), (T_ - .8, 1), (T_, .3)]))
        fxA.put(norm(o), C.tremble, lv('pebbles') + 2, air=-9)

    # the meteor. Rendered at its own speed, then read faster while it closes in and almost stopped at the hang.
    A = C.clouds - .7
    n = S(C.contact - A)
    ts = A + tt(n)
    slowdown = env(n, [(0, 1), (C.slow, 1), (C.slow + .12, .82), (C.hang - .08, .20), (C.hang, .15), (C.contact, .12)], t0=A, curve='cos')
    if on('meteor'):
        r = rng('meteor')
        dop = env(n, [(0, .62), (C.clouds, .70), (C.clouds + 1.2, .92), (C.slow, 1.45), (C.contact, 1.5)], t0=A, curve='exp')
        m = S(6.0)
        src = np.zeros((3, m))
        for i in range(3):
            x = noise(m, r, .9, 45)
            ro = np.tanh(1.3 * svf(x, 950 * slow(m, r, 7, .65, 1.5), .8) * slow(m, r, 27, .35, 1.25))
            howl = svf(x, 330 * slow(m, r, 2, .92, 1.1), 9, 'bp') + .7 * svf(x, 520 * slow(m, r, 2, .92, 1.1), 11, 'bp') + .4 * svf(x, 1240 * slow(m, r, 3, .9, 1.1), 9, 'bp')
            # rocket-like crackle: sudden steep fronts with slower release
            k = r.poisson(170 * 6.0)
            idx = r.integers(0, m, k)
            p = np.zeros(m)
            p[idx] = r.exponential(1, k) ** 1.5
            ker = np.exp(-np.arange(260) / 34.0) - .45 * np.exp(-np.arange(260) / 90.0)
            cr = fftconvolve(p, ker)[:m] * slow(m, r, 14, .1, 1)
            src[i] = .9 * rmsnorm(ro) + .95 * rmsnorm(howl) + .8 * rmsnorm(cr - cr.mean())
        v = warp(src, dop * slowdown)
        near = env(n, [(0, .012), (C.clouds - .03, .05), (C.clouds + .12, .22), (C.clouds + 1.2, .42), (C.slow - .25, 1), (C.slow, 1), (C.hang - .15, .22), (C.hang, .06),
                       (C.contact - .06, .02), (C.contact, .015)], t0=A, curve='exp')
        wide = env(n, [(0, .1), (C.clouds + .5, .35), (C.slow, 1.0), (C.contact, .3)], t0=A)
        bright = env(n, [(0, 500), (C.clouds, 1100), (C.clouds + 1.0, 2600), (C.slow - .1, 9500), (C.slow + .2, 3500), (C.hang, 450), (C.contact, 300)], t0=A, curve='exp')
        pn = np.interp(ts, [e['t'] for e in film.path], [e['pan'] for e in film.path])
        gl, gr = pan2(pn)
        y = np.stack([(v[0] + wide * v[1]) * gl, (v[0] + wide * v[2]) * gr]) * 1.2
        y = np.tanh(2.2 * svf(y, bright, .7) * near * 1.6)
        fxA.put(y, A, lv('meteor'), air=-14, big=-14)
        # the clouds tear: a double pressure front and a ripping rush of air
        m = S(1.6)
        tm = tt(m)
        o = np.zeros((2, m))
        for at, g in ((0, 1), (.055, .7)):
            q = np.maximum(tm - at, 0)
            o += g * (tm >= at) * ((1 - q / .009) * np.exp(-1.2 * q / .009) + .5 * (1 - q / .0025) * np.exp(-1.2 * q / .0025))
        for ch in range(2):
            o[ch] += .55 * svf(noise(m, r, .6, 60), env(m, [(0, 900), (.12, 3400), (.5, 1300), (1.6, 350)], curve='exp'), .9, 'bp') \
                * env(m, [(0, 0), (.004, .8), (.14, 1), (.45, .4), (1.55, 0)]) * slow(m, r, 26, .3, 1.2)
        fxA.put(norm(np.tanh(1.4 * o)), C.clouds, lv('meteor') - 2, -.2, big=-7, air=-10)

    if on('riser'):
        r = rng('riser')
        m = S(6)
        wt = np.minimum(tt(m) / (C.slow - A), 1.4)
        o = np.zeros((2, m))
        for i, st in enumerate((0, 1, 7, 12, 13, 19)):
            for ch in range(2):
                f = 146.8 * 2 ** ((st + 13 * wt ** 1.7 + .12 * slow(m, r, 4, -1, 1)) / 12)
                o[ch] += _saw_(f, r.random()) * (.75 ** (i // 2))
        o = svf(o, np.minimum(500 * 14 ** wt, 9000), 1.3) * (.45 + .55 * np.sin(2 * np.pi * np.cumsum(5 + 13 * wt) / SR) ** 2)
        o = warp(o, slowdown)
        e = env(n, [(0, 0), (.6, .06), (C.clouds + .8 - A, .22), (C.slow - .3 - A, .9), (C.slow - A, 1), (C.hang - .1 - A, .35), (C.hang + .1 - A, .07), (n / SR, .03)], curve='cos')
        fxA.put(rmsnorm(o[:, :n]) * e, A, lv('riser') + 14, big=-10)

    if on('contact'):
        r = rng('contact')
        o = np.zeros((2, S(.5)))
        for i in range(16):
            rock(o, 0 if i < 3 else r.exponential(.011), r.uniform(.1, .85), r.uniform(.5, 1), r.uniform(-.5, .5), r, air=17000, hard=2.2)
        for i in range(7):
            wood(o, r.exponential(.02), r.uniform(300, 1100), .5, r.uniform(-.5, .5), r, air=14000)
        t = tt(o.shape[1])
        o = norm(o) + .9 * (1 - t / .0011) * np.exp(-1.2 * t / .0011) + .7 * (1 - t / .006) * np.exp(-1.2 * t / .006)
        ph = 2 * np.pi * np.cumsum(70 + 260 * np.exp(-t / .012)) / SR
        o += .8 * np.sin(ph) * np.exp(-t / .035)
        fxA.put(norm(np.tanh(1.8 * o)), C.contact, lv('contact'), air=-12)

    if on('suck'):
        r = rng('suck')
        # into the contact: a backwards breath
        for t_end, d, g in ((C.contact, C.contact - C.hang - .02, 0), ):
            m = S(d)
            u = np.linspace(0, 1, m)
            y = np.stack([svf(noise(m, r, .7, 90), 260 * 9 ** u, 1.4, 'bp') for _ in range(2)]) * u ** 3.2 * (1 - np.exp(-(1 - u) * m / 90))
            fxA.put(norm(y), t_end - d, lv('suck') + 9 + g)
        # held breath: almost nothing, a faint glassy ring and the air being pulled in just before the blast
        d = h1 - h0
        m = S(d)
        u = np.linspace(0, 1, m)
        y = np.stack([svf(noise(m, r, .5, 90), 400 * 7 ** u, 1.6, 'bp') for _ in range(2)]) * (.012 + u ** 5)
        y = norm(y) * env(m, [(0, 0), (.03, 1), (d - .006, 1), (d, .1)])
        fxC.put(y, h0, lv('suck') - 8)

    # ============================================================ EFFECTS: blast in its own time, then slowed
    a = C.blast
    n = S(C.t28 + 4 - a)
    rate = env(n, [(0, 1), (s0 - .06, 1), (s0 + .22, .36), (s1 - .1, .30), (C.blast2 - .02, .95), (C.blast2, 1), (C.dur, 1)], t0=a, curve='cos')
    W = S(float(np.sum(rate)) / SR + .5)                    # length of the world in its own seconds
    if on('blast'):
        r = rng('blast')
        b = blast(W / SR, r)
        t = tt(W)
        # the island breaks in stages: smaller detonations inside the big one
        for at, g in ((.16, .5), (.33, .42), (.62, .5), (.95, .3)):
            bb = blast(1.5, r, 130, 45, .8, .4, 0)
            i = S(at)
            j = min(W - i, bb.shape[1])
            p = r.uniform(-.7, .7)
            b[:, i:i + j] += g * bb[:, :j] * np.array(pan2(p))[:, None] * 1.3
        b = np.tanh(1.5 * b) / 1.1 * env(W, [(0, 1.5), (.09, 1.35), (.30, .80), (.75, .62), (1.3, .60), (W / SR, .7)], curve='cos')
        fxB.put(warp(b, rate), a, lv('blast'), big=-10, air=-13)
    if on('tear'):
        r = rng('tear')
        fxC.put(tearing(r, 1.15), a, lv('tear'), air=-12, big=-16)
        fxC.put(tearing(r, .8), C.blast2, lv('tear') - 3, air=-12, big=-16)
        fxH.put(tearing(r, .8), C.slam, lv('tear') - 1, air=-12, big=-16)
    if on('passes'):
        r = rng('passes')
        for e in film.passes:
            t0, t1 = e['from'], max(e['to'], e['from'] + .3)
            if t1 - t0 > 1.1:
                t0 = t1 - 1.1
            fxC.put(passby(r, t1 - t0, e['panFrom'], e['panTo'], e['what']), t0, lv('passes') + 2 + 8 * (e['strength'] - .5), air=-14, big=-10)
    if on('waves'):
        r = rng('waves')                                   # the cubes change sides after each beat of the core
        for e in film.waves:
            m = S(min(2.8, e.get('until', e['t'] + 2.4) - e['t'] + .4))
            o = shower(m, r, env(m, [(0, 0), (.25, 25), (.9, 120), (1.5, 80), (m / SR - .2, 5), (m / SR, 0)]), (0, .28), 1.0, .5, (.3, .95), shape=1.4)
            fxC.put(norm(o), e['t'] + .1, lv('waves') + 6, big=-6, air=-10)
    if on('crown'):
        r = rng('crown')                                   # the crystal pushes out of the summit, one tone after another
        t0, t1, p = film.crown
        o = np.zeros((2, S(t1 - t0 + 1.4)))
        for i, m in enumerate((62, 66, 69, 74, 78, 81, 86, 90, 93)):
            glass(o, (t1 - t0) * .85 * (i / 8) ** .8, 440 * 2 ** ((m - 69) / 12), .35 + .05 * i, p + .5 * (-1) ** i * i / 9, r, ring=2.0)
        fxC.put(norm(o), t0, lv('crown') + 8, big=-6)
    if on('debris'):
        r = rng('debris')
        den = env(W, [(0, 0), (.10, 40), (.3, 95), (1.0, 110), (1.8, 80), (2.6, 60), (4.5, 30), (7, 8), (12, 2)])
        o = shower(W, r, den, (.02, 1.0), 1.0, .3, (.0, .9), amp=env(W, [(0, .7), (.5, 1), (2.5, .8), (6, .35)]), shape=2.0)
        fxB.put(np.tanh(1.6 * norm(warp(o, rate)) * 1.6), a, lv('debris'), big=-10, air=-9)
        # after the second blast: a new shower in normal time, thinning out into the quiet
        n2 = S(C.t28 + 4.5 - C.blast2)
        den = env(n2, [(0, 0), (.12, 50), (.5, 95), (1.5, 62), (3.0, 26), (5, 8), (8.4, 1)])
        o = shower(n2, r, den, (.0, .9), 1.0, .32, (.0, 1.0), amp=env(n2, [(0, 1), (1.5, .8), (4, .4), (8, .2)]), shape=1.9)
        fxC.put(np.tanh(1.5 * norm(o) * 1.5), C.blast2, lv('debris') - 1, big=-9, air=-9)
    if on('hiss'):
        r = rng('hiss')
        def steam(m, pts):
            o = np.zeros((2, m))
            for ch in range(2):
                x = noise(m, r, .2)
                o[ch] = svf(x, 3000 * slow(m, r, 4, .6, 1.6), 1.0, 'bp') * slow(m, r, 23, .15, 1) * slow(m, r, 6, .3, 1) \
                    + .5 * svf(x, 6500 * slow(m, r, 5, .8, 1.2), 2, 'bp') * slow(m, r, 31, .1, 1)
            return (rmsnorm(o) + .7 * rmsnorm(bubbles(m, r, 260, 500, 3500))) * env(m, pts, curve='cos')
        fxB.put(warp(steam(W, [(0, 0), (.35, 1), (1.2, .8), (3.5, .25), (7, 0), (20, 0)]), rate), a, lv('hiss') + 20, big=-10)
    if on('crystal'):
        r = rng('crystal')
        o = np.zeros((2, W))
        for i in range(70):
            glass(o, .03 + r.exponential(.9), r.uniform(900, 4800), r.uniform(.1, .6) ** 1.5, r.uniform(-1, 1), r, ring=r.uniform(.3, 1.2))
        fxB.put(norm(warp(o, rate)), a, lv('crystal') + 10, big=-6)
        o = np.zeros((2, S(5)))
        for i in range(34):
            glass(o, .02 + r.exponential(.8), r.uniform(1100, 5200), r.uniform(.1, .6) ** 1.5, r.uniform(-1, 1), r, ring=r.uniform(.4, 1.5))
        fxC.put(norm(o), C.blast2, lv('crystal') + 7, big=-6)
    if on('heart'):
        r = rng('heart')
        d = s1 - s0
        for i, k in enumerate((.10, .44, .76)):
            fxC.put(heartbeat(r, 50 + i), s0 + k * d, lv('heart') + i, big=-16)
        fxA.put(heartbeat(r, 48), C.hang + .02, lv('heart') - 7)
    if on('ringing'):
        r = rng('ringing')
        n3 = S(C.blast2 - s0 + .3)
        o = np.zeros((2, n3))
        for ch in range(2):
            for f, g in ((2380, 1), (2394, .7), (3570, .4), (4110, .25)):
                o[ch] += g * (.55 * np.sin(2 * np.pi * np.cumsum(f * (1 + .0015 * slow(n3, r, 6, -1, 1))) / SR + r.uniform(0, 6)) * slow(n3, r, 5, .5, 1)
                              + .5 * rmsnorm(svf(r.standard_normal(n3), f, 60, 'bp'), .5) * slow(n3, r, 7, .3, 1))
        e = env(n3, [(0, 0), (.25, 1), (1.4, .6), (n3 / SR - .5, .3), (n3 / SR - .3, 0)], curve='cos')
        fxC.put(rmsnorm(o) * e, s0, lv('ringing') + 20, big=-12)
    if on('blast2'):
        r = rng('blast2')
        # time sucks itself forward into it
        w = whoosh(r, .9, .9, -.3)
        fxC.put(w, C.blast2 - .9, lv('blast2') - 10)
        b = blast(5.5, r, 78, 24, .8, .6, 1.3)
        m = b.shape[1]
        t = tt(m)
        # core energy: a glowing, tearing growl that drops in pitch
        f = 48 + 170 * np.exp(-t / .22)
        gr = np.stack([_saw_(f * k, 0.1 * i) for i, k in enumerate((1.0, 1.007))])
        gr = np.tanh(2.5 * svf(gr, env(m, [(0, 7000), (.3, 1500), (1.2, 500), (5.5, 150)], curve='exp'), 2.0)) * env(m, [(0, 1), (.4, .7), (1.5, .2), (3.5, .01), (5.5, .0001)], curve='exp')
        b = np.tanh(1.5 * (b + .45 * gr * slow(m, r, 28, .5, 1.1))) / 1.1 * env(m, [(0, 1.4), (.10, 1.25), (.35, .8), (1.0, .65), (5.5, .7)], curve='cos')
        fxC.put(b, C.blast2, lv('blast2'), big=-7, air=-13)

    # ============================================================ EFFECTS: empty space
    if on('pulses'):
        r = rng('pulses')
        for i, p in enumerate(C.pulses):
            fxC.put(heartbeat(r, 46 + 2 * i, 1.25), p, lv('pulses') + 1.5 * i, big=-7)
            m = S(1.7)
            g = np.zeros((2, m))
            for f, a_ in ((73.4, .5), (146.8, .8), (220, .55), (293.7 * (1.0 if i < 2 else 1.06), .35), (440, .15)):
                for ch in range(2):
                    g[ch] += a_ * np.sin(2 * np.pi * f * r.uniform(.997, 1.003) * tt(m) + r.uniform(0, 6)) * slow(m, r, 8, .6, 1)
            e = env(m, [(0, 0), (.10, 1), (.45, .55), (1.65, 0)], curve='cos')
            fxC.put(norm(np.tanh(1.5 * g)) * e, p, lv('pulses') - 9 + 1.5 * i, big=-6)
    if on('ticks'):
        r = rng('ticks')
        n4 = S(C.t38 - C.t28 + 1)
        den = env(n4, [(0, 7), (3, 3.2), (8, 2.6), (n4 / SR, 9)])
        o = shower(n4, r, den, (0, .5), 1.0, .3, (.1, .9), shape=2.2)
        for i in range(7):
            glass(o, r.uniform(1, 9.5), r.uniform(1200, 3600), r.uniform(.05, .16), r.uniform(-.9, .9), r, ring=1.3)
        fxC.put(norm(o), C.t28, lv('ticks') + 8, big=-5)

    # ============================================================ EFFECTS: reform
    hits = C.hits
    R0, R1 = C.t38, C.slam
    n5 = S(R1 - R0)
    last = hits[-2][0]
    if on('pull'):
        r = rng('pull')
        u = tt(n5) / (R1 - R0)
        beat = .5 + .5 * np.cos(2 * np.pi * np.cumsum(1.2 + 7.5 * u ** 2.2) / SR)
        f = 36.7 * 2 ** (u ** 3 * 7 / 12)
        o = np.stack([_saw_(f * k, .3) + .7 * _saw_(2 * f * k2, .1) for k, k2 in ((1, 1.004), (1.005, .998))])
        o = svf(o, 170 + 1100 * u ** 2, 1.6) * (.35 + .65 * beat)
        e = env(n5, [(0, 0), (1.2, .5), (last - R0, 1), (R1 - R0 - .12, 1.4), (R1 - R0 - .03, .05), (R1 - R0, 0)], curve='cos')
        fxC.put(rmsnorm(o) * e, R0, lv('pull') + 20)
        # the first tug of the core at the very start of the act
        fxC.put(whoosh(r, .9, .5, .6), R0 - .15, lv('pull') + 1, big=-6)
    if on('gravel'):
        r = rng('gravel')
        tl = [R0] + [h[0] for h in hits]
        swell = np.zeros(n5)
        for x, y in zip(tl[:-1], tl[1:]):                   # each stretch rolls towards its hit
            i, j = S(x - R0), S(y - R0)
            v = np.linspace(0, 1, j - i)
            swell[i:j] = .30 + .7 * np.sin(np.pi * np.clip(v, 0, 1) ** 1.7) ** 1.2
        den = env(n5, [(0, 5), (1.5, 24), (5, 45), (last - R0, 95), (R1 - R0 - .25, 60), (R1 - R0, 0)]) * (.3 + swell)
        o = shower(n5, r, den, (.05, .7), .85, .15, (.05, .8), amp=swell, shape=1.7)
        # grinding: heavy faces dragging, stick and slip under it
        gr = np.zeros((2, n5))
        for ch in range(2):
            p = np.zeros(n5)
            idx = np.cumsum(r.exponential(1, 4000) / np.linspace(35, 110, 4000))
            idx = (idx[idx < n5 / SR - .1] * SR).astype(int)
            p[idx] = r.uniform(.2, 1, idx.size) ** 2
            z = fftconvolve(p, np.exp(-np.arange(700) / 120.) * r.standard_normal(700))[:n5]
            gr[ch] = sum(g * svf(z, fc * slow(n5, r, 4, .75, 1.3), 3, 'bp') for fc, g in ((170, 1.2), (340, 1), (760, .7), (1500, .35)))
        e = env(n5, [(0, 0), (1.0, .35), (last - R0, 1), (R1 - R0 - .15, .8), (R1 - R0 - .02, 0), (R1 - R0, 0)])
        fxC.put(norm(o) * e, R0, lv('gravel') + 3, air=-9, big=-15)
        fxC.put(rmsnorm(gr) * e * swell, R0, lv('gravel') + 15, air=-10)
    if on('whoosh'):
        r = rng('whoosh')
        side = 1
        prev = R0
        for h, p in hits[:-1]:
            lead = float(np.clip((h - prev) * .85, .24, .95))
            hp = film.hit_pan[hits.index((h, p))]
            side = np.sign(hp) if abs(hp) > .1 else side
            w = whoosh(r, lead, p, side * r.uniform(.6, 1))
            fxH.put(w, h - lead, lv('whoosh') - 10 + 8 * (p - .35), air=-14)
            side, prev = -side, h
        lead = min(1.15, R1 - last - .1)
        for sd, g in ((-.9, 0), (.9, -1), (0, 1)):
            fxH.put(whoosh(r, lead, .9, sd, tail=.03), R1 - lead, lv('whoosh') - 11 + g)
    order = ['boulder', 'gravel', 'slab', 'clay', 'wood', 'boulder', 'crystal', 'gravel', 'slab', 'wood', 'clay', 'boulder']
    if on('impacts'):
        r = rng('impacts')
        for i, (h, p) in enumerate(hits[:-1]):
            y = heavy_hit(r, p, order[i % len(order)])
            fxH.put(y, h, lv('impacts') - 9.0 + 13.5 * (p - .35), film.hit_pan[i] * .8, big=-13 + 5 * (p - .35), air=-9)
    if on('slam'):
        r = rng('slam')
        o = np.zeros((2, S(4.5)))
        m = o.shape[1]
        for k, g in (('boulder', 1), ('slab', .8), ('clay', .7), ('crystal', .5), ('gravel', .5)):
            y = heavy_hit(r, 1.0, k, 3.2)
            i = 0 if k in ('boulder', 'clay', 'slab') else S(r.uniform(.004, .03))
            o[:, i:i + y.shape[1]] += g * y[:, :m - i]
        o += .8 * blast(4.5, r, 95, 33, .8, .5, .2) * env(m, [(0, 1), (.4, .9), (1.6, .35), (4.4, .05)])
        o += .5 * shower(m, r, env(m, [(0, 0), (.1, 80), (.6, 60), (2, 14), (4.5, 1)]), (0, .8), .95, .15)
        fxH.put(np.tanh(1.5 * o) / 1.05 * env(m, [(0, 1.5), (.12, 1.35), (.35, .85), (1, .7), (4.5, .7)], curve='cos'), R1, lv('slam'), big=-11, air=-12)

    # ============================================================ EFFECTS: rebirth
    if on('cooling'):
        r = rng('cooling')
        m = S(4.6)
        o = np.zeros((2, m))
        for ch in range(2):
            x = noise(m, r, .3)
            o[ch] = svf(x, env(m, [(0, 5200), (1.2, 3400), (4.5, 1700)], curve='exp') * slow(m, r, 5, .7, 1.3), .9, 'bp') * slow(m, r, 21, .2, 1) * slow(m, r, 5, .35, 1)
        e = env(m, [(0, 0), (.35, 1), (1.0, .75), (2.2, .3), (4.5, 0)], curve='cos')
        fxC.put(rmsnorm(o) * e, R1 + .12, lv('cooling') + 20, big=-14)
        o = np.zeros((2, m))                                # stone ticks while it shrinks
        for i in range(46):
            at = .5 + 3.8 * r.beta(1.1, 1.9)
            f = r.uniform(1500, 5200)
            struck(o, at, f * np.array([1, 1.47, 2.31]), [.05, .03, .02], [.6, .4, .2], r.random() ** 2 * .8 + .1, r.uniform(-.8, .8), contact=.3, cdec=2500, air=11000, r=r)
        fxC.put(norm(o), R1, lv('cooling') + 3, air=-6, big=-12)
    if on('pops'):
        r = rng('pops')
        ts_ = sorted({round(e['t'], 3) for e in film.trees})
        pans = {round(e['t'], 3): e.get('pan', 0) for e in film.trees}
        house = film.house
        if len(ts_) < 3:                                    # own schedule: a playful, slightly swung run
            ts_ = [C.trees + x for x in (0, .17, .31, .50, .62, .78, 1.43)]
            house = house or (C.trees + .93, C.trees + 1.4, -.2)
        keep = []
        for x in ts_:
            if not keep or x - keep[-1] > .045:
                keep.append(x)
        scale = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90]
        for i, x in enumerate(keep):
            f = 440 * 2 ** ((scale[min(len(scale) - 1, int(i * (len(scale) - 1) / max(1, len(keep) - 1) * .85))] - 69) / 12)
            m = S(.35)
            t = tt(m)
            # cork-like: pitch jumps up as the air opens, plus a real wooden knock
            ph = 2 * np.pi * np.cumsum(f * (1 - .5 * np.exp(-t / .012))) / SR
            y = (np.sin(ph) + .22 * np.sin(2 * ph)) * np.exp(-t / .045) * np.minimum(1, t / .002)
            o = np.stack([y, y]) * .7
            wood(o, 0, f, .6, 0, r, ring=1.4)
            wood(o, .012, f * .5, .35, 0, r)
            for j in range(9):                              # leaves shake open
                at = .02 + r.exponential(.05)
                k = S(r.uniform(.008, .02))
                if S(at) + k < m:
                    o[:, S(at):S(at) + k] += .10 * np.hanning(k) * svf(r.standard_normal(k), r.uniform(2200, 5200), 2, 'bp')
            fxC.put(fades(norm(o), 0, .1), x, lv('pops') - r.uniform(0, 1.5), pans.get(round(x, 3), 0), air=-9)
        if house is not None:                               # the new building: three knocks and a settling thunk
            h0_, h1_, hp = house
            d = h1_ - h0_
            o = np.zeros((2, S(d + .8)))
            for at, f, a_ in ((0, 330, .5), (.24, 392, .55), (.46, 440, .6), (.66, 494, .7), (.84, 587, .8), (1, 196, 1.0), (1.01, 147, .8)):
                wood(o, at * d, f, a_, r.uniform(-.2, .2), r, ring=1.8)
            struck(o, d, [98, 170, 290], [.16, .1, .06], [1, .5, .3], .7, 0, contact=.5, cdec=120, air=1500, r=r)
            fxC.put(norm(o), h0_, lv('pops') + .5, hp, air=-8)
    if on('swarm'):
        r = rng('swarm')                                    # leaves and boards whirl up out of the ring and settle
        e1 = max([e['t'] for e in film.trees] + [C.trees + 1.5])
        n = S(e1 - C.trees + .5)
        o = np.zeros((2, n))
        for i in range(2600):
            t = C.trees * 0 + r.beta(1.7, 1.5) * (n / SR - .05)
            m = S(r.uniform(.006, .03))
            y = np.hanning(m) * svf(r.standard_normal(m), r.uniform(1300, 5600), 2.0, 'bp') * r.random() ** 1.7
            i0 = S(t)
            m = min(m, n - i0)
            gl, gr = pan2(np.clip(.8 * np.sin(2.4 * t + 1) + r.uniform(-.4, .4), -1, 1))
            o[0, i0:i0 + m] += gl * y[:m]
            o[1, i0:i0 + m] += gr * y[:m]
        fxC.put(rmsnorm(o) * env(n, [(0, .15), (.35, .8), (n / SR - .6, 1), (n / SR, 0)], curve='cos'), C.trees, lv('swarm') + 20, air=-9)

    # ============================================================ MUSIC
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    bar = 1.5
    beat = bar / 3

    def play(bus, r, kind, t, m, g, p=0.0, dur=3.0, hall=-9, **kw):
        y = mallet(hz(m), dur, r, **kw) if kind == 'mallet' else pluck(hz(m), dur, r, **kw)
        bus.put(y, t + r.uniform(-.004, .006), g, p, hall=hall)

    D5, E5, Fs5, G5, A5, B5 = 74, 76, 78, 79, 81, 83
    # the motif: seven notes, three quarter time.   D . F# | A . B | F# . E | A
    motif = [(0, D5, 0), (2, Fs5, -1.5), (3, A5, .5), (5, B5, -1), (6, Fs5, 0), (8, E5, -2), (9, 69, -.5)]
    if on('motif'):
        r = rng('motif')
        t0 = .6
        for b, m, g in motif:
            t = t0 + b * beat
            play(musA, r, 'mallet', t, m, lv('motif') + g, -.12)
            play(musA, r, 'pluck', t, m, lv('motif') + g - 6, .15, bright=3000)
        # it starts again, and freezes on its third note when the glint shows
        for b, m, g in motif[:2]:
            play(musA, r, 'mallet', t0 + (12 + b) * beat, m, lv('motif') + g - 1, -.12)
            play(musA, r, 'pluck', t0 + (12 + b) * beat, m, lv('motif') + g - 7, .15)
        play(musA, r, 'mallet', C.glint + .1, A5, lv('motif') - 6, -.1, bright=.4, hall=-3)
        play(musA, r, 'mallet', C.glint + .1, 70, lv('motif') - 8, .1, bright=.4, hall=-3)
        # aftermath: a lonely, minor memory of it, slower, with holes in it
        q = C.t28 + 2.0
        for dt, m, g in ((0, D5, -2), (1.35, 77, -4), (2.0, A5, -3), (5.75, D5, -5), (7.0, 77, -6), (7.75, E5, -5)):
            play(musB, r, 'mallet', q + dt, m, lv('motif') + g - 4.5, .1, dur=4, hall=-2, bright=.7)
    if on('accomp'):
        r = rng('accomp')
        chords = [(50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 66), (45, 57, 62, 64), (50, 57, 62, 66)]
        for i, ch in enumerate(chords):
            for j, k in enumerate((0, 2, 3, 1, 2, 3)):
                t = .6 + i * bar + j * beat / 2 * 1.0
                if t < C.glint:
                    play(musA, r, 'pluck', t, ch[k], lv('accomp') + (3 if j == 0 else -r.uniform(0, 3)), .35 - .1 * j, bright=1900)
    if on('pads'):
        r = rng('pads')
        for i, ch in enumerate([(50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 66), (45, 57, 62, 64)]):
            y = pad([hz(m) for m in ch], bar, r, cut=900, att=.7, rel=1.1)
            musA.put(rmsnorm(y), .1 + i * bar if i else 0.05, lv('pads') + 18, hall=-6)
        y = pad([hz(m) for m in (50, 57, 62, 66)], C.glint - 6.6 + .4, r, cut=850, att=.7, rel=1.4)
        musA.put(rmsnorm(y), 6.6, lv('pads') + 18, hall=-6)
    if on('dark'):
        r = rng('dark')
        # the bed darkens: D minor with a flat second, low strings and breath
        d = C.slow - C.glint
        y = pad([hz(m) for m in (38, 45, 50, 53)], d, r, att=3.5, rel=.7, det=.008, voices=3, cutenv=lambda n: env(n, [(0, 260), (4, 420), (d, 1500), (d + .7, 200)], curve='exp'))
        musA.put(rmsnorm(y), C.glint, lv('dark') + 20, hall=-8)
        d2 = C.slow - C.look
        y = pad([hz(m) for m in (51, 57, 58, 63)], d2, r, att=4.0, rel=.6, det=.01, voices=3, vib=.004, cutenv=lambda n: env(n, [(0, 400), (d2, 2600), (d2 + .6, 200)], curve='exp'))
        musA.put(rmsnorm(y), C.look, lv('dark') + 16, hall=-7)
        # after the storm: two hollow open fifths, far away
        y = pad([hz(m) for m in (50, 57, 64)], 5.0, r, cut=620, att=2.5, rel=3.0, voices=3)
        musB.put(rmsnorm(y), C.t28 + 1.2, lv('dark') + 11, hall=-5)
        y = pad([hz(m) for m in (46, 53, 62)], C.t38 - C.t28 - 6, r, cut=620, att=2.0, rel=2.0, voices=3)
        musB.put(rmsnorm(y), C.t28 + 6.0, lv('dark') + 11, hall=-5)

    if on('build'):
        r = rng('build')
        # harmony moves with the hits: Dm Dm F F Gm Gm Bb Bb C C A A, then D major on the slam
        H = [(38, 57, 62, 65), (38, 57, 62, 69), (41, 57, 60, 65), (41, 60, 65, 69), (43, 58, 62, 67), (43, 62, 67, 70), (46, 58, 65, 70), (46, 65, 70, 74),
             (48, 64, 67, 72), (48, 67, 72, 76), (45, 64, 69, 74), (45, 69, 73, 76)]
        mel = [62, 65, 69, 70, 65, 64, 57]                  # the motif again, in minor, as an engine
        q = 0
        for i, (h, p) in enumerate(hits[:-1]):
            nxt = hits[i + 1][0]
            gap = nxt - h
            ch = H[min(len(H) - 1, i)]
            # tuned drum under every hit
            m = S(1.3)
            f = hz(ch[0])
            f = f * 2 if f < 70 else f
            t = tt(m)
            y = sum(a_ * np.sin(2 * np.pi * np.cumsum(f * k * (1 + .06 * np.exp(-t / .03))) / SR) * np.exp(-t / d_) for k, a_, d_ in
                    ((1, 1, .32), (1.5, .55, .22), (1.99, .4, .18), (2.44, .25, .12))) * np.minimum(1, t / .003)
            y = y + .5 * filt(noise(m, r, .5), 'low', 900) * np.exp(-t / .02) * np.minimum(1, t / .002)
            musH.put(norm(y), h, lv('build') - 3 + 5 * p, 0, hall=-8)
            # chord swells into the next hit
            v = (i + 1) / 12
            y = pad([hz(x) for x in ch], gap, r, att=max(.12, gap * .75), rel=.35, det=.007, voices=3,
                    cutenv=lambda n, v=v, gap=gap: env(n, [(0, 350 + 350 * v), (gap, 1100 + 3000 * v), (gap + .35, 300)], curve='exp'))
            musB.put(rmsnorm(y), h, lv('build') + 2 + 6 * v, hall=-9)
            # engine: the gap is always cut into equal notes, so it locks to every hit and speeds up by itself
            if i < 11:
                k = max(2, int(round(gap / (.27 - .13 * v))))
                for j in range(k):
                    x = mel[q % 7] + (12 if i >= 7 and j % 2 else 0) + (ch[0] % 12 == 5 and mel[q % 7] == 64) * 1
                    q += 1
                    g = lv('build') - 3 + 5 * v + (2 if j == 0 else -r.uniform(0, 2.5))
                    play(musB, r, 'pluck', h + gap * j / k, x, g, .4 * (-1) ** j, dur=.9, hall=-12, bright=2400 + 1800 * v, t60=.8)
                    if i >= 4:
                        play(musB, r, 'mallet', h + gap * j / k, x - 12, g - 4, -.3 * (-1) ** j, dur=.7, hall=-14)
        # a drum roll grows through the last held breath
        t, k = last + .12, 0
        while t < R1 - .13:
            u = (t - last) / (R1 - last)
            m = S(.4)
            z = tt(m)
            f = 73.4 * (1.5 if k % 2 else 2.0)
            y = (np.sin(2 * np.pi * np.cumsum(f * (1 + .1 * np.exp(-z / .02))) / SR) + .5 * filt(noise(m, r, .4), 'low', 1300) * np.exp(-z / .012)) * np.exp(-z / .10) * np.minimum(1, z / .002)
            musB.put(norm(y), t, lv('build') - 12 + 10 * u, .3 * (-1) ** k, hall=-9)
            t += .115 - .045 * u
            k += 1

    if on('bloom'):
        r = rng('bloom')
        lb = lv('bloom')
        # the slam opens into a wide D major
        y = pad([hz(m) for m in (38, 50, 57, 62, 66, 69)], 1.2, r, att=.03, rel=2.4, det=.007, voices=4, cutenv=lambda n: env(n, [(0, 3200), (.6, 1500), (n / SR, 420)], curve='exp'))
        musB.put(rmsnorm(y), R1, lb + 6, hall=-5)
        g0 = C.sunrise - 2 * bar                            # so that the third bar of the motif opens with the sun
        # warm harmony: D | Bm7 | Gmaj7 A | Em7 A7 | Dmaj9
        prog = [(g0 - .35, bar + .3, (50, 57, 62, 66), 900, -3), (g0 + bar - .05, bar, (47, 54, 57, 62, 66), 1150, -1.5), (C.sunrise - .15, 2 * beat, (43, 55, 59, 62, 66, 71), 2100, 1),
                (C.sunrise + 2 * beat - .05, beat, (45, 57, 62, 64, 69), 2000, 1), (g0 + 3 * bar - .05, 2 * beat, (40, 55, 59, 62, 67, 71), 2000, .5),
                (g0 + 3 * bar + 2 * beat - .05, beat, (45, 55, 61, 64, 69), 1900, .5), (g0 + 4 * bar - .03, .5, (38, 50, 57, 62, 66, 69, 74), 1700, -2)]
        for i, (t, d, ch, c, g) in enumerate(prog):
            fin = i == len(prog) - 1
            y = pad([hz(m) for m in ch], d, r, cut=c, att=.45 if not fin else .25, rel=.8 if not fin else 1.75, voices=3, vib=.0025, formant=(i >= 2))
            musB.put(rmsnorm(y), t, lb - 2 + g, hall=-6)
        # the motif in full, octaves and thirds, now with an ending
        full = [(0, D5, 62, 0), (2, Fs5, 66, -1), (3, A5, 66, 0), (5, B5, 74, -1), (6, Fs5 + 12, 79, 1.5), (8, E5 + 12, 73, 0), (9, 79, 71, 0), (10, E5, 67, -1), (11, 73, 64, -1), (12, D5, 66, 1)]
        for b, m, lo, g in full:
            t = g0 + b * beat
            hi = b >= 6
            play(musB, r, 'mallet', t, m, lb + g, -.1, dur=3.2)
            play(musB, r, 'pluck', t, m, lb + g - 5, .15, dur=3.0, bright=3400)
            play(musB, r, 'mallet', t, lo, lb + g - 6, -.3)
            if hi and m < 88:
                play(musB, r, 'mallet', t, m + 12, lb + g - 10, .3, bright=.6)
            if hi:
                play(musB, r, 'pluck', t, m - 12, lb + g - 6, .3, dur=3.0)
        # broken chords underneath
        arps = [(50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 66), (45, 57, 62, 64), (40, 55, 59, 67), (45, 55, 61, 64)]
        for i in range(24):
            t = g0 + i * beat / 2
            b = i // 2
            c = arps[0] if b < 3 else arps[1] if b < 6 else arps[2] if b < 8 else arps[3] if b < 9 else arps[4] if b < 11 else arps[5]
            start = i in (0, 6, 12, 16, 18, 22)
            k = 0 if start else (1, 2, 3, 2)[i % 4]
            play(musB, r, 'pluck', t, c[k], lb - 6.5 + (3 if start else -r.uniform(0, 2)) + min(2, i * .12), .4 * np.sin(i * 1.3), bright=2200, dur=2.4)
        # resting place: D major with the ninth, rolled upwards
        for i, m in enumerate((38, 50, 57, 62, 66, 69, 74, 78, 81, 86)):
            play(musB, r, 'pluck' if i < 6 else 'mallet', g0 + 12 * beat + .048 * i, m, lb - 5 - .5 * i, -.4 + .09 * i, dur=1.9, hall=-5)
    return B


from dsp import _saw as _saw_


# ---------------------------------------------------------------- output
def write_wav(path, x):
    y = np.round(np.clip(x, -1, 1) * 8388607).astype(np.int32).T.reshape(-1)
    b = y.astype('<i4').view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--set', nargs='*', default=[], help='name=dB, relative to the built-in level')
    ap.add_argument('--solo', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--cues', default=os.path.join(HERE, '..', 'cues.json'))
    ap.add_argument('--events', default=os.path.join(HERE, '..', 'events.json'))
    a = ap.parse_args()
    t0 = time.time()
    L = dict(LEVELS)
    acts = dict(ACTS)
    for s in a.set:
        k, v = s.split('=')
        d = L if k in L else acts if k in acts else sys.exit(f'unknown level "{k}". Known: {", ".join([*L, *acts])}')
        d[k] += float(v)
    C = Cues(a.cues)
    ev = read_events(a.events)
    film = Film(a.events, C)
    print('cues', C.used, '| events:', len(ev))
    N = S(C.dur)
    B = build(C, ev, L, set(a.solo.split(',')) if a.solo else None, film)
    print(f'built {time.time() - t0:.1f} s')
    irs = {
        # open air near the ground, close scattered reflections
        'air': make_ir('air', (.5, .7, .8, .7, .5, .3), .02, 14, (.008, .07), .8),
        # the sky: long, dark, with far echo clouds
        'big': make_ir('big', (5.0, 5.4, 4.8, 3.4, 1.9, .9), .09, 16, (.02, .19), .55, ((.42, .35, .16), (.78, .28, .24), (1.25, .18, .34))),
        'hall': make_ir('hall', (2.2, 2.7, 2.8, 2.3, 1.6, .9), .03, 12, (.012, .08), .4),
    }
    irs['big'] = filt(irs['big'], 'high', 70, 1)
    stems = {'ambience': np.zeros((2, N)), 'effects': np.zeros((2, N)), 'music': np.zeros((2, N))}
    for k, b in B.items():
        stems[{'am': 'ambience', 'fx': 'effects', 'mu': 'music'}[k[:2]]] += b.render(irs)
    f = env(N, [(0, 0), (.12, 1), (C.dur - .9, 1), (C.dur - .02, 0), (C.dur, 0)], curve='cos')
    # act faders move slowly, except inside the held breath before the blast
    h0, h1 = C.hush
    sw = {'omen': (C.act['omen']['from'] - .5, 1.0), 'fall': (C.act['fall']['from'] - .3, 1.0), 'impact': (h0, h1 - h0),
          'aftermath': (C.t28 - 1, 1.5), 'reform': (C.t38 - .3, 1.2), 'rebirth': (C.slam + 1.0, 1.0)}
    pts = [(0, acts['calm'])]
    for k, (t, d) in sw.items():
        pts += [(t, pts[-1][1]), (t + d, acts[k])]
    f = f * db(env(N, pts + [(C.dur, acts['rebirth'])], curve='cos'))
    for k in stems:
        stems[k] = filt(stems[k], 'high', 24, 2) * f * db(L[k])
    mix = sum(stems.values())
    if a.solo:
        write_wav(a.out or os.path.join(HERE, 'solo.wav'), mix)
        print('solo peak', np.abs(mix).max())
        return
    # loudness and true peak: one gain curve for the mix, applied to every stem, so stems still add up to the mix
    # First the bass alone is held down (below 170 Hz, zero phase), so that the big booms do not push away the middle, which is
    # all a phone can play. Then the limiter for everything.
    sos = butter(2, 170, 'low', fs=SR, output='sos')
    low = {k: sosfiltfilt(sos, v, axis=1) for k, v in stems.items()}
    g = db(TARGET_LUFS - lufs(mix))
    for _ in range(2):
        lg = limiter_gain(sum(low.values()) * g, CEILING - 5.5, look=.006, rel=.22)
        y = mix + sum(low.values()) * (lg - 1)
        g *= db(TARGET_LUFS - lufs(y * g * limiter_gain(y * g, CEILING)))
    lg = limiter_gain(sum(low.values()) * g, CEILING - 5.5, look=.006, rel=.22)
    for k in stems:
        stems[k] = stems[k] + low[k] * (lg - 1)
    mix = sum(stems.values())
    print(f'bass held down by up to {-20 * np.log10(lg.min()):.1f} dB')
    for _ in range(3):
        lim = limiter_gain(mix * g, CEILING)
        g *= db(TARGET_LUFS - lufs(mix * g * lim))
    lim = limiter_gain(mix * g, CEILING)
    out = os.path.dirname(a.out) if a.out else HERE
    for k in stems:
        stems[k] = stems[k] * g * lim
        write_wav(os.path.join(out, k + '.wav'), stems[k])
    mix = sum(stems.values())
    write_wav(a.out or os.path.join(HERE, 'mix.wav'), mix)
    print(f'gain {20 * np.log10(g):.1f} dB, deepest limiting {20 * np.log10(lim.min()):.1f} dB, {lufs(mix):.2f} LUFS, '
          f'true peak {20 * np.log10(truepeak_env(mix).max()):.2f} dB, {mix.shape[1]} samples, {time.time() - t0:.1f} s')


if __name__ == '__main__':
    main()
