#!/usr/bin/env python3
"""Montador de talking head: corta por palavra, legenda ASS curta (1-4 palavras), gráficos de texto
sutis acima da cabeça e normalização de áudio. Cor do bruto intacta (só recodifica, sem LUT).

Uso (da raiz):  python maestro/ferramentas/montar_legendado.py <job-dir> <spec.json> [--saida nome.mp4] [--previa]

spec.json:
{
 "takes": [[ini_bruto, fim_bruto], ...],      # tempos do bruto; encaixados nas palavras da transcrição
 "pad_antes": 0.10, "pad_depois": 0.18,        # folga ao redor das palavras (s)
 "y_legenda": 330,                              # topo da legenda (px, canvas 1080x1920): acima da cabeça
 "troca": {"tireóide": "tireoide"},            # correções ortográficas na legenda
 "graficos": [ {"t": seg_bruto, "dur": 2.4, "linhas": [["p","texto pequeno"],["g","TEXTO GRANDE"]],
                 "oculta_legenda": true, "y": 200} ],
 "sem_legenda": [[ini_bruto, fim_bruto]]        # trechos sem legenda
}
"""
import json, os, re, subprocess, sys, shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTES = os.path.join(RAIZ, "biblioteca", "fontes")


def ass_t(s):
    s = max(0.0, s)
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


def carregar_palavras(job):
    d = json.load(open(os.path.join(job, "analise", "transcricao.json"), encoding="utf8"))
    out = []
    for s in d["segmentos"]:
        for w in s["palavras"]:
            t = w["t"].strip()
            if (t in ("%", "%.", "%,", "+", "+.", "+,") or (t.startswith("-") and len(t) > 1)) and out:
                out[-1]["t"] += t; out[-1]["f"] = w["f"]; continue
            out.append(dict(t=t, i=w["i"], f=w["f"], p=w.get("p", 1.0)))
    return out


def _norm(t):
    return re.sub(r"[^\wÀ-ÿ%]", "", t.lower())


def resolver(take, palavras):
    """take = [ini, fim] em segundos, ou {"de": "frase inicial", "ate": "frase final", "apos": t_min}
    (a frase é procurada nas palavras transcritas, a partir de 'apos'); devolve [ini, fim] em s."""
    if isinstance(take, list):
        return take
    if "texto" in take:  # take manual: [ini, fim] exatos + texto; palavras distribuídas pelo tamanho
        a, b = take["t"]; toks = take["texto"].split(); tot = sum(len(x) + 1 for x in toks); cur = a; ws = []
        for x in toks:
            d = (b - a) * (len(x) + 1) / tot
            ws.append(dict(t=x, i=cur, f=cur + d * 0.9, p=1.0)); cur += d
        return {"a": a, "b": b, "ws": ws, "exato": True}
    def achar(frase, apos, depois_de=None):
        alvo = [_norm(x) for x in frase.split()]
        for k in range(len(palavras) - len(alvo) + 1):
            if palavras[k]["i"] < apos:
                continue
            if all(_norm(palavras[k + j]["t"]) == alvo[j] for j in range(len(alvo))):
                return palavras[k]["i"], palavras[k + len(alvo) - 1]["f"]
        raise SystemExit(f"frase não encontrada após {apos}: {frase}")
    i0, f0 = achar(take["de"], take.get("apos", 0))
    _, f1 = achar(take["ate"], i0 - 0.001) if take.get("ate") else (0, f0)
    return [i0 - 0.001, f1 + 0.001]


def dividir_pausas(takes, palavras, gap_max):
    """Divide um take em dois onde há pausa interna maior que gap_max (a pausa some do corte)."""
    out = []
    for tk in takes:
        if isinstance(tk, dict):
            out.append(tk); continue
        a, b = tk
        ws = [w for w in palavras if a <= (w["i"] + w["f"]) / 2 <= b]
        ini = a
        for x, y in zip(ws, ws[1:]):
            if y["i"] - x["f"] > gap_max:
                out.append([ini, x["f"] + 0.001]); ini = y["i"] - 0.001
        out.append([ini, b])
    return out


def silencios(job, margem_db=9.0, d=0.15):
    """Silêncios reais (limiar adaptativo: piso de ruído do próprio áudio + margem). Cache em analise/silencios.json."""
    import audioop, math, wave
    cache = os.path.join(job, "analise", "silencios.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    w = wave.open(os.path.join(job, "analise", "audio16k.wav")); sr = w.getframerate(); n = int(sr * 0.02)
    db = []
    while True:
        fr = w.readframes(n)
        if len(fr) < n * 2:
            break
        db.append(20 * math.log10(max(audioop.rms(fr, 2), 1) / 32768))
    ordenado = sorted(db); piso = ordenado[int(len(ordenado) * 0.10)]
    thr = max(-52.0, min(-34.0, piso + margem_db))
    out, ini = [], None
    for k, v in enumerate(db):
        t = k * 0.02
        if v < thr and ini is None:
            ini = t
        elif v >= thr and ini is not None:
            if t - ini >= d:
                out.append([ini, t])
            ini = None
    if ini is not None and len(db) * 0.02 - ini >= d:
        out.append([ini, 1e9])
    json.dump(out, open(cache, "w"))
    print(f"silêncios: piso {piso:.1f} dB, limiar {thr:.1f} dB, {len(out)} trechos")
    return out


def refinar(takes, palavras, sil, gap_corte):
    """Cada take vira pedaços de fala (corta silêncios >= gap_corte). Se o tempo das palavras da transcrição for
    incoerente (palavra esticada sobre silêncio), redistribui as palavras pelo tamanho dentro da fala efetiva."""
    out = []
    for tk in takes:
        if isinstance(tk, dict):
            out.append(tk); continue
        a, b = tk
        ws = [w for w in palavras if a <= (w["i"] + w["f"]) / 2 <= b]
        # encaixe nos silêncios reais: o fim vai para onde a fala acaba, o início para onde começa
        # (aprendido em 15/12/2026: tempos de palavra da transcrição erram o fim em 0,1-0,5 s)
        cand_b = [s0 for s0, s1 in sil if s1 - s0 >= 0.15 and b - 0.30 <= s0 <= b + 0.45]
        if cand_b:
            b = min(cand_b, key=lambda s0: abs(s0 - b)) + 0.03
        cand_a = [s1 for s0, s1 in sil if s1 - s0 >= 0.15 and a - 0.30 <= s1 <= a + 0.70 and s1 < 1e8]
        if cand_a:
            a = max(0.0, min(cand_a, key=lambda s1: abs(s1 - a)) - 0.03)
        # fala efetiva = [a,b] menos silêncios
        fala, cur = [], a
        for s0, s1 in sil:
            if s1 <= a or s0 >= b:
                continue
            if s0 > cur:
                fala.append([cur, min(s0, b)])
            cur = max(cur, s1)
        if cur < b:
            fala.append([cur, b])
        # junta fala separada por silêncio curto (< gap_corte)
        pecas = []
        for f in fala:
            if pecas and f[0] - pecas[-1][1] < gap_corte:
                pecas[-1][1] = f[1]
            else:
                pecas.append(list(f))
        pecas = [pc for pc in pecas if pc[1] - pc[0] >= 0.2]
        if not pecas:
            raise SystemExit(f"take {a}-{b} sem fala detectada")
        def cruza(w):  # palavra esticada sobre silêncio longo ou duração absurda
            if w["f"] - w["i"] > 1.5:
                return True
            return any(min(w["f"], s1) - max(w["i"], s0) > 0.25 and s1 - s0 >= 0.5 for s0, s1 in sil)
        insano = any(cruza(w) for w in ws)
        if not insano:
            grupos_w = [[] for _ in pecas]
            for w in ws:  # cada palavra vai ao pedaço de fala mais próximo (nunca fica sem legenda)
                m = (w["i"] + w["f"]) / 2
                k = min(range(len(pecas)), key=lambda q: max(0.0, pecas[q][0] - m, m - pecas[q][1]))
                grupos_w[k].append(w)
            for pc, wp in zip(pecas, grupos_w):
                if wp:
                    out.append({"a": pc[0], "b": pc[1], "ws": wp})
            continue
        tot_t = sum(pc[1] - pc[0] for pc in pecas); tot_c = sum(len(w["t"]) + 1 for w in ws); k = 0
        for n, pc in enumerate(pecas):
            quota = tot_c * (pc[1] - pc[0]) / tot_t; acc = 0; wp = []
            while k < len(ws) and (acc < quota - 1e-9 or n == len(pecas) - 1) :
                if acc > 0 and acc + (len(ws[k]["t"]) + 1) / 2 > quota and n < len(pecas) - 1:
                    break
                wp.append(ws[k]); acc += len(ws[k]["t"]) + 1; k += 1
            tc = sum(len(w["t"]) + 1 for w in wp) or 1; cur = pc[0]; nw = []
            for w in wp:
                dd = (pc[1] - pc[0]) * (len(w["t"]) + 1) / tc
                nw.append(dict(t=w["t"], i=cur, f=cur + dd * 0.9, p=min(w["p"], 0.6))); cur += dd
            if nw:
                out.append({"a": pc[0], "b": pc[1], "ws": nw})
    return out


def encaixar(takes, palavras, pa, pd, dur_total):
    """Ajusta cada take às palavras dentro dele: entra pa antes da 1ª palavra, sai pd depois da última."""
    res = []
    for tk in takes:
        if isinstance(tk, dict):
            if tk.get("exato"):  # take manual com tempos medidos na forma de onda: sem folga
                res.append([max(0, tk["a"] - 0.03), min(dur_total, tk["b"] + 0.03), tk["ws"]]); continue
            res.append([max(0, tk["a"] - pa), min(dur_total, tk["b"] + pd), tk["ws"]]); continue
        a, b = tk
        ws = [w for w in palavras if a <= (w["i"] + w["f"]) / 2 <= b]
        if not ws:
            raise SystemExit(f"take {a}-{b} sem palavras")
        extra = 0.2 if ws[0]["p"] < 0.3 else 0.0
        res.append([max(0, ws[0]["i"] - pa - extra), min(dur_total, ws[-1]["f"] + pd), ws])
    for k in range(len(res) - 1):  # nunca sobrepor o próximo take
        if res[k][1] > res[k + 1][0]:
            meio = (res[k][1] + res[k + 1][0]) / 2
            res[k][1] = meio; res[k + 1][0] = meio
    return res


def aplicar_troca(pals, troca):
    """Troca sequências de palavras (comparação sem pontuação/caixa); mantém a pontuação final."""
    out = []; k = 0
    chaves = sorted(((_norm_seq(a), b) for a, b in troca.items()), key=lambda x: -len(x[0]))
    while k < len(pals):
        for alvo, novo in chaves:
            seq = pals[k:k + len(alvo)]
            if len(seq) == len(alvo) and [_norm(w["t"]) for w in seq] == alvo:
                fim = re.search(r"[.,;:!?…]+$", seq[-1]["t"])
                out.append(dict(t=novo + (fim.group(0) if fim else ""), i=seq[0]["i"], f=seq[-1]["f"], p=min(w["p"] for w in seq)))
                k += len(alvo); break
        else:
            out.append(pals[k]); k += 1
    return out


def _norm_seq(frase):
    return [_norm(x) for x in frase.split()]


def grupos(palavras_out, troca):
    """Agrupa em 1-4 palavras; quebra em pontuação, pausa > 0.35 s ou 4 palavras."""
    gs, cur = [], []
    for w in palavras_out:
        cur.append(w)
        fim_frase = re.search(r"[.?!…:,;]$", w["t"])
        if len(cur) >= 4 or fim_frase:
            gs.append(cur); cur = []
        elif False:
            pass
    if cur:
        gs.append(cur)
    # evita grupo órfão de 1 palavra quando dá para juntar com o anterior (sem passar de 4)
    fin = []
    for g in gs:
        if fin and len(g) == 1 and len(fin[-1]) < 4 and not re.search(r"[.?!…]$", fin[-1][-1]["t"]) and g[0]["i"] - fin[-1][-1]["f"] < 0.3:
            fin[-1].append(g[0])
        else:
            fin.append(g)
    out = []
    for g in fin:
        txt = " ".join(x["t"] for x in g)
        for k, v in troca.items():
            txt = txt.replace(k, v)
        txt = re.sub(r"[.,;:…]+$", "", txt)
        out.append((g[0]["i"], g[-1]["f"], txt, min(x["p"] for x in g)))
    # cada legenda fica até o início da próxima (máx. 0.25 s além do fim da fala)
    fim = []
    for k, (i, f, txt, p) in enumerate(out):
        lim = out[k + 1][0] if k + 1 < len(out) else f + 0.3
        fim.append((i, min(max(f + 0.25, f), lim), txt, p))
    return fim


def main():
    a = sys.argv[1:]
    job = os.path.abspath(a[0]); spec = json.load(open(a[1], encoding="utf8"))
    nome = "montagem.mp4"
    if "--saida" in a:
        nome = a[a.index("--saida") + 1]
    man = json.load(open(os.path.join(job, "manifesto.json"), encoding="utf8"))
    src = man["entradas"][0]["caminho"]
    dur_total = man["entradas"][0]["midia"]["duracao"]
    palavras = carregar_palavras(job)
    takes = [resolver(t, palavras) for t in spec["takes"]]
    takes = refinar(takes, palavras, silencios(job), spec.get("gap_corte", 0.7))
    segs = encaixar(takes, palavras, spec.get("pad_antes", 0.10), spec.get("pad_depois", 0.08), dur_total)

    # mapa bruto -> saída
    acum = 0.0; mapa = []
    for ini, fim, ws in segs:
        mapa.append((ini, fim, acum)); acum += fim - ini
    dur_out = acum

    def para_saida(t):
        for ini, fim, off in mapa:
            if ini - 1e-6 <= t <= fim + 1e-6:
                return off + (t - ini)
        return None

    def saida_i(t):  # palavra que cai numa pausa cortada: vai para o início do próximo trecho
        for ini, fim, off in mapa:
            if t <= fim + 1e-6:
                return off + max(0.0, t - ini)
        return dur_out

    def saida_f(t):  # fim que cai numa pausa cortada: fica no fim do trecho anterior
        ult = 0.0
        for ini, fim, off in mapa:
            if t < ini:
                return ult
            ult = off + (fim - ini)
            if t <= fim:
                return off + (t - ini)
        return ult

    pals = []
    sem = spec.get("sem_legenda", [])
    for ini, fim, ws in segs:
        for w in ws:
            if True:
                if any(s0 <= w["i"] <= s1 for s0, s1 in sem):
                    continue
                pals.append(dict(t=w["t"], i=saida_i(w["i"]), f=max(saida_i(w["i"]) + 0.05, saida_f(w["f"])), p=w["p"]))
    pals = aplicar_troca(pals, {"tireóide": "tireoide", **spec.get("troca", {})})
    json.dump([dict(t=w["t"], i=round(w["i"], 3), f=round(w["f"], 3)) for w in pals], open(os.path.join(job, "timeline", "palavras_saida.json"), "w", encoding="utf8"), ensure_ascii=False)
    leg = grupos(pals, {})

    # gráficos
    grafs = []
    for g in spec.get("graficos", []):
        tb = g["t"]
        if isinstance(tb, dict):
            tb = resolver(dict(de=tb["frase"], apos=tb.get("apos", 0)), palavras)[0] + 0.001
        t0 = para_saida(tb)
        if t0 is None:  # a fala efetiva pode começar um pouco depois da palavra: usa o próximo corte
            for ini, fim, off in mapa:
                if ini - 0.8 <= tb < ini:
                    t0 = off; break
        if t0 is None:
            raise SystemExit(f"gráfico em t={tb} fora dos takes")
        grafs.append((t0, min(t0 + g["dur"], dur_out), g))
    # remove legenda coberta por gráfico marcado (mesmo texto)
    def coberta(i, f):
        return any(g.get("oculta_legenda") and (min(f, t1) - max(i, t0)) > 0.5 * (f - i) for t0, t1, g in grafs)
    leg = [l for l in leg if not coberta(l[0], l[1])]

    y = spec.get("y_legenda", 330)
    tam = spec.get("tam_legenda", 46)
    ass = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Leg,Poppins SemiBold,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,3,8,60,60,{y},1",
        "Style: P,Poppins SemiBold,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,3,8,60,60,200,1",
        "Style: G,Poppins ExtraBold,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,1,0,0,100,100,-1,0,1,0,4,8,60,60,200,1",
        "Style: M,Poppins ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,1,0,0,100,100,-1,0,1,0,4,8,60,60,200,1",
        "Style: S,Instrument Serif,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,1,0,0,100,100,0,0,1,0,4,8,60,60,200,1",
        "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for i, f, txt, p in leg:
        ass.append(f"Dialogue: 0,{ass_t(i)},{ass_t(f)},Leg,,0,0,0,,{{\\fad(60,40)}}{txt}")
    for t0, t1, g in grafs:
        yy = g.get("y", 200)
        # empilha linhas de cima para baixo: p=40px, g=92px, s=84px
        alt = {"p": 56, "g": 128, "m": 92, "s": 100}
        cur = yy
        for estilo, texto in g["linhas"]:
            ass.append(f"Dialogue: 1,{ass_t(t0)},{ass_t(t1)},{estilo.upper()},,0,0,{cur},,{{\\fad(180,160)}}{texto}")
            cur += alt[estilo]
    ass_txt = "\n".join(ass) + "\n"

    rend = os.path.join(job, "render"); os.makedirs(rend, exist_ok=True)
    fdir = os.path.join(rend, "fontes"); os.makedirs(fdir, exist_ok=True)
    for f in ("Poppins-SemiBold.ttf", "Poppins-ExtraBold.ttf", "InstrumentSerif-Italic.ttf", "InstrumentSerif-Regular.ttf"):
        shutil.copy(os.path.join(FONTES, f), fdir)
    open(os.path.join(rend, "legenda.ass"), "w", encoding="utf8").write(ass_txt)

    # EDL e legenda em texto (registro)
    os.makedirs(os.path.join(job, "timeline"), exist_ok=True)
    with open(os.path.join(job, "timeline", "edl.csv"), "w", encoding="utf8") as fh:
        fh.write("ordem,entrada,saida,dur,inicio_na_saida,texto\n")
        for k, (ini, fim, ws) in enumerate(segs, 1):
            fh.write(f"{k},{ini:.2f},{fim:.2f},{fim-ini:.2f},{mapa[k-1][2]:.2f},\"{' '.join(w['t'] for w in ws)}\"\n")
    with open(os.path.join(job, "timeline", "legendas.txt"), "w", encoding="utf8") as fh:
        for i, f, txt, p in leg:
            fh.write(f"{i:7.2f}-{f:7.2f}  p={p:.2f}  {txt}\n")

    # alertas de edição (aprendidos em 15/12/2026): repetição/retake dentro do corte e corte no meio da fala
    import audioop, wave as _wv
    alertas = []
    ws_all = [w for _, _, ws in segs for w in ws]
    for k in range(len(pals) - 1):
        for n in (1, 2):
            if k + 2 * n <= len(pals):
                x = [_norm(w["t"]) for w in pals[k:k + n]]; y = [_norm(w["t"]) for w in pals[k + n:k + 2 * n]]
                if x == y and all(len(z) > 2 for z in x):
                    alertas.append(f"repetição em {pals[k]['i']:.2f}s: '{' '.join(w['t'] for w in pals[k:k + 2 * n])}' (retake?)")
        for j in range(k + 1, min(k + 6, len(pals))):
            if _norm(pals[k]["t"]) == _norm(pals[j]["t"]) and len(_norm(pals[k]["t"])) > 3 and pals[j]["i"] - pals[k]["i"] < 3.0 and j - k > 1:
                alertas.append(f"palavra repetida em {pals[k]['i']:.2f}s: '{' '.join(w['t'] for w in pals[k:j + 1])}' (início refeito ou autocorreção?)")
    wv = _wv.open(os.path.join(job, "analise", "audio16k.wav")); sr = wv.getframerate()
    import math as _m
    def _db(t0, dur):
        wv.setpos(max(0, int(t0 * sr))); fr = wv.readframes(int(dur * sr))
        return 20 * _m.log10(max(audioop.rms(fr, 2), 1) / 32768) if fr else -99
    for k, (ini, fim, ws) in enumerate(segs):
        if k + 1 < len(segs) and abs(segs[k + 1][0] - fim) < 0.02:
            continue  # emenda contínua: não é corte
        antes, depois = _db(fim - 0.06, 0.06), _db(fim, 0.12)
        if (depois > -42 and antes > -50) or antes > -40:
            alertas.append(f"corte em {fim:.2f}s do bruto com fala {'logo depois' if depois > -42 else 'no fim'} ({antes:.0f}/{depois:.0f} dB): pode comer o fim da palavra")
    open(os.path.join(job, "timeline", "alertas.txt"), "w", encoding="utf8").write("\n".join(alertas) + "\n")
    for x in alertas:
        print("ALERTA:", x)
    if "--seco" in a:
        print(f"[seco] takes={len(segs)} saída≈{dur_out:.1f}s legendas={len(leg)} gráficos={len(grafs)}")
        return
    # filtro
    n = len(segs); partes = []; cat = ""
    for k, (ini, fim, ws) in enumerate(segs):
        d = fim - ini
        partes.append(f"[0:v]trim={ini:.3f}:{fim:.3f},setpts=PTS-STARTPTS,fps=30[v{k}]")
        partes.append(f"[0:a]atrim={ini:.3f}:{fim:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={d-0.015:.3f}:d=0.015[a{k}]")
        cat += f"[v{k}][a{k}]"
    partes.append(f"{cat}concat=n={n}:v=1:a=1[vc][ac]")
    partes.append("[vc]null[vo]" if "--limpo" in a else "[vc]ass=legenda.ass:fontsdir=fontes[vo]")
    fg = ";\n".join(partes)
    open(os.path.join(rend, "filtro.txt"), "w", encoding="utf8").write(fg)
    bruto_out = os.path.join(rend, "_sem_norm.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-/filter_complex", "filtro.txt", "-map", "[vo]", "-map", "[ac]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", "30", "-fps_mode", "cfr", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "_sem_norm.mp4"]
    if "--previa" in a:
        cmd[cmd.index("-crf") + 1] = "28"; cmd[cmd.index("-preset") + 1] = "veryfast"
    print(f"takes={n} saída≈{dur_out:.1f}s legendas={len(leg)} gráficos={len(grafs)}", flush=True)
    subprocess.run(cmd, cwd=rend, check=True)

    # loudnorm em 2 passadas (só áudio) e remux com vídeo copiado
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", "_sem_norm.mp4", "-vn", "-af", "loudnorm=I=-15:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                        cwd=rend, capture_output=True, text=True)
    js = json.loads(p1.stderr[p1.stderr.rindex("{"):p1.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-15:TP=-2:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000,alimiter=limit=0.79:level=disabled")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "_sem_norm.mp4", "-c:v", "copy", "-af", af, "-ar", "48000", "-ac", "1", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", nome], cwd=rend, check=True)
    os.remove(bruto_out)
    print("pronto:", os.path.join(rend, nome), f"(áudio antes {js['input_i']} LUFS)")


if __name__ == "__main__":
    main()
