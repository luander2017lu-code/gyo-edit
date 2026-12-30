"""Registro de roteiros por conta, para não repetir modelo nem gancho. Só biblioteca padrão.

registro.py ver --conta "Loja X"
registro.py salvar --conta "Loja X" --video "..." --modelo teste-extremo --mecanismo resultado --emocao alivio --formato "mão e produto"
registro.py trocar --conta "Loja X" --id 4 --mecanismo contradicao
registro.py descartar --conta "Loja X" --id 4
registro.py fichas desafio escala
"""
import argparse, datetime, json, os, re, sys, unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve()
RAIZ = Path(os.environ.get("GYO_RAIZ") or AQUI.parents[3])
DADOS = Path(os.environ.get("GYO_REGISTRO") or RAIZ / "conhecimento" / "roteiros-usados.json")
DESCANSO = 3   # modelo e mecanismo dos últimos N roteiros da conta não se repetem
MODELOS = re.findall(r"^\| \d+ \| (.+?) \| `([\w-]+)`", (AQUI.parents[1] / "references" / "modelos.md").read_text(encoding="utf-8"), re.M)
FAMILIA = dict((c, f) for f, c in re.findall(r"^\| (\w+) \| `([\w-]+)` \|", (AQUI.parents[1] / "references" / "nucleo.md").read_text(encoding="utf-8"), re.M))


def chave(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", t)


def abrir():
    # arquivo quebrado: falha aqui, sem sobrescrever
    return json.loads(DADOS.read_text(encoding="utf-8")) if DADOS.exists() else {"proximo": 1, "itens": []}


def gravar(d):
    DADOS.parent.mkdir(parents=True, exist_ok=True)
    tmp = DADOS.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, DADOS)


def da_conta(d, conta):
    return [i for i in d["itens"] if chave(i["conta"]) == chave(conta)]


def ver(d, conta):
    itens = da_conta(d, conta)
    if not itens:
        outras = sorted({i["conta"] for i in d["itens"]})
        print(f'Primeiro roteiro da conta "{conta}": nada em descanso.' + (f" Contas com registro: {', '.join(outras)}." if outras else ""))
        return
    print(f"{len(itens)} roteiro(s) de {itens[-1]['conta']}. Últimos:")
    for i in itens[-6:]:
        print(f"  #{i['id']} {i['data']} · {i['video']} · modelo {i['modelo']} · gancho {i['mecanismo']} ({FAMILIA[i['mecanismo']]}) · {i['emocao']} · {i['formato']}")
    rec = itens[-DESCANSO:]
    print("Em descanso (só se a pessoa pedir):")
    print("  modelos:", ", ".join(sorted({i["modelo"] for i in rec})))
    print("  ganchos:", ", ".join(sorted({i["mecanismo"] for i in rec})))
    print("Variar se der: emoção", ", ".join(sorted({i["emocao"] for i in rec})), "· formato", "; ".join(sorted({i["formato"] for i in rec})))
    usados = {i["modelo"] for i in itens}
    print("Nunca usados aqui:", ", ".join(c for _, c in MODELOS if c not in usados) or "nenhum, todos já saíram")


def fichas(cods):
    txt = (AQUI.parents[1] / "references" / "modelos.md").read_text(encoding="utf-8")
    nomes = {c: n for n, c in MODELOS}
    for c in cods:
        print(re.search(rf"^### \d+\. {re.escape(nomes[c])}\n.*?(?=^##|\Z)", txt, re.M | re.S).group().strip() + "\n")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Registro anti-repetição de roteiros")
    s = p.add_subparsers(dest="acao", required=True)
    cods, mecs = [c for _, c in MODELOS], list(FAMILIA)
    s.add_parser("fichas").add_argument("codigos", nargs="+", choices=cods)
    for nome in ("ver", "salvar", "trocar", "descartar"):
        q = s.add_parser(nome)
        q.add_argument("--conta", required=True)
        if nome in ("trocar", "descartar"):
            q.add_argument("--id", type=int, required=True)
        if nome in ("salvar", "trocar"):
            ob = nome == "salvar"
            q.add_argument("--video", required=ob)
            q.add_argument("--modelo", required=ob, choices=cods)
            q.add_argument("--mecanismo", required=ob, choices=mecs)
            q.add_argument("--emocao", required=ob)
            q.add_argument("--formato", required=ob)
            q.add_argument("--objetivo", choices=["vender", "alcance", "autoridade", "contato", "relacao"])
            q.add_argument("--duracao", type=int)
            q.add_argument("--pedido", action="store_true", help="a pessoa pediu este modelo ou gancho")
    a = p.parse_args()
    if a.acao == "fichas":
        return fichas(a.codigos)
    d = abrir()
    if a.acao == "ver":
        return ver(d, a.conta)
    campos = ("video", "modelo", "mecanismo", "emocao", "formato", "objetivo", "duracao")
    if a.acao == "salvar":
        rec = da_conta(d, a.conta)[-DESCANSO:]
        i = {"id": d["proximo"], "data": datetime.date.today().isoformat(), "conta": a.conta, **{c: getattr(a, c) for c in campos}}
        d["itens"].append(i)
        d["proximo"] += 1
        for c in ("modelo", "mecanismo"):
            if not a.pedido and any(r[c] == i[c] for r in rec):
                print(f"ATENÇÃO: {c} {i[c]} estava em descanso nesta conta. Se a pessoa não pediu, trocar.")
        print(f"Salvo como #{i['id']}.")
    else:
        i = next((x for x in da_conta(d, a.conta) if x["id"] == a.id), None)
        if not i:
            sys.exit(f"Não achei o #{a.id} na conta {a.conta}. Rode 'ver' para conferir.")
        if a.acao == "descartar":
            d["itens"].remove(i)
            print(f"#{a.id} descartado: não conta mais como usado.")
        else:
            i.update({c: getattr(a, c) for c in campos if getattr(a, c) is not None})
            print(f"#{a.id} atualizado.")
    gravar(d)


if __name__ == "__main__":
    main()
