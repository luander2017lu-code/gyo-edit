# uso: python -I frases.py BRUTO [a b]  -> falas do bruto (palavras.py: trecho a-b com as pausas |x.x|; frases.py: frases com tempo)
import json,sys,glob,os
sys.stdout.reconfigure(encoding="utf-8")
for n in sys.argv[1:]:
    p=glob.glob(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "audio", "t", n, "*.json"))
    if not p: print(n,"sem transcrição"); continue
    w=json.load(open(p[0],encoding="utf-8"))
    print(f"===== {n} ({len(w)} palavras)")
    line=[];st=None;last=None
    for x in w:
        if last is not None and (x["start"]-last>0.9 or len(line)>=14):
            print(f"{st:7.1f}  {' '.join(line)}"); line=[]; st=None
        if st is None: st=x["start"]
        line.append(x["text"]); last=x["end"]
    if line: print(f"{st:7.1f}  {' '.join(line)}")
