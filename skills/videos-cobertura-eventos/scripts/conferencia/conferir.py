# Conferência das legendas: palavras com tempo dos DOIS transcritores num trecho de um bruto.
# uso (na pasta do evento): python -I conferencia/conferir.py IMG_8635 74 87 [IMG_x a b ...]
# Só vai para a tela o que os dois ouviram igual. Divergiu (número, nome, palavra) -> sem legenda nesse trecho.
import json, glob, sys, os
sys.stdout.reconfigure(encoding="utf-8")
EV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
for i in range(0, len(a), 3):
    n, t0, t1 = a[i], float(a[i + 1]), float(a[i + 2])
    pk = glob.glob(os.path.join(EV, "brutos", "audio", "t", n, "*.json"))
    wh = os.path.join(EV, "conferencia", "whisper", n + ".json")
    pk = json.load(open(pk[0], encoding="utf-8")) if pk else []
    wh = json.load(open(wh, encoding="utf-8")) if os.path.exists(wh) else []
    print("## %s %.2f-%.2f" % (n, t0, t1))
    print("PARAKEET:", " ".join("%s[%.2f]" % (w["text"], w["start"]) for w in pk if t0 <= w["start"] <= t1) or "(nada)")
    print("WHISPER: ", " ".join("%s[%.2f%s]" % (w["text"], w["start"], "" if w.get("p", 1) >= 0.6 else " p%.2f" % w["p"]) for w in wh if t0 <= w["start"] <= t1) or "(nada / não transcrito)")
