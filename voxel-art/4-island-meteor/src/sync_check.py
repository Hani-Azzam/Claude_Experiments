"""Decodes sound and picture out of a finished film and compares the moment each blow is seen with the moment it is heard.
python3 sync_check.py <film.mp4>      Reads ../cues.json. The picture changes on whole frames, so up to 33 ms is one frame."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt
here = os.path.dirname(os.path.abspath(__file__))
cues = json.load(open(os.path.join(here, '..', 'cues.json')))
f = sys.argv[1]
W, H, SR = 90, 160, 48000
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W).astype(float)
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
print(len(v), 'frames,', len(a) / SR, 's of sound')
d = np.r_[0, np.abs(np.diff(v, axis=0)).mean((1, 2))]
b = np.r_[0, np.maximum(np.diff(v, axis=0), 0).mean((1, 2))]     # how much light is added from one frame to the next
y = (sosfilt(butter(4, 300, 'high', fs=SR, output='sos'), a.sum(1)) ** 2)
c = np.r_[0, np.cumsum(y)]
worst = 0
for name, t in [('contact', 19.0), ('main blast', 19.35), ('second blast', 24.0)] + [(f'hit {h["power"]}', h['t']) for h in cues['hits']]:
    k = np.arange(int(round((t - .05) * 1000)), int(round((t + .05) * 1000)))
    e = lambda q: c[(q * SR // 1000)]
    j = np.log((e(k + 6) - e(k) + 1e-3) / (e(k) - e(k - 6) + 1e-3))
    ta = k[int(np.argmax(j))] / 1000
    i = np.arange(int(round(t * 30)) - 3, int(round(t * 30)) + 5)
    s = b[i] - b[i - 1]
    ti = i[int(np.argmax(s))] / 30
    worst = max(worst, abs(ta - ti))
    print(f'{name:13s} cue {t:6.2f}   seen {ti:7.3f}   heard {ta:7.3f}   apart {1000 * (ta - ti):+5.0f} ms   (change of picture {d[int(round(ti * 30))]:.1f})')
print(f'largest distance {worst * 1000:.0f} ms')
