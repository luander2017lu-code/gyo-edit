# -*- coding: utf-8 -*-
"""Nenhuma fala cortada (manual 3.5): cada corte termina 0,25 s depois que a voz realmente acaba (medido no áudio),
sem invadir a próxima palavra do bruto. Começo: 0,12 s antes da 1ª palavra, sem pegar a anterior."""
import json, wave, os, functools
import numpy as np
A = os.path.dirname(os.path.abspath(__file__))
@functools.lru_cache(None)
def audio(b):
    w = wave.open(os.path.join(A, "brutos", "audio", b + ".wav")); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    h = 160; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); return 20 * np.log10(e + 1e-9)   # 10 ms
@functools.lru_cache(None)
def pal(b): return json.load(open(os.path.join(A, "brutos", b + ".json"), encoding="utf-8"))
def ajusta(b, cortes):
    e = audio(b); W = pal(b); piso = np.percentile(e, 20); lim = max(piso + 12, -42); out = []
    for c in cortes:
        a, z = c[0], c[1]
        dentro = [w for w in W if a - .05 <= w["start"] < z]
        if dentro:
            u = dentro[-1]; prox = [w["start"] for w in W if w["start"] > u["start"] + .01]; nx = prox[0] if prox else u["start"] + 3
            i = int(u["start"] * 100); fim = u["start"] + .25
            while i < min(len(e) - 15, int((u["start"] + 1.6) * 100)):
                if (e[i:i + 15] < lim).all(): break
                i += 1
            fim = i / 100 + .25; z = round(min(max(z, fim), nx - .08), 2)
            p0 = dentro[0]; ant = [w["end"] for w in W if w["start"] < p0["start"] - .01]; a = round(max(min(a, p0["start"] - .12), min(ant[-1] + .04, p0["start"] - .06) if ant else 0), 2)
        out.append((a, z) + tuple(c[2:]))
    return out
