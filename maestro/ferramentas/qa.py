# -*- coding: utf-8 -*-
"""QA técnico do render (não substitui a revisão editorial nem a aprovação humana).
  python maestro/ferramentas/qa.py <video> [--job <job-id>] [--largura 1080 --altura 1920 --fps 30]
         [--duracao-min s --duracao-max s] [--lufs -14] [--sem-audio] [--permitir-preto] [--permitir-silencio]
         [--caixas caixas.json] [--folha] [--revisao revisao.json]
Saída: qa.json ao lado do vídeo (ou em <job>/render/). Código 1 = falha bloqueante.
Estados: passou | falhou | aviso | nao_verificado. 'nao_verificado' nunca vira 'passou' sozinho.
caixas.json: [{"texto": "...", "x":..,"y":..,"w":..,"h":..}] em pixels do quadro final (caixas de texto declaradas na timeline).
revisao.json: itens editoriais/visuais conferidos por pessoa ou agente: [{"id":"sentido_fala","estado":"passou","evidencia":"..."}]."""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *

EDITORIAIS = ["sentido_fala", "legenda_fiel", "ortografia_ptbr", "safe_area_visual", "continuidade", "identidade_marca", "dados_confirmados", "briefing"]


def item(lista, id_, estado, evid, bloqueante=None):
    if bloqueante is None:
        bloqueante = estado == "falhou"
    lista.append({"id": id_, "estado": estado, "bloqueante": bool(bloqueante and estado == "falhou"), "evidencia": evid})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--job"); ap.add_argument("--largura", type=int); ap.add_argument("--altura", type=int); ap.add_argument("--fps", type=float)
    ap.add_argument("--duracao-min", type=float); ap.add_argument("--duracao-max", type=float); ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--sem-audio", action="store_true"); ap.add_argument("--permitir-preto", action="store_true"); ap.add_argument("--permitir-silencio", action="store_true")
    ap.add_argument("--caixas"); ap.add_argument("--folha", action="store_true"); ap.add_argument("--revisao"); ap.add_argument("--saida")
    a = ap.parse_args(argv)
    v = os.path.abspath(a.video); it = []
    if not os.path.isfile(v):
        print("ERRO: arquivo não existe:", v, file=sys.stderr); return 2
    # 1. decodificação completa
    cod, _, err = rodar(["ffmpeg", "-v", "error", "-xerror", "-i", v, "-f", "null", "-"], 1800)
    erros = [l for l in err.splitlines() if l.strip()]
    item(it, "decodificacao", "passou" if cod == 0 and not erros else "falhou", "ffmpeg -xerror: código %d; %s" % (cod, "; ".join(erros[:3]) or "sem erros"))
    try:
        r = resumo_midia(v)
    except ErroMaestro as e:
        item(it, "ffprobe", "falhou", str(e)); return fechar(a, v, it, None)
    vi, au, dur = r.get("video"), r.get("audio"), r["duracao"]
    item(it, "trilha_video", "passou" if vi else "falhou", str(vi))
    if a.sem_audio:
        item(it, "trilha_audio", "passou" if not au else "aviso", "sem áudio esperado; encontrado: %s" % au)
    else:
        item(it, "trilha_audio", "passou" if au else "falhou", str(au))
    if vi:
        w, h = vi["largura"], vi["altura"]
        if vi["rotacao"] in (90, -90, 270, -270):
            w, h = h, w
        if a.largura and a.altura:
            item(it, "resolucao", "passou" if (w, h) == (a.largura, a.altura) else "falhou", "%dx%d (rotação %d); esperado %dx%d" % (w, h, vi["rotacao"], a.largura, a.altura))
        else:
            item(it, "resolucao", "nao_verificado", "%dx%d; sem alvo informado" % (w, h))
        if a.fps:
            item(it, "fps", "passou" if abs(vi["fps"] - a.fps) < 0.05 else "falhou", "%.3f; esperado %.3f" % (vi["fps"], a.fps))
        else:
            item(it, "fps", "nao_verificado", "%.3f; sem alvo" % vi["fps"])
    # duração e sincronia aproximada
    if a.duracao_min is not None or a.duracao_max is not None:
        ok = (a.duracao_min is None or dur >= a.duracao_min - 0.05) and (a.duracao_max is None or dur <= a.duracao_max + 0.05)
        item(it, "duracao", "passou" if ok else "falhou", "%.3f s; faixa %s–%s" % (dur, a.duracao_min, a.duracao_max))
    else:
        item(it, "duracao", "nao_verificado", "%.3f s; sem faixa informada" % dur)
    if vi and au and vi["duracao"] and au["duracao"]:
        d = abs(vi["duracao"] - au["duracao"])
        item(it, "duracao_video_x_audio", "passou" if d <= 0.2 else "falhou", "diferença %.3f s (vídeo %.3f, áudio %.3f); não prova sincronia labial" % (d, vi["duracao"], au["duracao"]))
    # tela preta
    if vi:
        _, _, e2 = rodar(["ffmpeg", "-v", "info", "-i", v, "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"], 1800)
        pretos = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e2)
        est = "passou" if not pretos else ("aviso" if a.permitir_preto else "falhou")
        item(it, "tela_preta", est, "trechos pretos ≥0,5 s: %s" % (pretos[:5] or "nenhum"))
    # silêncio e loudness
    if au:
        _, _, e3 = rodar(["ffmpeg", "-v", "info", "-i", v, "-af", "silencedetect=n=-50dB:d=1.5", "-vn", "-f", "null", "-"], 1800)
        sil = re.findall(r"silence_start: ([\d.]+)", e3)
        item(it, "silencio", "passou" if not sil else ("aviso" if a.permitir_silencio else "falhou"), "silêncios ≥1,5 s em: %s" % (sil[:5] or "nenhum"))
        _, _, e4 = rodar(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"], 1800)
        mi = re.findall(r"I:\s+(-?[\d.]+) LUFS", e4); mp = re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", e4)
        if mi:
            lufs = float(mi[-1]); pico = float(mp[-1]) if mp and mp[-1] not in ("-inf", "inf") else -99.0
            item(it, "loudness", "passou" if abs(lufs - a.lufs) <= 2 else "aviso", "%.1f LUFS integrado; referência %.1f ±2 (medição, não escuta)" % (lufs, a.lufs))
            item(it, "pico_verdadeiro", "passou" if pico <= -1.0 else "falhou", "%.1f dBTP; limite -1,0" % pico)
        else:
            item(it, "loudness", "nao_verificado", "ebur128 sem leitura")
    # caixas de texto declaradas x área segura (5% ação, 10% título)
    if a.caixas and vi:
        W, H = (vi["largura"], vi["altura"]) if vi["rotacao"] not in (90, -90, 270, -270) else (vi["altura"], vi["largura"])
        fora = []
        for c in ler_json(a.caixas, []):
            mx, my = 0.10 * W, 0.10 * H
            if c["x"] < mx or c["y"] < my or c["x"] + c["w"] > W - mx or c["y"] + c["h"] > H - my:
                fora.append(c.get("texto", "?")[:40])
        item(it, "safe_area_declarada", "falhou" if fora else "passou", "caixas fora da área de título (10%%): %s" % (fora or "nenhuma"))
    else:
        item(it, "safe_area_declarada", "nao_verificado", "sem caixas.json")
    # licenças dos ativos registrados no job
    if a.job:
        m = manifesto(a.job); ruins = [x["nome"] for x in m.get("ativos", []) if (x.get("licenca") or "desconhecida").lower() in ("", "desconhecida", "incerta", "?")]
        item(it, "licencas", "falhou" if ruins else "passou", "ativos sem licença confirmada: %s (de %d)" % (ruins or "nenhum", len(m.get("ativos", []))))
    else:
        item(it, "licencas", "nao_verificado", "sem job: ativos não conferidos")
    # itens editoriais: só valem se alguém revisou e registrou evidência
    rev = {x["id"]: x for x in (ler_json(a.revisao, []) if a.revisao else [])}
    for e in EDITORIAIS:
        if e in rev:
            x = rev[e]; item(it, e, x.get("estado", "nao_verificado"), x.get("evidencia", ""), x.get("bloqueante", x.get("estado") == "falhou"))
        else:
            item(it, e, "nao_verificado", "revisão visual/editorial não registrada")
    folha = None
    if a.folha and vi and dur > 0:
        folha = os.path.splitext(v)[0] + "_folha.jpg"
        n = 24; passo = max(dur / n, 0.04)
        rodar(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "fps=1/%.4f,scale=180:-2,tile=6x4" % passo, "-frames:v", "1", folha], 600)
    return fechar(a, v, it, folha)


def fechar(a, v, it, folha):
    bloq = [x["id"] for x in it if x["bloqueante"]]
    res = {"video": v, "sha256": sha256(v), "em": agora(), "aprovado_tecnico": not bloq, "bloqueantes": bloq,
           "nao_verificados": [x["id"] for x in it if x["estado"] == "nao_verificado"], "folha": folha, "itens": it,
           "observacao": "QA técnico automático. Aprovação do operador/cliente é separada."}
    saida = a.saida or (os.path.join(pasta_job(a.job), "render", os.path.basename(v) + ".qa.json") if a.job else v + ".qa.json")
    gravar_json(saida, res)
    for x in it:
        print("%-24s %-15s %s" % (x["id"], x["estado"] + (" (BLOQ)" if x["bloqueante"] else ""), x["evidencia"][:110]))
    print("QA:", "SEM BLOQUEIOS" if not bloq else "BLOQUEADO por " + ", ".join(bloq), "| relatório:", saida)
    return 1 if bloq else 0


if __name__ == "__main__":
    sys.exit(main())
