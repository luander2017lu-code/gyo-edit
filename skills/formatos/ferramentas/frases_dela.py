# -*- coding: utf-8 -*-
"""Frase a frase (pela pontuação da transcrição): altura média da voz e volume. ELA = voz da médica (aguda e alta); "  ?" = outra pessoa ou dúvida.
uso: $PY frases_dela.py IMG_x [so_ela]"""
import sys, json, wave, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
n = sys.argv[1]; w = wave.open("audio/%s.wav" % n); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
W = json.load(open(n + ".json", encoding="utf-8")); F = [[]]
for p in W:
    if F[-1] and p["start"] - F[-1][-1]["end"] > .45: F.append([])
    F[-1].append(p)
    if p["text"].rstrip()[-1:] in ".?!": F.append([])
def med(a, b):
    r, e = [], []
    for i in range(int(a * sr), int(b * sr) - 800, 320):
        s = x[i:i + 800]; v = np.sqrt((s ** 2).mean())
        if v < .006: continue
        e.append(v); s = s * np.hanning(800); c = np.correlate(s, s, "full")[799:]; l = np.arange(sr // 400, sr // 70); k = l[c[l].argmax()]
        if c[k] > .5 * c[0]: r.append(sr / k)
    return (np.median(r) if r else 0), (20 * np.log10(np.sqrt(np.mean(np.square(e)))) if e else -90)
for f in F:
    if not f: continue
    a, b = f[0]["start"], f[-1]["end"]; hz, db = med(a, b); ela = hz > 185 and db > -29
    if len(sys.argv) > 2 and not ela: continue
    print("%s %7.2f-%7.2f %4.0fHz %4.0fdB  %s" % ("ELA" if ela else "  ?", a, b, hz, db, " ".join(p["text"] for p in f)))
