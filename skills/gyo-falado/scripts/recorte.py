# Recorta as pessoas (RVM, neste computador) para passar 3D ou título por trás delas. ~0,35 s por quadro.
# uso: recorte.py <base.mp4> <saida.webm> <quadro_inicial> <quadros> [linha_da_mesa]   (Python do whisperx; vídeo 1080x1920 a 60 q/s)
# linha_da_mesa: daqui para baixo tudo fica na frente (mesa, livros). Conferir braços e mãos de perto depois.
import os, subprocess, sys
import cv2, numpy as np, onnxruntime as ort
base, saida, i0, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); mesa = int(sys.argv[5]) if len(sys.argv) > 5 else 1920
mod = os.path.expanduser("~/ferramentas-video/modelos/rvm/rvm_mobilenetv3_fp32.onnx")
if not os.path.exists(mod): sys.exit("Falta o modelo RVM em " + mod + ". Alternativa: hyperframes remove-background.")
o = ort.SessionOptions(); o.intra_op_num_threads = 4; s = ort.InferenceSession(mod, o, providers=["CPUExecutionProvider"])
cap = cv2.VideoCapture(base); cap.set(cv2.CAP_PROP_POS_FRAMES, i0); F = [q for ok, q in (cap.read() for _ in range(n)) if ok]
if len(F) < n: print(f"AVISO: só {len(F)} de {n} quadros")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1080x1920", "-r", "60", "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "14", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "6", "-row-mt", "1", "-g", "15", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", saida], stdin=subprocess.PIPE)
r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; k = min(8, len(F) - 1)
for i, f in [(-1, F[j]) for j in range(k, 0, -1)] + list(enumerate(F)):   # aquece de trás para a frente: evita borda falha no 1º quadro
    im = cv2.cvtColor(cv2.resize(f, (720, 1280), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    _, al, *r = s.run(None, {"src": im.transpose(2, 0, 1)[None], "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([.4], np.float32)})
    if i < 0: continue
    a = np.clip((cv2.resize(al[0, 0], (1080, 1920), interpolation=cv2.INTER_CUBIC) - .06) / .88, 0, 1); a[mesa:] = 1; p.stdin.write(np.dstack([f, (a * 255).astype(np.uint8)]).tobytes())
p.stdin.close(); p.wait(); print("recorte pronto:", saida, len(F), "quadros")
