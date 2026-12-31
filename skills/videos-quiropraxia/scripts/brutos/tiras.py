# -*- coding: utf-8 -*-
"""Folhas de conferência: cada candidato = 4 quadros (t-1,5 / t-0,5 / t / t+1) do proxy, com rótulo.
uso: python -I tiras.py IMG_1920 [min_nota]  ou  python -I tiras.py lista IMG_1920:12.5,40 IMG_1922:80"""
import json, sys, os
import numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
TW, TH = 110, 196

def quadro(cap, t, fps):
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(t * fps)))
    ok, f = cap.read()
    return cv2.resize(f, (TW, TH)) if ok else np.zeros((TH, TW, 3), np.uint8)

def tira(n, t, rot):
    cap = cv2.VideoCapture(os.path.join(AQUI, "proxy", n + ".mp4")); fps = cap.get(cv2.CAP_PROP_FPS)
    fs = [quadro(cap, t + d, fps) for d in (-1.5, -0.5, 0, 1.0)]
    s = np.hstack(fs)
    cv2.rectangle(s, (0, 0), (4 * TW, 16), (0, 0, 0), -1)
    cv2.putText(s, rot, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 255, 255), 1)
    return np.pad(s, ((0, 4), (0, 6), (0, 0)))

def folha(tiras, saida, cols=3):
    linhas = [np.hstack(tiras[i:i + cols] + [np.zeros_like(tiras[0])] * (cols - len(tiras[i:i + cols])))
              for i in range(0, len(tiras), cols)]
    cv2.imencode(".jpg", np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tofile(saida)

if __name__ == "__main__":
    os.makedirs(os.path.join(AQUI, "mapas", "tiras"), exist_ok=True)
    if sys.argv[1] == "lista":
        itens = []
        for a in sys.argv[3:]:
            n, ts = a.split(":"); itens += [(n, float(t)) for t in ts.split(",")]
        folha([tira(n, t, "%s %.1f" % (n[4:], t)) for n, t in itens], sys.argv[2])
    else:
        n = sys.argv[1]; mn = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
        c = json.load(open(os.path.join(AQUI, "mapas", "ajustes.json")))[n]
        c = [x for x in c if (x["som"] or x["pal"]) and x["nota"] >= mn]
        ts = [tira(n, x["t"], "%s %.1f s%.0f %s" % (n[4:], x["t"], x["som"], x["pal"][:14])) for x in c]
        for k in range(0, len(ts), 24):
            folha(ts[k:k + 24], os.path.join(AQUI, "mapas", "tiras", "%s_%d.jpg" % (n, k // 24)))
        print(n, len(ts), "tiras")
