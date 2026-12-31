# -*- coding: utf-8 -*-
"""Legendas no padrão da REF 3 (cobertura de eventos), para vídeo vertical 1080x1920.

Cada texto = "lead" pequeno (frase de entrada) + "kw" palavra-chave grande em caixa alta (1-2 linhas)
+ "sub" opcional embaixo. A palavra-chave pode ficar ATRÁS das pessoas (recorte RVM), como na ref 3.
Entradas (medidas na ref 3):
  convergir : letras espaçadas e desfocadas que se juntam (SOBRENATURAL, VAI FAZER)
  fantasma  : cópia grande e transparente que encolhe/desliza até o lugar (PODER, ELE É UM PAI)
  acender   : cinza desfocado que acende para branco (CRESCER)
Saída: desfoque + fade (0,35 s).
"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.join(AQUI, "fontes", "Montserrat-VF.woff2")
_fc = {}

def fonte(peso, tam):
    k = (peso, int(tam))
    if k not in _fc:
        f = ImageFont.truetype(FONTE, int(tam)); f.set_variation_by_axes([peso]); _fc[k] = f
    return _fc[k]

def eo(x):  # ease out cubic
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3

def eio(x):
    x = min(max(x, 0.0), 1.0); return 3 * x * x - 2 * x * x * x

# ---------------------------------------------------------------- medidas (px em 1080x1920)
LEAD_T, LEAD_P = 40, 650       # frase de entrada: Montserrat SemiBold 40
KW_T, KW_P = 132, 900          # palavra-chave: Montserrat Black 132 (encolhe até caber)
SUB_T, SUB_P = 38, 600
KW_TRACK = 0.0                 # entreletra extra (em fração do tamanho)
GAP_LEAD = 10                  # espaço lead -> kw
LINHA = 0.96                   # entrelinha da kw
SOMBRA = (0, 0, 0, 120)        # sombra suave para ler em fundo claro (o salão é branco)
MAX_W = 940

def medir_kw(linhas, tam):
    f = fonte(KW_P, tam); larg = []
    for l in linhas:
        w = sum(f.getlength(ch) for ch in l) + KW_TRACK * tam * max(0, len(l) - 1)
        larg.append(w)
    return larg

def layout(ev):
    """posições finais de cada letra (relativas ao canto do bloco) e o tamanho do bloco."""
    linhas = ev["kw"].upper().split("\n")
    tam = KW_T * ev.get("escala", 1.0)
    while max(medir_kw(linhas, tam)) > ev.get("max_w", MAX_W) and tam > 60: tam -= 2
    f = fonte(KW_P, tam)
    asc, desc = f.getmetrics()
    letras = []
    y = 0
    if ev.get("lead"):
        fl = fonte(LEAD_P, LEAD_T)
        y_lead = 0; y = LEAD_T + GAP_LEAD
    larg = medir_kw(linhas, tam)
    alin = ev.get("alinhar", "esq")
    W = max(larg + ([fonte(LEAD_P, LEAD_T).getlength(ev["lead"])] if ev.get("lead") else [0]))
    for li, l in enumerate(linhas):
        x = 0 if alin == "esq" else (W - larg[li]) / 2 if alin == "centro" else W - larg[li]
        for ch in l:
            letras.append((ch, x, y + li * tam * LINHA))
            x += f.getlength(ch) + KW_TRACK * tam
    y_fim = y + (len(linhas) - 1) * tam * LINHA + tam * 0.86
    sub_y = y_fim + 14 if ev.get("sub") else None
    H = (sub_y + SUB_T + 6) if ev.get("sub") else y_fim
    return dict(letras=letras, tam=tam, W=W, H=H, sub_y=sub_y, linhas=linhas, larg=larg, alin=alin)

def desenhar(ev, tau, dur, x0, y0, LW=1080, LH=1920):
    """RGBA (LH x LW) do texto no tempo local tau (s desde o início do texto)."""
    L = ev.get("_lay") or layout(ev); ev["_lay"] = L
    anim = ev.get("anim", "convergir")
    saida = eio((tau - (dur - 0.4)) / 0.4)                      # 0 -> 1 nos últimos 0,4 s
    camada = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    pad = 60
    bw, bh = int(L["W"] + 2 * pad + 400), int(L["H"] + 2 * pad)
    # --- lead
    if ev.get("lead"):
        a = eo(tau / 0.35) * (1 - saida)
        if a > 0.01:
            lt = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(lt)
            xl = 0 if L["alin"] == "esq" else (L["W"] - fonte(LEAD_P, LEAD_T).getlength(ev["lead"])) / 2 if L["alin"] == "centro" else L["W"] - fonte(LEAD_P, LEAD_T).getlength(ev["lead"])
            d.text((pad + xl, pad + (1 - eo(tau / 0.35)) * 10), ev["lead"], font=fonte(LEAD_P, LEAD_T), fill=(255, 255, 255, int(255 * a)))
            colar(camada, lt, x0 - pad, y0 - pad, sombra=True, blur=6 * saida)
    # --- palavra-chave
    t = tau - ev.get("atraso_kw", 0.25 if ev.get("lead") else 0.0)
    if t > 0:
        f = fonte(KW_P, L["tam"]); n = len(L["letras"])
        kt = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(kt)
        blur = 0.0
        if anim == "convergir":
            e = eo(t / 0.75); blur = 12 * (1 - e)
            cx = L["W"] / 2
            for i, (ch, x, y) in enumerate(L["letras"]):
                xi = x + (x - cx) * 0.55 * (1 - e)
                ai = eo((t - 0.03 * i) / 0.45) * (1 - saida)
                d.text((pad + xi, pad + y), ch, font=f, fill=(255, 255, 255, int(255 * ai)))
        elif anim == "acender":
            e = eo(t / 0.6); blur = 8 * (1 - e)
            g = int(120 + 135 * e); ai = (0.45 + 0.55 * e) * (1 - saida) * eo(t / 0.15)
            for ch, x, y in L["letras"]:
                d.text((pad + x, pad + y), ch, font=f, fill=(g, g, g, int(255 * ai)))
        else:  # fantasma
            e = eo(t / 0.7); ai = eo(t / 0.4) * (1 - saida)
            for ch, x, y in L["letras"]:
                d.text((pad + x, pad + y), ch, font=f, fill=(255, 255, 255, int(255 * ai)))
            # cópia grande e transparente que encolhe até o lugar
            if e < 0.999:
                esc = 1 + 1.4 * (1 - e)
                big = kt.resize((int(bw * esc), int(bh * esc)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4 + 8 * (1 - e)))
                big.putalpha(big.getchannel("A").point(lambda v: int(v * 0.30 * (1 - e))))
                dx = (ev.get("lado_fantasma", -1)) * 260 * (1 - e)
                colar(camada, big, int(x0 - pad - (big.width - bw) / 2 + dx), int(y0 - pad - (big.height - bh) / 2), sombra=False, blur=0)
        blur += 9 * saida
        colar(camada, kt, x0 - pad, y0 - pad, sombra=True, blur=blur)
    # --- sub
    t_sub = ev.get("atraso_sub", 0.55)          # a sub pode entrar no tempo da fala dela
    if ev.get("sub") and tau > t_sub:
        a = eo((tau - t_sub) / 0.35) * (1 - saida)
        st = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        ls = fonte(SUB_P, SUB_T).getlength(ev["sub"])
        xs = 0 if L["alin"] == "esq" else (L["W"] - ls) / 2 if L["alin"] == "centro" else L["W"] - ls
        d.text((pad + xs, pad + L["sub_y"]), ev["sub"], font=fonte(SUB_P, SUB_T), fill=(255, 255, 255, int(255 * a)))
        colar(camada, st, x0 - pad, y0 - pad, sombra=True, blur=6 * saida)
    return camada

def caixas(ev):
    """caixas (x, y, w, h) de cada letra da palavra-chave e da lead, relativas ao bloco."""
    L = ev.get("_lay") or layout(ev); ev["_lay"] = L
    f = fonte(KW_P, L["tam"]); cx = []
    for ch, x, y in L["letras"]:
        if ch.strip():
            b = f.getbbox(ch); cx.append((x + b[0], y + b[1], b[2] - b[0], b[3] - b[1]))
    lead = None
    if ev.get("lead"):
        fl = fonte(LEAD_P, LEAD_T); b = fl.getbbox(ev["lead"]); lead = (b[0], b[1], b[2] - b[0], b[3] - b[1])
    sub = None
    if ev.get("sub"):                       # a sub também precisa ficar livre (não cair em cima de rosto)
        fs = fonte(SUB_P, SUB_T); b = fs.getbbox(ev["sub"]); ls = b[2] - b[0]
        xs = 0 if L["alin"] == "esq" else (L["W"] - ls) / 2 if L["alin"] == "centro" else L["W"] - ls
        sub = (xs + b[0], L["sub_y"] + b[1], ls, b[3] - b[1])
    return L, cx, lead, sub

def posicionar(ev, uniao, y_pref=None, seguro=(300, 1250), margem=70):
    """escolhe x0, y0 do bloco. uniao = recorte das pessoas (máximo no tempo do texto), float 0-1, 1920x1080.
    Na ref 3 a palavra passa um pouco atrás da cabeça: queremos ~10% da palavra coberta, nenhuma letra
    coberta mais que ~35%, a lead sempre livre e o bloco perto da altura das cabeças."""
    L, cx, lead, sub = caixas(ev)
    H, W = uniao.shape
    integ = np.pad(uniao, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    def cob(x, y, w, h):
        x0, y0 = int(max(0, min(W, x))), int(max(0, min(H, y))); x1, y1 = int(max(0, min(W, x + w))), int(max(0, min(H, y + h)))
        if x1 <= x0 or y1 <= y0: return 0.0
        s = integ[y1, x1] - integ[y0, x1] - integ[y1, x0] + integ[y0, x0]
        return s / max(1.0, w * h)
    if y_pref is None:
        linhas = np.where(uniao[:, int(W * 0.15):int(W * 0.85)].max(1) > 0.5)[0]
        topo = linhas[0] if len(linhas) else 700
        y_pref = min(max(topo - L["H"] * 0.55, seguro[0]), seguro[1] - L["H"])
    atras = ev.get("atras", 1)
    xs = {"esq": margem, "centro": (W - L["W"]) / 2, "dir": W - margem - L["W"]}
    melhor = None
    for nome, x0 in xs.items():
        for y0 in range(seguro[0], int(seguro[1] - L["H"]) + 1, 15):
            cl = [cob(x0 + x, y0 + y, w, h) for x, y, w, h in cx]
            tot = float(np.mean(cl)); pior = max(cl)
            c = sum(max(0.0, v - 0.30) for v in cl) * 8 + max(0.0, pior - 0.45) * 20
            c += (abs(tot - 0.10) * 3) if atras else tot * 12
            if lead: c += cob(x0 + lead[0], y0 + lead[1], lead[2], lead[3]) * 25
            if sub: c += cob(x0 + sub[0], y0 + sub[1], sub[2], sub[3]) * 25
            c += abs(y0 - y_pref) / 700 + (0.08 if nome == "centro" else 0.0)
            if melhor is None or c < melhor[0]: melhor = (c, int(x0), int(y0), nome, tot, pior)
    return melhor

def colar(camada, img, x, y, sombra=True, blur=0.0):
    if blur > 0.3: img = img.filter(ImageFilter.GaussianBlur(blur))
    if sombra:
        a = img.getchannel("A").filter(ImageFilter.GaussianBlur(14))
        s = Image.new("RGBA", img.size, SOMBRA[:3] + (0,)); s.putalpha(a.point(lambda v: int(v * SOMBRA[3] / 255)))
        camada.alpha_composite(s, (int(x), int(y + 4))) if fora_ok(camada, s, x, y + 4) else colar_seguro(camada, s, x, y + 4)
    camada.alpha_composite(img, (int(x), int(y))) if fora_ok(camada, img, x, y) else colar_seguro(camada, img, x, y)

def fora_ok(c, i, x, y):
    return x >= 0 and y >= 0 and x + i.width <= c.width and y + i.height <= c.height

def colar_seguro(c, i, x, y):
    x, y = int(x), int(y)
    l, t = max(0, -x), max(0, -y)
    r, b = min(i.width, c.width - x), min(i.height, c.height - y)
    if r > l and b > t:
        c.alpha_composite(i.crop((l, t, r, b)), (x + l, y + t))
