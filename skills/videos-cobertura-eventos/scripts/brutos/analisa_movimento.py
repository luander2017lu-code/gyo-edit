# -*- coding: utf-8 -*-
"""Análise de câmera de cada bruto, para escolher takes BONITOS (cinematográficos):
- movimento global da câmera por quadro (pan x/y em px/s numa tela de 1080 de largura) via correlação de fase;
- tremor (jerk: quanto o movimento muda de um quadro para o outro);
- nitidez (variância do Laplaciano; baixa = borrado/giro rápido).
Saída por bruto:
  mapas/mov_<bruto>.txt   -> uma linha a cada 0,5 s: tempo, pan x, pan y, tremor, nitidez, classificação
  mapas/mov_<bruto>.jpg   -> folha 2 quadros/s com o tempo real e a seta do movimento
  e trechos bons (>= 1,5 s): câmera parada estável, pan/travelling suave na mesma direção, sem borrão.
uso (na pasta do evento): $PY -I brutos/analisa_movimento.py IMG_8541 IMG_8542 ...   (ou sem argumentos = todos)
Lê os brutos de evento.json (brutos + brutos_extra). HLG -> SDR só para a análise.
"""
import os, sys, json, glob, subprocess
import numpy as np, cv2
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__)); EV = os.path.dirname(AQUI)
cfg = json.load(open(os.path.join(EV, "evento.json"), encoding="utf-8"))
PASTAS = [cfg["brutos"]] + cfg.get("brutos_extra", [])
FPS_A, W, H = 6, 180, 320
HLG = "zscale=min=bt2020nc:pin=bt2020:tin=bt709:rin=tv:m=bt709:p=bt709:t=bt709:r=tv,format=yuv420p,"

def achar(n):
    for d in PASTAS:
        ps = [p for p in glob.glob(os.path.join(glob.escape(d), n + ".*")) if " (" not in os.path.basename(p)]
        if ps: return ps[0]

def analisar(n):
    src = achar(n)
    if not src: print(n, "não achei"); return
    out_txt = os.path.join(AQUI, "mapas", "mov_%s.txt" % n)
    if os.path.exists(out_txt): print(n, "já feito"); return
    tr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", src],
                        capture_output=True, text=True).stdout.strip()
    vf = (HLG if tr == "arib-std-b67" else "") + "fps=%d,scale=%d:%d" % (FPS_A, W, H)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "0", "-i", src, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    fr = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    p.wait()
    if len(fr) < 2: print(n, "sem quadros"); return
    esc = 1080 / W
    han = cv2.createHanningWindow((W, H), cv2.CV_32F)
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in fr]
    mv = [(0.0, 0.0)]
    for a, b in zip(g, g[1:]):
        (dx, dy), _ = cv2.phaseCorrelate(a, b, han)
        mv.append((-dx * esc * FPS_A, -dy * esc * FPS_A))          # px/s em 1080 de largura (direção da câmera)
    mv = np.array(mv)
    nit = np.array([cv2.Laplacian(x, cv2.CV_32F).var() for x in g])
    jerk = np.r_[0, np.linalg.norm(np.diff(mv, axis=0), axis=1)]
    t = np.arange(len(fr)) / FPS_A
    linhas = []; janela = FPS_A // 2
    for i in range(0, len(fr), janela):
        s = slice(i, i + janela)
        vx, vy = mv[s, 0].mean(), mv[s, 1].mean(); tj = jerk[s].mean(); nt = nit[s].mean()
        vel = np.hypot(vx, vy)
        if nt < 25 or vel > 900: c = "BORRÃO/GIRO"
        elif tj > 450: c = "tremido"
        elif vel < 60: c = "parada"
        else:
            d = ("dir" if vx > 0 else "esq") if abs(vx) > abs(vy) else ("baixo" if vy > 0 else "cima")
            c = "pan %s %s" % (d, "suave" if tj < 250 else "irregular")
        linhas.append((t[i], vx, vy, tj, nt, c))
    # trechos bons: classificação estável (parada ou pan suave na mesma direção) por >= 1,5 s
    bons = []; ini = None; atual = None
    for (tt, *_, c) in linhas + [(t[-1] + 0.5, 0, 0, 0, 0, "fim")]:
        ok = c == "parada" or c.endswith("suave")
        if ok and c == atual: continue
        if atual is not None and (atual == "parada" or atual.endswith("suave")) and tt - ini >= 1.5:
            bons.append((ini, tt, atual))
        ini, atual = tt, c
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("# %s  (pan em px/s; tremor; nitidez)\n" % n)
        for (tt, vx, vy, tj, nt, c) in linhas:
            f.write("%5.1f  pan %+6.0f %+6.0f  tremor %4.0f  nitidez %5.0f  %s\n" % (tt, vx, vy, tj, nt, c))
        f.write("TRECHOS BONS: " + ("; ".join("%.1f-%.1f %s" % b for b in bons) or "nenhum") + "\n")
    # folha 2 quadros/s com seta do movimento
    idx = list(range(0, len(fr), FPS_A // 2))
    th = []
    for i in idx:
        im = cv2.resize(fr[i], (135, 240)); vx, vy = mv[i]
        c = (int(67), int(120)); cv2.arrowedLine(im, c, (int(67 + np.clip(vx / 8, -60, 60)), int(120 + np.clip(vy / 8, -100, 100))), (0, 255, 255), 2, tipLength=0.3)
        cv2.rectangle(im, (0, 0), (135, 16), (0, 0, 0), -1)
        cv2.putText(im, "%.1f" % t[i], (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        if nit[i] < 25: cv2.putText(im, "BORRAO", (3, 232), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 255), 1)
        th.append(im)
    col = 12; th += [np.zeros_like(th[0])] * ((-len(th)) % col)
    folha = np.vstack([np.hstack(th[k:k + col]) for k in range(0, len(th), col)])
    cv2.imencode(".jpg", folha, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tofile(os.path.join(AQUI, "mapas", "mov_%s.jpg" % n))
    print(n, "ok:", "; ".join("%.1f-%.1f %s" % b for b in bons) or "sem trecho bom", flush=True)

if __name__ == "__main__":
    nomes = sys.argv[1:] or sorted({os.path.splitext(os.path.basename(p))[0] for d in PASTAS[:1] for p in glob.glob(os.path.join(glob.escape(d), "*.*")) if " (" not in p})
    os.makedirs(os.path.join(AQUI, "mapas"), exist_ok=True)
    for n in nomes: analisar(n)
