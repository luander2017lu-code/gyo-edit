# -*- coding: utf-8 -*-
"""Sessões técnicas (jobs) do GYO EDIT.
  python maestro/ferramentas/job.py novo --cliente "Nome" --entrada "<arquivo ou pasta>" [--entrada ...] --pedido "..." [--slug x]
  python maestro/ferramentas/job.py novo --cliente "Nome" --do-zero --pedido "..."     (vídeo sem gravação; --entrada é opcional, para fotos)
  python maestro/ferramentas/job.py etapa <job-id> <0-15> --skill x --uso "o que ela mudou no vídeo"
  python maestro/ferramentas/job.py etapa <job-id> <0-15> --reserva x --motivo "por que a principal não deu"     ("à mão" exige --tentadas a,b)
  python maestro/ferramentas/job.py etapa <job-id> <0-15> --nao-cabe --motivo "..." [--pedido-da-pessoa]
  python maestro/ferramentas/job.py etapas <job-id> [--herdar <job-anterior>]      (mostra as 16; sem todas respondidas, entregar.py não entrega)
  python maestro/ferramentas/job.py estado <job-id> <diagnostico|planejado|montagem|render|qa|entregue|bloqueado> [--nota "..."]
  python maestro/ferramentas/job.py falha <job-id> --etapa render --erro "..."     (conta ciclos de correção; passa de 2 = bloqueado)
  python maestro/ferramentas/job.py registrar <job-id> --tipo skill|agente|ferramenta|mcp|ativo --nome x [--uso "..."] [--licenca "..."] [--origem "..."]
  python maestro/ferramentas/job.py verificar <job-id>      (confere se os brutos continuam idênticos, por hash)
  python maestro/ferramentas/job.py retomar <job-id>        (mostra estado, arquivos e próximo passo)
  python maestro/ferramentas/job.py listar
Os brutos nunca são copiados nem alterados: o manifesto guarda caminho absoluto, hash e parâmetros."""
import argparse, os, secrets, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import etapas

MIDIA = (".mov", ".mp4", ".m4v", ".mkv", ".avi", ".mts", ".mxf", ".webm", ".wav", ".mp3", ".m4a", ".aac", ".flac", ".jpg", ".jpeg", ".png", ".heic")
SUBPASTAS = ["analise", "timeline", "render", "logs", "ativos"]
PROXIMO = {"diagnostico": "analisar mídia, transcrever, mapear falas e takes (falas.jsonl)", "planejado": "montar rough cut conforme decisao.md",
           "montagem": "refinar e renderizar prévia/final em render/", "render": "rodar qa.py no render", "qa": "corrigir falhas ou entregar com entregar.py",
           "entregue": "aguardar retorno do operador", "bloqueado": "ler o motivo no histórico e decidir com o operador"}


def expandir(entradas):
    arqs = []
    for e in entradas:
        e = os.path.abspath(e)
        if os.path.isdir(e):
            for d, _, fs in os.walk(e):
                arqs += [os.path.join(d, f) for f in sorted(fs) if f.lower().endswith(MIDIA)]
        elif os.path.isfile(e):
            arqs.append(e)
        else:
            raise ErroMaestro("entrada não encontrada: %s" % e)
    if not arqs:
        raise ErroMaestro("nenhuma mídia nas entradas")
    return arqs


def cmd_novo(a):
    nome_seguro(a.cliente, "cliente")
    if not a.entrada and not a.do_zero:
        raise ErroMaestro("informe --entrada com o material gravado, ou --do-zero para um vídeo sem gravação")
    arqs = expandir(a.entrada) if a.entrada else []
    os.makedirs(PROC, exist_ok=True)
    base = "%s-%s-%s" % (time.strftime("%Y%m%d-%H%M%S"), slug(a.cliente, 20), slug(a.slug or a.pedido or "job", 24))
    for _ in range(20):                                   # criação exclusiva: dois jobs nunca dividem a pasta
        job = "%s-%s" % (base, secrets.token_hex(2))
        p = os.path.join(PROC, job)
        try:
            os.makedirs(p, exist_ok=False); break
        except FileExistsError:
            continue
    else:
        raise ErroMaestro("não consegui criar pasta única de job")
    for s in SUBPASTAS:
        os.makedirs(os.path.join(p, s))
    ent = []
    for f in arqs:
        item = {"caminho": f, "tamanho": os.path.getsize(f), "sha256": sha256(f), "dentro_de_brutos": dentro(f, BRUTOS)}
        try:
            item["midia"] = resumo_midia(f)
        except ErroMaestro as e:
            item["midia_erro"] = str(e)
        ent.append(item)
    m = {"versao_manifesto": 1, "job_id": job, "cliente": a.cliente, "pedido": a.pedido or "", "criado_em": agora(),
         "estado": "diagnostico", "historico": [{"em": agora(), "estado": "diagnostico", "nota": "job criado"}],
         "do_zero": bool(a.do_zero), "etapas": {}, "entradas": ent, "perfil_entrega": {}, "restricoes": [], "recursos_usados": [], "ativos": [], "falhas": [],
         "ciclos_correcao": 0, "saidas": []}
    gravar_json(os.path.join(p, "manifesto.json"), m)
    fora = [e["caminho"] for e in ent if not e["dentro_de_brutos"]]
    print("JOB", job); print("pasta:", p); print("entradas:", len(ent))
    print("primeira etapa:", "0, gyo-narrativa (roteiro)" if a.do_zero else "1, openmontage (direção)", "| registre cada uma com: job.py etapa")
    if fora:
        print("aviso: %d entrada(s) fora de vídeos-brutos/ (só leitura, nada é copiado)" % len(fora))
    return job


def cmd_estado(a):
    m = manifesto(a.job)
    if a.estado not in ESTADOS:
        raise ErroMaestro("estado inválido: %s" % a.estado)
    if m["estado"] == "entregue" and a.estado != "entregue" and not a.forcar:
        raise ErroMaestro("job já entregue; para revisar, crie um job novo ou use --forcar")
    if a.estado in ("montagem", "render") and ESTADOS.index(m["estado"]) > ESTADOS.index(a.estado) and m["estado"] != "bloqueado":
        m["ciclos_correcao"] += 1                      # voltar de qa para montagem/render = ciclo de correção
        if m["ciclos_correcao"] > LIMITE_CICLOS and not a.forcar:
            m["estado"] = "bloqueado"; m["historico"].append({"em": agora(), "estado": "bloqueado", "nota": "limite de %d ciclos de correção" % LIMITE_CICLOS})
            salvar_manifesto(a.job, m); raise ErroMaestro("limite de ciclos atingido; job bloqueado (use --forcar com justificativa)")
    m["estado"] = a.estado; m["historico"].append({"em": agora(), "estado": a.estado, "nota": a.nota or ""})
    salvar_manifesto(a.job, m); print(a.job, "->", a.estado)


def cmd_falha(a):
    m = manifesto(a.job)
    m["falhas"].append({"em": agora(), "etapa": a.etapa, "erro": a.erro[:2000]})
    n = sum(1 for f in m["falhas"] if f["etapa"] == a.etapa)
    if n > LIMITE_CICLOS:
        m["estado"] = "bloqueado"; m["historico"].append({"em": agora(), "estado": "bloqueado", "nota": "%d falhas em %s" % (n, a.etapa)})
        print("BLOQUEADO: %d falhas na etapa %s. Pare, diagnostique e informe o operador." % (n, a.etapa))
    else:
        print("falha %d/%d em %s registrada; tente um fallback" % (n, LIMITE_CICLOS, a.etapa))
    salvar_manifesto(a.job, m)


def cmd_registrar(a):
    m = manifesto(a.job)
    item = {"em": agora(), "tipo": a.tipo, "nome": a.nome, "uso": a.uso or ""}
    if a.tipo == "ativo":
        item.update(licenca=a.licenca or "desconhecida", origem=a.origem or "")
        m["ativos"].append(item)
    else:
        m["recursos_usados"].append(item)
    salvar_manifesto(a.job, m); print("registrado:", a.tipo, a.nome)


def cmd_etapa(a):
    m = manifesto(a.job)
    x = etapas.registrar(m, a.numero, a.skill, a.reserva, a.nao_cabe, a.motivo, a.uso, a.pedido, a.tentadas)
    salvar_manifesto(a.job, m); print("etapa", a.numero, etapas.ETAPAS[a.numero][0], "->", x["como"], x.get("skill", ""))


def cmd_etapas(a):
    m = manifesto(a.job)
    if a.herdar:
        print("etapas trazidas:", etapas.herdar(m, manifesto(a.herdar))); salvar_manifesto(a.job, m)
    etapas.mostrar(m); f = etapas.pendentes(m)
    print("faltam %d" % len(f) if f else "todas respondidas")


def cmd_verificar(a):
    m = manifesto(a.job); ruins = []
    for e in m["entradas"]:
        if not os.path.exists(e["caminho"]):
            ruins.append(("SUMIU", e["caminho"]))
        elif os.path.getsize(e["caminho"]) != e["tamanho"] or sha256(e["caminho"]) != e["sha256"]:
            ruins.append(("ALTERADO", e["caminho"]))
    for t, c in ruins:
        print(t, c)
    print("brutos intactos: %d/%d" % (len(m["entradas"]) - len(ruins), len(m["entradas"])))
    return 1 if ruins else 0


def cmd_retomar(a):
    m = manifesto(a.job); p = pasta_job(a.job)
    print("job:", a.job, "| cliente:", m["cliente"], "| estado:", m["estado"], "| ciclos:", m["ciclos_correcao"])
    print("pedido:", m["pedido"])
    for s in ["decisao.md", "analise/falas.jsonl", "analise/mapa.md"] + ["timeline", "render"]:
        q = os.path.join(p, s)
        if os.path.isdir(q):
            print(" %-20s %s" % (s + "/", ", ".join(sorted(os.listdir(q))[:12]) or "(vazio)"))
        else:
            print(" %-20s %s" % (s, "ok" if os.path.exists(q) else "falta"))
    if m["falhas"]:
        print("última falha:", m["falhas"][-1])
    if "etapas" in m:
        f = etapas.pendentes(m); print("etapas sem resposta:", "; ".join(f) if f else "nenhuma")
    print("próximo passo:", PROXIMO.get(m["estado"], "?"))


def cmd_listar(a):
    if not os.path.isdir(PROC):
        return
    for j in sorted(os.listdir(PROC)):
        mf = os.path.join(PROC, j, "manifesto.json")
        if os.path.exists(mf):
            m = ler_json(mf); print("%-60s %-11s %s" % (j, m["estado"], m["cliente"]))


def main(argv=None):
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    n = sp.add_parser("novo"); n.add_argument("--cliente", required=True); n.add_argument("--entrada", action="append"); n.add_argument("--do-zero", action="store_true", dest="do_zero"); n.add_argument("--pedido", default=""); n.add_argument("--slug")
    e = sp.add_parser("estado"); e.add_argument("job"); e.add_argument("estado"); e.add_argument("--nota"); e.add_argument("--forcar", action="store_true")
    f = sp.add_parser("falha"); f.add_argument("job"); f.add_argument("--etapa", required=True); f.add_argument("--erro", required=True)
    r = sp.add_parser("registrar"); r.add_argument("job"); r.add_argument("--tipo", required=True, choices=["skill", "agente", "ferramenta", "mcp", "ativo"]); r.add_argument("--nome", required=True); r.add_argument("--uso"); r.add_argument("--licenca"); r.add_argument("--origem")
    t = sp.add_parser("etapa"); t.add_argument("job"); t.add_argument("numero", type=int); g = t.add_mutually_exclusive_group(required=True); g.add_argument("--skill"); g.add_argument("--reserva"); g.add_argument("--nao-cabe", action="store_true", dest="nao_cabe")
    t.add_argument("--uso"); t.add_argument("--motivo"); t.add_argument("--tentadas"); t.add_argument("--pedido-da-pessoa", action="store_true", dest="pedido")
    t = sp.add_parser("etapas"); t.add_argument("job"); t.add_argument("--herdar")
    for c in ("verificar", "retomar"):
        sp.add_parser(c).add_argument("job")
    sp.add_parser("listar")
    a = ap.parse_args(argv)
    try:
        return {"novo": cmd_novo, "estado": cmd_estado, "falha": cmd_falha, "registrar": cmd_registrar, "etapa": cmd_etapa, "etapas": cmd_etapas, "verificar": cmd_verificar, "retomar": cmd_retomar, "listar": cmd_listar}[a.cmd](a)
    except ErroMaestro as e:
        print("ERRO:", e, file=sys.stderr); return 2


if __name__ == "__main__":
    r = main(); sys.exit(r if isinstance(r, int) else 0)
