# -*- coding: utf-8 -*-
import sys, os, json, glob
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar
for f in sorted(glob.glob(os.path.join(montar.AQUI, "roteiros", "*.json"))):
    rot = json.load(open(f, encoding="utf-8"))
    cenas, textos, marcas, dur = montar.preparar(rot)
    print("=====", rot["nome"])
    for i, c in enumerate(cenas):
        ws = montar.palavras(c["clip"])
        fim = [w["text"] for w in ws if c["in"] <= w["start"] < c["out"]]
        cortado = [w["text"] for w in ws if w["start"] < c["out"] < w["end"]]
        seg = cenas[i + 1] if i + 1 < len(cenas) else None
        continua = seg and seg["clip"] == c["clip"] and 0 <= seg["in"] - c["out"] < 3.0
        if c.get("fo", 1) == 1 and not continua:
            prox = [w["text"] for w in ws if c["out"] <= w["start"] < c["out"] + 1.0]
            print("  %-9s %7.2f  ...%-38s | depois no bruto: %s%s" % (c["clip"], c["out"], " ".join(fim[-4:])[-38:], " ".join(prox[:3]), "  <<CORTA PALAVRA" if cortado else ""))
