# Folha com vários momentos do projeto HyperFrames, sem renderizar. uso: previas.py <pasta hf> <saida.jpg> 0,1.7,3.6
import glob, os, re, subprocess, sys, tempfile
hf, saida, t = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3]; d = tempfile.mkdtemp(prefix="previas-")
cli = os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs")
r = subprocess.run(["node", cli, "snapshot", ".", "--no-end", "-o", d, "--at", t], cwd=hf, capture_output=True, text=True, encoding="utf-8", errors="replace")
F = sorted(glob.glob(os.path.join(d, "frame-*.png")), key=lambda f: int(re.search(r"frame-(\d+)", f).group(1)))
if not F: sys.exit("nenhuma prévia saiu:\n" + (r.stdout + r.stderr)[-1200:])
c = ["ffmpeg", "-v", "error", "-y"]
for f in F: c += ["-i", f]
g = "".join(f"[{i}]scale=405:720[v{i}];" for i in range(len(F))) + "".join(f"[v{i}]" for i in range(len(F))) + (f"hstack={len(F)}" if len(F) > 1 else "null")
subprocess.run(c + ["-filter_complex", g, "-frames:v", "1", saida], check=True); print(saida, len(F), "momentos; quadros inteiros em", d)
