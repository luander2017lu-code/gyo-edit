# uso: python -I tiras.py saida.jpg BRUTO [BRUTO...] -> cada bruto numa linha: todos os quadros-chave com o tempo
import sys, os, cv2, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__)); TW, TH = 90, 160
linhas = []
for n in sys.argv[2:]:
    cap = cv2.VideoCapture(os.path.join(AQUI, "chave", n + ".mp4")); fs = []
    while True:
        ok, f = cap.read()
        if not ok: break
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        f = cv2.resize(f, (TW, TH)); cv2.rectangle(f, (0, 0), (TW, 13), (0, 0, 0), -1)
        cv2.putText(f, "%.1f" % t, (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1); fs.append(f)
    fs = fs[:22]
    lab = np.zeros((TH, 70, 3), np.uint8); cv2.putText(lab, n[4:], (2, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    row = np.hstack([lab] + fs + [np.zeros((TH, TW, 3), np.uint8)] * (22 - len(fs)))
    linhas.append(np.pad(row, ((0, 3), (0, 0), (0, 0))))
cv2.imencode(".jpg", np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tofile(sys.argv[1])
