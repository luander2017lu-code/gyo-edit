# -*- coding: utf-8 -*-
"""Acha os AJUSTES (thrust com as mãos, estalo, martelo) em cada bruto cruzando:
  imagem: pico de movimento (diferença entre quadros do proxy 12 qps) curto e forte;
  som: pico transiente (com ou sem fala por cima);
  fala: palavras-gatilho perto ("solta", "respira", "relaxa", "foi", "pronto", "isso", "estral").
uso: python -I ajustes.py [IMG_...]  -> mapas/ajustes_IMG.txt + mapas/ajustes.json + folhas de conferência"""
import json, sys, glob, os, re
import numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapa import picos, frases
AQUI = os.path.dirname(os.path.abspath(__file__))
GATILHO = re.compile(r"\b(solt|respir|relax|foi\b|pronto|isso\b|estral|vai\b|vamos|encaix|ajust)", re.I)

def movimento(n):
    cap = cv2.VideoCapture(os.path.join(AQUI, "proxy", n + ".mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS) or 12
    prev = None; m = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f, (135, 240)), cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32)
        m.append(0.0 if prev is None else float(np.mean(np.abs(g - prev))))
        prev = g
    return np.array(m), fps

def candidatos(n):
    m, fps = movimento(n)
    t = np.arange(len(m)) / fps
    # base local (mediana de 6 s) para achar arrancadas curtas
    k = int(6 * fps) | 1
    pad = np.pad(m, (k // 2, k // 2), mode="edge")
    base = np.array([np.median(pad[i:i + k]) for i in range(len(m))])
    z = (m - base) / (base + 1.0)
    ps = picos(n)
    ws, fr = frases(n)
    out = []; last = -10
    for i in range(1, len(m) - 1):
        if z[i] > 1.2 and m[i] > 2.0 and z[i] >= z[i - 1] and z[i] >= z[i + 1] and t[i] - last > 1.5:
            som = [s for tp, s in ps if abs(tp - t[i]) <= 0.4]
            pal = [w["text"] for w in ws if abs(w["start"] - t[i]) <= 2.0 and GATILHO.search(w["text"])]
            nota = z[i] + (max(som) / 10 if som else 0) + (0.8 if pal else 0)
            out.append({"t": round(float(t[i]), 2), "z": round(float(z[i]), 2), "som": round(max(som), 1) if som else 0,
                        "pal": " ".join(pal[:4]), "nota": round(float(nota), 2)})
            last = t[i]
    return out

if __name__ == "__main__":
    alvos = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(AQUI, "proxy", "*.mp4")))
    tudo = {}
    for n in alvos:
        c = candidatos(n); tudo[n] = c
        fortes = [x for x in c if x["som"] or x["pal"]]
        print("=====", n, len(c), "arrancadas,", len(fortes), "com som/gatilho")
        with open(os.path.join(AQUI, "mapas", "ajustes_%s.txt" % n), "w", encoding="utf-8") as f:
            for x in c: f.write("%7.2f z%5.2f som%5.1f nota%5.2f  %s\n" % (x["t"], x["z"], x["som"], x["nota"], x["pal"]))
    json.dump(tudo, open(os.path.join(AQUI, "mapas", "ajustes.json"), "w"), indent=0)
