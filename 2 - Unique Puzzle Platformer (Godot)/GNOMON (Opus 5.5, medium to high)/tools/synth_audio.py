"""Offline synthesis of every sound in GNOMON. Run: py -3.11 tools/synth_audio.py assets/audio"""
import numpy as np, wave, sys, os

SR = 44100
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/audio"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.005, d=0.1, s=0.6, r=0.2):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(na, 1)
    e[:na] = np.linspace(0, 1, na)
    e[na:na + nd] = np.linspace(1, s, len(e[na:na + nd]))
    if nr > 0:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lowpass(x, cutoff):
    # one-pole, vectorised via cumulative filter (loop in python is fine for short sfx)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def fft_filter(x, lo=0, hi=SR / 2):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # soft edges
    return np.fft.irfft(X * m, len(x))


def reverb(x, dur=1.8, mix=0.25, damp=3000):
    n = int(dur * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6.9 / dur))
    ir = fft_filter(ir, 80, damp)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    L = len(x) + n
    N = 1 << int(np.ceil(np.log2(L)))
    wet = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:L]
    dry = np.concatenate([x, np.zeros(n)])
    return dry * (1 - mix) + wet * mix * 0.5


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


def trim_tail(x, thresh=0.0008):
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    end = min(len(x), idx[-1] + int(0.02 * SR))
    y = x[:end].copy()
    f = min(len(y), int(0.02 * SR))
    y[-f:] *= np.linspace(1, 0, f)
    return y


def save(name, x, peak=0.9, stereo=False):
    x = norm(x, peak)
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("wrote", name, round(len(x) / SR, 2), "s")


def bell(freq, dur=3.0, bright=1.0):
    t = t_(dur)
    partials = [(0.5, 0.6, 1.2), (1.0, 1.0, 1.0), (2.0, 0.55, 1.6), (2.76, 0.45, 2.2), (5.4, 0.25 * bright, 3.5), (8.93, 0.12 * bright, 5.0)]
    y = np.zeros_like(t)
    for ratio, amp, dk in partials:
        y += amp * np.sin(2 * np.pi * freq * ratio * t + rng.random() * 6) * np.exp(-t * dk * 1.2)
    y *= np.minimum(1, t / 0.002)
    return y


def pluck(freq, dur=2.0, damp=0.996, bright=0.5):
    n = int(dur * SR)
    N = int(SR / freq)
    buf = rng.uniform(-1, 1, N)
    buf = lowpass(buf, 2000 + 6000 * bright) if N > 4 else buf
    y = np.zeros(n)
    idx = 0
    prev = 0.0
    for i in range(n):
        v = buf[idx]
        nxt = buf[(idx + 1) % N]
        buf[idx] = damp * 0.5 * (v + nxt)
        y[i] = v
        idx = (idx + 1) % N
    return y


def mx(*xs):
    n = max(len(x) for x in xs)
    out = np.zeros(n)
    for x in xs:
        out[:len(x)] += x
    return out


def noise(dur):
    return rng.standard_normal(int(dur * SR))


# ---------------------------------------------------------------- SFX
# Jump: a small bronze "tink" + upward air
t = t_(0.28)
tink = bell(1320, 0.28, 0.6) * 0.35
air = fft_filter(noise(0.28), 900, 5000) * np.exp(-t * 14) * 0.25
sweep = np.sin(2 * np.pi * (300 * t + 900 * t * t)) * np.exp(-t * 18) * 0.35
save("jump", reverb(tink + air + sweep, 0.5, 0.15), 0.6)

# Land: soft thud + faint ring
t = t_(0.3)
thud = np.sin(2 * np.pi * 90 * t * np.exp(-t * 8)) * np.exp(-t * 22)
grit = fft_filter(noise(0.3), 200, 2500) * np.exp(-t * 35) * 0.4
ring = bell(880, 0.3, 0.3) * 0.08
save("land", thud + grit + ring, 0.55)

# Footsteps: tiny metallic taps
for k, f in enumerate((2400, 2150)):
    t = t_(0.09)
    tap = fft_filter(noise(0.09), 1500, 7000) * np.exp(-t * 90) * 0.5 + np.sin(2 * np.pi * f * t) * np.exp(-t * 70) * 0.25
    save("step%d" % k, tap, 0.3)

# Cast (departure): reversed inky whoosh dissolving
t = t_(0.35)
wh = fft_filter(noise(0.35), 300, 3500) * (t / 0.35) ** 2
low = np.sin(2 * np.pi * 70 * t) * (t / 0.35) ** 3 * 0.6
cast = np.concatenate([wh + low, np.zeros(10)])
# Cast arrival: soft "fwump" + shimmer
t2 = t_(0.6)
fw = fft_filter(noise(0.6), 150, 1800) * np.exp(-t2 * 12) * 0.9
sh = sum(np.sin(2 * np.pi * f * t2 + rng.random() * 6) for f in (1760, 2217, 2637)) * np.exp(-t2 * 7) * 0.12
arr = fw + sh
# the game plays cast as one sound: short pre-swell then arrival (pre-swell is short to stay responsive)
pre = cast[-int(0.08 * SR):]
save("cast", reverb(np.concatenate([pre, arr]), 1.2, 0.3), 0.8)

# Cloth pass: fabric flutter
t = t_(0.45)
fl = fft_filter(noise(0.45), 400, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)) * np.exp(-t * 7)
save("cloth", fl, 0.6)

# Denied cast: dull wooden click
t = t_(0.12)
dn = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 60) + fft_filter(noise(0.12), 500, 2000) * np.exp(-t * 80) * 0.3
save("deny", dn, 0.35)

# Glint pickup: sparkle chime (bright rising arpeggio)
y = np.zeros(int(0.9 * SR))
for i, f in enumerate((1568, 1976, 2349, 3136)):
    o = int(i * 0.035 * SR)
    b = bell(f, 0.9 - i * 0.035, 1.2) * 0.4
    y[o:o + len(b)] += b[: len(y) - o]
save("glint", reverb(y, 1.2, 0.35), 0.55)

# Checkpoint: mellow bell
save("checkpoint", trim_tail(reverb(mx(bell(523.25, 3.5, 0.8), bell(784, 3.0, 0.4) * 0.4), 2.5, 0.35)), 0.7)

# Death: clock ticks + reversed swell
t = t_(0.5)
y = np.zeros(int(0.5 * SR))
for i, o in enumerate((0.0, 0.12, 0.24)):
    tk = fft_filter(noise(0.05), 2000, 8000) * np.exp(-t_(0.05) * 120) * (1 - i * 0.2)
    s = int(o * SR)
    y[s:s + len(tk)] += tk
swell = bell(392, 0.5, 0.5)[::-1] * 0.25
y[: len(swell)] += swell
save("death", reverb(y, 0.8, 0.2), 0.6)

# Respawn: soft rising two-note
y = np.zeros(int(0.8 * SR))
b1 = bell(659.25, 0.8, 0.4) * 0.5
b2 = bell(987.77, 0.65, 0.4) * 0.4
y[: len(b1)] += b1
o = int(0.1 * SR)
y[o:o + len(b2)] += b2[: len(y) - o]
save("respawn", reverb(y, 1.0, 0.3), 0.45)

# Minute (collectible): ticking chime
y = np.zeros(int(1.4 * SR))
for i, f in enumerate((1046.5, 1318.5, 1568, 2093)):
    o = int(i * 0.09 * SR)
    b = bell(f, 1.3 - i * 0.09, 0.9) * 0.45
    y[o:o + len(b)] += b[: len(y) - o]
    tk = fft_filter(noise(0.03), 3000, 9000) * np.exp(-t_(0.03) * 150) * 0.3
    y[o:o + len(tk)] += tk
save("minute", reverb(y, 1.5, 0.35), 0.65)

# Goal: big tower bell chord
y = mx(bell(261.63, 6.0, 0.9), bell(392.0, 5.5, 0.7) * 0.6, bell(523.25, 5.0, 0.6) * 0.5, bell(130.81, 6.0, 0.4) * 0.6)
save("goal", trim_tail(reverb(y, 3.5, 0.4)), 0.85)

# UI
save("ui_move", bell(1760, 0.15, 0.2) * np.exp(-t_(0.15) * 30), 0.25)
save("ui_select", reverb(mx(bell(1046.5, 0.6, 0.5), bell(1568, 0.5, 0.4) * 0.5), 0.8, 0.25), 0.4)

# ---------------------------------------------------------------- MUSIC INSTRUMENT SAMPLES (C4 based)
save("inst_bell", trim_tail(reverb(bell(261.63, 4.0, 0.7), 2.5, 0.35)), 0.8)
save("inst_pluck", trim_tail(reverb(pluck(261.63, 2.5, 0.997, 0.55), 1.8, 0.3)), 0.8)
# soft marimba-like mallet
t = t_(1.5)
mal = (np.sin(2 * np.pi * 261.63 * t) + 0.3 * np.sin(2 * np.pi * 261.63 * 4 * t) * np.exp(-t * 12)) * np.exp(-t * 3.2)
mal *= np.minimum(1, t / 0.003)
save("inst_mallet", trim_tail(reverb(mal, 1.5, 0.3)), 0.8)


# Pad: loopable drone at C3 (fifth + octave), slowly breathing; crossfade loop
def pad(freqs, dur=12.0, bright=1500):
    t = t_(dur + 2.0)
    y = np.zeros_like(t)
    for f in freqs:
        for det in (-0.35, 0.0, 0.4):
            ff = f * (2 ** (det / 12 / 8))
            ph = rng.random() * 6
            # soft saw via few harmonics
            for h in range(1, 7):
                y += np.sin(2 * np.pi * ff * h * t + ph * h) / (h ** 1.6)
    y = fft_filter(y, 40, bright)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * t / 6.0)
    y *= lfo
    # crossfade loop
    n = int(dur * SR)
    x = int(2.0 * SR)
    out = y[:n].copy()
    fade = np.linspace(0, 1, x)
    out[:x] = y[n:n + x] * (1 - fade) + y[:x] * fade
    return out


save("inst_pad", pad([130.81, 196.0, 261.63], 12.0, 1400), 0.5)

# ---------------------------------------------------------------- AMBIENCE LOOPS
def loopify(y, xf=1.5):
    x = int(xf * SR)
    body = y[:-x].copy()
    fade = np.linspace(0, 1, x)
    body[:x] = y[-x:] * (1 - fade) + body[:x] * fade
    return body


# wind: slowly modulated band noise
t = t_(16.0)
w = fft_filter(noise(16.0), 120, 900)
mod = 0.5 + 0.5 * np.sin(2 * np.pi * t / 7.3) * np.sin(2 * np.pi * t / 3.1 + 1)
save("amb_wind", loopify(w * (0.35 + 0.65 * mod)), 0.5)

# water: bubbly high band noise with random droplets
w = fft_filter(noise(14.0), 600, 4500) * 0.3
for _ in range(90):
    o = rng.integers(0, len(w) - 4000)
    f = rng.uniform(900, 2200)
    tt = t_(0.08)
    w[o:o + len(tt)] += np.sin(2 * np.pi * f * tt * (1 + tt * 6)) * np.exp(-tt * 60) * 0.5
save("amb_water", loopify(w), 0.45)

# night: crickets (amplitude-modulated high sine chirps)
t = t_(15.0)
y = np.zeros_like(t)
for c in range(4):
    f = rng.uniform(4200, 5200)
    rate = rng.uniform(2.2, 3.4)
    chirp = (np.sin(2 * np.pi * rate * t + c) > 0.6).astype(float)
    chirp = lowpass(chirp, 60) if False else np.convolve(chirp, np.ones(400) / 400, mode="same")
    y += np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * t)) * chirp * rng.uniform(0.1, 0.25)
y += fft_filter(noise(15.0), 100, 500) * 0.05
save("amb_night", loopify(y), 0.35)

# birds for morning: sparse chirps
y = fft_filter(noise(18.0), 150, 700) * 0.04
for _ in range(26):
    o = rng.integers(0, len(y) - SR)
    f0 = rng.uniform(2500, 4200)
    n_notes = rng.integers(2, 6)
    for k in range(n_notes):
        tt = t_(0.07)
        seg = np.sin(2 * np.pi * (f0 * tt + rng.uniform(-8000, 8000) * tt * tt)) * np.sin(np.pi * tt / 0.07) * 0.25
        s = o + int(k * 0.09 * SR)
        y[s:s + len(seg)] += seg
save("amb_birds", loopify(y), 0.4)

print("AUDIO_DONE")
