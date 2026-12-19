#!/usr/bin/env python3
"""Gera o projeto Remotion de um vídeo de fala a partir de um roteiro.json (âncoras por frase).

Uso (da raiz):  python maestro/ferramentas/gerar_projeto.py <job-dir> [--roteiro timeline/roteiro.json]
Pré-requisito: `montar_legendado.py <job> <spec.json> --saida base_limpa.mp4 --limpo` (gera render/base_limpa.mp4,
timeline/edl.csv e timeline/palavras_saida.json).

roteiro.json
{
 "base": "render/base_limpa.mp4",
 "musica": "C:/.../digital-clouds.mp3",            # opcional (padrão: digital-clouds), "musica_vol": 0.1
 "legenda_top": 292,                                  # px; acima da cabeça
 "lateral_zoom": {"escala": 1.55, "x": 290},          # zoom lateral nos títulos laterais
 "broll": [ {"quando": "frase inicial", "dur": 2.0 | "ate": "frase final", "clip": "<id da biblioteca>",
             "de": 3, "pos": "46% 50%", "sfx": "pilulas|caneta|vidro|relogio|null"} ],
 "motion": [ {"tipo": "titulo_lateral|cartao|stat|numero|comparacao|chips|pares|imagem|ondas", "quando": "frase", "dur": 2.4 | "ate": "frase",
              "oculta_legenda": true, ...parâmetros do tipo...} ],
 "sfx": [ ["chip", "frase", 0.2] ]                    # extras opcionais: [arquivo, frase ou segundos, volume]
}
`imagem`: {"lado": "left|right|topo", "imgs": [{"id": "foto_exemplo", "label": "exemplo", "quando": "frase (opcional)", "pos": "50% 50%"}], "legenda_top": 500 (opcional, só topo)}; fotos em biblioteca/imagens (crédito da licença aparece no cartão).
Itens de `chips`: "itens": [{"txt": "ansiedade", "quando": "ansiedade"}].
Tempos de `quando`/`ate`: primeira palavra da frase encontrada nas palavras do vídeo final (a partir de "apos": s, opcional).
"""
import csv, json, os, re, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELO = os.path.join(RAIZ, "maestro", "modelos", "talking-head-remotion")
BIB = os.path.join(RAIZ, "biblioteca")
MUSICA_PADRAO = os.path.join(BIB, "musica", "mixkit", "digital-clouds.mp3")
NODE_MODULES = os.path.expanduser("~/ferramentas-video/repositorios/OpenMontageInc__OpenMontage/remotion-composer/node_modules")
SFX_LIC = {"pilulas": "earshot", "caneta": "earshot", "vidro": "earshot", "relogio": "earshot", "contador": "earshot",
           "titulo": "earshot", "chip": "earshot", "whoosh_suave": "earshot"}


def norm(t):
    return re.sub(r"[^\wÀ-ÿ%]", "", t.lower())


class Tempo:
    def __init__(self, palavras):
        self.w = palavras
        self.n = [norm(x["t"]) for x in palavras]

    def achar(self, frase, apos=0.0, n=0):
        alvo = [norm(x) for x in frase.split()]
        achados = 0
        for k in range(len(self.w) - len(alvo) + 1):
            if self.w[k]["i"] < apos:
                continue
            if self.n[k:k + len(alvo)] == alvo:
                if achados == n:
                    return self.w[k]["i"], self.w[k + len(alvo) - 1]["f"]
                achados += 1
        raise SystemExit(f"frase não encontrada (apos={apos}, n={n}): {frase!r}")


def janela(it, tp, total):
    """resolve t0/t1 de um item (broll/motion) a partir de quando/ate/dur/t0/t1"""
    if "t0" in it:
        t0 = it["t0"]
    else:
        t0 = tp.achar(it["quando"], it.get("apos", 0.0), it.get("n", 0))[0] + it.get("deslocar", 0.0)
    if "t1" in it:
        t1 = it["t1"]
    elif "ate" in it:
        t1 = tp.achar(it["ate"], t0 - 0.01, it.get("n_ate", 0))[1] + it.get("folga", 0.15)
    else:
        t1 = t0 + it.get("dur", 2.5)
    return round(t0, 3), round(min(t1, total), 3)


def main():
    a = sys.argv[1:]
    job = os.path.abspath(a[0])
    rot_path = os.path.join(job, a[a.index("--roteiro") + 1] if "--roteiro" in a else "timeline/roteiro.json")
    rot = json.load(open(rot_path, encoding="utf8"))
    palavras = json.load(open(os.path.join(job, "timeline", "palavras_saida.json"), encoding="utf8"))
    tp = Tempo(palavras)
    base = os.path.join(job, rot.get("base", "render/base_limpa.mp4"))
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base]).decode())
    rem = os.path.join(job, "remotion")
    for d in ("src", "public/fonts", "public/sfx", "public/broll"):
        os.makedirs(os.path.join(rem, d), exist_ok=True)
    for f in ("Gyo.tsx", "Root.tsx", "index.ts"):
        shutil.copy(os.path.join(MODELO, "src", f), os.path.join(rem, "src", f))
    for f in ("package.json", "tsconfig.json"):
        shutil.copy(os.path.join(MODELO, f), os.path.join(rem, f))
    for f in os.listdir(os.path.join(BIB, "fontes")):
        if f.startswith("Poppins-"):
            shutil.copy(os.path.join(BIB, "fontes", f), os.path.join(rem, "public", "fonts", f))
    if not os.path.exists(os.path.join(rem, "node_modules")):
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(rem, "node_modules").replace("/", "\\"), NODE_MODULES.replace("/", "\\")],
                           capture_output=True)
        else:
            os.symlink(NODE_MODULES, os.path.join(rem, "node_modules"))
    shutil.copy(base, os.path.join(rem, "public", "base.mp4"))
    musica = rot.get("musica", MUSICA_PADRAO)
    shutil.copy(os.path.expanduser(musica), os.path.join(rem, "public", "musica.mp3"))
    _lista = json.load(open(os.path.join(BIB, "broll", "INDICE.json"), encoding="utf8"))
    indice = {c["clip_id"]: c for c in _lista}

    # ---- B-roll ----
    broll, sfx, ativos = [], [], []
    for b in rot.get("broll", []):
        cid = b["clip"]
        lista = list(indice)
        if isinstance(cid, int):
            cid = _lista[cid]["clip_id"]
        elif cid not in indice:
            cand = [x for x in lista if cid in x]
            cid = cand[0] if len(cand) == 1 else cid
        if cid not in indice:
            raise SystemExit(f"clip desconhecido: {cid} (veja biblioteca/broll/INDICE.json)")
        t0, t1 = janela(b, tp, total)
        print(f"  B-roll {cid[-22:]:22s} {t0:6.2f}-{t1:6.2f}  <- {b.get('quando', b.get('t0'))!r}")
        if t1 - t0 < 1.2:
            print(f"AVISO: B-roll {cid} muito curto ({t1 - t0:.1f}s)")
        dst = f"broll/{cid}.mp4"
        shutil.copy(os.path.join(RAIZ, indice[cid]["path"]), os.path.join(rem, "public", dst))
        broll.append(dict(src=dst, t0=t0, t1=t1, **{"from": b.get("de", 2.0)}, pos=b.get("pos", "50% 50%")))
        ativos.append(("clip", cid, "Mixkit License (uso comercial livre, sem atribuição)", indice[cid]["source_url"]))
        sfx.append(["sfx/whoosh_suave.wav", round(t0 - 0.12, 2), 0.14])
        if b.get("sfx"):
            sfx.append([f"sfx/{b['sfx']}.wav", round(t0 + b.get("sfx_dt", 0.25), 2), 0.22])
    img_idx = {x["id"]: x for x in json.load(open(os.path.join(BIB, "imagens", "INDICE.json"), encoding="utf8"))}
    os.makedirs(os.path.join(rem, "public", "img"), exist_ok=True)
    legenda_janelas = []
    # ---- motion ----
    motion, lateral, ocultar = [], [], []
    lz = rot.get("lateral_zoom", {"escala": 1.55, "x": 290})
    for m in rot.get("motion", []):
        t0, t1 = janela(m, tp, total)
        item = {k: v for k, v in m.items() if k not in ("quando", "ate", "dur", "apos", "n", "n_ate", "deslocar", "folga", "oculta_legenda", "zoom_lateral", "sfx", "legenda_top")}
        item.update(t0=t0, t1=t1)
        print(f"  motion {m['tipo']:15s} {t0:6.2f}-{t1:6.2f}  <- {m.get('quando', m.get('t0'))!r}")
        if m["tipo"] in ("chips", "pares"):
            item["itens"] = [dict(txt=i["txt"], t=round(tp.achar(i["quando"], t0 - 0.2)[0], 3)) for i in m["itens"]]
            for it in item["itens"]:
                sfx.append(["sfx/chip.wav", it["t"], 0.2])
            if m["tipo"] == "pares":
                sfx.append(["sfx/whoosh_suave.wav", round(t0 - 0.1, 2), 0.14])
        if m["tipo"] == "imagem":
            imgs = []
            for im in m["imgs"]:
                reg = img_idx[im["id"]]
                dst = f"img/{im['id']}.jpg"
                shutil.copy(os.path.join(RAIZ, reg["arquivo"]), os.path.join(rem, "public", dst))
                ti = round(tp.achar(im["quando"], t0 - 0.3)[0], 3) if im.get("quando") else t0
                imgs.append(dict(src=dst, label=im.get("label"), credito=reg["credito"], pos=im.get("pos", "50% 50%"), zoom=im.get("zoom", 1.0), t=ti))
                ativos.append(("imagem", im["id"], reg["licenca"] + " (crédito exibido no cartão)", reg["pagina"]))
                sfx.append(["sfx/chip.wav", ti, 0.22])
            item["imgs"] = imgs
            sfx.append(["sfx/whoosh_suave.wav", round(t0 - 0.15, 2), 0.2])
            if m["lado"] in ("left", "right"):
                lateral.append((t0, t1, m["lado"]))
                legenda_janelas.append(dict(t0=t0, t1=t1, dx=(250 if m["lado"] == "left" else -250)))  # legenda não invade a foto
            elif m.get("legenda_top"):
                legenda_janelas.append(dict(t0=t0, t1=t1, top=m["legenda_top"]))
        motion.append(item)
        if m.get("oculta_legenda"):
            ocultar.append((t0, t1))
        t = m["tipo"]
        if t == "titulo_lateral":
            sfx += [["sfx/whoosh_suave.wav", round(t0 - 0.2, 2), 0.2], ["sfx/titulo.wav", round(t0 + 0.25, 2), 0.16]]
            if m.get("zoom_lateral", True):
                lateral.append((t0, t1, m.get("lado", "left")))
        elif t == "chips":
            sfx.append(["sfx/whoosh_suave.wav", round(t0 - 0.2, 2), 0.2])
            if m.get("zoom_lateral", True):
                lateral.append((t0, t1, "right"))
        elif t in ("cartao", "comparacao", "ondas"):
            sfx.append(["sfx/chip.wav", round(t0 + 0.1, 2), 0.28])
        elif t == "stat":
            sfx += [["sfx/contador.wav", round(t0 + 0.2 + k * 0.11, 2), 0.16] for k in range(11)] + [["sfx/chip.wav", round(t0 + 1.5, 2), 0.28]]
        elif t == "numero":
            sfx.append(["sfx/titulo.wav", round(t0 + 0.1, 2), 0.14])
    for e in rot.get("sfx", []):
        nome, quando, vol = e
        tt = quando if isinstance(quando, (int, float)) else tp.achar(quando)[0]
        sfx.append([f"sfx/{nome}.wav", round(tt, 2), vol])
    for f in sorted({s[0] for s in sfx}):
        shutil.copy(os.path.join(MODELO, "sfx", os.path.basename(f)), os.path.join(rem, "public", "sfx", os.path.basename(f)))
        ativos.append(("sfx", os.path.basename(f), "gerado pelo earshot (livre)", "earshot make"))

    # ---- câmera: push-in alternado por trecho + zoom lateral nos títulos laterais ----
    edl = list(csv.DictReader(open(os.path.join(job, "timeline", "edl.csv"), encoding="utf8")))
    padroes = [(1.0, 1.07), (1.12, 1.19), (1.0, 1.10), (1.15, 1.22), (1.04, 1.12)]
    cam = []
    for k, seg in enumerate(edl):
        s0 = float(seg["inicio_na_saida"]); s1 = s0 + float(seg["dur"])
        a0, a1 = padroes[k % len(padroes)]
        if cam:
            cam.append(dict(t=round(s0 - 0.02, 3), s=cam[-1]["s"], x=cam[-1]["x"]))
        cam.append(dict(t=round(s0, 3), s=a0, x=0)); cam.append(dict(t=round(s1 - 0.02, 3), s=a1, x=0))
    # injeta zoom lateral (janelas ordenadas; janelas coladas passam direto de um lado ao outro)
    lateral.sort()
    for (t0, t1, lado) in lateral:
        cam = [c for c in cam if not (t0 - 0.45 <= c["t"] <= t1 + 0.05)]
    for k, (t0, t1, lado) in enumerate(lateral):
        sgn = 1 if lado == "left" else -1
        colado = k > 0 and t0 - lateral[k - 1][1] < 0.8
        if not colado:
            cam.append(dict(t=round(t0 - 0.05, 3), s=1.08, x=0))
        cam.append(dict(t=round(t0 + (0.35 if colado else 0.4), 3), s=lz["escala"], x=sgn * lz["x"]))
        cam.append(dict(t=round(t1 - 0.03, 3), s=lz["escala"] + 0.03, x=sgn * (lz["x"] + 10)))
    cam.sort(key=lambda c: c["t"])
    cam.append(dict(t=round(total, 3), s=cam[-1]["s"], x=cam[-1]["x"]))

    config = dict(dur=round(total, 3), camera=cam, broll=broll, motion=motion, sfx=sfx, musica="musica.mp3",
                  musica_vol=rot.get("musica_vol", 0.1), legenda_top=rot.get("legenda_top", 292), legenda_janelas=legenda_janelas)
    json.dump(config, open(os.path.join(rem, "public", "config.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)

    # ---- legendas: páginas de 1-3 palavras; some só onde o motion repete o texto ----
    pages, cur = [], []
    for k, x in enumerate(palavras):
        cur.append(x)
        nx = palavras[k + 1] if k + 1 < len(palavras) else None
        if re.search(r"[.?!,;:]$", x["t"]) or nx is None or nx["i"] - x["f"] > 0.3 or len(cur) >= 3:
            pages.append(cur); cur = []
    caps = []
    for k, pg in enumerate(pages):
        s_, e_ = pg[0]["i"], pg[-1]["f"]
        nxs = pages[k + 1][0]["i"] if k + 1 < len(pages) else e_ + 0.4
        e2 = min(e_ + 0.25, nxs)
        if any(min(e2, o1) - max(s_, o0) > 0.5 * (e2 - s_) for o0, o1 in ocultar):
            continue
        caps.append(dict(start=round(s_, 3), end=round(e2, 3), words=[dict(t=re.sub(r"[.,;:]+$", "", w["t"]), i=w["i"], f=w["f"]) for w in pg]))
    json.dump(caps, open(os.path.join(rem, "public", "captions.json"), "w", encoding="utf8"), ensure_ascii=False)

    # ---- avisos de qualidade ----
    avisos = []
    ms = sorted(motion, key=lambda m: m["t0"])
    for x, y in zip(ms, ms[1:]):
        if y["t0"] < x["t1"] - 0.05 and "chips" not in (x["tipo"], y["tipo"]):
            avisos.append(f"motions sobrepostos: {x['tipo']} {x['t0']}-{x['t1']} e {y['tipo']} {y['t0']}-{y['t1']}")
    for m in motion:
        if m["tipo"] not in ("titulo_lateral", "chips") and m.get("top", 1000) > 1180:
            avisos.append(f"motion {m['tipo']} em {m['t0']}s muito baixo (área da interface do Reels)")
    for b in broll:
        for m in motion:
            if m["tipo"] in ("cartao", "stat", "comparacao", "numero", "ondas") and min(b["t1"], m["t1"]) - max(b["t0"], m["t0"]) > 0.3:
                avisos.append(f"B-roll {b['t0']}-{b['t1']} sob motion {m['tipo']} {m['t0']}-{m['t1']} (ok se de propósito)")
    dens = (len(motion) + len(broll)) / (total / 60)
    print(f"duração {total:.1f}s | camera {len(cam)} chaves | b-roll {len(broll)} | motion {len(motion)} | legendas {len(caps)} | sfx {len(sfx)} | densidade {dens:.1f}/min")
    for v in avisos:
        print("AVISO:", v)
    # ---- registra licenças no job ----
    jid = os.path.basename(job)
    vistos = set()
    for tipo, nome, lic, orig in ativos + [("musica", os.path.basename(musica), "Mixkit Stock Music Free License (redes/anúncios online)", musica),
                                           ("fonte", "Poppins", "OFL", "biblioteca/fontes")]:
        if (tipo, nome) in vistos:
            continue
        vistos.add((tipo, nome))
        subprocess.run([sys.executable, os.path.join(RAIZ, "maestro", "ferramentas", "job.py"), "registrar", jid, "--tipo", "ativo",
                        "--nome", f"{tipo}:{nome}", "--licenca", lic, "--origem", orig], capture_output=True)
    print("projeto:", rem)


if __name__ == "__main__":
    main()
