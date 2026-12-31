# -*- coding: utf-8 -*-
"""Mapa de cada bruto: falas (frases pela transcrição) + AÇÕES (picos de som fora da fala:
estalo = pico isolado forte; martelo = sequência regular de picos 0,5–0,9 s).
uso: python -I mapa.py IMG_1919 [IMG_...]  -> imprime e grava mapas/IMG_xxxx.txt e mapas/acoes.json"""
import json, sys, glob, os, wave
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as sw
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))

def picos(n):
    w = wave.open(os.path.join(AQUI, "audio", n + ".wav")); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: x = x[::2]
    hop = int(sr * 0.01); e = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same")[::hop] + 1e-9)
    db = 20 * np.log10(e); k = 101
    med = np.median(sw(np.pad(db, (k // 2, k // 2), mode="edge"), k), axis=1)
    sal = db - med
    out = []; last = -100
    for i in range(1, len(sal) - 1):
        if sal[i] > 15 and sal[i] >= sal[i - 1] and sal[i] >= sal[i + 1] and db[i] > -32 and i - last > 25:
            out.append((i / 100, float(sal[i]))); last = i
    return out

def frases(n, gap=0.6):
    ws = json.load(open(glob.glob(os.path.join(AQUI, "audio", "t", n, "*.json"))[0], encoding="utf-8"))
    fr = []
    for w in ws:
        if fr and w["start"] - fr[-1]["fim"] <= gap and not fr[-1]["txt"].rstrip().endswith((".", "?", "!")):
            fr[-1]["fim"] = w["end"]; fr[-1]["txt"] += " " + w["text"]
        else:
            fr.append({"ini": w["start"], "fim": w["end"], "txt": w["text"]})
    return ws, fr

def acoes(n):
    ws, fr = frases(n)
    def na_fala(t): return any(w["start"] - 0.05 <= t <= w["end"] + 0.05 for w in ws)
    ps = [(t, s) for t, s in picos(n) if not na_fala(t)]
    # agrupa picos próximos (≤1,6 s) em ações
    grupos = []
    for t, s in ps:
        if grupos and t - grupos[-1][-1][0] <= 1.6: grupos[-1].append((t, s))
        else: grupos.append([(t, s)])
    res = []
    for g in grupos:
        ts = [t for t, _ in g]; smax = max(s for _, s in g)
        if len(g) >= 4:
            dif = np.diff(ts); tipo = "MARTELO" if 0.4 <= np.median(dif) <= 1.0 else "SEQ"
        elif smax >= 24: tipo = "ESTALO"
        else: tipo = "som" if smax < 20 else "batida"
        res.append({"ini": ts[0], "fim": ts[-1], "n": len(g), "max": round(smax, 1), "tipo": tipo})
    return fr, res

if __name__ == "__main__":
    os.makedirs(os.path.join(AQUI, "mapas"), exist_ok=True)
    tudo = {}
    alvos = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(AQUI, "audio", "*.wav")))
    for n in alvos:
        fr, ac = acoes(n)
        tudo[n] = ac
        ev = [(f["ini"], "  %6.1f-%6.1f  %s" % (f["ini"], f["fim"], f["txt"])) for f in fr]
        ev += [(a["ini"], ">>%6.1f-%6.1f  [%s x%d, %s dB]" % (a["ini"], a["fim"], a["tipo"], a["n"], a["max"])) for a in ac if a["tipo"] != "som"]
        ev.sort()
        txt = "\n".join(e for _, e in ev)
        open(os.path.join(AQUI, "mapas", n + ".txt"), "w", encoding="utf-8").write(txt)
        print("=====", n, "ações:", sum(1 for a in ac if a["tipo"] in ("MARTELO", "ESTALO", "SEQ", "batida")))
    json.dump(tudo, open(os.path.join(AQUI, "mapas", "acoes.json"), "w"), indent=0)
