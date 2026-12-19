# -*- coding: utf-8 -*-
"""Copia as skills dos repositórios revisados para ~/.claude/skills. Nunca sobrescreve uma skill que já existia.
uso: python instalar_skills.py          (instala o que falta e grava o registro em skills-instaladas.json)
Modo: on = Claude usa sozinho; name-only = aparece só o nome; user-invocable-only = só quando o usuário digita /nome"""
import datetime, json, os, re, shutil, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
H = os.path.expanduser("~"); B = os.path.join(H, "ferramentas-video", "repositorios"); S = os.path.join(H, ".claude", "skills"); REG = os.path.join(H, "ferramentas-video", "skills-instaladas.json"); CFG = os.path.join(H, ".claude", "settings.json")
LIGADAS = {"humanizer", "content-strategy", "copywriting", "social", "grilling", "grill-me", "i-have-adhd"}
N, U = "name-only", "user-invocable-only"
# repositório: (pastas de skills, modo)
FONTES = {
 "kajisho5__ffmpeg-skill": (["."], N), "ychoi-kr__claude-ffmpeg-skill": (["."], N), "AgriciDaniel__claude-shorts": (["."], N),
 "CloudAI-X__threejs-skills": (["skills/*"], N), "iart-ai__motion-skills": (["skills/*"], N), "Barty-Bart__motion-graphics": (["skills/*"], N),
 "mattypark__Motion-graphics-skill": (["skills/*"], N), "NiazMorshed2007__reanimate": (["skills/*"], N), "remotion-dev__skills": (["skills/*"], N), "LottieFiles__motion-design-skill": (["skills/*"], N),
 "Tejashmakwana__motionmaxxing": (["."], N), "Leonxlnx__cinetic": (["skills/*"], N), "alchaincyf__huashu-art-motion": (["."], N), "alexgreensh__anidoodle": (["skills/*"], N),
 "greensock__gsap-skills": (["skills/*"], N), "pbakaus__impeccable": ([".claude/skills/*"], N),
 "iart-ai__tiktok-video-skills": (["skills/*"], N), "iart-ai__text-message-video-skills": (["skills/*"], N),
 "iart-ai__youtube-video-skills": (["skills/*"], N), "iart-ai__ecommerce-video-skills": (["skills/*"], N),
 "iart-ai__ad-video-skills": (["skills/*"], N), "iart-ai__data-animation-skills": (["skills/*"], N),
 "iart-ai__explainer-video-skills": (["skills/*"], N), "iart-ai__map-animation-skills": (["skills/*"], N),
 "iart-ai__web-animation-skills": (["skills/*"], N), "iart-ai__motion-design-skills": (["skills/*"], N),
 "iart-ai__kinetic-typography-skills": (["skills/*"], N), "iart-ai__freelance-motion-skills": (["skills/*"], N),
 "iart-ai__webgl-animation-skills": (["skills/*"], N), "iart-ai__manim-skills": (["skills/*"], N),
 "iart-ai__generative-illustration-skills": (["skills/*"], N), "iart-ai__javascript-animation-skills": (["skills/*"], N),
 "iart-ai__lower-thirds-skills": (["skills/*"], N), "iart-ai__b-roll-skills": (["skills/*"], N),
 "iart-ai__talking-head-skills": (["skills/*"], N),
 "mattpocock__skills": (["skills/productivity/grill*"], U), "coreyhaines31__marketingskills": (["skills/*"], N), "anthropics__skills": (["skills/*"], N), "blader__humanizer": (["."], N), "ayghri__i-have-adhd": (["skills/*"], U)}
JA_TEM = {"anthropics__skills": {"docx", "pdf", "pptx", "xlsx", "skill-creator", "claude-api"}}                    # já vêm com o Claude deste usuário
DEPENDE_DO_PROXY = {"caveman-setup", "caveman-manage", "caveman-discover", "caveman-optimize", "caveman-evidence-review", "caveman-explore", "caveman-learn", "caveman-stats"}
RENOMEIA = {"code-review": "mp-code-review"}                                                                        # "code-review" já é comando do Claude Code
FORA = {".git", ".github", ".claude", ".agents", ".cursor", ".codex", "node_modules", "__pycache__", ".claude-plugin", ".codex-plugin", "tests", "evals"}


def pastas(r, padrao):
    if padrao == ".": return [r]
    import glob
    return sorted(p for p in glob.glob(os.path.join(r, padrao)) if os.path.exists(os.path.join(p, "SKILL.md")))


def ler(p, d):
    if not os.path.exists(p): return d
    with open(p, encoding="utf-8") as f: return json.load(f)


os.makedirs(S, exist_ok=True); reg = ler(REG, {}); novos, pulados = 0, []
for repo, (padroes, modo) in FONTES.items():
    r = os.path.join(B, repo); rev = subprocess.run(["git", "-C", r, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    for pd in padroes:
        for p in pastas(r, pd):
            t = open(os.path.join(p, "SKILL.md"), encoding="utf-8", errors="replace").read(); m = re.search(r"^name:\s*(.+)$", t, re.M); n = m[1].strip().strip("\"'")
            if n in JA_TEM.get(repo, ()): pulados.append(n + " (já tem)"); continue
            if n in DEPENDE_DO_PROXY: pulados.append(n + " (depende do proxy do Caveman)"); continue
            d = RENOMEIA.get(n, n); dest = os.path.join(S, d)
            if os.path.exists(dest):
                if d not in reg: pulados.append(d + " (já existia)"); continue
                if reg[d]["versao"][:7] == rev[:7]: continue
                g = os.path.join(H, ".gyo-edit-backup", "skills-" + datetime.date.today().isoformat(), d)      # versão nova: guarda a antiga
                if os.path.exists(g): shutil.rmtree(dest)
                else: os.makedirs(os.path.dirname(g), exist_ok=True); shutil.move(dest, g)
            shutil.copytree(p, dest, ignore=lambda b, L: [x for x in L if x in FORA or x.endswith((".mp4", ".mov", ".gif"))])
            if d != n:
                q = os.path.join(dest, "SKILL.md"); open(q, "w", encoding="utf-8", newline="\n").write(t.replace(m[0], "name: " + d, 1))
            reg[d] = dict(repo="https://github.com/" + repo.replace("__", "/", 1), versao=rev, modo="on" if d in LIGADAS else modo, data=datetime.date.today().isoformat()); novos += 1
json.dump(reg, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
c = ler(CFG, {}); o = c.setdefault("skillOverrides", {})
for k, v in reg.items():
    if v["modo"] != "on": o.setdefault(k, v["modo"])
json.dump(c, open(CFG + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=2); json.load(open(CFG + ".tmp", encoding="utf-8")); os.replace(CFG + ".tmp", CFG)
print("novas:", novos, "| registradas:", len(reg), "\npuladas:", ", ".join(pulados))
