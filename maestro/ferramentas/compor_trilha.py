# Trilha original (síntese em numpy, sem terceiros): tensão contida + motivação. Lá menor (Am-F-C-G), 90 BPM.
# uso: compor_trilha.py <saida.wav> [dur_s=78]
import sys, numpy as np
SR = 48000; BPM = 90; BEAT = 60 / BPM
out = sys.argv[1]; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 78.0
N = int(DUR * SR); rng = np.random.default_rng(7)
def midi(n): return 440 * 2 ** ((n - 69) / 12)
def lp(x, fc):                       # passa-baixa de 1 polo (fc pode ser vetor)
    a = 1 - np.exp(-2 * np.pi * np.asarray(fc) / SR)
    y = np.empty_like(x); s = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y
def env(n, a, r, curve=2.0):
    t = np.arange(n) / SR; e = np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / r) if r else np.minimum(t / a, 1)
    return e
L = np.zeros(N); R = np.zeros(N)
def put(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[: N - i]; buf[i:i + len(x)] += x * g
CH = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]   # raiz, notas do pad
BAR = 4 * BEAT; CHD = 2 * BAR                                       # 2 compassos por acorde (5,33 s)
def pad(notes, dur, fc0, fc1):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, m in enumerate(notes):
        for det in (-0.07, 0.0, 0.07):
            f = midi(m) * 2 ** (det / 12)
            ph = (t * f) % 1; y += (2 * ph - 1) * (0.5 if det == 0 else 0.35)
    y = lp(y, np.linspace(fc0, fc1, n))
    e = np.minimum(t / 1.6, 1) * np.minimum((dur - t) / 1.2, 1)
    return y * e / len(notes) / 3
def sub(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * midi(m - 24) * t) * np.minimum(t / .08, 1) * np.minimum((dur - t) / .3, 1)
def pluck(m, g=1.0):
    n = int(1.4 * SR); t = np.arange(n) / SR; f = midi(m); y = 0
    for h, a in ((1, 1), (2, .45), (3, .22), (4, .1)): y = y + a * np.sin(2 * np.pi * f * h * t)
    y = y * np.exp(-t / .35) * np.minimum(t / .004, 1)
    return lp(y, 2600) * g
def kick():
    n = int(.5 * SR); t = np.arange(n) / SR; f = 46 + 90 * np.exp(-t / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .13)
def clap():
    n = int(.35 * SR); t = np.arange(n) / SR; y = rng.normal(0, 1, n)
    return lp(y, 2400) * np.exp(-t / .07) * .6
nch = int(np.ceil(DUR / CHD))
for c in range(nch):
    t0 = c * CHD; root, notes = CH[c % 4]
    prog = min(1, t0 / 40)                                           # o filtro vai abrindo ao longo do vídeo
    p = pad(notes, CHD + 1.4, 350 + 900 * prog, 700 + 1800 * prog)
    put(L, p, t0, .9); put(R, np.roll(p, 220), t0, .9)               # abertura estéreo leve
    s = sub(root, CHD + .4); put(L, s, t0, .55); put(R, s, t0, .55)
    if t0 >= 12:                                                      # arpejo (8ªs) entra aos 12 s
        arp = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[1] + 12]
        for k in range(int(CHD / (BEAT / 2))):
            tt = t0 + k * BEAT / 2; m = arp[k % 4] + (12 if (k % 8 == 7 and t0 > 45) else 0)
            g = (.11 if t0 < 40 else .16) * (1.0 if k % 2 == 0 else .7); pl = pluck(m, g)
            put(L, pl, tt, .6 + .3 * ((k % 4) / 3)); put(R, pl, tt, .9 - .3 * ((k % 4) / 3))
    if t0 >= 18:                                                      # pulso (bumbo suave) a cada tempo
        for b in range(8):
            put(L, kick(), t0 + b * BEAT, .30 if t0 < 49 else .36); put(R, kick(), t0 + b * BEAT, .30 if t0 < 49 else .36)
    if t0 >= 48:                                                      # a partir dos institucionais: palma suave nos tempos 2 e 4
        for b in (1, 3, 5, 7):
            cl = clap(); put(L, cl, t0 + b * BEAT, .22); put(R, cl, t0 + b * BEAT, .22)
# riser de ruído antes do take 2 (38-41.9 s) e cauda
rn = int(3.9 * SR); tt = np.arange(rn) / SR; ns = lp(rng.normal(0, 1, rn), 300 + 4200 * (tt / 3.9) ** 2) * (tt / 3.9) ** 2 * .5
put(L, ns, 38.0); put(R, ns, 38.0)
# reverb (IR de ruído com decaimento) por FFT
def reverb(x, rt=2.2, mix=.32):
    n = int(rt * SR); t = np.arange(n) / SR; ir = rng.normal(0, 1, n) * np.exp(-t * 3.0 / rt * 2.3); ir = lp(ir, 3500)
    nf = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[: len(x)]
    return x * (1 - mix) + y / np.max(np.abs(y)) * np.max(np.abs(x)) * mix * 1.4
L = reverb(L); R = reverb(R)
fade = np.minimum(np.arange(N) / (2.5 * SR), 1) * np.minimum((N - np.arange(N)) / (3.0 * SR), 1)
st = np.stack([L * fade, R * fade], 1); st = st / np.max(np.abs(st)) * 0.8
import wave
pcm = (st * 32767).astype('<i2')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', out, DUR)
