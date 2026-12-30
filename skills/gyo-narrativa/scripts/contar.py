"""Confere se a fala cabe no tempo. Lê a tabela do roteiro (colunas Tempo e Fala) de um arquivo .md ou da entrada padrão.

contar.py roteiro.md            contar.py - < roteiro.md
"""
import re, sys

RITMO, MAXIMO = 2.5, 3.2   # palavras por segundo: confortável no vídeo todo e limite numa cena


def fala(t):
    t = re.sub(r"\*?\([^)]*\)\*?", " ", t)                      # (sem fala), (silêncio)
    t = re.sub(r"\*\*[^*]{1,40}:\*\*|\*\*[^*]{1,40}\*\*:", " ", t)   # **Dono:**
    return re.findall(r"\w+(?:[-'’]\w+)*", re.sub(r"\[[^\]]*\]", " item ", t))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    txt = sys.stdin.buffer.read().decode("utf-8") if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8").read()
    linhas, cab = [], None
    for l in txt.splitlines():
        if not l.strip().startswith("|"):
            cab = None
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        nomes = [re.sub(r"\W", "", x).lower() for x in c]
        if "tempo" in nomes and ("fala" in nomes or "narração" in nomes):
            cab = (nomes.index("tempo"), nomes.index("fala") if "fala" in nomes else nomes.index("narração"))
            continue
        if cab and len(c) > max(cab):
            n = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", re.sub(r"^\W*\d+\.\W+", "", c[cab[0]]))]
            if len(n) >= 2 and n[1] > n[0]:
                linhas.append((n[0], n[1], len(fala(c[cab[1]]))))
    if not linhas:
        sys.exit("Não achei tabela com as colunas Tempo e Fala.")
    fim, total = max(l[1] for l in linhas), sum(l[2] for l in linhas)
    teto = int(fim * RITMO * 0.95)
    print(f"{total} palavras em {fim:g} s. Teto confortável: {teto}. {'Cabe.' if total <= teto else f'Passou: cortar {total - teto}.'}")
    for a, b, p in linhas:
        if p / (b - a) > MAXIMO:
            print(f"  {a:g}–{b:g} s: {p} palavras é corrido demais; até {int((b - a) * MAXIMO)} nessa cena.")


if __name__ == "__main__":
    main()
