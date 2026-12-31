# uso: python -I frases.py BRUTO [gap]  -> frases com tempo (quebra em pausas > gap s)
import json, sys, glob, os
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
n = sys.argv[1]; gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
p = glob.glob(os.path.join(AQUI, "audio", "t", n, "*.json"))
if not p: print(n, "sem transcrição"); sys.exit()
w = json.load(open(p[0], encoding="utf-8"))
line = []; st = None; last = None
for x in w:
    if last is not None and (x["start"] - last > gap):
        print("%7.2f-%7.2f  %s" % (st, last, " ".join(line))); line = []; st = None
    if st is None: st = x["start"]
    line.append(x["text"]); last = x["end"]
if line: print("%7.2f-%7.2f  %s" % (st, last, " ".join(line)))
