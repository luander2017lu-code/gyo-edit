"""Fila de produtos sem vídeo de uma loja. Só biblioteca padrão.
loja.py importar <lista.txt> --loja <apelido> [--url U] [--shop N]   lista: id|V ou -|vendidos|nota|nome
loja.py bloco    --loja <apelido> [--n 5]                            escolhe os próximos sem vídeo
loja.py marcar   --loja <apelido> --id I --como fazendo|feito|pular|livre [--job J]
loja.py resumo   --loja <apelido>"""
import argparse, datetime, json, os, re, sys, unicodedata
from pathlib import Path

RAIZ = Path(os.environ.get("GYO_RAIZ") or Path(__file__).resolve().parents[3])
# data comemorativa: palavras que dão certeza -> (começo, fim) em mês/dia da procura. Palavra duvidosa (coelho, bruxa, rena) fica de fora de propósito
EPOCAS = {"Natal": (r"(?<!pre )(?<!pre-)\bnatal(in[oa]s?)?\b|papai noel|\bpresepio", (9, 15), (12, 25)), "Halloween": (r"\bhalloween\b", (9, 1), (10, 31)),
          "Ano Novo": (r"\bano novo\b|\breveillon\b", (11, 15), (12, 31)), "Páscoa": (r"\bpascoa\b", (1, 15), (4, 25))}
simples = lambda s: unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()


def fora_de_epoca(nome, hoje):
    for ep, (pal, a, b) in EPOCAS.items():
        if re.search(pal, simples(nome)) and not a <= (hoje.month, hoje.day) <= b: return ep


def vendidos(t):
    t = t.lower().strip(); mil = "mil" in t; n = re.sub(r"[^\d,.]", "", t)
    return int(float(n.replace(".", "").replace(",", ".")) * 1000) if mil else int(re.sub(r"\D", "", n) or 0)


def main():
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); c = p.add_subparsers(dest="cmd", required=True)
    for n in ("importar", "bloco", "marcar", "resumo"):
        q = c.add_parser(n); q.add_argument("--loja", required=True)
        if n == "importar": q.add_argument("lista"); q.add_argument("--url"); q.add_argument("--shop")
        if n == "bloco": q.add_argument("--n", type=int, default=5, choices=range(1, 6))
        if n == "marcar": q.add_argument("--id", required=True); q.add_argument("--como", required=True, choices=["fazendo", "feito", "pular", "livre"]); q.add_argument("--job")
    a = p.parse_args(); arq = RAIZ / "conhecimento/ecommerce/lojas" / (re.sub(r"[^a-z0-9]+", "-", simples(a.loja)).strip("-") + ".json")
    d = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"loja": a.loja, "produtos": {}}; P = d["produtos"]; hoje = datetime.date.today()
    if a.cmd != "importar" and not P: sys.exit("Loja ainda não lida. Rode a leitura da vitrine primeiro (references/lote.md).")
    if a.cmd == "importar":
        L = [l.strip().split("|", 4) for l in Path(a.lista).read_text(encoding="utf-8-sig").splitlines() if l.strip()]
        ruins = [l for l in L if len(l) != 5 or not l[0].isdigit() or l[1] not in ("V", "-") or not re.fullmatch(r"[\d.]+", l[3])]
        if ruins or not L: sys.exit(f"Lista com formato errado: {ruins[:2]}")
        for i in P.values(): i["na_vitrine"] = False
        for i, v, n, nota, nome in L: P.setdefault(i, {}).update(nome=nome.strip(), video=v == "V", vendidos=vendidos(n), nota=float(nota), na_vitrine=True)
        d["lida_em"] = hoje.isoformat(); d["url"] = a.url or d.get("url"); d["shop"] = a.shop or d.get("shop")
    elif a.cmd == "marcar":
        if a.id not in P: sys.exit("Produto não está na lista desta loja.")
        P[a.id].pop("estado", None) if a.como == "livre" else P[a.id].update(estado=a.como, em=hoje.isoformat(), **({"job": a.job} if a.job else {}))
    if a.cmd in ("importar", "marcar"):
        arq.parent.mkdir(parents=True, exist_ok=True); t = arq.with_suffix(".tmp"); t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, arq)
    vit = {i: x for i, x in P.items() if x["na_vitrine"]}; fila = [(i, x) for i, x in vit.items() if not x["video"] and x.get("estado") not in ("feito", "pular")]
    if a.cmd == "bloco":
        # regras do operador: mais vendidos primeiro; data comemorativa que com certeza já passou espera a próxima temporada
        espera = [(i, x) for i, x in fila if fora_de_epoca(x["nome"], hoje) and x.get("estado") != "fazendo"]
        fila = [t for t in fila if t not in espera]
        fila.sort(key=lambda t: (t[1].get("estado") != "fazendo", -t[1]["vendidos"], -t[1].get("nota", 0)))
        for k, (i, x) in enumerate(fila[:a.n], 1):
            link = f"https://shopee.com.br/product/{d['shop']}/{i}" if d.get("shop") else ""
            print(f"{k}. {x['nome']} | {x['vendidos']} vendidos | id {i} | {link}" + (" | já começado" if x.get("estado") == "fazendo" else ""))
        if not fila: print("Nenhum produto disponível para vídeo agora.")
        if espera: print(f"Esperando a data voltar ({len(espera)}): " + "; ".join(f"{x['nome']} ({x['vendidos']} vendidos, volta em {'%02d/%02d' % EPOCAS[fora_de_epoca(x['nome'], hoje)][1][::-1]})" for _, x in sorted(espera, key=lambda t: -t[1]["vendidos"])))
    print(f"{d['loja']}: {len(vit)} na vitrine, {sum(x['video'] for x in vit.values())} com vídeo, {sum(1 for x in vit.values() if x.get('estado') == 'feito' and not x['video'])} prontos esperando publicar, {len(fila)} na fila (lida em {d.get('lida_em')})")


if __name__ == "__main__": main()
