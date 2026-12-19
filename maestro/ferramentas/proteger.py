# -*- coding: utf-8 -*-
"""Hook PreToolUse do GYO EDIT (camada extra; NÃO é garantia de segurança).
Bloqueia, por heurística, comandos e edições que escrevam, movam ou apaguem em:
  vídeos-brutos/ (originais), exportação/ (só via entregar.py) e no legado VIDEOS GYO.
Leitura (ffprobe, ffmpeg -i <bruto> <saída fora>, cat, ls, cp de bruto para fora) continua permitida.
Limitação: scripts que abrem arquivos por conta própria não são inspecionados; a integridade
dos brutos é conferida por hash (job.py verificar). Erro interno = não bloqueia (fail-open), e avisa."""
import json, os, re, sys, unicodedata

PROTEGIDOS = {"vídeos-brutos": "brutos", "videos-brutos": "brutos", "exportação": "exportação", "exportacao": "exportação", "videos gyo": "legado VIDEOS GYO"}
MUDA = r"rm|rmdir|del|erase|rd|unlink|shred|truncate|mv|move|ren|rename|remove-item|move-item|rename-item|clear-content|set-content|add-content|out-file|new-item|tee|touch|dd|attrib|icacls|takeown|chmod|chown|ln|mklink|mkdir|md"
COPIA = r"cp|copy|xcopy|robocopy|copy-item|rsync"
RE_MUDA = re.compile(r"(?:^|[\s;&|(`])(?:%s)(?:\.exe)?(?=$|[\s;&|)])" % MUDA)
RE_COPIA = re.compile(r"(?:^|[\s;&|(`])(?:%s)(?:\.exe)?(?=$|[\s;&|)])" % COPIA)
RE_INPLACE = re.compile(r"\b(?:sed|perl)\s+(?:-\w*\s+)*-i|\bgit\s+(?:checkout|reset|clean|rm|mv|stash|restore)\b")


def norm(s):
    return unicodedata.normalize("NFC", s).replace("\\", "/").lower()


def alvo(txt):
    t = norm(txt)
    for k, nome in PROTEGIDOS.items():
        if k in t:
            return nome
    return None


def tokens(seg):
    return [x.strip("\"'") for x in re.findall(r'"[^"]*"|\'[^\']*\'|\S+', seg)]


def avaliar_comando(cmd):
    c = norm(cmd)
    if not alvo(c):
        return None
    if re.search(r"maestro/ferramentas/(entregar|job|qa)\.py", c) and not RE_MUDA.search(re.sub(r"python\S*\s+\S*maestro/ferramentas/\S+\.py.*", "", c)):
        return None                                               # ferramentas próprias: entregar.py é o único caminho para exportação
    for seg in re.split(r"&&|\|\||;|\n|\|", c):
        if not alvo(seg):
            continue
        for m in re.finditer(r">{1,2}\s*(\"[^\"]*\"|'[^']*'|\S+)", seg):
            if alvo(m.group(1)):
                return "redirecionamento grava em %s" % alvo(m.group(1))
        if RE_INPLACE.search(seg):
            return "edição no lugar / git destrutivo em %s" % alvo(seg)
        if RE_MUDA.search(seg):
            return "comando que apaga, move, renomeia ou grava em %s" % alvo(seg)
        tk = [t for t in tokens(seg) if t]
        if RE_COPIA.search(seg):
            dest = [t for t in tk[1:] if not t.startswith("-") and not t.startswith("/")] or tk[-1:]
            if dest and alvo(dest[-1]):
                return "cópia com destino em %s (origem pode ser lida; destino protegido)" % alvo(dest[-1])
            continue
        if tk and re.search(r"(^|/)ffmpeg(\.exe)?$", tk[0]):
            pos = [t for i, t in enumerate(tk[1:], 1) if not t.startswith("-") and not tk[i - 1].startswith("-")]
            if pos and alvo(pos[-1]):
                return "ffmpeg com saída em %s" % alvo(pos[-1])
    return None


def main():
    try:
        d = json.load(sys.stdin)
        tool, ti = d.get("tool_name", ""), d.get("tool_input", {}) or {}
        motivo = None
        if tool in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
            p = ti.get("file_path") or ti.get("notebook_path") or ""
            if alvo(p):
                motivo = "edição direta de arquivo em %s" % alvo(p)
        elif tool in ("Bash", "PowerShell"):
            motivo = avaliar_comando(ti.get("command", ""))
        if motivo:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                  "permissionDecisionReason": "GYO EDIT protegeu: %s. Brutos e legado são só leitura; entregas só via maestro/ferramentas/entregar.py. Se for realmente necessário, peça ao operador." % motivo}}, ensure_ascii=False))
        return 0
    except Exception as e:                                       # fail-open documentado
        print("proteger.py: erro interno (%s); não bloqueei" % e, file=sys.stderr)
        return 0


if __name__ == "__main__":
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
