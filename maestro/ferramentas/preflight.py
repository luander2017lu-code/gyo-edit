# -*- coding: utf-8 -*-
"""Confere, de verdade, as ferramentas locais que o Maestro usa. Grava maestro/preflight.json.
  python maestro/ferramentas/preflight.py [--rapido]
Não instala nada, não usa rede, não gasta créditos."""
import glob, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *

FV = os.path.join(HOME, "ferramentas-video")
CHECKS = []


def chk(id_, categoria, fn, essencial=False, uso=""):
    try:
        ok, evid = fn()
    except Exception as e:
        ok, evid = False, "erro: %s" % e
    CHECKS.append({"id": id_, "categoria": categoria, "ok": bool(ok), "essencial": essencial, "evidencia": str(evid)[:300], "uso": uso})


def exe(nome, args=("-version",), linha=0):
    def f():
        p = shutil.which(nome)
        if not p:
            return False, "não está no PATH"
        c, o, e = rodar([p] + list(args), 60)
        txt = (o or e).strip().splitlines()
        return c == 0, "%s | %s" % (p, txt[linha] if txt else "")
    return f


def py_import(py, mods, extra=""):
    def f():
        if not os.path.exists(py):
            return False, "não existe: %s" % py
        c, o, e = rodar([py, "-I", "-c", "import %s; print('ok %s')%s" % (mods, mods, extra)], 180)
        linhas = (o.strip() or e.strip()).splitlines() or [""]
        return c == 0 and "ok" in o, " / ".join(linhas[-2:])[:200] + " | " + py
    return f


def arquivo(p):
    return lambda: (os.path.exists(p), p + (" (%.0f MB)" % (os.path.getsize(p) / 1e6) if os.path.isfile(p) else ""))


def claude_exe():
    achados = sorted(glob.glob(os.path.join(HOME, ".antigravity-ide", "extensions", "anthropic.claude-code-*", "resources", "native-binary", "claude.exe")))
    p = shutil.which("claude") or (achados[-1] if achados else None)
    if not p:
        return False, "claude não encontrado (nem no PATH, nem na extensão)"
    c, o, e = rodar([p, "--version"], 60)
    return c == 0, "%s | %s" % (p, o.strip())


def main():
    rapido = "--rapido" in sys.argv
    chk("ffmpeg", "midia", exe("ffmpeg"), True, "corte, mix, render, QA")
    chk("ffprobe", "midia", exe("ffprobe"), True, "inventário e QA")
    chk("node", "runtime", exe("node", ("--version",)), True, "HyperFrames, Remotion")
    chk("npx", "runtime", exe("npx", ("--version",)), False)
    chk("python", "runtime", (lambda: (True, sys.executable + " | " + sys.version.split()[0])), True, "ferramentas do Maestro")
    chk("git", "runtime", exe("git", ("--version",)), False, "versionar a configuração do Maestro")
    chk("uv", "runtime", exe("uv", ("--version",)), False)
    chk("hyperframes", "render", exe("hyperframes", ("--version",)), True, "montagem/render em HTML")
    chk("threejs", "render", arquivo(os.path.join(FV, "kit-web", "node_modules", "three", "build", "three.module.js")), False, "cenas 3D (WebGL/WebGPU) dentro do HyperFrames")
    chk("yt-dlp", "midia", exe("yt-dlp", ("--version",)), False, "baixar referência pública (com licença)")
    chk("claude-code", "runtime", claude_exe, False, "sessões novas e testes headless")
    chk("earshot", "audio", arquivo(os.path.join(HOME, ".local", "bin", "earshot.exe" if os.name == "nt" else "earshot")), False, "MCP earshot (medir/ouvir/criar sons)")
    chk("sfx-biblioteca", "audio", arquivo(os.path.join(HOME, "Sounds", "SFX")), False, "efeitos reais licenciados")
    chk("disco_livre_gb", "sistema", lambda: (shutil.disk_usage(RAIZ).free > 20e9, "%.1f GB livres" % (shutil.disk_usage(RAIZ).free / 1e9)), True)
    chk("gpu_ffmpeg", "sistema", lambda: (bool(os.environ.get("VIDEOS_GYO_FFMPEG_GPU")), "VIDEOS_GYO_FFMPEG_GPU=%s (notebook sem placa = normal)" % os.environ.get("VIDEOS_GYO_FFMPEG_GPU", "não definida")))
    chk("modelo_rvm", "modelos", arquivo(os.path.join(FV, "modelos", "rvm", "rvm_mobilenetv3_fp32.onnx")), False, "recorte de pessoa (matting)")
    chk("modelo_lama", "modelos", arquivo(os.path.join(FV, "modelos", "big-lama.pt")), False, "remover objetos / limpar quadro")
    chk("whisper_cache", "modelos", lambda: (lambda d: (bool(d), ", ".join(d)))([x.replace("models--", "") for x in os.listdir(os.path.join(HOME, ".cache", "huggingface", "hub")) if x.startswith("models--")] if os.path.isdir(os.path.join(HOME, ".cache", "huggingface", "hub")) else []), False, "transcrição local")
    if not rapido:
        chk("venv_whisperx", "transcricao", py_import(os.path.join(FV, "whisperx", "Scripts", "python.exe"), "faster_whisper"), True, "transcrição com timestamps (passe áudio como numpy; av.open falha nesta versão)")
        chk("venv_rea_video", "analise", py_import(os.path.join(FV, "rea-video", ".venv", "Scripts", "python.exe"), "cv2, numpy, PIL"), False, "visão computacional, quadros, rea-video")
        chk("rea-video", "analise", arquivo(os.path.join(FV, "rea-video", ".venv", "Scripts", "rea-video.exe")), False, "engenharia reversa de referências")
        chk("openmontage", "opcional", py_import(os.path.join(FV, "repositorios", "OpenMontageInc__OpenMontage", ".venv", "Scripts", "python.exe"), "sys", "; import os; os.chdir(r'%s'); sys.path.insert(0, os.getcwd()); from tools.tool_registry import registry; registry.discover(); print(len(registry.list_all()), 'ferramentas')" % os.path.join(FV, "repositorios", "OpenMontageInc__OpenMontage")), False, "planejamento/QA opcional")
    ess = [c for c in CHECKS if c["essencial"] and not c["ok"]]
    res = {"em": agora(), "raiz": RAIZ, "home": HOME, "essenciais_faltando": [c["id"] for c in ess], "checks": CHECKS}
    os.makedirs(os.path.join(RAIZ, "maestro"), exist_ok=True)
    gravar_json(os.path.join(RAIZ, "maestro", "preflight.json"), res)
    for c in CHECKS:
        print("%-16s %-4s %s %s" % (c["id"], "ok" if c["ok"] else "FALTA", "*" if c["essencial"] else " ", c["evidencia"][:120]))
    print("essenciais faltando:", res["essenciais_faltando"] or "nenhum")
    return 1 if ess else 0


if __name__ == "__main__":
    sys.exit(main())
