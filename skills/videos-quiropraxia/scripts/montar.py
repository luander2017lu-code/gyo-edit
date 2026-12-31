# -*- coding: utf-8 -*-
"""Montador do projeto quiropraxia (formato viral refs 5-8 + visual refs 1-4).

uso:
  python -I montar.py roteiros/01.json            -> renderiza o vídeo
  python -I montar.py roteiros/01.json --snap 3 12 40   -> só quadros de conferência (com textos)
  python -I montar.py roteiros/01.json --rascunho -> render rápido em 540x960

Roteiro JSON:
{
 "nome": "01-dor-nivel-8",
 "lut": "quente",
 "cenas": [ {"clip":"IMG_1910","in":655.0,"out":661.5, "zoom":1, "pb":0, "crop":[1.0,0.5,0.5], "vol":1.0} ],
 "textos": [
   {"tipo":"gancho","texto":"CASO GRAVE!","ini":0.1,"fim":3.4},
   {"tipo":"historia","texto":"Ele chegou com **dor 8**\\nde 0 a 10 😢","ini":4,"fim":8.5, "y":900},
   {"tipo":"segue","ini":20,"fim":24.5},
   {"tipo":"continua","texto":"Continua na **parte 2**…\\nSegue para não perder 🙏","ini":..,"fim":..}
 ]
}
Tempos dos textos são no tempo FINAL do vídeo. "**palavra**" = ExtraBold; o resto Medium.
"""
import json, os, sys, subprocess, hashlib, math, random, shutil
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
# lote.json (escrito pelo novo_lote.sh): {"brutos": "<pasta dos brutos>", "exportacao": "<pasta de saída>"}
_CFG = json.load(open(os.path.join(AQUI, "lote.json"), encoding="utf-8")) if os.path.exists(os.path.join(AQUI, "lote.json")) else {}
ED = os.path.abspath(os.path.join(AQUI, "..", ".."))
BRUTOS = _CFG.get("brutos") or os.path.join(ED, "vídeos-brutos", "quiropraxia")
EXPORT = _CFG.get("exportacao") or os.path.join(ED, "exportação", "quiropraxia")
TMP = os.path.join(AQUI, "render")
SEGS = os.path.join(TMP, "segs")
FONTE = os.path.join(AQUI, "fontes", "Montserrat-VF.woff2")
EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
LUTS = {"quente": os.path.join(AQUI, "luts", "iphone-hlg-quente.cube"),
        "natural": os.path.join(AQUI, "luts", "iphone-hlg-natural.cube")}
W, H, FPS = 1080, 1920, 24
VERMELHO = (8, 179, 188)  # faixa do gancho: verde-turquesa #08B3BC (pedido do usuário, 04/12/2026)

# ---------------------------------------------------------------- fontes
_fc = {}
def fonte(peso, tam):
    k = (peso, tam)
    if k not in _fc:
        f = ImageFont.truetype(FONTE, tam)
        f.set_variation_by_axes([peso])
        _fc[k] = f
    return _fc[k]
_ec = {}
def femoji(tam):
    if tam not in _ec:
        _ec[tam] = ImageFont.truetype(EMOJI, tam)
    return _ec[tam]

def e_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0xFE0F, 0x200D)

def runs_da_linha(linha):
    """'Ele chegou **travado** 😢' -> [(txt, 'b'|'m'|'e')]"""
    linha = linha.replace("…", "...")
    linha = "".join(ch for ch in linha if not e_emoji(ch)).rstrip()  # sem emojis (pedido do usuário)
    out = []; bold = False; buf = ""
    i = 0
    while i < len(linha):
        if linha[i:i+2] == "**":
            if buf: out.append((buf, "b" if bold else "m")); buf = ""
            bold = not bold; i += 2; continue
        ch = linha[i]
        if e_emoji(ch):
            if buf: out.append((buf, "b" if bold else "m")); buf = ""
            if out and out[-1][1] == "e": out[-1] = (out[-1][0] + ch, "e")
            else: out.append((ch, "e"))
        else:
            buf += ch
        i += 1
    if buf: out.append((buf, "b" if bold else "m"))
    return out

def fonte_run(tipo, tam, peso_m=500, peso_b=800):
    if tipo == "e": return femoji(int(tam * 0.92))
    return fonte(peso_b if tipo == "b" else peso_m, tam)

def largura(runs, tam, pm=500, pb=800):
    return sum(fonte_run(t, tam, pm, pb).getlength(s) for s, t in runs)

# ---------------------------------------------------------------- desenho
def sombra(camada, raio=10, opac=0.6, dy=3, raio2=3, opac2=0.45):
    a = np.array(camada.split()[-1], dtype=np.float32)
    base = Image.fromarray(a.astype(np.uint8))
    s1 = base.filter(ImageFilter.GaussianBlur(raio))
    s2 = base.filter(ImageFilter.GaussianBlur(raio2))
    s = np.maximum(np.array(s1, np.float32) * opac, np.array(s2, np.float32) * opac2)
    sh = Image.new("RGBA", camada.size, (0, 0, 0, 0))
    sh.putalpha(Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)))
    out = Image.new("RGBA", camada.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, dy))
    out.alpha_composite(camada)
    return out

def bloco_texto(linhas, tam, nvis=None, pm=500, pb=800, entre=1.28, cor=(255, 255, 255)):
    """desenha linhas centralizadas; nvis = nº de caracteres visíveis (máquina de escrever)."""
    lr = [runs_da_linha(l) for l in linhas]
    ws = [largura(r, tam, pm, pb) for r in lr]
    lh = int(tam * entre)
    bw = int(max(ws) + 60); bh = lh * len(lr) + 40
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    resta = 10**9 if nvis is None else nvis
    for i, (runs, w) in enumerate(zip(lr, ws)):
        x = (bw - w) / 2; y = 20 + i * lh
        for s, t in runs:
            f = fonte_run(t, tam, pm, pb)
            if resta <= 0: break
            vis = s if t == "e" else s[:resta]
            if t == "e":
                d.text((x, y + tam * 0.06), vis, font=f, embedded_color=True)
                resta -= 1
            else:
                d.text((x, y), vis, font=f, fill=cor)
                resta -= len(vis)
            x += f.getlength(s)
    return im

def n_chars(linhas):
    n = 0
    for l in linhas:
        for s, t in runs_da_linha(l):
            n += 1 if t == "e" else len(s)
    return n

def ease_out(x): return 1 - (1 - x) ** 3

def quadro_texto(ev, t):
    """retorna (imagem RGBA, x, y, chave) do evento no tempo t (relativo ao vídeo) ou None"""
    ini, fim = ev["ini"], ev["fim"]
    if t < ini or t >= fim: return None
    r = t - ini; resto = fim - t
    tipo = ev["tipo"]
    if tipo in ("historia", "continua"):
        linhas = ev["texto"].split("\n")
        tam = ev.get("tam", 52)
        total = n_chars(linhas)
        nvis = min(total, int(r * ev.get("cps", 18)) + 1)
        a = 1.0 if resto > 0.2 else resto / 0.2
        a = round(a, 2)
        chave = ("h", id(ev), nvis, a)
        def faz():
            im = sombra(bloco_texto(linhas, tam, nvis))
            return mult_alpha(im, a)
        y = ev.get("y", 900)
        return chave, faz, y
    if tipo == "gancho":
        k = min(1.0, r / 0.5)
        a = ease_out(k) if resto > 0.15 else resto / 0.15
        esc = 1.1 - 0.1 * ease_out(k)
        fr = int(r * FPS)
        dx = dy = 0
        if r < 0.3:
            rnd = random.Random(fr); dx = rnd.randint(-2, 2); dy = rnd.randint(-2, 2)
        a = round(a, 2); esc = round(esc, 3)
        chave = ("g", id(ev), a, esc, dx, dy)
        def faz():
            im = faixa(ev["texto"], ev.get("tam", 60))
            if esc != 1.0:
                im = im.resize((int(im.width * esc), int(im.height * esc)), Image.LANCZOS)
            im = sombra(im, raio=14, opac=0.45, dy=4, raio2=4, opac2=0.25)
            return mult_alpha(im, a), dx, dy
        return chave, faz, ev.get("y", 900)
    if tipo == "segue":
        k = min(1.0, r / 0.35)
        a = ease_out(k) if resto > 0.3 else resto / 0.3
        off = int(40 * (1 - ease_out(k)))
        a = round(a, 2)
        chave = ("s", id(ev), a, off)
        def faz():
            im = sombra(bloco_texto([ev.get("texto", "**Me segue** 🙌")], ev.get("tam", 68), pm=800))
            return mult_alpha(im, a), 0, off
        return chave, faz, ev.get("y", 1250)
    raise ValueError(tipo)

def mult_alpha(im, a):
    if a >= 0.999: return im
    al = np.array(im.split()[-1], np.float32) * max(0.0, a)
    im = im.copy(); im.putalpha(Image.fromarray(al.astype(np.uint8)))
    return im

def faixa(texto, tam):
    runs = runs_da_linha(texto)
    while largura(runs, tam, 800, 800) > 960 and tam > 36:
        tam -= 2
    f = fonte(800, tam)
    w = largura(runs, tam, 800, 800)
    padx, pady = 26, 14
    asc, desc = f.getmetrics()
    th = int(tam * 1.0)
    bw = int(w + 2 * padx); bh = int(th + 2 * pady + tam * 0.18)
    im = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + bw, 20 + bh), radius=10, fill=VERMELHO + (255,))
    x = 20 + padx
    ytxt = 20 + (bh - th) / 2 - tam * 0.08
    for s, t in runs:
        ft = fonte_run(t, tam, 800, 800)
        if t == "e": d.text((x, ytxt + tam * 0.05), s, font=ft, embedded_color=True)
        else: d.text((x, ytxt), s, font=ft, fill=(255, 255, 255))
        x += ft.getlength(s)
    return im

def compor(evs, t, cache):
    partes = []
    for ev in evs:
        q = quadro_texto(ev, t)
        if q: partes.append(q)
    if not partes: return ("vazio",), None
    chave = tuple(p[0] for p in partes)
    return chave, partes

def render_camada(evs, dur, pasta):
    os.makedirs(pasta, exist_ok=True)
    for f in os.listdir(pasta): os.remove(os.path.join(pasta, f))
    vazio = os.path.join(pasta, "vazio.png")
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(vazio)
    nq = int(round(dur * FPS))
    lista = []; ultimo = None; cont = 0; ncache = {}
    for i in range(nq):
        t = i / FPS
        chave, partes = compor(evs, t, None)
        if chave != ultimo:
            if ultimo is not None: lista.append([arq, cont])
            if partes is None: arq = vazio
            else:
                if chave not in ncache:
                    tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    for ch, faz, y in partes:
                        r = faz()
                        if isinstance(r, tuple): im, dx, dy = r
                        else: im, dx, dy = r, 0, 0
                        x0 = (W - im.width) // 2 + dx
                        y0 = int(y - im.height / 2) + dy
                        tela.alpha_composite(im, (max(0, x0), max(0, y0)))
                    p = os.path.join(pasta, "q%05d.png" % len(ncache))
                    tela.save(p, compress_level=1)
                    ncache[chave] = p
                arq = ncache[chave]
            ultimo = chave; cont = 0
        cont += 1
    lista.append([arq, cont])
    txt = os.path.join(pasta, "lista.txt")
    with open(txt, "w", encoding="utf-8") as f:
        for a, c in lista:
            f.write("file '%s'\nduration %.6f\n" % (a.replace("\\", "/"), c / FPS))
        f.write("file '%s'\n" % vazio.replace("\\", "/"))
    return txt, len(ncache)

# ---------------------------------------------------------------- vídeo
def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(" ".join(cmd)); print(r.stderr[-3000:]); raise SystemExit(1)
    return r

_src = {}
def fonte_bruto(clip):
    """arquivo do bruto (IMG_1908.MOV, .mov, .mp4...) e se é HLG/BT.2020 (iPhone HDR) ou SDR comum."""
    if clip not in _src:
        import glob
        ps = [p for p in glob.glob(os.path.join(BRUTOS, clip + ".*")) if p.lower().endswith((".mov", ".mp4", ".m4v"))]
        if not ps: print("bruto não encontrado:", clip, "em", BRUTOS); raise SystemExit(1)
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=color_transfer,color_primaries", "-of", "csv=p=0", ps[0]],
                           capture_output=True, text=True)
        _src[clip] = (ps[0], "bt2020" in r.stdout or "arib-std-b67" in r.stdout or "smpte2084" in r.stdout)
    return _src[clip]

def filtro_cena(c, lut, rasc=False):
    hdr = fonte_bruto(c["clip"])[1]
    if lut == "bruto" and not hdr:  # bruto SDR (BT.709): cor intocada
        vf = ["format=gbrp16le"]
    elif lut == "bruto":  # cor do bruto, sem grade (04/12/2026): HLG exibido como SDR, só BT.2020 -> BT.709
        vf = ["zscale=min=bt2020nc:pin=bt2020:tin=bt709:rin=tv:m=bt709:p=bt709:t=bt709:r=full", "format=gbrp16le"]
    else:
        vf = ["zscale=min=bt2020nc:rin=tv:r=full:m=bt2020nc", "format=gbrp16le",
              "lut3d='%s':interp=tetrahedral" % LUTS[lut].replace("\\", "/").replace(":", "\\:")]
    vf.append("scale=%d:%d:flags=lanczos" % (W, H))
    esc, cx, cy = c.get("crop", [1.0, 0.5, 0.5])
    if esc > 1.0:
        cw, ch = int(W / esc) // 2 * 2, int(H / esc) // 2 * 2
        x = int(min(max(cx * W - cw / 2, 0), W - cw)); y = int(min(max(cy * H - ch / 2, 0), H - ch))
        vf.append("crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (cw, ch, x, y, W, H))
    if c.get("zoom"):
        z = c.get("zoom") if isinstance(c.get("zoom"), float) else 0.06
        durz = max(3.5, (c["out"] - c["in"]))
        vf.append("scale=w='trunc(%d*(1+%.3f*min(t/%.2f\\,1))/2)*2':h=-2:eval=frame:flags=bicubic,crop=%d:%d" % (W, z, durz, W, H))
    if c.get("pb"): vf.append("hue=s=0")
    if lut != "bruto": vf.append("vignette=angle=%s:eval=init" % ("0.5" if lut == "natural" else "PI/5"))
    vf.append("fps=%d" % FPS)
    if rasc: vf.append("scale=540:960")
    vf.append("format=yuv420p")
    return ",".join(vf)

def segmento(c, lut, rasc=False):
    os.makedirs(SEGS, exist_ok=True)
    k = hashlib.md5(json.dumps([c, lut, rasc, 3], sort_keys=True).encode()).hexdigest()[:12]
    out = os.path.join(SEGS, "%s_%s.mkv" % (c["clip"], k))
    if os.path.exists(out): return out
    src = fonte_bruto(c["clip"])[0]
    d = c["out"] - c["in"]
    nq = int(round(d * FPS)); d = nq / FPS
    fa = min(0.012, d / 4)
    af = "aresample=48000"
    if c.get("fi", 1): af += ",afade=t=in:d=%.3f" % fa
    if c.get("fo", 1): af += ",afade=t=out:st=%.3f:d=%.3f" % (d - fa, fa)
    if c.get("vol", 1.0) != 1.0: af += ",volume=%.2f" % c["vol"]
    tmp = out + ".tmp.mkv"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % c["in"], "-i", src, "-t", "%.4f" % d,
        "-vf", filtro_cena(c, lut, rasc), "-af", af, "-frames:v", str(nq),
        "-c:v", "libx264", "-preset", "veryfast" if rasc else "ultrafast", "-crf", "28" if rasc else "12",
        "-c:a", "pcm_s16le", "-ac", "2", tmp])
    os.replace(tmp, out)
    return out

def duracao_total(cenas):
    return sum(int(round((c["out"] - c["in"]) * FPS)) / FPS for c in cenas)

_pal = {}
def palavras(clip):
    if clip not in _pal:
        import glob
        p = glob.glob(os.path.join(AQUI, "brutos", "audio", "t", clip, "*.json"))
        ws = json.load(open(p[0], encoding="utf-8")) if p else []
        for w in ws:   # a transcrição às vezes estica a palavra por segundos: limita ao tempo de fala
            letras = sum(ch.isalnum() for ch in w["text"])
            w["end"] = min(w["end"], w["start"] + 0.35 + 0.11 * letras)
        _pal[clip] = ws
    return _pal[clip]

PRE, POS = 0.14, 0.30   # folga antes da 1ª palavra / depois da última (a transcrição marca o fim cedo)
FINAL = (".", "?", "!", "...", "…")

def ajustar_fim(clip, out, maxext=2.5, ini_min=0.0):
    """nunca corta no meio da palavra nem da frase: estende até o fim da frase (máx. maxext s)."""
    ws = palavras(clip)
    prev = [i for i, w in enumerate(ws) if w["start"] < out]
    if not prev: return out
    i0 = i = prev[-1]
    if out - ws[i]["end"] > POS: return out            # já está no silêncio depois da palavra
    while (not ws[i]["text"].rstrip().endswith(FINAL) and i + 1 < len(ws)
           and ws[i + 1]["start"] - ws[i]["end"] < 0.45 and ws[i + 1]["end"] <= out + maxext):
        i += 1
    acabou = ws[i]["text"].rstrip().endswith(FINAL) or i + 1 >= len(ws) or ws[i + 1]["start"] - ws[i]["end"] >= 0.45
    if not acabou:   # a frase não termina perto: volta para o fim da frase anterior
        j = i0
        while j > 0 and not ws[j]["text"].rstrip().endswith(FINAL): j -= 1
        if j > 0 and ws[j]["end"] > ini_min + 1.0:
            i = j
    nxt = ws[i + 1]["start"] if i + 1 < len(ws) else ws[i]["end"] + 1
    return round(min(ws[i]["end"] + POS, nxt - 0.08) if not acabou and i < i0 else max(out, min(ws[i]["end"] + POS, nxt - 0.08)), 3)

def ajustar_ini(clip, inn):
    """nunca começa no meio da palavra: recua para antes dela."""
    ws = palavras(clip)
    for j, w in enumerate(ws):
        if w["end"] > inn and w["start"] < inn + PRE:
            ant = ws[j - 1]["end"] + 0.06 if j else 0.0
            return round(max(min(inn, w["start"] - PRE), ant, 0.0), 3)
        if w["start"] >= inn + PRE: break
    return inn

def expandir(c):
    """cena com "auto": corta só os silêncios longos (> gap) guiado pelas palavras da transcrição;
    troca aberto/fechado só em pausas reais de fim de frase (nada de corte no meio da fala)."""
    if not c.get("auto"): return [c]
    gap = c.get("gap", 0.65)
    ws = [w for w in palavras(c["clip"]) if w["start"] >= c["in"] - 0.05 and w["end"] <= c["out"] + 0.05]
    if not ws: return [dict(c, auto=False)]
    blocos = []; a = ws[0]["start"]; b = ws[0]["end"]
    for w in ws[1:]:
        if w["start"] - b > gap: blocos.append([a, b]); a = w["start"]
        b = max(b, w["end"])
    blocos.append([a, b])
    out = []
    for i, (a, b) in enumerate(blocos):
        ini = max(a - PRE, c["in"]) if i == 0 else a - PRE
        fim = min(b + POS, c["out"]) if i == len(blocos) - 1 else b + POS
        if out and ini - out[-1]["out"] < 0.30: out[-1]["out"] = round(fim, 3); continue
        if fim - ini < 0.35: continue
        d = {k: v for k, v in c.items() if k not in ("auto", "gap", "alterna")}
        d["in"] = round(ini, 3); d["out"] = round(fim, 3)
        out.append(d)
    if c.get("alterna", 1):
        base = c.get("crop", [1.0, 0.5, 0.5])
        fecha = c.get("fechado", [1.16, 0.5, 0.42])
        novo = []; k = 0
        for d in out:
            ini = d["in"]; cortes = []
            for w1, w2 in zip(ws, ws[1:]):
                if w1["end"] < d["in"] or w2["start"] > d["out"]: continue
                g = w2["start"] - w1["end"]
                p = w1["end"] + min(g / 2, 0.2)
                fimfrase = w1["text"].rstrip().endswith(FINAL)
                if p - ini < 3.2 or d["out"] - p < 1.8: continue
                if (g >= 0.12 and (fimfrase or w1["text"].rstrip().endswith(","))) or g >= 0.3 or (g >= 0.08 and p - ini >= 5.0):
                    p = d["in"] + round((p - d["in"]) * FPS) / FPS   # no quadro exato: emenda contínua
                    cortes.append(round(p, 4)); ini = p
            pts = [d["in"]] + cortes + [d["out"]]
            for a, b in zip(pts, pts[1:]):
                e = dict(d); e["in"] = a; e["out"] = b
                e["crop"] = fecha if k % 2 else base
                if k % 2 == 0 and "zoom" in e and k > 0: e.pop("zoom")
                novo.append(e); k += 1
        out = novo
    return out

def preparar(rot):
    """expande cenas automáticas e converte textos presos a cenas em tempos finais."""
    cenas = []; marcas = []; t = 0.0; coberturas = []
    orig = rot["cenas"]
    for k, c in enumerate(orig):
        ini = t
        c = dict(c)
        cob = c.pop("cobre", [])
        # emenda contínua do mesmo take (out desta = in da próxima): não mexe nessa borda
        cola_ant = k > 0 and orig[k - 1]["clip"] == c["clip"] and abs(orig[k - 1]["out"] - c["in"]) < 0.01
        cola_prox = k + 1 < len(orig) and orig[k + 1]["clip"] == c["clip"] and abs(orig[k + 1]["in"] - c["out"]) < 0.01
        if not c.get("seco"):
            if not cola_ant: c["in"] = ajustar_ini(c["clip"], c["in"])
            if not cola_prox: c["out"] = ajustar_fim(c["clip"], c["out"], ini_min=c["in"])
        for d in expandir(c):
            cenas.append(d); t += int(round((d["out"] - d["in"]) * FPS)) / FPS
        marcas.append((ini, t))
        for b in cob:   # cena de ajuste POR CIMA da fala (som dela baixo por baixo)
            a0 = ini + b.get("ini", 0.0); dur = min(b["dur"], t - a0)
            if dur > 0.5:
                coberturas.append({"clip": b["clip"], "in": b["in"], "out": round(b["in"] + dur, 3), "t0": round(a0, 3),
                                   "vol": b.get("vol", 0.35), "crop": b.get("crop", [1.0, 0.5, 0.5])})
    # emendas contínuas (mesmo take, sem tempo tirado): sem micro-fade no som
    for i in range(1, len(cenas)):
        if cenas[i]["clip"] == cenas[i - 1]["clip"] and abs(cenas[i]["in"] - cenas[i - 1]["out"]) < 0.002:
            cenas[i]["fi"] = 0; cenas[i - 1]["fo"] = 0
    rot["_cob"] = coberturas
    textos = []
    for ev in rot.get("textos", []):
        e = dict(ev)
        if "cena" in e:
            s0 = marcas[e["cena"]][0]
            e["ini"] = s0 + e.get("ini", 0.0)
            if "fim_cena" in e: e["fim"] = marcas[e["fim_cena"]][1] + e.get("fim", 0.0)
            elif "dur" in e: e["fim"] = e["ini"] + e["dur"]
            else: e["fim"] = s0 + e["fim"]
        if e.get("ate_o_fim"): e["fim"] = t
        if "do_fim" in e: e["ini"] = t - e["do_fim"]; e["fim"] = t
        e["fim"] = min(e["fim"], t)
        textos.append(e)
    return cenas, textos, marcas, t

def posicionar(textos, video):
    """texto central, mas sobe/desce para não tampar rosto nem a ação (mão no pé, martelo...).
    y "auto" (ou ausente) = escolhe; o y dado vira só a preferência. "fixo": 1 mantém o y."""
    import cv2
    fr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    pf = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
    cap = cv2.VideoCapture(video)
    S = 4  # 1080x1920 -> 270x480
    def ler(t):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        return cv2.resize(f, (W // S, H // S)) if ok else None
    for e in textos:
        if e.get("fixo"): continue
        pref = e.get("y", 960) if isinstance(e.get("y"), (int, float)) else (900 if e["tipo"] == "gancho" else 1000)
        nl = len(e.get("texto", "").split("\n"))
        alt = 110 if e["tipo"] == "gancho" else int(nl * 52 * 1.28 + 40)
        a, b = e["ini"] + 0.15, max(e["ini"] + 0.3, e["fim"] - 0.15)
        custo_rosto = np.zeros(H // S, np.float32); custo_mov = np.zeros(H // S, np.float32); n = 0
        for t in np.linspace(a, b, max(3, min(8, int((b - a) * 2)))):
            f1 = ler(t); f2 = ler(t + 0.25)
            if f1 is None or f2 is None: continue
            n += 1
            g1 = cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(f2, cv2.COLOR_BGR2GRAY)
            big = cv2.resize(g1, (W // 2, H // 2))
            rostos = list(fr.detectMultiScale(big, 1.1, 5, minSize=(40, 40))) + list(pf.detectMultiScale(big, 1.1, 5, minSize=(40, 40)))
            for (x, y, w, h) in rostos:
                y0 = max(0, int((y - 0.3 * h) / 2)); y1 = int((y + 1.3 * h) / 2)
                custo_rosto[y0:y1] += 1.0
            d = cv2.absdiff(cv2.GaussianBlur(g1, (7, 7), 0), cv2.GaussianBlur(g2, (7, 7), 0))
            m = (d[:, 15:255] > 14).astype(np.float32)
            frac = m.mean()
            if frac < 0.45:   # câmera parada: o que mexe é a ação
                custo_mov += m.mean(1)
        if not n: continue
        custo_rosto /= n; custo_mov /= n
        melhor = None
        for yc in range(560, 1541, 20):
            r0, r1 = (yc - alt // 2) // S, (yc + alt // 2) // S
            c = 3.0 * custo_rosto[r0:r1].mean() + 2.0 * custo_mov[r0:r1].mean() + 0.22 * abs(yc - pref) / 400
            if melhor is None or c < melhor[0]: melhor = (c, yc)
        e["y"] = melhor[1]

def render(rot, rasc=False, snaps=None):
    nome = rot["nome"]; lut = rot.get("lut", "quente")
    base = os.path.join(TMP, nome); os.makedirs(base, exist_ok=True)
    cenas, textos, marcas, dur = preparar(rot)
    rot = dict(rot, textos=textos)
    with open(os.path.join(base, "linha_do_tempo.txt"), "w", encoding="utf-8") as f:
        for i, (a, b) in enumerate(marcas):
            c = rot["cenas"][i]
            f.write("cena %2d  %6.2f-%6.2f  %s %.1f-%.1f\n" % (i, a, b, c["clip"], c["in"], c["out"]))
        for e in textos: f.write("texto %s %.2f-%.2f %s\n" % (e["tipo"], e["ini"], e["fim"], e.get("texto", "").replace("\n", " / ")))
    if "--plano" in sys.argv:
        print(open(os.path.join(base, "linha_do_tempo.txt"), encoding="utf-8").read()); print("total %.1f s, %d cortes" % (dur, len(cenas))); return
    segs = [segmento(c, lut, rasc) for c in cenas]
    lista = os.path.join(base, "cenas.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for s in segs: f.write("file '%s'\n" % s.replace("\\", "/"))
    junto = os.path.join(base, "junto%s.mkv" % ("_r" if rasc else ""))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", junto])
    cob = rot.get("_cob", [])
    if cob:
        junto2 = os.path.join(base, "junto_cob%s.mkv" % ("_r" if rasc else ""))
        args = ["ffmpeg", "-v", "error", "-y", "-i", junto]
        fc = []; vprev = "[0:v]"; alab = ["[0:a]"]
        for k, b in enumerate(cob):
            args += ["-i", segmento(dict(clip=b["clip"], **{"in": b["in"], "out": b["out"], "crop": b["crop"]}), lut, rasc)]
            t0, t1 = b["t0"], b["t0"] + b["out"] - b["in"]
            fc.append("[%d:v]setpts=PTS-STARTPTS+%.4f/TB[b%d]" % (k + 1, t0, k))
            fc.append("%s[b%d]overlay=0:0:enable='between(t,%.4f,%.4f)':eof_action=pass[v%d]" % (vprev, k, t0, t1 - 0.001, k))
            vprev = "[v%d]" % k
            fc.append("[%d:a]volume=%.2f,adelay=%d:all=1[a%d]" % (k + 1, b["vol"], int(t0 * 1000), k)); alab.append("[a%d]" % k)
        fc.append("%samix=inputs=%d:normalize=0:duration=first[am]" % ("".join(alab), len(alab)))
        sh(args + ["-filter_complex", ";".join(fc), "-map", vprev, "-map", "[am]", "-t", "%.4f" % dur,
                   "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-c:a", "pcm_s16le", junto2])
        junto = junto2
    posicionar(rot.get("textos", []), junto)
    with open(os.path.join(base, "linha_do_tempo.txt"), "a", encoding="utf-8") as f:
        for b in cob: f.write("cobre %.2f-%.2f %s %.1f\n" % (b["t0"], b["t0"] + b["out"] - b["in"], b["clip"], b["in"]))
        for e in rot.get("textos", []): f.write("y %s %.2f %s\n" % (e["tipo"], e["ini"], e.get("y")))
    camada, nimg = render_camada(rot.get("textos", []), dur, os.path.join(base, "camada"))
    print("duração %.2f s, %d cenas, %d imagens de texto" % (dur, len(segs), nimg))
    if snaps:
        os.makedirs(os.path.join(base, "snaps"), exist_ok=True)
        for t in snaps:
            p = os.path.join(base, "snaps", "t%06.2f.jpg" % t)
            sh(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", junto, "-f", "concat", "-safe", "0", "-i", camada,
                "-filter_complex", "[1:v]trim=start=%.3f,setpts=PTS-STARTPTS[o];[0:v]scale=%d:%d[b];[o]scale=%d:%d[o2];[b][o2]overlay=0:0" % (t, W // 2, H // 2, W // 2, H // 2),
                "-frames:v", "1", p])
        print("snaps em", os.path.join(base, "snaps"))
        return
    os.makedirs(EXPORT, exist_ok=True)
    # áudio: 2 passadas de loudnorm (-14 LUFS, limitador 0.70 a 192 kHz -> pico <= -1,5 dBTP depois do AAC (04/12))
    pre = "highpass=f=75,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=180:makeup=2"
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", junto, "-af", pre + ",loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    js = r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1]
    m = json.loads(js)
    ln = ("loudnorm=I=-14:TP=-2.0:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (m["input_i"], m["input_tp"], m["input_lra"], m["input_thresh"], m["target_offset"]))
    escala = "scale=540:960," if rasc else ""
    saida = os.path.join(EXPORT if not rasc else base, nome + ("-rascunho" if rasc else "") + ".mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", junto, "-f", "concat", "-safe", "0", "-i", camada,
        "-filter_complex", "[1:v]%sformat=rgba[o];[0:v][o]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v];[0:a]%s,%s,aresample=192000,alimiter=limit=0.70:attack=1:release=60:level=0,aresample=48000[a]" % (escala, pre, ln),
        "-map", "[v]", "-map", "[a]", "-t", "%.4f" % dur,
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida])
    print("ok", saida)
    return saida

if __name__ == "__main__":
    rot = json.load(open(sys.argv[1], encoding="utf-8"))
    if "--snap" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--snap") + 1:]]
        render(rot, rasc="--rascunho" in sys.argv, snaps=ts)
    else:
        render(rot, rasc="--rascunho" in sys.argv)
