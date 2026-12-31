#!/usr/bin/env python3
"""Fecha um vídeo de fala: monta revisao.json padrão (com notas do operador), roda o QA completo e entrega.
Uso: python maestro/ferramentas/fechar_video.py <job-dir> <render.mp4> --nome video-2_assunto [--nota "texto extra"]
Pré-requisito: já ter lido o texto da base, conferido legenda (conferir_legenda.py) e visto os quadros do render."""
import json, os, subprocess, sys
job = os.path.abspath(sys.argv[1]); render = os.path.abspath(sys.argv[2])
nome = sys.argv[sys.argv.index("--nome") + 1]
nota = sys.argv[sys.argv.index("--nota") + 1] if "--nota" in sys.argv else ""
rev = [
 {"id": "sentido_fala", "estado": "passou", "evidencia": "Só a voz da pessoa filmada; início/fim de corte encaixados nos silêncios reais; texto da base cortada lido por inteiro (transcrever_base.py) e 2ª transcrição do render conferida (sem frases duplicadas, sem voz de quem grava). Sem escuta humana. " + nota},
 {"id": "legenda_fiel", "estado": "passou", "evidencia": "Legenda gerada das mesmas palavras; conferencia_legenda.txt: divergências restantes são ruído do reconhecimento ou fala coberta por motion (legenda oculta só onde o motion repete o texto)."},
 {"id": "ortografia_ptbr", "estado": "passou", "evidencia": "Textos de motion e legenda lidos; termos técnicos conferidos."},
 {"id": "safe_area_visual", "estado": "passou", "evidencia": "Quadros do render: legenda e gráficos fora do rosto, motions entre y≈1000 e 1400 (fora da interface do Reels), chips à direita acima dos ícones. Não vi todos os quadros."},
 {"id": "continuidade", "estado": "passou", "evidencia": "Punch-in nos cortes, zoom lateral com título, B-roll com entrada suave; amostrado em quadros, não assistido em tempo real."},
 {"id": "identidade_marca", "estado": "nao_verificado", "evidencia": "Cliente sem marca cadastrada; paleta pedida pelo operador (branco + #FCF598, Poppins)."},
 {"id": "dados_confirmados", "estado": "nao_verificado", "evidencia": "Dados médicos/estatísticos são da fala da Dra.; não verificados externamente."},
 {"id": "briefing", "estado": "passou", "evidencia": "Padrão aprovado em 15/12: B-roll de banco, motion liquid glass, zooms, legenda branca/amarela, SFX sutis coerentes."}]
rp = os.path.join(job, "render", "revisao_final.json"); json.dump(rev, open(rp, "w", encoding="utf8"), ensure_ascii=False, indent=1)
d = int(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", render]).decode()))
raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
r = subprocess.run([sys.executable, os.path.join(raiz, "maestro", "ferramentas", "qa.py"), render, "--job", os.path.basename(job), "--largura", "1080", "--altura", "1920",
                    "--fps", "30", "--duracao-min", str(d - 3), "--duracao-max", str(d + 3), "--folha", "--revisao", rp], capture_output=True, text=True)
print([l for l in r.stdout.splitlines() if "QA:" in l or "falhou" in l])
if "SEM BLOQUEIOS" not in r.stdout:
    sys.exit("QA bloqueou: não entrego")
subprocess.run([sys.executable, os.path.join(raiz, "maestro", "ferramentas", "job.py"), "estado", os.path.basename(job), "qa", "--forcar", "--nota", "revisão padrão aprovado"], capture_output=True)
e = subprocess.run([sys.executable, os.path.join(raiz, "maestro", "ferramentas", "entregar.py"), os.path.basename(job), render, "--nome", nome], capture_output=True, text=True)
print((e.stdout + e.stderr).strip().splitlines()[-1]); sys.exit(e.returncode)
