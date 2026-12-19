# -*- coding: utf-8 -*-
"""Funções comuns das ferramentas do GYO EDIT. Só Python padrão.
A raiz do workspace vem de MAESTRO_RAIZ (usado nos testes) ou da posição deste arquivo."""
import hashlib, json, os, re, subprocess, sys, time, unicodedata

RAIZ = os.path.abspath(os.environ.get("MAESTRO_RAIZ") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
HOME = os.path.expanduser("~")
BRUTOS = os.path.join(RAIZ, "vídeos-brutos")
PROC = os.path.join(RAIZ, "processamento")
EXPORT = os.path.join(RAIZ, "exportação")
LEGADO = os.path.join(HOME, "Documents", "VIDEOS GYO")
ESTADOS = ["diagnostico", "planejado", "montagem", "render", "qa", "entregue", "bloqueado"]
LIMITE_CICLOS = 2

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")


class ErroMaestro(Exception):
    pass


def agora():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def sha256(caminho, bloco=1 << 20):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for b in iter(lambda: f.read(bloco), b""):
            h.update(b)
    return h.hexdigest()


def slug(txt, maximo=40):
    t = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return (t or "sem-nome")[:maximo].strip("-")


def nome_seguro(txt, campo="nome"):
    """Nome de cliente/arquivo: sem separador de pasta, sem '..', sem caracteres proibidos no Windows."""
    if not txt or txt.strip() != txt or txt in (".", "..") or ".." in txt or re.search(r'[\\/:*?"<>|\x00-\x1f]', txt):
        raise ErroMaestro("%s inválido: %r (sem barras, '..', ':' ou caracteres especiais)" % (campo, txt))
    return txt


def dentro(caminho, base):
    """Verdadeiro se o caminho real (resolvendo links e junções) está dentro da base real."""
    c, b = os.path.realpath(caminho), os.path.realpath(base)
    try:
        return os.path.commonpath([os.path.normcase(c), os.path.normcase(b)]) == os.path.normcase(b)
    except ValueError:
        return False


def tem_link(caminho, ate):
    """Procura link simbólico ou junção entre 'ate' e 'caminho' (inclusive)."""
    p = os.path.abspath(caminho); fim = os.path.abspath(ate)
    while True:
        if os.path.lexists(p) and (os.path.islink(p) or (hasattr(os.path, "isjunction") and os.path.isjunction(p))):
            return p
        if os.path.normcase(p) == os.path.normcase(fim) or os.path.dirname(p) == p:
            return None
        p = os.path.dirname(p)


def ler_json(caminho, padrao=None):
    if not os.path.exists(caminho):
        return padrao
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def gravar_json(caminho, dados):
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    json.load(open(tmp, encoding="utf-8"))
    os.replace(tmp, caminho)


def rodar(cmd, timeout=600):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def ffprobe(caminho):
    cod, out, err = rodar(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", caminho], 120)
    if cod != 0:
        raise ErroMaestro("ffprobe falhou em %s: %s" % (caminho, err.strip()[:300]))
    return json.loads(out)


def resumo_midia(caminho):
    d = ffprobe(caminho); r = {"duracao": float(d.get("format", {}).get("duration", 0) or 0), "formato": d.get("format", {}).get("format_name")}
    for s in d.get("streams", []):
        if s.get("codec_type") == "video" and "video" not in r:
            rot = 0
            for sd in s.get("side_data_list", []) or []:
                if "rotation" in sd: rot = int(float(sd["rotation"]))
            if "rotate" in (s.get("tags") or {}): rot = int(s["tags"]["rotate"])
            num, den = (s.get("avg_frame_rate") or "0/1").split("/")
            r["video"] = {"codec": s.get("codec_name"), "largura": s.get("width"), "altura": s.get("height"),
                          "fps": round(float(num) / float(den), 3) if float(den) else 0, "rotacao": rot,
                          "pix_fmt": s.get("pix_fmt"), "cor": s.get("color_transfer"), "time_base": s.get("time_base"),
                          "duracao": float(s.get("duration", 0) or 0)}
        if s.get("codec_type") == "audio" and "audio" not in r:
            r["audio"] = {"codec": s.get("codec_name"), "canais": s.get("channels"), "taxa": s.get("sample_rate"),
                          "duracao": float(s.get("duration", 0) or 0)}
    return r


def pasta_job(job_id):
    nome_seguro(job_id, "job-id")
    p = os.path.join(PROC, job_id)
    if not os.path.isdir(p) or not dentro(p, PROC):
        raise ErroMaestro("job não encontrado: %s" % job_id)
    return p


def manifesto(job_id):
    return ler_json(os.path.join(pasta_job(job_id), "manifesto.json"))


def salvar_manifesto(job_id, m):
    m["atualizado_em"] = agora()
    gravar_json(os.path.join(pasta_job(job_id), "manifesto.json"), m)
