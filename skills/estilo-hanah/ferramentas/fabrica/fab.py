# -*- coding: utf-8 -*-
"""FÁBRICA do ESTILO HANAH (cópia própria da fábrica da skill formatos, adaptada em 10/12/2026: voz ~10 dB acima da música como nos vídeos dela, trilha em seções que trocam nas viradas, render pela placa de vídeo quando houver). Cada vídeo é um dicionário em videos.py; os brutos ficam em projeto.py. Aqui: corte, sincronia, legenda, HTML e mix.
uso:  $PY fab.py corte <id|tudo>   recorta a fala (imagem + voz, já em sincronia) e o recorte da pessoa
      $PY fab.py html  <id|tudo>   gera v/<id>/index.html (HyperFrames)
      $PY fab.py som   <id|tudo>   mixa e junta com v/<id>/imagem.mp4 -> exportação
Em html/js, @35.60@ = momento do vídeo em que o bruto está em 35,60 s (2º uso do mesmo trecho: @35.60#2@)."""
import os, sys, re, json, subprocess, wave, shutil
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); SR = 48000; FPS = 30
from projeto import BRUTOS, SAIDA       # BRUTOS = {id: dict(arq=caminho, cor=filtro ffmpeg ou "", fix={tempo da palavra: texto certo})}


# Placa de vídeo NVIDIA (09/12/2026): só vale no PC que tem a variável VIDEOS_GYO_FFMPEG_GPU
# (caminho de um ffmpeg com NVENC; ver INSTALACAO-FERRAMENTAS.md, seção 3). Sem ela, o comando sai igual.
# Com ela: decodifica na placa, reduz antes da conversão de cor do HLG e o H.264 sai pelo NVENC (cq = crf + 6).
def gpu(cmd):
    g = __import__("os").environ.get("VIDEOS_GYO_FFMPEG_GPU")
    cmd = [str(x) for x in cmd]
    if not g or not cmd or cmd[0] != "ffmpeg" or "libx264" not in cmd:
        return cmd
    out, i = [g], 1
    while i < len(cmd):
        a = cmd[i]
        if a == "-i" and cmd[i + 1] != "-":
            out += ["-hwaccel", "cuda"]                                  # decodifica o bruto (HEVC do iPhone) na placa
        if a == "-vf" and "zscale" in cmd[i + 1]:                         # reduz antes de converter a cor: 2x mais rápido, mesma imagem
            f = cmd[i + 1].split(","); z = next(k for k, x in enumerate(f) if x.startswith("zscale"))
            s = next((x for x in f[z:] if x.startswith("scale=") and "flags=lanczos" in x and "eval=frame" not in x), None)
            out += ["-vf", ",".join(([s] if s else []) + f)]; i += 2; continue
        if a == "-c:v" and cmd[i + 1] == "libx264":
            out += ["-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-b:v", "0", "-spatial-aq", "1"]; i += 2; continue
        if a == "-preset":
            i += 2; continue
        if a == "-crf":
            out += ["-cq", str(int(float(cmd[i + 1])) + 6)]; i += 2; continue   # NVENC precisa de ~6 a mais para a mesma qualidade
        out.append(a); i += 1
    return out


def ff(*a): subprocess.run(gpu(["ffmpeg", "-v", "error", "-y", *map(str, a)]), check=True)
def pasta(v): p = os.path.join(A, "v", v["id"]); os.makedirs(os.path.join(p, "assets"), exist_ok=True); return p
def q(x): return round(round(x * FPS) / FPS, 4)                       # cortes na grade de quadros


def op(c): return c[2] if len(c) > 2 else {}


def linha(v):
    """[(entra, sai, t)] na linha do tempo do vídeo; a velocidade de cada corte está em op(corte)["vel"]"""
    t = v.get("ini", 0.0); r = []
    for c in v["cortes"]: a, b = c[:2]; k = op(c).get("vel", 1); d = q((b - a) / k); r.append((a, a + d * k, round(t, 4))); t += d
    return r, round(t, 4)


def T(v, s, n=1):
    L = linha(v)[0]; c = [(x, op(v["cortes"][i]).get("vel", 1)) for i, x in enumerate(L) if x[0] - .2 <= s <= x[1] + .2]
    if not c: raise SystemExit("%s: %.2f não está nos cortes" % (v["id"], s))
    (a, b, t), k = c[min(n, len(c)) - 1]; return max(0.0, round(t + (s - a) / k, 3))


def quadro_vertical(o):
    """preenche 1080x1920 sem distorcer (bruto horizontal, quadrado ou vertical). x, y = centro do interesse (0 a 1); zoom >= 1"""
    z = o.get("zoom", 1); return "scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*%.3f:(ih-1920)*%.3f,setsar=1" % (round(540 * z) * 2, round(960 * z) * 2, o.get("x", .5), o.get("y", .5))


def tem_audio(f): return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip())


def corte(v):
    p = pasta(v); src = BRUTOS[v["bruto"]]["arq"]; L, fim = linha(v); C = [op(c) for c in v["cortes"]]; arq = lambda o: BRUTOS[o.get("bruto", v["bruto"])]["arq"]
    ent, fv = [], ""
    for i, (a, b, t) in enumerate(L):
        k = C[i].get("vel", 1); ent += ["-ss", "%.4f" % a, "-t", "%.4f" % (b - a + .1), "-i", arq(C[i])]
        fv += "[%d:v:0]setpts=(PTS-STARTPTS)/%.4f,fps=%d,%s,trim=duration=%.4f,setpts=PTS-STARTPTS[v%d];" % (i, k, FPS, quadro_vertical(C[i]), (b - a) / k, i)
    n = len(L); ff(*ent, "-filter_complex", fv + "".join("[v%d]" % i for i in range(n)) + "concat=n=%d:v=1:a=0,%s,tpad=stop_mode=clone:stop_duration=%.3f,format=yuv420p[v]" % (n, (BRUTOS[v["bruto"]].get("cor") or "null"), max(0, v["fim"] - fim) + .1), "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", 15, "-g", 15, "-movflags", "+faststart", os.path.join(p, "assets", "ela.mp4"))
    tot = np.zeros(int((v["fim"] + 1) * SR), np.float32)
    for i, (a, b, t) in enumerate(L):
        o = C[i]; k = o.get("vel", 1)
        if o.get("mudo") or not tem_audio(arq(o)): continue
        real = v.get("audio") == "real"                                # som do lugar (processo, ASMR, evento): só um nível, sem tratar como voz
        af = "highpass=f=40" if real else "highpass=f=80,afftdn=nr=8:nf=-45,equalizer=f=240:t=q:w=1:g=-2,equalizer=f=3600:t=q:w=1.2:g=1.8,deesser=i=0.3,acompressor=threshold=-22dB:ratio=2.6:attack=8:release=120"
        if k != 1: af += ",atempo=%.4f" % min(2, max(.5, k))
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % a, "-t", "%.4f" % (b - a), "-i", arq(o), "-map", "0:a:0", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
        x = np.frombuffer(r.stdout, np.float32).copy()[:int((b - a) / k * SR)]; w = int(.02 * SR)
        if len(x) < 2 * w: continue
        e = np.array([np.sqrt((x[z:z + w] ** 2).mean()) for z in range(0, len(x) - w, w)]); act = x[:len(e) * w].reshape(-1, w)[e > e.max() * .07]; g = 10 ** (-19 / 20) / (np.sqrt((act ** 2).mean()) + 1e-9)
        x *= min(g, 8.0 if real else 30.0); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        z = int(t * SR); m = min(len(x), len(tot) - z); tot[z:z + m] += x[:m]
    wv = wave.open(os.path.join(p, "voz.wav"), "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(tot, -.98, .98) * 32767).astype(np.int16).tobytes()); wv.close()
    for k, (a, b) in enumerate(v.get("recorte", [])): recorte(p, a, b, k)
    for nome, s, d in v.get("extras", []):                           # plano mudo extra do mesmo bruto
        ff("-ss", s, "-t", d, "-i", src, "-map", "0:v:0", "-an", "-vf", "fps=30,%s,%s,format=yuv420p" % (quadro_vertical({}), BRUTOS[v["bruto"]].get("cor") or "null"), "-c:v", "libx264", "-crf", 15, "-g", 15, os.path.join(p, "assets", nome + ".mp4"))
    print(v["id"], "fala até %.2f, vídeo %.2f" % (fim, v["fim"]))


def recorte(p, a, b, k):
    """pessoa com fundo transparente (RVM) -> assets/rec<k>.webm, para texto passar atrás dela"""
    import onnxruntime as ort
    s = ort.InferenceSession(os.path.expanduser("~/ferramentas-video/modelos/rvm/rvm_mobilenetv3_fp32.onnx"), providers=["CPUExecutionProvider"]); rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    import cv2
    v = os.path.join(p, "assets", "ela.mp4"); n = int(round((b - a) * FPS)); r = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "%.4f" % a, "-i", v, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "18", "-b:v", "0", "-g", "15", "-row-mt", "1", "-cpu-used", "4", os.path.join(p, "assets", "rec%d.webm" % k)], stdin=subprocess.PIPE)
    prim = True
    for _ in range(n):
        z = r.stdout.read(1080 * 1920 * 3)
        if len(z) < 1080 * 1920 * 3: break
        f = np.frombuffer(z, np.uint8).reshape(1920, 1080, 3); m = cv2.resize(f, (720, 1280), interpolation=cv2.INTER_AREA).astype(np.float32).transpose(2, 0, 1)[None] / 255
        for _k in range(4 if prim else 1):
            o = s.run(None, {"src": m, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": np.array([.35], np.float32)}); rec = o[2:]
        prim = False; al = np.clip((cv2.resize(o[1][0, 0], (1080, 1920), interpolation=cv2.INTER_LINEAR) - .06) / .88, 0, 1); w.stdin.write(np.dstack([f, (al * 255).astype(np.uint8)]).tobytes())
    w.stdin.close(); w.wait(); r.wait()


def palavras(v):
    out = []
    for c, (a, b, t) in zip(v["cortes"], linha(v)[0]):
        o = op(c); n = o.get("bruto", v["bruto"]); k = o.get("vel", 1); p = os.path.join(A, "brutos", "%s.json" % n)
        if o.get("mudo") or not os.path.exists(p): continue
        fx = {**BRUTOS[n].get("fix", {}), **v.get("fix", {})}; ant = len(out)
        for x in json.load(open(p, encoding="utf-8")):
            x = dict(x, end=min(x["end"], x["start"] + .35 + .11 * sum(ch.isalnum() for ch in x["text"])))   # transcrição que estica a palavra (09/12/2026)
            if a - .15 <= x["start"] and x["end"] > a + .05 and x["start"] < b - .12:   # palavra que começa no corte entra; o fim dela é limitado ao corte
                if x["start"] in (v.get("leg") or {}).get("tira", []): continue
                s = fx.get(x["start"], x["text"]); ini = t + max(0, x["start"] - a) / k; f = t + (min(x["end"], b) - a) / k
                if s == "" and out: out[-1][2] = f; continue
                if s: out.append([s, round(ini, 3), round(f, 3), x["start"]])
        if len(out) > ant: out[-1].append("fim")
    return out


def legendas(v):
    """grupos curtos; quebra na pontuação, na pausa, no corte e em max caracteres. leg = {css, max, forte, pula:[(a,b)], y, quebra:[tempo do bruto]}"""
    o = v.get("leg")
    if not o: return "", "", ""
    W = palavras(v)
    if not W: return "", "", ""
    G = [[]]; mx = o.get("max", 24); qb = o.get("quebra", [])
    for i, w in enumerate(W):
        if any(a <= w[1] < b for a, b in o.get("pula", [])):
            if G[-1]: G.append([])
            continue
        n = len(" ".join(z[0] for z in G[-1])) + 1 + len(w[0])
        if G[-1] and (n > mx or w[1] - G[-1][-1][2] > .45 or w[3] in qb): G.append([])
        G[-1].append(w)
        if re.search(r"[.?!:]$", w[0]) or "fim" in w[4:] or (w[0].endswith(",") and len(" ".join(z[0] for z in G[-1])) > mx * .5): G.append([])
    G = [g for g in G if g]; h, j = [], []; modo = o.get("modo", "palavra")
    norm = lambda s: re.sub(r"[^\wáéíóúâêôãõç%-]", "", s.lower()); forte = {norm(z) for z in o.get("forte", [])}
    for k, g in enumerate(G):
        a = max(0.0, g[0][1] - .05); prox = G[k + 1][0][1] - .05 if k + 1 < len(G) else v["fim"]; b = min(prox, g[-1][2] + .55)
        h.append('<div class="lg" id="lg%d">%s</div>' % (k, " ".join('<span class="w%s" id="w%d-%d">%s</span>' % (" d" if norm(w[0]) in forte else "", k, i, w[0]) for i, w in enumerate(g))))
        j.append("tl.set('#lg%d',{visibility:'visible'},%.3f);tl.set('#lg%d',{visibility:'hidden'},%.3f);" % (k, a, k, b))
        if modo == "palavra": j += ["tl.fromTo('#w%d-%d',{opacity:0,y:12,filter:'blur(7px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.16,ease:'power3.out'},%.3f);" % (k, i, max(0, w[1] - .05)) for i, w in enumerate(g)]
        elif modo == "pop": j.append("tl.fromTo('#lg%d',{scale:.86},{scale:1,duration:.14,ease:'back.out(2)'},%.3f);" % (k, a))
        print("   %5.2f-%5.2f %s" % (a, b, " ".join(w[0] for w in g)))
    return ".lg{position:absolute;left:70px;width:940px;top:%dpx;text-align:center;visibility:hidden;line-height:1.16;%s}.lg .w{display:inline-block}%s" % (o.get("y", 1240), o["css"], ".lg .d{%s}" % o["destaque"] if o.get("destaque") else ""), "\n".join(h), "\n".join(j)


JS = r"""
const tl=gsap.timeline({paused:true});
const prog=(t,a,d,e)=>gsap.parseEase(e||'none')(gsap.utils.clamp(0,1,(t-a)/d));
const H=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
function foco(s,t,o={}){tl.fromTo(s,{opacity:0,filter:'blur(14px)',y:o.y===undefined?24:o.y},{opacity:1,filter:'blur(0px)',y:0,duration:o.d||.5,ease:'power3.out',stagger:o.st||0},t)}
function some(s,t,o={}){tl.to(s,{opacity:0,filter:'blur(12px)',duration:o.d||.28,ease:'power2.in'},t)}
function conta(s,a,b,t,d,f,e){const el=document.querySelector(s),o={v:a};const w=()=>{el.textContent=f(o.v)};w();tl.fromTo(o,{v:a},{v:b,duration:d,ease:e||'power2.out',onUpdate:w},t)}
function traco(s,t,d,st){document.querySelectorAll(s).forEach((p,i)=>{const L=p.getTotalLength?p.getTotalLength():400;gsap.set(p,{strokeDasharray:L+2,strokeDashoffset:L+2});tl.to(p,{strokeDashoffset:0,duration:d||.6,ease:'power2.inOut'},t+i*(st||.08))})}
// câmera: [tempo, escala, duração(0 = corte seco), x, y]
function camera(C,org){gsap.set('.cam',{transformOrigin:org});C.forEach(([t,s,d,x,y],i)=>{const p={scale:s,x:x||0,y:y||0};if(i===0&&!d)gsap.set('.cam',p);if(d)tl.to('.cam',{...p,duration:d,ease:d>1.6?'none':'power3.inOut'},t);else tl.set('.cam',p,t)})}
function quadro(f,fim){const o={t:0};f(0);tl.fromTo(o,{t:0},{t:fim,duration:fim,ease:'none',onUpdate:()=>f(o.t)},0)}
"""
F = "@font-face{font-family:'Pop';font-weight:500;src:url('assets/fonts/Poppins-Medium.ttf')}@font-face{font-family:'Pop';font-weight:600;src:url('assets/fonts/Poppins-SemiBold.ttf')}@font-face{font-family:'Pop';font-weight:700;src:url('assets/fonts/Poppins-Bold.ttf')}@font-face{font-family:'Pop';font-weight:800;src:url('assets/fonts/Poppins-ExtraBold.ttf')}@font-face{font-family:'Man';font-weight:200 800;src:url('assets/fonts/Manrope.ttf')}"


def html(v):
    p = pasta(v); fd = os.path.join(p, "assets", "fonts"); os.makedirs(fd, exist_ok=True); fo = os.path.join(A, "fontes")
    for x in os.listdir(fo): shutil.copy(os.path.join(fo, x), fd)
    tk = lambda s: re.sub(r"@([\d.]+)(?:#(\d))?@", lambda m: "%.3f" % T(v, float(m.group(1)), int(m.group(2) or 1)), s)
    print("==", v["id"]); c, h, j = legendas(v); fala = linha(v)[1] - v.get("ini", 0); vid = lambda id, src, a, d, x="", ms=0: '<video id="%s" class="clip" muted playsinline data-start="%.3f" data-duration="%.3f" data-media-start="%.3f" data-track-index="%d" src="assets/%s" style="%s"></video>' % (id, a, d, ms, 2 + (hash(id) % 5), src, x)
    body = tk(v["html"]); V100 = "position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"
    body = body.replace("{ELA}", vid("ela", "ela.mp4", v.get("ini", 0), v["fim"] - v.get("ini", 0) - .001, V100))
    for k, (a, b) in enumerate(v.get("recorte", [])): body = body.replace("{REC%d}" % k, vid("rec%d" % k, "rec%d.webm" % k, a, b - a, V100))
    for nome, s, d in v.get("extras", []): body = re.sub(r"\{X:%s:([\d.]+):([\d.]+)\}" % nome, lambda m: vid("x-" + nome, nome + ".mp4", float(m.group(1)), float(m.group(2)), V100), body)
    for m in re.finditer(r"\{B:([\w-]+):([\d.]+):([\d.]+)\}", body):   # b-roll de broll/prep/<nome>.mp4 (09/12/2026)
        shutil.copy(os.path.join(A, "broll", "prep", m.group(1) + ".mp4"), os.path.join(p, "assets", m.group(1) + ".mp4"))
    body = re.sub(r"\{B:([\w-]+):([\d.]+):([\d.]+)\}", lambda m: vid("b-%s-%d" % (m.group(1), float(m.group(2)) * 10), m.group(1) + ".mp4", float(m.group(2)), float(m.group(3)), V100), body)
    doc = """<!doctype html>
<html lang="pt-BR" data-resolution="portrait"><head><meta charset="UTF-8"><title>%s</title><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>%shtml,body{margin:0;padding:0;width:1080px;height:1920px;overflow:hidden;background:%s}#root{position:absolute;inset:0;overflow:hidden;font-variant-numeric:lining-nums}*{font-variant-numeric:lining-nums !important}#hr{font-variant-numeric:lining-nums tabular-nums !important}.ch{position:absolute;inset:0;overflow:hidden}.ab{position:absolute}.ce{position:absolute;left:0;width:1080px;text-align:center}svg{overflow:visible}
%s
%s</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="%s" data-width="1080" data-height="1920">
%s
<div id="legs" class="ch" style="z-index:50">%s</div>
</div>
<script>(()=>{%s
%s
%s
window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;})();</script></body></html>""" % (v["titulo"], F, v.get("fundo", "#1d1714"), tk(v["css"]), c, v["fim"], body, h, JS, tk(v["js"]), j)
    open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(doc)
    open(os.path.join(p, "hyperframes.json"), "w").write('{"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","media":{"autoProxy":true}}')


def ler(p, af="anull"):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


_s = {}
def sfx(n):
    if n not in _s:
        OV = os.path.join(A, "sfx-biblioteca", "openverse"); UI = os.path.join(A, "sfx-biblioteca", "uisfx-cc0", "studio")
        M = dict(wh=OV + "/whoosh/swipe-whoosh_b7ae7822.mp3", wh2=OV + "/whoosh/swing-1-5_2242127b.mp3", wh3=OV + "/whoosh/digital-whoosh-softwav_70ebf580.mp3", boom=OV + "/impacto-grave/boomwav_8183388d.mp3", rise=OV + "/riser/riser_96a9062b.mp3", snap=UI + "/snap.mp3", check=UI + "/check.mp3")
        x = ler(M.get(n) or os.path.join(A, "sfx", n + ".wav")); _s[n] = x / (np.abs(x).max() + 1e-9)
    return _s[n]


PESO = "highpass=f=60,treble=g=4:f=1500"                                # aproxima como o ouvido percebe o volume
def media(x, n): c = np.cumsum(np.pad(x, (n // 2 + 1, n - n // 2 - 1), mode="edge"), dtype=np.float64); return np.maximum(0, c[n - 1:] - np.concatenate([[0], c[:-n]]))[:len(x)] / n


def nivel_trilha(v, voz_k, mu_k, g):
    """ganho da trilha: a voz fica v["voz_acima"] dB acima (padrão 10, medido nos vídeos da Hanah: voz -19,6 LUFS, trilha -29,1) e sobe no máximo 3 dB nas pausas longas"""
    f = g > .6; alvo = v.get("voz_acima", 10); P = (mu_k ** 2).mean(1); V = np.sqrt((voz_k[f] ** 2).mean()); loc = np.sqrt(media(P, 2 * SR)) + 1e-9
    c = np.minimum(1, np.sqrt(P.mean()) / loc) * 10 ** (-min(3, (v.get("musica") or ())[3] if len(v.get("musica") or ()) > 3 else 3) * g / 20)      # segura os trechos em que a música cresce
    c *= V * 10 ** (-alvo / 20) / (np.sqrt((P * c ** 2)[f].mean()) + 1e-9); print("%s: voz %.1f dB acima da trilha" % (v["id"], 20 * np.log10(V / np.sqrt((P * c ** 2)[f].mean())))); return c


def trilha(v, af, N):
    """música do vídeo, cada parte normalizada a -17 dBFS RMS.
    v["musica"]  = (arquivo, início no arquivo, dB sem fala, sobe nas pausas)            -> uma faixa
    v["musicas"] = [(arquivo, início no arquivo, entra no vídeo em s), ...]           -> troca de faixa nas viradas, como a Hanah"""
    L = v.get("musicas") or [(v["musica"][0], v["musica"][1], 0.0)]; out = np.zeros((N, 2), np.float32); X = int(.12 * SR)
    for k, (m, ini, t0) in enumerate(L):
        t1 = L[k + 1][2] if k + 1 < len(L) else N / SR; a = int(t0 * SR); n = min(N - a, int((t1 - t0) * SR) + X)
        if n <= 0: continue
        x = ler(os.path.join(A, "musica", m if m.endswith((".mp3", ".wav")) else m + ".mp3"), af)[int(ini * SR):][:n].copy(); x *= 10 ** (-17 / 20) / (np.sqrt((x ** 2).mean()) + 1e-9)
        if k: x[:X] *= np.linspace(0, 1, X)[:, None]
        if k + 1 < len(L): x[-X:] *= np.linspace(1, 0, X)[:, None]
        out[a:a + len(x)] += x
    return out


def som(v, so=False):
    p = pasta(v); N = int(v["fim"] * SR); fit = lambda x: np.vstack([x[:N], np.zeros((max(0, N - len(x)), 2), np.float32)])
    voz = fit(ler(os.path.join(p, "voz.wav"))); e = np.abs(voz[:, 0]) * (0 if v.get("audio") == "real" else 1); w = int(.01 * SR); e = np.array([np.sqrt((e[i:i + w] ** 2).mean()) for i in range(0, N, w)]); g = np.zeros(len(e)); z = 0.0
    for i, a in enumerate((e > 10 ** (-38 / 20)).astype(float)): z += (a - z) * (.22 if a > z else .03); g[i] = z
    g = np.interp(np.arange(N), np.arange(len(g)) * w, g); mix = voz * 1.15
    EQ = "equalizer=f=2600:t=q:w=1.1:g=-2.5"
    if v.get("musica") or v.get("musicas"):
        mu = trilha(v, EQ, N)
        if (g > .6).any(): mu *= nivel_trilha(v, fit(ler(os.path.join(p, "voz.wav"), PESO)) * 1.15, trilha(v, EQ + "," + PESO, N), g)[:, None]
        else: mu *= 10 ** (((v.get("musica") or ("", 0, -10))[2] + 7) / 20)       # sem fala: vale o dB do campo musica
        f = int(.7 * SR); mu[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.4; mix = mix + mu
    for c in v.get("sfx", []):
        n, t, db = c[:3]; o = c[3] if len(c) > 3 else {}; x = sfx(n); t = T(v, float(t[1:].split("#")[0]), int((t.split("#") + ["1"])[1])) + o.get("d", 0) if isinstance(t, str) else t
        if o.get("corta"): x = x[:int(o["corta"] * SR)].copy(); k = min(len(x), int(.12 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
        if o.get("pico", n[:2] in ("wh", "bo", "ri", "hi")): t -= np.abs(x).max(1).argmax() / SR
        i = int(t * SR)
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * 10 ** (db / 20)
    pk = np.abs(mix).max(); b = os.path.join(p, "mix_bruto.wav"); wv = wave.open(b, "wb"); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix / max(1, pk) * 32700).astype(np.int16).tobytes()); wv.close()
    r = subprocess.run(["ffmpeg", "-i", b, "-af", "loudnorm=I=-14:TP=-2:print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr; gan = -13.8 - float(json.loads(r[r.rindex("{"):r.rindex("}") + 1])["input_i"])
    mx = os.path.join(p, "mix.wav"); ff("-i", b, "-af", "volume=%.2fdB,aresample=192000,alimiter=limit=0.72:attack=2:release=80:level=0,aresample=48000" % gan, "-c:a", "pcm_s24le", mx)
    out = os.path.join(SAIDA, v["grupo"], v["arq"] + ".mp4"); os.makedirs(os.path.dirname(out), exist_ok=True); img = os.path.join(p, "imagem.mp4")
    if os.path.exists(img) and not so: ff("-i", img, "-i", mx, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-metadata", "title=" + v["titulo"], "-metadata", "description=" + v.get("desc", ""), "-movflags", "+faststart", out)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out if os.path.exists(out) and not so else mx, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr; print(v["id"], [l.strip() for l in r[r.rindex("Summary"):].split("\n") if "I:" in l or "Peak:" in l])


if __name__ == "__main__":
    from videos import VIDEOS
    cmd = sys.argv[1]; ids = sys.argv[2:]
    for v in VIDEOS:
        if "tudo" in ids or v["id"] in ids or v["id"][0] in ids: {"corte": corte, "html": html, "som": som, "sosom": lambda v: som(v, True)}[cmd](v)
