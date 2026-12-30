"""Mistura narração, música e efeitos em -14 LUFS. uso: mixar.py <som.json>   (python com numpy)
som.json: {"duracao":16.1,"voz":[[0.03,"voz/narracao.wav"]],"musica":"...mp3","musica_inicio":0,"efeitos":[[1.9,"...mp3",-18]],"saida":"hf/assets/som.wav"}
voz aceita [tempo, arquivo, de, ate] para encaixar uma frase só. Caminhos: relativos ao som.json ou à raiz do workspace."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000; J = Path(sys.argv[1]).resolve(); C = json.loads(J.read_text(encoding="utf-8")); RAIZ = Path(__file__).resolve().parents[3]


def achar(p):
    for b in (J.parent, RAIZ):
        if (b / p).exists(): return str(b / p)
    sys.exit(f"Arquivo não encontrado: {p}")


def ler(p, af="anull", ini=0, dur=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(ini)] + (["-t", str(dur)] if dur else []) + ["-i", achar(p), "-af", af, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


rms = lambda x: np.sqrt((x ** 2).mean()); n = int(C["duracao"] * SR); V = np.zeros((n, 2), np.float32); X = V.copy()
FALA = "highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2"
if C.get("voz_natural"): FALA = "highpass=f=55"   # pessoa gravada de verdade: a voz fica como veio
for t, p, *corte in C["voz"]:
    a = ler(p, FALA, corte[0] if corte else 0, corte[1] - corte[0] if corte else None); f = int(.012 * SR)
    a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; a *= 10 ** (-17 / 20) / rms(a[np.abs(a).max(1) > .02])
    i = int(t * SR)
    if i + len(a) > n + SR * .05: print(f"AVISO: a voz em {t}s passa do fim do vídeo e será cortada")
    a = a[:max(0, n - i)]; V[i:i + len(a)] += a
M = np.zeros_like(V)
if C.get("musica"):
    m = ler(C["musica"], "highpass=f=40", C.get("musica_inicio", 0), C["duracao"] + .2)[:n]
    if len(m) < n: print("AVISO: a música acaba antes do vídeo")
    M[:len(m)] = m * 10 ** (C.get("musica_db", -23.2) / 20) / rms(m); k = int(.01 * SR); e = np.abs(V).max(1); g = 0; env = []
    for v in e[:n // k * k].reshape(-1, k).max(1): alvo = float(v > .02); g += (alvo - g) * (.35 if alvo > g else .045); env.append(g)
    M *= (10 ** (-7.5 * np.interp(np.arange(n), np.arange(len(env)) * k, env) / 20))[:, None]
    f = int(.7 * SR); M[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; M[:480] *= np.linspace(0, 1, 480)[:, None]
for t, p, db in C.get("efeitos", []):
    a = ler(p); pk = np.abs(a).max(); on = np.where(np.abs(a).max(1) > pk * .08)[0][0]; a = a[on:on + int(1.2 * SR)] / pk * 10 ** (db / 20)
    f = max(1, min(len(a) // 4, 4800)); a[-f:] *= np.linspace(1, 0, f)[:, None]; i = int(t * SR); a = a[:max(0, n - i)]; X[i:i + len(a)] += a
Y = (V + M + X).astype(np.float32); ent = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]
lufs = lambda y: float(subprocess.run(["ffmpeg", "-v", "info", *ent, "-af", "ebur128", "-f", "null", "-"], input=y.tobytes(), capture_output=True).stderr.decode(errors="ignore").rsplit("I:", 1)[1].split("LUFS")[0])
s = J.parent / C["saida"]; s.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-af", f"volume={-14 - lufs(Y)}dB,alimiter=limit=0.80:level=0:attack=2:release=60", "-c:a", "pcm_s16le", str(s)], input=Y.tobytes(), check=True)
print("pronto:", s, "|", round(lufs(ler(str(s))), 1), "LUFS")
