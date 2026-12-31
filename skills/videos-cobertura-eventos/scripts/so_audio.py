# uso: $PY -I so_audio.py roteiros/X.json  (na pasta do evento)
# refaz só o áudio de um roteiro e remonta os 2 entregáveis com som (imagem e legendas já renderizadas)
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar as M
rot = json.load(open(sys.argv[1], encoding="utf-8")); nome = rot["nome"]; pasta = os.path.join(M.TMP, nome)
M.transicoes(rot)                      # mesma cauda dos planos (cache)
ts = []; t = 0.0
for p in rot["planos"]:
    nq = int(round(p["dur"] * M.FPS)); ts.append((t, t + nq / M.FPS, p)); t += nq / M.FPS
audio = M.montar_audio(rot, ts, t, pasta)
base = os.path.join(pasta, "imagem.mkv"); com = os.path.join(pasta, "com_legenda.mp4")
M.sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "prores_ks", "-profile:v", "3",
      "-pix_fmt", "yuv422p10le", "-vendor", "apl0", "-c:a", "pcm_s24le", "-shortest", os.path.join(M.EXPORT, nome + "_sem-legenda.mov")])
M.sh(["ffmpeg", "-v", "error", "-y", "-i", com, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
      "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", os.path.join(M.EXPORT, nome + ".mp4")])
print("ok")
