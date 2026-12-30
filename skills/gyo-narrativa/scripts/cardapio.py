"""Monta a página visual dos modelos (3 quadros cada) a partir de references/modelos.md e assets/cardapio/desenhos.js.

cardapio.py                       só monta
cardapio.py --abrir               monta e abre no navegador
cardapio.py --abrir teste-extremo abre já no modelo
"""
import argparse, html, json, re, sys, webbrowser
from pathlib import Path

S = Path(__file__).resolve().parents[1]
PASTA = S / "assets" / "cardapio"
CORES = ["prova", "simbolo", "gente", "ideia", "ensino", "serie"]   # fundo dos quadros, na ordem dos grupos


def montar():
    md = (S / "references" / "modelos.md").read_text(encoding="utf-8")
    js = (PASTA / "desenhos.js").read_text(encoding="utf-8")
    info = {n: dict(nome=a, cod=b, como=d, serve=e, ter=f) for n, a, b, d, e, f in
            re.findall(r"^\| (\d+) \| (.+?) \| `([\w-]+)` \| (.+?) \| (.+?) \| (.+?) \|$", md, re.M)}
    alvo = re.search(r"^\*\*Por objetivo.*?:\*\* (.+)$", md, re.M).group(1).rstrip(".")
    alvos = [(n.strip(), re.findall(r"\d+", l)) for n, l in (x.split(":") for x in alvo.split("·"))]
    faltam = [i["cod"] for i in info.values() if f"'{i['cod']}':[" not in js]
    if faltam:
        sys.exit("Sem desenho em desenhos.js: " + ", ".join(faltam))
    e, corpo = html.escape, []
    partes = re.split(r"^## (.+)$", md.split("\n---", 1)[1], flags=re.M)[1:]
    for k, (grupo, txt) in enumerate(zip(partes[::2], partes[1::2])):
        cards = ""
        for n in re.findall(r"^### (\d+)\.", txt, re.M):
            i = info[n]
            cards += (f'<article id="{i["cod"]}" data-n="{n}"><div class="quadros" data-cod="{i["cod"]}" data-cor="{CORES[k % 6]}"></div>'
                      f'<h3><span>{n}</span>{e(i["nome"])}</h3><p>{e(i["como"])}</p>'
                      f'<dl><dt>Bom para</dt><dd>{e(i["serve"])}</dd><dt>Precisa ter</dt><dd>{e(i["ter"])}</dd></dl></article>')
        corpo.append(f"<section><h2>{e(grupo.strip())}</h2><div class='grade'>{cards}</div></section>")
    botoes = "<button aria-pressed='true' data-n=''>Todos</button>" + "".join(
        f"<button aria-pressed='false' data-n='{' '.join(ns)}'>{e(n[0].upper() + n[1:])}</button>" for n, ns in alvos)
    pag = (PASTA / "pagina.html").read_text(encoding="utf-8")
    for a, b in (("{{TOTAL}}", str(len(info))), ("{{BOTOES}}", botoes), ("{{CORPO}}", "\n".join(corpo)), ("{{DESENHOS}}", js)):
        pag = pag.replace(a, b)
    saida = PASTA / "cardapio.html"
    saida.write_bytes(pag.replace("\r\n", "\n").encode("utf-8"))
    return saida, {i["cod"] for i in info.values()}


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Página visual dos modelos")
    p.add_argument("--abrir", nargs="?", const="", metavar="codigo")
    a = p.parse_args()
    saida, cods = montar()
    if a.abrir and a.abrir not in cods:
        sys.exit(f"Modelo {a.abrir} não existe. Códigos: {', '.join(sorted(cods))}")
    print(f"{len(cods)} modelos em {saida}")
    if a.abrir is not None:
        webbrowser.open(saida.as_uri() + (f"#{a.abrir}" if a.abrir else ""))
