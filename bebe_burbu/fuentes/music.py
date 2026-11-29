import numpy as np, wave, sys
SR = 44100
rng = np.random.default_rng(7)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def pluck(freq, dur, amp=0.25):
    n = int(SR * dur); p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out * amp

def xylo(freq, dur, amp=0.22):
    t = np.arange(int(SR * dur)) / SR
    s = (np.sin(2*np.pi*freq*t) + 0.35*np.sin(2*np.pi*freq*3.93*t)*np.exp(-t*18)
         + 0.12*np.sin(2*np.pi*freq*9.2*t)*np.exp(-t*30))
    return s * np.exp(-t * 5.5) * amp * np.minimum(1, t * 400)

# I - V - vi - IV in C, ukulele voicings (midi)
CH = {'C': [67, 60, 64, 67], 'G': [67, 62, 67, 71], 'Am': [69, 60, 64, 69], 'F': [69, 60, 65, 69]}
PROG = ['C', 'G', 'Am', 'F']
# original 4-bar melody, (midi, beats); None = rest
MEL = [(76,1),(76,.5),(79,.5),(81,1),(79,1),
       (74,1),(74,.5),(76,.5),(79,2),
       (76,1),(72,.5),(74,.5),(76,1),(81,1),
       (79,.5),(77,.5),(76,.5),(74,.5),(72,2)]
MEL2 = [(72,.5),(74,.5),(76,1),(79,1),(76,1),
        (74,1),(71,1),(74,2),
        (76,.5),(76,.5),(81,1),(79,1),(76,1),
        (77,1),(74,1),(72,2)]

def render(bpm, seconds, lullaby=False):
    beat = 60 / bpm; total = int(SR * seconds) + SR * 3
    out = np.zeros(total)
    def add(sig, t):
        i = int(t * SR); j = min(total, i + len(sig)); out[i:j] += sig[:j - i]
    t = 0.0; bar = 0; cache = {}
    while t < seconds:
        ch = CH[PROG[bar % 4]]
        if lullaby:
            for k, n in enumerate([ch[1], ch[2], ch[3], ch[2]]):
                key = (n, 'l'); cache.setdefault(key, pluck(midi(n), 2.0, 0.22))
                add(cache[key], t + k * beat)
        else:
            pattern = [0, 1, 1.5, 2.5, 3]  # down, down-up, up, down
            for k, b in enumerate(pattern):
                for s, n in enumerate(ch):
                    key = (n, 'u'); cache.setdefault(key, pluck(midi(n), 1.2, 0.12))
                    add(cache[key] * (0.8 if k % 2 else 1), t + b * beat + s * 0.012)
        t += 4 * beat; bar += 1
    # melody
    t = 0.0; phrase = 0
    while t < seconds:
        for n, b in (MEL if phrase % 2 == 0 else MEL2):
            if t >= seconds: break
            add(xylo(midi(n), 1.6, 0.16 if lullaby else 0.2), t)
            t += b * beat
        phrase += 1
    out = out[:int(SR * seconds)]
    # soft bass on roots
    return out

a = render(105, 75.0)
b = render(80, 15.0, lullaby=True)
fade = np.linspace(1, 0, SR * 4); b[-len(fade):] *= fade
x = np.concatenate([a, b])
x = x / np.max(np.abs(x)) * 0.8
st = np.stack([x, x], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok', len(x) / SR)
