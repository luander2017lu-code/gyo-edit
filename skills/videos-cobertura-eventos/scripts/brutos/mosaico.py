# folhas: cada bruto = 5 quadros-chave espaçados + nome e duração
import glob, os, sys, cv2, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__)); TW, TH = 108, 192
linhas = []
for p in sorted(glob.glob(os.path.join(AQUI, "chave", "*.mp4"))):
    n = os.path.basename(p)[:-4]; cap = cv2.VideoCapture(p); fs = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fs.append(cv2.resize(f, (TW, TH)))
    if not fs: fs = [np.zeros((TH, TW, 3), np.uint8)]
    idx = np.linspace(0, len(fs) - 1, 5).round().astype(int)
    tira = np.hstack([fs[i] for i in idx])
    lab = np.zeros((20, tira.shape[1], 3), np.uint8)
    cv2.putText(lab, "%s  (%d kf)" % (n, len(fs)), (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    linhas.append(np.pad(np.vstack([lab, tira]), ((0, 4), (0, 6), (0, 0))))
cols = 3; por = 24
for k in range(0, len(linhas), por):
    g = linhas[k:k + por]; g += [np.zeros_like(linhas[0])] * ((-len(g)) % cols)
    folha = np.vstack([np.hstack(g[i:i + cols]) for i in range(0, len(g), cols)])
    cv2.imencode(".jpg", folha, [cv2.IMWRITE_JPEG_QUALITY, 82])[1].tofile(os.path.join(AQUI, "mapas", "mosaico_%d.jpg" % (k // por)))
print(len(linhas))
