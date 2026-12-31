# -*- coding: utf-8 -*-
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiras import quadro, TW, TH, AQUI
# uso: janelas.py saida.jpg ROTULO:BRUTO:a:b ...  (10 quadros por janela; BRUTO = nome do arquivo sem extensão, ou só o número de IMG_xxxx)
linhas = []
for a in sys.argv[2:]:
    rot, n, x, y = a.split(":"); x = float(x); y = float(y)
    cap = cv2.VideoCapture(os.path.join(AQUI, "proxy", (n if not n.isdigit() else "IMG_" + n) + ".mp4")); fps = cap.get(cv2.CAP_PROP_FPS)
    ts = np.linspace(x, y, 10)
    fs = []
    for t in ts:
        f = quadro(cap, t, fps).copy(); cv2.putText(f, "%.1f" % t, (2, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1); fs.append(f)
    s = np.hstack(fs); cv2.rectangle(s, (0, 0), (300, 15), (0, 0, 0), -1)
    cv2.putText(s, "%s %s %.1f-%.1f" % (rot, n, x, y), (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
    linhas.append(np.pad(s, ((0, 4), (0, 0), (0, 0))))
cv2.imencode(".jpg", np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 82])[1].tofile(sys.argv[1])
