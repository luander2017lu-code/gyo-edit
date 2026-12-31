# -*- coding: utf-8 -*-
"""Busca no Mixkit só itens com "Stock Video Free License" (o rótulo da página do item).
uso: python mixkit.py busca "termo" [vertical]      -> id, licença, resoluções, nome
     python mixkit.py baixa <id> <arquivo> <slug>   -> baixa em 2160/1080/720 e anota em CREDITOS.txt"""
import sys, re, subprocess, os, time
sys.stdout.reconfigure(encoding="utf-8")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"


def get(u):
    for k in range(6):
        r = subprocess.run(["curl", "-s", "-L", "-A", UA, "-w", "\n%{http_code}", u], capture_output=True).stdout.decode("utf-8", "replace")
        s, c = r.rsplit("\n", 1)
        if c != "429":
            time.sleep(2.5); return s
        time.sleep(20 * (k + 1))
    return ""


def licenca(p): return re.findall(r'data-license="(video\w+)"', p)[:1]


if sys.argv[1] == "busca":
    t = sys.argv[2].replace(" ", "-"); u = "https://mixkit.co/free-stock-video/%s/%s" % (t, "?orientation=vertical" if len(sys.argv) > 3 else "")
    s = get(u); vistos = []
    for m in re.finditer(r'href="/free-stock-video/([a-z0-9-]+)-(\d+)/"', s):
        if m.group(2) not in [v[1] for v in vistos]: vistos.append((m.group(1), m.group(2)))
    for nome, i in vistos[:9]:
        p = get("https://mixkit.co/free-stock-video/%s-%s/" % (nome, i))
        print(i, licenca(p), nome, flush=True)
else:
    i, arq, slug = sys.argv[2], sys.argv[3], sys.argv[4]
    pg = "https://mixkit.co/free-stock-video/%s-%s/" % (slug, i); p = get(pg)
    if licenca(p) != ["videoFree"]: raise SystemExit("licença não é Free: %s" % licenca(p))
    for r in ("2160", "1080", "720"):
        u = "https://assets.mixkit.co/videos/%s/%s-%s.mp4" % (i, i, r)
        c = subprocess.run(["curl", "-s", "-o", arq + ".mp4", "-w", "%{http_code}", "-A", UA, u], capture_output=True, text=True).stdout
        if c == "200" and os.path.getsize(arq + ".mp4") > 100000:
            open("CREDITOS.txt", "a", encoding="utf-8").write("%s.mp4  Mixkit %s (%sp)  Stock Video Free License  %s\n" % (arq, i, r, pg)); print("ok", arq, r); break
        time.sleep(1.5)
    else: print("falhou", i)
