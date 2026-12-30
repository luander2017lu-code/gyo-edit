"""Narração pelo VoiceStudio local. uso: voz.py conferir | perfis (cria as vozes padrão) | gravar <roteiro.json> | juntar <roteiro.json>
roteiro.json: {"voz":"feminina|masculina","frases":["Bloco 1: duas a quatro frases que se emendam.","Bloco 2."],"direcao":"opcional, em inglês"}   (gravar: só biblioteca padrão; juntar: numpy + faster_whisper)"""
import json, os, re, sys, time, uuid, hashlib, subprocess, urllib.request, urllib.error
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
RAIZ = Path(os.environ.get("GYO_RAIZ") or SKILL.parents[1])
API = os.environ.get("VOICESTUDIO_URL", "http://127.0.0.1:3900")
SR, RESPIRO, PAUSA_MAX = 48000, .20, .62   # o acerto fino das pausas é do pontuar()


def config():
    c = json.loads((SKILL / "assets/vozes/vozes.json").read_text(encoding="utf-8"))
    local = RAIZ / "conhecimento/ecommerce/vozes.json"
    if local.exists(): c.update(json.loads(local.read_text(encoding="utf-8")))
    return c


def pedir(rota, corpo=None, tipo="application/json", limite=30):
    r = urllib.request.Request(API + rota, corpo, {"Content-Type": tipo} if corpo else {})
    return urllib.request.urlopen(r, timeout=limite).read()


def perfis():
    ler = lambda: {p["name"].lower(): p for p in json.loads(pedir("/profiles"))}
    try: return ler()
    except OSError: pass
    cli = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/VoiceStudio/resources/cli/voicestudio.exe"
    if cli.exists():   # abre só o motor, sem a janela: gasta menos memória
        print("abrindo o VoiceStudio em segundo plano...", flush=True); subprocess.run([str(cli), "voices", "list"], env=dict(os.environ, OMNIVOICE_CPU_GENERATE_TIMEOUT_S="2700", OMNIVOICE_VOXCPM2_RECV_TIMEOUT_S="2700"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    try: return ler()
    except OSError: sys.exit("O VoiceStudio não respondeu. Abra o programa e rode de novo.")


def garantir(v):
    """Cria o perfil da voz neste computador se ainda não existir."""
    if v["perfil"].lower() in perfis(): return
    if not v.get("audio"): sys.exit(f"O perfil \"{v['perfil']}\" não existe no VoiceStudio e não há áudio de referência para recriar.")
    b = uuid.uuid4().hex; partes = b""
    for k, x in dict(name=v["perfil"], ref_text=v["texto"], language="pt", kind="clone").items():
        partes += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{x}\r\n'.encode()
    partes += f'--{b}\r\nContent-Disposition: form-data; name="ref_audio"; filename="ref.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()
    partes += (SKILL / "assets/vozes" / v["audio"]).read_bytes() + f"\r\n--{b}--\r\n".encode()
    pedir("/profiles", partes, f"multipart/form-data; boundary={b}", 120); print("perfil criado:", v["perfil"])


def voz(c, nome):
    v = c.get(nome)
    if not v: sys.exit(f"A voz \"{nome}\" ainda não foi definida. Use a outra ou escolha uma (references/narracao.md).")
    return v


def direcao(r, c): return (r.get("direcao") or c.get(r.get("voz", "feminina"), {}).get("direcao") or c.get("direcao") or "").strip()


def arquivo(p, r, c, i, frase):
    v = voz(c, r.get("voz", "feminina")); chave = json.dumps([v["perfil"], c["motor"], c["passos"], v.get("semente", 7), direcao(r, c), c.get("forca", 2.0), frase], ensure_ascii=False)
    return p.parent / f"f{i:02d}-{hashlib.sha1(chave.encode()).hexdigest()[:8]}.wav"   # texto ou voz mudou: só essa frase é refeita


def gravar(p):
    c, r = config(), json.loads(p.read_text(encoding="utf-8")); v = voz(c, r.get("voz", "feminina")); garantir(v); erros = 0
    for i, frase in enumerate(r["frases"], 1):
        o = arquivo(p, r, c, i, frase)
        if o.exists(): print(i, "já gravada"); continue
        b = dict(model=c["motor"], voice=v["perfil"], language="pt", response_format="wav", input=frase, seed=v.get("semente", 7), num_step=c["passos"], guidance_scale=c.get("forca", 2.0), **({"instruct": direcao(r, c)} if direcao(r, c) else {}))
        for tentativa in (1, 2, 3):
            t = time.time()
            try:
                a = pedir("/v1/audio/speech", json.dumps(b).encode(), limite=2800); tmp = o.with_suffix(".parcial"); tmp.write_bytes(a); os.replace(tmp, o)
                print(i, "ok", round(time.time() - t), "s", flush=True); break
            except urllib.error.HTTPError as e: m = e.read().decode(errors="ignore")[:200]; fim = e.code < 500
            except OSError as e: m, fim = repr(e)[:200], False
            print(i, f"falhou (tentativa {tentativa}): {m}", flush=True)
            if fim or tentativa == 3: erros += 1; break
            time.sleep(20)
    sys.exit(f"{erros} frase(s) sem gravar. Feche programas pesados e rode de novo: as prontas são mantidas." if erros else 0)


BORDAO = {"tá", "né", "viu", "hein", "ok", "certo", "sabe"}   # perguntinha no fim da frase: sai colada, sem pausa antes
PAUSAS = dict(bordao=(.03, .06), virgula=(.07, .14), ponto=(.18, .26), solta=(0, .08))   # segundos (mínimo, máximo)


def pontuar(y, R, T):
    """Acerta cada pausa pela pontuação do texto. y: áudio; R: palavras; T: [(início, fim)]. Devolve áudio, tempos e o que mudou."""
    import numpy as np
    k = int(.01 * SR); f = int(.005 * SR); e = np.sqrt((y[:len(y) // k * k].reshape(-1, k) ** 2).mean(1)); q = e < e.max() * 10 ** (-32 / 20)
    B = [[a, b] for a, b in np.where(np.diff(np.r_[0, q.astype(int), 0]))[0].reshape(-1, 2) if b - a >= 3]; S = []
    for a, b in B:   # respiração curtinha no meio não divide a pausa
        if S and a - S[-1][1] <= 5: S[-1][1] = b
        else: S.append([a, b])
    S = [s for s in S if s[1] - s[0] >= 5 and s[0] > 5 and s[1] < len(e) - 5]; tipo, usados, nota = {}, set(), []
    for i in range(len(R) - 1):
        fim = R[i].rstrip('"\')»”')[-1:]
        if fim not in ",.;:!?…": continue
        pal = re.sub(r"[^\w]", "", R[i + 1].lower()); t = "bordao" if pal in BORDAO and R[i + 1].rstrip('"').endswith("?") and fim == "," else "ponto" if fim in ".!?…" else "virgula"
        # a transcrição costuma pôr o silêncio dentro da palavra seguinte: procurar dali até o fim dela
        c = [(abs(s[0] / 100 - T[i][1]), n) for n, s in enumerate(S) if n not in usados and s[1] / 100 > T[i][1] - .15 and s[0] / 100 < T[i + 1][1] + .05]
        if not c: nota.append(f"{R[i]} {R[i + 1]}: sem pausa na gravação"); continue
        n = min(c)[1]; usados.add(n); tipo[n] = (t, f"{R[i]} {R[i + 1]}")
    M, saida, ult = [], [], 0   # M: (instante, quanto soma dali em diante)
    for n, (a, b) in enumerate(S):
        t, nome = tipo.get(n, ("solta", "pausa no meio da frase")); d = (b - a) / 100; alvo = min(max(d, PAUSAS[t][0]), PAUSAS[t][1])
        if abs(alvo - d) < .015: continue
        meio = (a + b) * k // 2; dif = int((alvo - d) * SR); c1, c2 = (meio + dif // 2, meio - (dif - dif // 2)) if dif < 0 else (meio, meio)
        s = y[ult:c1].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); saida += [s, np.zeros(max(0, dif), np.float32)]; ult = c2
        M.append((a / 100, b / 100, alvo - d)); nota.append(f"{nome}: {d:.2f} -> {alvo:.2f}s")
    s = y[ult:].copy(); s[:f] *= np.linspace(0, 1, f); saida.append(s)
    def novo(x):
        d = 0
        for a, b, v in M:
            if x >= b: d += v
            elif x > a: d += v * (x - a) / (b - a)
        return x + d
    return np.concatenate(saida), [(novo(a), novo(b)) for a, b in T], nota


def juntar(p):
    import difflib, numpy as np
    from faster_whisper import WhisperModel
    c, r = config(), json.loads(p.read_text(encoding="utf-8")); A = [(arquivo(p, r, c, i, f), f) for i, f in enumerate(r["frases"], 1)]
    falta = [f for a, f in A if not a.exists()]
    if falta: sys.exit("Faltam frases: " + " | ".join(falta))
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=3); limpo = lambda s: re.sub(r"[^\w]", "", s.lower())
    k = int(.01 * SR); f = int(.006 * SR); pos = .06; saida = [np.zeros(int(pos * SR), np.float32)]; P, F = [], []
    for nb, (arq, frase) in enumerate(A, 1):
        esp = float((r.get("espera") or {}).get(str(nb), 0))   # silêncio de propósito depois do bloco (jogo, revelação)
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-af", f"atempo={c.get('velocidade', 1)}", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); viva = e > np.percentile(e, 95) * .035; on = np.where(viva)[0]
        if not len(on): sys.exit(f"{arq.name} está muda; apague e grave de novo.")
        fica = np.ones(len(e), bool); fica[:max(0, on[0] - 2)] = False; fica[on[-1] + 7:] = False
        for a, b in zip(on[:-1], on[1:]):   # encurta só pausa maior que PAUSA_MAX, cortando no meio dela
            ex = (b - a - 1) - int(PAUSA_MAX * 100)
            if ex > 0: q = a + 1 + (b - a - 1) // 2 - ex // 2; fica[q:q + ex] = False
        y = np.zeros(0, np.float32)
        for a, b in np.where(np.diff(np.r_[0, fica.astype(int), 0]))[0].reshape(-1, 2):
            s = x[a * k:b * k].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); y = np.concatenate([y, s])
        y *= 10 ** (-17 / 20) / np.sqrt((y[np.abs(y) > np.abs(y).max() * .05] ** 2).mean()); D = len(y) / SR
        t16 = np.interp(np.arange(0, len(y), 3), np.arange(len(y)), y).astype(np.float32)
        H = [(w.word.strip(), w.start, w.end) for z in m.transcribe(t16, language="pt", word_timestamps=True)[0] for w in z.words]
        R = frase.split(); T = [None] * len(R)
        for o in difflib.SequenceMatcher(None, [limpo(q) for q in R], [limpo(h[0]) for h in H], autojunk=False).get_matching_blocks():
            for d in range(o.size): T[o.a + d] = H[o.b + d][1:]
        conferir = [R[i] for i in range(len(R)) if T[i] is None]
        for i in range(len(R)):
            if T[i] is None:
                a = T[i - 1][1] if i else 0; q = next((z for z in range(i + 1, len(R)) if T[z]), None); b = T[q][0] if q else D; T[i] = (a, a + max(0, b - a) / ((q or len(R)) - i))
        y, T, nota = pontuar(y, R, T); D = len(y) / SR
        for z in nota: print("  pausa |", z)
        print(arq.name, f"{D:.2f}s", "| ouviu:", " ".join(h[0] for h in H), "| conferir:", conferir or "nada", flush=True)
        P += [[w, round(a + pos, 3), round(b + pos, 3)] for w, (a, b) in zip(R, T)]; F.append([round(pos, 3), round(pos + D, 3)])
        saida += [y, np.zeros(int((RESPIRO + esp) * SR), np.float32)]; pos += D + RESPIRO + esp
    z = np.concatenate(saida); w = p.parent / "narracao.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(w)], input=z.astype(np.float32).tobytes(), check=True)
    (p.parent / "tempos.json").write_text(json.dumps(dict(duracao=round(len(z) / SR, 3), frases=F, palavras=P), ensure_ascii=False), encoding="utf-8")
    v = np.sqrt((z[:len(z) // k * k].reshape(-1, k) ** 2).mean(1)); v = v < v.max() * 10 ** (-32 / 20); g = np.where(np.diff(np.r_[0, v.astype(int), 0]))[0].reshape(-1, 2)
    longas = [f"{a / 100:.1f}s ({(b - a) / 100:.2f})" for a, b in g if b - a > 32 and b < len(v) - 5]; print("pausas longas demais:", ", ".join(longas) or "nenhuma")
    print("pronto:", w, f"{len(z) / SR:.2f}s; tempos em tempos.json")


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "perfis":
        c = config(); [garantir(c[n]) for n in ("feminina", "masculina") if c.get(n)]; cmd = "conferir"
    if cmd == "conferir":
        c, ps = config(), perfis()
        for n in ("feminina", "masculina"): print(n + ":", "ainda não definida" if not c.get(n) else c[n]["perfil"] + (" (pronta)" if c[n]["perfil"].lower() in ps else " (será criada na primeira gravação)"))
        try: ok = any(x["repo_id"] == c["modelo"] and x["installed"] for x in json.loads(pedir("/models", limite=90))["models"])
        except KeyError: ok = None
        print("modelo", c["modelo"] + ":", {True: "instalado", False: "NÃO instalado: baixar pelo VoiceStudio, com o ok da pessoa", None: "não deu para conferir"}[ok])
    elif cmd in ("gravar", "juntar") and len(sys.argv) == 3: (gravar if cmd == "gravar" else juntar)(Path(sys.argv[2]).resolve())
    else: sys.exit(__doc__)
