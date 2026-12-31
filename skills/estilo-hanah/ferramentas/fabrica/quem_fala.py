# -*- coding: utf-8 -*-
"""Acha falas que podem ser de OUTRA pessoa (alguém lendo o texto, entrevistador): volume ou altura de voz fora do padrão.
uso: $PY quem_fala.py brutos/audio/<id>.wav brutos/<id>.json   -> confira na imagem a boca e o olhar dos trechos marcados"""
import sys, json, wave, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; W = json.load(open(sys.argv[2], encoding="utf-8")); G = [[]]
for p in W:
    if G[-1] and p["start"] - G[-1][-1]["end"] > .5: G.append([])
    G[-1].append(p)
def med(a, b):
    r, n = [], []
    for i in range(int(a * sr), int(b * sr) - 800, 400):
        s = x[i:i + 800]; e = np.sqrt((s ** 2).mean())
        if e < .004: continue
        n.append(e); s = s * np.hanning(800); c = np.correlate(s, s, "full")[799:]; l = np.arange(sr // 350, sr // 75); k = l[c[l].argmax()]
        if c[k] > .45 * c[0]: r.append(sr / k)
    return (np.median(r) if r else 0), (20 * np.log10(np.sqrt(np.mean(np.square(n)))) if n else -90)
R = [(g[0]["start"], g[-1]["end"], " ".join(p["text"] for p in g), *med(g[0]["start"], g[-1]["end"])) for g in G if g]
if not R: print("sem fala"); sys.exit()
D = np.array([r[1] - r[0] for r in R])
def mp(k):                                                          # mediana pesada pela duração: a referência é quem mais fala
    v = np.array([r[k] for r in R]); o = v.argsort(); return v[o][np.searchsorted(D[o].cumsum(), D.sum() / 2)]
f0, n0 = mp(3), mp(4)
for a, b, t, f, n in R: print("%7.2f-%7.2f %4.0f Hz %4.0f dB %s %s" % (a, b, f, n, "<< CONFERIR" if n < n0 - 4.5 or (f and abs(f - f0) > 45) else "", t))
