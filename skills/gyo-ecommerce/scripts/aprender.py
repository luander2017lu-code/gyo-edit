"""Memória local da skill: registra retornos e transforma repetição em regra. Só biblioteca padrão."""
import argparse, datetime, json, os, sys
from pathlib import Path

RAIZ = Path(os.environ.get("GYO_RAIZ") or Path(__file__).resolve().parents[3])
PASTA = RAIZ / "conhecimento" / "ecommerce"
DADOS, TEXTO = PASTA / "aprendizados.json", PASTA / "APRENDIZADOS-LOCAIS.md"
SINAIS = ["correcao", "reprovado", "aprovado", "resultado"]
AREAS = ["voz", "gancho", "roteiro", "texto", "cta", "visual", "ritmo", "musica", "processo"]


def abrir():
    if not DADOS.exists():
        return {"proximo": 1, "itens": []}
    return json.loads(DADOS.read_text(encoding="utf-8"))   # arquivo quebrado: falha aqui, sem sobrescrever


def nivel(i):
    if i["escopo"] == "video":
        return "observacao"
    minimo = 3 if i["sinal"] == "resultado" else 2
    return "regra" if i["fixa"] or len(set(i["videos"])) >= minimo else "observacao"


def linha(i):
    onde = "" if i["escopo"] == "sempre" else f" [{i['escopo']}]"
    return f"- **#{i['id']} {i['area']}**{onde}: {i['regra']}  \n  _{i['sinal']}, {i['data']}, {len(set(i['videos']))} vídeo(s): \"{i['frase']}\"_"


def montar(itens):
    ativos = [i for i in itens if i["ativo"]]
    partes = ["# O que a skill aprendeu com você", "", "Gerado por `aprender.py`; não editar à mão."]
    for nome, tit in (("regra", "Regras (seguir sempre)"), ("observacao", "Observações (pistas)")):
        L = sorted((i for i in ativos if nivel(i) == nome), key=lambda i: (AREAS.index(i["area"]), i["id"]))
        partes += ["", f"## {tit}", *([linha(i) for i in L] or ["Nada ainda."])]
    return "\n".join(partes) + "\n"


def salvar(d):
    PASTA.mkdir(parents=True, exist_ok=True)
    for arq, txt in ((DADOS, json.dumps(d, ensure_ascii=False, indent=1)), (TEXTO, montar(d["itens"]))):
        tmp = arq.with_suffix(arq.suffix + ".tmp"); tmp.write_text(txt, encoding="utf-8"); os.replace(tmp, arq)


def achar(d, n):
    i = next((i for i in d["itens"] if i["id"] == n and i["ativo"]), None)
    if not i: sys.exit(f"Não existe aprendizado ativo #{n}. Rode: aprender.py ler")
    return i


def escopo(v):
    if v in ("sempre", "video") or (v.startswith("loja:") and v[5:].strip()): return v
    raise argparse.ArgumentTypeError("use sempre, video ou loja:<nome>")


def novo(d, a, base=None):
    b = base or {}
    i = dict(id=d["proximo"], data=datetime.date.today().isoformat(), sinal=a.sinal or b.get("sinal"), area=a.area or b.get("area"),
             escopo=a.escopo or b.get("escopo"), frase=a.frase.strip(), regra=a.regra.strip(), fixa=bool(a.fixa or b.get("fixa")),
             videos=[a.video] if a.video else ["sem-video"], ativo=True)
    d["proximo"] += 1; d["itens"].append(i); return i


def main():
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(); c = p.add_subparsers(dest="cmd", required=True)
    l = c.add_parser("ler"); l.add_argument("--loja")
    for nome in ("registrar", "substituir"):
        r = c.add_parser(nome); ob = nome == "registrar"
        if not ob: r.add_argument("--id", type=int, required=True)
        r.add_argument("--sinal", choices=SINAIS, required=ob); r.add_argument("--area", choices=AREAS, required=ob)
        r.add_argument("--escopo", type=escopo, required=ob); r.add_argument("--frase", required=True); r.add_argument("--regra", required=True)
        r.add_argument("--video"); r.add_argument("--fixa", action="store_true")
    r = c.add_parser("reforcar"); r.add_argument("--id", type=int, required=True); r.add_argument("--video", required=True); r.add_argument("--escopo", type=escopo)
    r = c.add_parser("esquecer"); r.add_argument("--id", type=int, required=True)
    a = p.parse_args(); d = abrir()
    if a.cmd == "ler":
        v = [i for i in d["itens"] if i["escopo"] != "video" and (i["escopo"] == "sempre" or i["escopo"][5:].lower() == (a.loja or "").lower())]
        print(montar(v)); outras = sorted({i["escopo"][5:] for i in d["itens"] if i["ativo"] and i["escopo"].startswith("loja:")} - {a.loja})
        if outras: print("Há aprendizados próprios destas lojas (ver com --loja):", ", ".join(outras))
        return
    if a.cmd == "registrar":
        igual = next((i for i in d["itens"] if i["ativo"] and i["escopo"] == a.escopo and i["regra"].lower() == a.regra.strip().lower()), None)
        if igual:
            igual["videos"].append(a.video or "sem-video"); igual["fixa"] |= a.fixa; i = igual
        else: i = novo(d, a)
    elif a.cmd == "reforcar":
        i = achar(d, a.id); i["videos"].append(a.video); i["escopo"] = a.escopo or i["escopo"]
    elif a.cmd == "substituir":
        v = achar(d, a.id); i = novo(d, a, v); i["fixa"] |= nivel(v) == "regra"; v["ativo"] = False; v["trocado_por"] = i["id"]
    else:
        i = achar(d, a.id); i["ativo"] = False
    salvar(d); print(f"#{i['id']} " + (nivel(i) if i["ativo"] else "arquivado") + f": {i['regra']}")


if __name__ == "__main__":
    main()
