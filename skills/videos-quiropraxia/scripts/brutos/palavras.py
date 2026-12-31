# uso: python -I palavras.py BRUTO [a b]  -> falas do bruto (palavras.py: trecho a-b com as pausas |x.x|; frases.py: frases com tempo)
import json,sys,glob
sys.stdout.reconfigure(encoding="utf-8")
n=sys.argv[1]; a=float(sys.argv[2]); b=float(sys.argv[3])
w=json.load(open(glob.glob(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "audio", "t", n, "*.json"))[0],encoding="utf-8"))
out=[];last=None
for x in w:
    if x["start"]<a or x["start"]>b: continue
    if last is not None and x["start"]-last>0.6: out.append(f"|{x['start']-last:.1f}|")
    out.append(f"{x['text']}@{x['start']:.1f}")
    last=x["end"]
print(" ".join(out))
