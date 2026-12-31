"""Counts large flashes and looks for sudden jumps in a finished film or a folder of frames.
python3 flash_check.py <film.mp4 | framesDir>      A flash: relative luminance rises by 0.1 or more on over 25 % of the picture
(from a dark side below 0.8) inside a sixth of a second. An own test after the usual three-per-second rule, not a certified tool."""
import subprocess, sys
import numpy as np
W, H = 54, 96
src = sys.argv[1]
cmd = ['ffmpeg', '-v', 'error', '-i', src] if src.endswith('.mp4') else ['ffmpeg', '-v', 'error', '-framerate', '30', '-i', src + '/%05d.png']
raw = subprocess.run(cmd + ['-vf', f'scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3) / 255.0
lin = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
L = lin @ np.array([.2126, .7152, .0722])
n = len(L)
starts, last = [], -99
for i in range(1, n):
    lo = L[max(0, i - 5):i].min(0)
    share = np.mean((L[i] - lo >= .1) & (lo < .8))
    if share > .25 and i - last > 5:
        starts.append((round(i / 30, 2), round(float(share), 2)))
    if share > .25:
        last = i
t = [s for s, _ in starts]
print(n, 'frames; large flashes:', starts)
print('most within any one second:', max([sum(a <= b < a + 1 for b in t) for a in t] or [0]))
d = np.abs(np.diff(x.mean(3), axis=0)).mean((1, 2)) * 255
med = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(n - 1)])
j = np.argsort(-(d / (med + .5)))[:14]
print('strongest jumps against their surroundings (time, levels, ratio):', sorted((round((i + 1) / 30, 2), round(float(d[i]), 1), round(float(d[i] / (med[i] + .5)), 1)) for i in j))
print('frames equal to the one before:', [(i + 1) for i in range(n - 1) if d[i] < .02][:20], '| mean level min', round(float(x.mean((1, 2, 3)).min() * 255), 1))
