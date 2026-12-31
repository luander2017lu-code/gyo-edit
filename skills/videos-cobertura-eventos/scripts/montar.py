# -*- coding: utf-8 -*-
"""Montador dos vídeos de COBERTURA DE EVENTOS (padrão das refs; legendas da ref 3), vertical 1080x1920.

uso: python -I montar.py roteiros/X.json [--sem-texto] [--so-texto]

Roteiro JSON:
{
 "nome": "evento-100-vendido",
 "voz":    [ {"clip":"IMG_8584","in":12.3,"out":18.9,"t":0.0}, ... ],   # falas do palco (a narração do vídeo); "t" = onde entram
 "planos": [ {"clip":"IMG_8643","in":20.0,"dur":3.2,"vel":0.5,"som":0.0,"crop":[1.0,0.5,0.5]}, ... ],  # imagens, em ordem
 "textos": [ {"t":4.1,"dur":3.6,"lead":"Em apenas","kw":"100% VENDIDO","anim":"convergir","atras":1}, ... ],
 "musica": {"arquivo":"audio/musica.mp3","vol":0.16,"inicio":0.0,"fade":2.5}
}
Cor: NENHUM ajuste. Bruto SDR passa como está; bruto HDR (HLG) só tem a troca técnica obrigatória para SDR
(a mesma "cor do bruto" aprovada na quiropraxia). O usuário vai colorir depois: sai também a versão limpa e as
legendas numa camada com alfa.
"""
import json, os, sys, subprocess, hashlib, glob, time
import numpy as np, cv2

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import legendas as LEG

# pastas do evento: evento.json (criado pelo novo_evento.sh) diz onde estão os brutos e para onde vai a entrega
_cfg = os.path.join(AQUI, "evento.json")
_ev = json.load(open(_cfg, encoding="utf-8")) if os.path.exists(_cfg) else {}
BRUTOS = _ev.get("brutos") or os.path.join(AQUI, "material bruto para edição")
BRUTOS_EXTRA = _ev.get("brutos_extra", [])      # outras pastas de brutos do mesmo evento (ex. os do 1º vídeo)
EXPORT = _ev.get("exportacao") or os.path.join(AQUI, "entrega")
TMP = os.path.join(AQUI, "render"); SEGS = os.path.join(TMP, "segs")
W, H, FPS = 1080, 1920, 30
RVM = os.path.expanduser("~/ferramentas-video/modelos/rvm/rvm_mobilenetv3_fp32.onnx")
HLG = "zscale=min=bt2020nc:pin=bt2020:tin=bt709:rin=tv:m=bt709:p=bt709:t=bt709:r=tv,format=yuv420p"

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(" ".join(cmd)[:2000]); print(r.stderr[-3000:]); raise SystemExit(1)
    return r

_src = {}
_dur_bruto = {}
def bruto(clip):
    if clip not in _src:
        ps = []
        for d in [BRUTOS] + BRUTOS_EXTRA:
            ps = [p for p in glob.glob(os.path.join(glob.escape(d), clip + ".*")) if not p.endswith(".tmp")]
            if ps: break
        if not ps: raise SystemExit("bruto não encontrado: " + clip)
        r = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer,r_frame_rate",
                "-of", "csv=p=0", ps[0]]).stdout.strip().replace("\n", ",").split(",")
        fr = [x for x in r if "/" in x] or ["30/1"]
        n, d = fr[0].split("/")
        _src[clip] = (ps[0], "arib-std-b67" in r, float(n) / float(d))
    return _src[clip]

# ---------------------------------------------------------------- planos (imagem)
def plano(p):
    """trecho do bruto -> 1080x1920, 30 qps, velocidade, recorte; áudio próprio (para o 'som' do plano)."""
    os.makedirs(SEGS, exist_ok=True)
    src, hdr, fps_src = bruto(p["clip"])
    vel = p.get("vel", 1.0); dur = p["dur"]; nq = int(round(dur * FPS))
    cauda = p.get("_cauda", 0.0)                 # quadros a mais no fim, para a transição com o próximo plano
    nq_t = nq + int(round(cauda * FPS))
    if p["clip"] not in _dur_bruto:
        _dur_bruto[p["clip"]] = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]).stdout.strip() or 0)
    falta = p["in"] + (dur + cauda) * vel - _dur_bruto[p["clip"]]
    if falta > 0.02:   # o plano pede mais do que o bruto tem: o vídeo encurta e a voz em sincronia desalinha
        raise SystemExit("PLANO MAIOR QUE O BRUTO: %s in %.2f + %.2f s (+%.2f de transição) x vel %.2f passa %.2f s do fim (%.2f s). Ajuste in/dur."
                         % (p["clip"], p["in"], dur, cauda, vel, falta, _dur_bruto[p["clip"]]))
    k = hashlib.md5(json.dumps([p["clip"], p["in"], nq_t, vel, p.get("crop"), p.get("espelho"), 4], sort_keys=True).encode()).hexdigest()[:12]
    out = os.path.join(SEGS, "%s_%s.mkv" % (p["clip"], k))
    if os.path.exists(out): return out
    vf = []
    if hdr: vf.append(HLG)
    vf.append("setpts=(PTS-STARTPTS)/%.4f" % vel)
    vf.append("fps=%d" % FPS)
    esc, cx, cy = p.get("crop", [1.0, 0.5, 0.5])
    vf.append("scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos" % (int(W * esc), int(H * esc)))
    vf.append("crop=%d:%d:(iw-%d)*%.3f:(ih-%d)*%.3f" % (W, H, W, cx, H, cy))
    if p.get("espelho"): vf.append("hflip")
    vf.append("format=yuv420p")
    af = "asetpts=PTS-STARTPTS,atempo=%.4f,aresample=48000" % vel if vel >= 0.5 else "asetpts=PTS-STARTPTS,atempo=0.5,atempo=%.4f,aresample=48000" % (vel / 0.5)
    tmp = out + ".tmp.mkv"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % p["in"], "-i", src, "-t", "%.4f" % ((dur + cauda) * vel + 0.5),
        "-vf", ",".join(vf), "-af", af, "-frames:v", str(nq_t), "-t", "%.4f" % (nq_t / FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p",
        "-c:a", "pcm_s16le", "-ac", "2", "-ar", "48000", tmp])
    os.replace(tmp, out)
    return out

def transicoes(rot):
    """duração da transição na ENTRADA de cada plano (0 = corte seco). Roteiro: "transicao": {"tipo": "fade", "dur": 0.3}
    vale para todos; um plano pode ter "trans": {"tipo": ..., "dur": ...} ou "trans": null (corte seco).
    O plano que entra começa no tempo dele (a voz em sincronia não desalinha); o plano que sai ganha 'dur' s de cauda."""
    pad = rot.get("transicao"); out = []
    for i, p in enumerate(rot["planos"]):
        tr = p.get("trans", pad) if i > 0 else None
        out.append((tr["tipo"], float(tr["dur"])) if tr and tr.get("dur", 0) > 0 else None)
    for i, p in enumerate(rot["planos"]):
        nxt = out[i + 1] if i + 1 < len(out) else None
        p["_cauda"] = nxt[1] if nxt else 0.0
    return out

def montar_imagem(rot, pasta):
    """junta os planos: corte seco (concat) ou com transições leves (xfade) entre eles."""
    trs = transicoes(rot)
    if any(trs): return montar_imagem_xfade(rot, pasta, trs)
    lista = os.path.join(pasta, "planos.txt"); ts = []; t = 0.0
    with open(lista, "w", encoding="utf-8") as f:
        for i, p in enumerate(rot["planos"]):
            s = plano(p); f.write("file '%s'\n" % s.replace("\\", "/").replace("'", "'\\''"))
            nq = int(round(p["dur"] * FPS)); ts.append((t, t + nq / FPS, p)); t += nq / FPS
            print("  plano %2d %6.2f-%6.2f %s %.2f vel %.2f" % (i, ts[-1][0], ts[-1][1], p["clip"], p["in"], p.get("vel", 1)), flush=True)
    base = os.path.join(pasta, "imagem.mkv")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", base])
    return base, ts, t

def montar_imagem_xfade(rot, pasta, trs):
    segs, ts = [], []; t = 0.0
    for i, p in enumerate(rot["planos"]):
        segs.append(plano(p))
        nq = int(round(p["dur"] * FPS)); ts.append((t, t + nq / FPS, p)); t += nq / FPS
        print("  plano %2d %6.2f-%6.2f %s %.2f vel %.2f %s" % (i, ts[-1][0], ts[-1][1], p["clip"], p["in"], p.get("vel", 1),
              ("<- %s %.2fs" % trs[i]) if trs[i] else ""), flush=True)
    ins, fil = [], []
    for i, s in enumerate(segs):
        ins += ["-i", s]; fil.append("[%d:v]fps=%d,settb=AVTB,format=yuv420p,setpts=PTS-STARTPTS[v%d]" % (i, FPS, i))
    ant = "v0"
    for i in range(1, len(segs)):
        tipo, d = trs[i] or ("fade", 1.0 / FPS)        # corte seco = 1 quadro de fusão (invisível)
        fil.append("[%s][v%d]xfade=transition=%s:duration=%.4f:offset=%.4f[x%d]" % (ant, i, tipo, d, ts[i][0], i)); ant = "x%d" % i
    base = os.path.join(pasta, "imagem.mkv")
    sh(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fil), "-map", "[%s]" % ant, "-t", "%.4f" % t,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", base])
    return base, ts, t

# ---------------------------------------------------------------- áudio
def montar_audio(rot, ts, dur, pasta):
    """voz (falas do palco) + som próprio dos planos (vol 'som') + música (ducking sob a voz)."""
    ins, fil, mix = [], [], []
    for i, v in enumerate(rot["voz"]):
        src = bruto(v["clip"])[0]; ins += ["-ss", "%.3f" % v["in"], "-t", "%.3f" % (v["out"] - v["in"]), "-i", src]
        fa = min(0.04, (v["out"] - v["in"]) / 4)
        # nivela cada fala em -17 LUFS (o iPhone gravou cada uma num volume diferente)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", "%.3f" % v["in"], "-t", "%.3f" % (v["out"] - v["in"]), "-i", src,
                            "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        try: lufs = float(r.stderr[r.stderr.rindex("Summary"):].split("I:")[1].split("LUFS")[0])
        except Exception: lufs = -20.0
        ganho = 10 ** ((-17.0 - lufs) / 20) * v.get("vol", 1.0)
        print("  voz %d %s %.2f-%.2f  %.1f LUFS -> ganho %.2f" % (i, v["clip"], v["in"], v["out"], lufs, ganho), flush=True)
        fil.append("[%d:a]aresample=48000,pan=stereo|c0=c0|c1=c0,afade=t=in:d=%.3f,afade=t=out:st=%.3f:d=%.3f,volume=%.3f,adelay=%d|%d[v%d]"
                   % (i, fa, v["out"] - v["in"] - fa, fa, ganho, int(v["t"] * 1000), int(v["t"] * 1000), i))
    nv = len(rot["voz"])
    fil.append("".join("[v%d]" % i for i in range(nv)) + "amix=inputs=%d:normalize=0:dropout_transition=0,apad,atrim=0:%.3f[voz]" % (nv, dur))
    # som próprio dos planos: só onde 'som' > 0
    k = nv; somas = []
    for (a, b, p) in ts:
        if p.get("som", 0) > 0:
            seg = plano(p); ins += ["-i", seg]
            fil.append("[%d:a]atrim=0:%.3f,afade=t=in:d=0.08,afade=t=out:st=%.3f:d=0.25,volume=%.2f,adelay=%d|%d[s%d]"
                       % (k, b - a, max(0, b - a - 0.25), p["som"], int(a * 1000), int(a * 1000), k))
            somas.append("[s%d]" % k); k += 1
    if somas:
        fil.append("".join(somas) + "amix=inputs=%d:normalize=0:dropout_transition=0,apad,atrim=0:%.3f[amb]" % (len(somas), dur))
    m = rot.get("musica")
    if m:
        ins += ["-ss", "%.3f" % m.get("inicio", 0), "-i", os.path.join(AQUI, m["arquivo"])]
        fil.append("[voz]asplit=2[voz1][chave]")
        fil.append("[%d:a]aresample=48000,atrim=0:%.3f,afade=t=out:st=%.3f:d=%.2f,volume=%.3f[mus0]"
                   % (k, dur, dur - m.get("fade", 2.5), m.get("fade", 2.5), m.get("vol", 0.16)))
        fil.append("[mus0][chave]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=450:makeup=1[mus]")
        partes = "[voz1][mus]" + ("[amb]" if somas else "")
        fil.append(partes + "amix=inputs=%d:normalize=0:dropout_transition=0[mix]" % (3 if somas else 2))
    else:
        fil.append("[voz]" + ("[amb]" if somas else "") + "amix=inputs=%d:normalize=0:dropout_transition=0[mix]" % (2 if somas else 1))
    bruto_wav = os.path.join(pasta, "mix_bruto.wav")
    sh(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fil), "-map", "[mix]", "-ar", "48000", bruto_wav])
    # -14 LUFS (2 passadas) + limitador a 192 kHz (pico real <= -1,5 dBTP depois do AAC)
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", bruto_wav, "-af", "loudnorm=I=-14:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ln = ("loudnorm=I=-14:TP=-2:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (j["input_i"], j["input_tp"], j["input_lra"], j["input_thresh"], j["target_offset"]))
    final = os.path.join(pasta, "audio_final.wav")
    sh(["ffmpeg", "-v", "error", "-y", "-i", bruto_wav, "-af", ln + ",equalizer=f=2000:width_type=o:w=1.4:g=-2,aresample=192000,alimiter=limit=0.70:attack=1:release=60:level=0,aresample=48000",
        "-ar", "48000", "-c:a", "pcm_s24le", final])
    return final

# ---------------------------------------------------------------- recorte das pessoas (RVM) e legendas
class Recorte:
    def __init__(self):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = 3
        self.s = ort.InferenceSession(RVM, so, providers=["CPUExecutionProvider"]); self.reset()
    def reset(self):
        self.rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    def __call__(self, rgb_small):
        src = (rgb_small.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        out = self.s.run(None, {"src": src, "r1i": self.rec[0], "r2i": self.rec[1], "r3i": self.rec[2], "r4i": self.rec[3],
                                "downsample_ratio": np.array([0.4], np.float32)})
        self.rec = out[2:]
        return out[1][0, 0]

def ler_quadros(video, t0, n, w=W, h=H):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "%.4f" % t0, "-i", video, "-frames:v", str(n), "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h), "-"], stdout=subprocess.PIPE)
    for _ in range(n):
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.stdout.close(); p.wait()

def mattes_textos(rot, base, pasta):
    """roda o RVM nos quadros de cada texto (com 0,5 s de aquecimento) e guarda os recortes (540x960)."""
    rv = None; res = {}
    for i, ev in enumerate(rot.get("textos", [])):
        if not ev.get("atras", 1): continue
        sob = [(round(a0, 3), pl["clip"], pl["in"], pl.get("vel", 1), pl.get("crop")) for (a0, b0, pl) in rot["_ts"] if a0 < ev["t"] + ev["dur"] and b0 > ev["t"] - 0.5]
        k = hashlib.md5(json.dumps([ev["t"], ev["dur"], sob], sort_keys=True).encode()).hexdigest()[:10]
        cache = os.path.join(pasta, "matte_%02d_%s.npy" % (i, k))
        if os.path.exists(cache): res[i] = np.load(cache); continue
        rv = rv or Recorte(); rv.reset()
        aq = min(0.5, ev["t"]); t0 = ev["t"] - aq
        n = int(round((ev["dur"] + aq) * FPS)) + 1
        ms = []
        for q in ler_quadros(base, t0, n, 540, 960):
            ms.append((rv(q) * 255).astype(np.uint8))
        ms = np.stack(ms[int(round(aq * FPS)):]); np.save(cache, ms); res[i] = ms
        print("  recorte texto %d: %d quadros" % (i, len(ms)), flush=True)
    return res

def compor(rot, base, mattes, saida_com, saida_alfa):
    """lê a imagem montada, desenha as legendas (atrás das pessoas quando 'atras') e grava:
    saida_com (vídeo com legendas, sem áudio) e saida_alfa (só as legendas, ProRes 4444 com alfa)."""
    evs = rot.get("textos", [])
    for i, ev in enumerate(evs):
        if "x0" in ev: continue
        if i in mattes:
            uni = np.max(mattes[i].astype(np.float32) / 255, axis=0)
            uni = cv2.resize(uni, (W, H), interpolation=cv2.INTER_LINEAR)
            uni = cv2.dilate(uni, np.ones((9, 9), np.uint8))
        else:
            uni = np.zeros((H, W), np.float32)
        m = LEG.posicionar(ev, uni, y_pref=ev.get("y_pref"), seguro=tuple(ev.get("seguro", (300, 1250))))
        if i in mattes and m[5] > 0.6:      # pessoa enche o quadro: a legenda vai para a frente dela
            ev["atras"] = 0; mattes.pop(i)
            m = LEG.posicionar(ev, uni, y_pref=ev.get("y_pref"), seguro=tuple(ev.get("seguro", (300, 1250))))
        ev["x0"], ev["y0"] = m[1], m[2]
        print("  texto %d %-22s x=%d y=%d cobre=%.2f pior=%.2f" % (i, ev["kw"].replace("\n", " "), m[1], m[2], m[4], m[5]), flush=True)
    nq = int(round(rot["_dur"] * FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", saida_com], stdin=subprocess.PIPE)
    alf = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                            "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0", saida_alfa], stdin=subprocess.PIPE)
    vazio = np.zeros((H, W, 4), np.uint8)
    for q, fr in enumerate(ler_quadros(base, 0, nq)):
        t = q / FPS; ativos = [(i, ev) for i, ev in enumerate(evs) if ev["t"] <= t < ev["t"] + ev["dur"]]
        if not ativos:
            enc.stdin.write(fr.tobytes()); alf.stdin.write(vazio.tobytes()); continue
        cam = np.zeros((H, W, 4), np.float32)
        for i, ev in ativos:
            c = np.asarray(LEG.desenhar(ev, t - ev["t"], ev["dur"], ev["x0"], ev["y0"])).astype(np.float32) / 255
            if i in mattes:
                j = min(len(mattes[i]) - 1, int(round((t - ev["t"]) * FPS)))
                a = cv2.resize(mattes[i][j].astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LINEAR)
                c[..., 3] *= (1 - a)
            a = c[..., 3:4]; cam[..., :3] = cam[..., :3] * (1 - a) + c[..., :3] * a; cam[..., 3:4] = cam[..., 3:4] * (1 - a) + a
        out = fr.astype(np.float32) * (1 - cam[..., 3:4]) + cam[..., :3] * 255 * cam[..., 3:4]
        enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
        alf.stdin.write(np.clip(cam * 255, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); alf.stdin.close(); enc.wait(); alf.wait()

# ---------------------------------------------------------------- tudo
def render(rot, sem_texto=False):
    nome = rot["nome"]; pasta = os.path.join(TMP, nome); os.makedirs(pasta, exist_ok=True); os.makedirs(EXPORT, exist_ok=True)
    t0 = time.time()
    base, ts, dur = montar_imagem(rot, pasta); rot["_dur"] = dur; rot["_ts"] = ts
    print("imagem: %.1f s (%.0f s de trabalho)" % (dur, time.time() - t0), flush=True)
    audio = montar_audio(rot, ts, dur, pasta)
    print("áudio pronto (%.0f s)" % (time.time() - t0), flush=True)
    with open(os.path.join(pasta, "linha_do_tempo.txt"), "w", encoding="utf-8") as f:
        for i, (a, b, p) in enumerate(ts): f.write("plano %2d %6.2f-%6.2f %s %.2f vel %.2f som %.2f\n" % (i, a, b, p["clip"], p["in"], p.get("vel", 1), p.get("som", 0)))
        for v in rot["voz"]: f.write("voz %6.2f-%6.2f %s %.2f-%.2f\n" % (v["t"], v["t"] + v["out"] - v["in"], v["clip"], v["in"], v["out"]))
        for e in rot.get("textos", []): f.write("texto %6.2f-%6.2f %s | %s\n" % (e["t"], e["t"] + e["dur"], e.get("lead", ""), e["kw"].replace("\n", " / ")))
    limpo = os.path.join(EXPORT, nome + "_sem-legenda.mov")
    sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "prores_ks", "-profile:v", "3",
        "-pix_fmt", "yuv422p10le", "-vendor", "apl0", "-c:a", "pcm_s24le", "-shortest", limpo])
    if sem_texto: return
    mattes = mattes_textos(rot, base, pasta)
    com = os.path.join(pasta, "com_legenda.mp4"); alfa = os.path.join(EXPORT, nome + "_legendas-alfa.mov")
    compor(rot, base, mattes, com, alfa)
    final = os.path.join(EXPORT, nome + ".mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", com, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", final])
    print("PRONTO %s (%.0f s)" % (final, time.time() - t0), flush=True)

if __name__ == "__main__":
    rot = json.load(open(sys.argv[1], encoding="utf-8"))
    render(rot, sem_texto="--sem-texto" in sys.argv)
