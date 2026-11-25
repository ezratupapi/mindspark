import numpy as np, soundfile as sf, os
from scenes import SCENES
from render import scene_duration, vo_info, LEAD
SR = 24000
rng = np.random.default_rng(7)
starts, t = [], 0.0
for s in SCENES:
    starts.append(t); t += round(scene_duration(s) * 30) / 30
total = t
N = int(total * SR) + SR
vo = np.zeros(N); sfx = np.zeros(N); duck = np.zeros(N)

def add(buf, x, at):
    i = int(at * SR); j = min(N, i + len(x)); buf[i:j] += x[:j - i]

def env(n, a=0.005, r=None):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r: nr = int(r * SR); e[-nr:] *= np.linspace(1, 0, nr)
    return e

def whoosh(d=0.4):
    n = int(d * SR); x = rng.standard_normal(n)
    k = np.linspace(0, 1, n); out = np.zeros(n); y = 0
    for i in range(n):
        a = 0.02 + 0.25 * np.sin(np.pi * k[i]); y += a * (x[i] - y); out[i] = y
    return out * np.sin(np.pi * k) ** 2 * 1.6

def bell(f=1320, d=0.9):
    tt = np.arange(int(d * SR)) / SR
    return (np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*f*2.01*tt)) * np.exp(-tt*6) * 0.25

def honk(d=0.35):
    tt = np.arange(int(d * SR)) / SR; f = 330 - 60 * tt
    ph = 2*np.pi*np.cumsum(f)/SR
    x = np.sign(np.sin(ph)) * 0.5 + np.sin(2*ph) * 0.3
    return x * env(len(tt), 0.01, 0.08) * 0.22

def crack():
    n = int(0.12*SR); return rng.standard_normal(n) * np.exp(-np.arange(n)/SR*45) * 0.5

def hiss(d=1.2):
    n = int(d*SR); x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(6)/6, 'same')
    return x * env(n, 0.05, 0.6) * 0.25

def sting():
    tt = np.arange(int(1.6*SR))/SR; out = 0
    for f in (261.6, 329.6, 392.0, 523.3):
        out = out + np.sin(2*np.pi*f*tt) * np.exp(-tt*2.5)
    return out * 0.12

for s, st in zip(SCENES, starts):
    k = s["key"]
    a, d = vo_info(k)
    if a is not None:
        if a.ndim > 1: a = a.mean(1)
        add(vo, a, st + LEAD)
        add(duck, np.ones(len(a) + int(0.3*SR)), st + LEAD - 0.1)
    if st > 0: add(sfx, whoosh(), st - 0.15)
    if s["era"]: add(sfx, bell(), st + 0.15)
    if k == "title": add(sfx, sting(), st)
    if k == "knight":
        for tv in (0.6, 2.0, 3.4): add(sfx, honk(), st + LEAD + tv)
    if k == "jazz": add(sfx, crack(), st + LEAD + 1.4)
    if k == "robot": add(sfx, hiss(), st + LEAD + 3.0)
    if k == "egypt": add(sfx, crack()*0.6, st + LEAD + 2.9)
    if k == "end": add(sfx, bell(1760, 1.2), st + 0.2)

# music: quirky pizzicato loop, 104 bpm
bpm = 104; beat = 60/bpm
def pluck(f, d=0.28, amp=0.18):
    tt = np.arange(int(d*SR))/SR
    return (np.sin(2*np.pi*f*tt) + 0.3*np.sin(4*np.pi*f*tt)) * np.exp(-tt*14) * amp
mus = np.zeros(N)
prog = [(261.63, [0,4,7,12]), (220.0, [0,3,7,12]), (174.61, [0,4,7,12]), (196.0, [0,4,7,10])]
pattern = [0, 2, 1, 3, 2, 1, 3, 2]
i = 0; tm = 0.0
while tm < total:
    bar = int(tm / (4*beat)) % 4
    root, iv = prog[bar]
    step = int(round(tm / (beat/2))) % 8
    note = root * 2 ** (iv[pattern[step]] / 12)
    add(mus, pluck(note), tm)
    if step in (0, 4): add(mus, pluck(root/2, 0.5, 0.28), tm)
    if step % 2 == 1:
        n = int(0.03*SR); add(mus, rng.standard_normal(n)*np.exp(-np.arange(n)/SR*150)*0.05, tm)
    tm += beat/2
# music level: duck under voice, fade out during space zoom, back for end card
sm = np.convolve(duck > 0, np.ones(int(0.15*SR))/int(0.15*SR), 'same')
level = 0.85 - 0.55 * sm
sp = SCENES.index(next(s for s in SCENES if s["key"]=="space"))
a0 = int((starts[sp]+LEAD+vo_info("space")[1]*0.55)*SR); a1 = int(starts[sp+1]*SR)
level[a0:a1] *= np.linspace(1, 0.15, a1-a0)
mus *= level
mix = vo * 1.0 + sfx + mus
mix = mix[:int(total*SR)]
fade = int(1.2*SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix /= max(1e-9, np.max(np.abs(mix))) / 0.95
sf.write("soundtrack.wav", mix, SR)
print("total", round(total, 2))
