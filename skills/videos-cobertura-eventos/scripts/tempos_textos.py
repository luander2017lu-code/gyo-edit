# tempos (70% de cada legenda) lidos de render/<nome>/linha_do_tempo.txt -> um por linha (usado pelo revisar.sh)
# escreve só "\n" (sem "\r"): no bash do Windows o "\r" grudaria no tempo e o ffmpeg recusaria.
import re, sys
out = []
for l in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"texto\s+([\d.]+)-\s*([\d.]+)", l)
    if m:
        a, b = map(float, m.groups()); out.append("%.2f" % (a + (b - a) * 0.7))
sys.stdout.buffer.write(("\n".join(out) + "\n").encode())
