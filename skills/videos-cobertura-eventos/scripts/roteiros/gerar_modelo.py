# -*- coding: utf-8 -*-
"""MODELO de roteiro de cobertura de evento. Copie para roteiros/gerar_<nome>.py, preencha e rode:
    python -I roteiros/gerar_<nome>.py      (na pasta do evento)   -> roteiros/<nome>.json
    $PY -I montar.py roteiros/<nome>.json   (em segundo plano, ~15-20 min por minuto de vídeo na 1ª vez)

Escreva aqui em cima a HISTÓRIA, fala por fala, com o bruto e o tempo de cada uma, e onde cada fala foi conferida
(conferencia/<nome>.md). Exemplos reais aprovados: $SKILL/references/exemplo-premiacao-gerar.py (evento todo) e
$SKILL/references/exemplo-ganhador-bmw-gerar.py (vídeo de uma pessoa).

REGRAS que este arquivo tem que cumprir:
- A VOZ conduz: falas reais do palco/das pessoas, uma atrás da outra, sem buraco > ~2 s (preencha com som do evento).
- Cada fala começa e termina numa pausa (palavras com tempo: conferencia/conferir.py). Nunca cortar no meio da palavra.
- Fala em SINCRONIA: o plano e a voz começam no mesmo 'in' do mesmo bruto (V(..., plano=i) com o mesmo in de P).
  Fala sobre imagem de outro plano (corte em L) é ok; quem fala tem que ser quem a história diz.
- LEGENDA: só o que os 2 transcritores ouviram igual. Cada texto fica DENTRO de um plano (não atravessa corte),
  entra com a fala (atraso_kw = quando a palavra-chave é dita) e dura 2,3-4,5 s.
- 1 legenda a cada ~7-10 s. Palavra-chave curta (1 linha cabe em 940 px; 2 linhas com "\\n" só se houver espaço).
- 60 qps vira câmera lenta limpa com vel 0.5-0.6 (só sem voz em sincronia). 'som' = som do próprio plano (0.3-0.6
  em reação/aplauso; ~0.45 em grito/abraço; 0 se tiver palavrão ou fala por cima de outra voz).
- Cor: NADA. O montador só faz a troca técnica HLG->SDR.
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__)); FPS = 30

def P(clip, a, dur, vel=1.0, som=0.0, **kw):
    """plano de imagem: bruto IMG_<clip> a partir de 'a' s, 'dur' s na tela, velocidade, som próprio.
    kw: crop=[escala, cx, cy] (ex. [1.12, 0.5, 0.0] amplia ancorado no topo = desce as cabeças), espelho=1."""
    d = dict(clip="IMG_%d" % clip, **{"in": a}, dur=dur, vel=vel, som=som); d.update(kw); return d

planos = [
    # P(8635, 7.30, 5.40),             # 0  gancho (sinc): a reação/fala mais forte
    # P(8551, 1.00, 2.80, 0.5),        # 1  detalhe em câmera lenta
]
ini = []; t = 0.0
for p in planos:
    ini.append(t); t += round(p["dur"] * FPS) / FPS
DUR = t

def V(clip, a, b, plano, desloc=0.0, **kw):
    """fala: bruto IMG_<clip> de a até b, entra no início do 'plano' (+desloc). kw: vol=1.0 (cada fala é nivelada em -17 LUFS)."""
    d = {"clip": "IMG_%d" % clip, "in": a, "out": b, "t": round(ini[plano] + desloc, 4)}; d.update(kw); return d

voz = [
    # V(8635, 7.30, 12.70, 0),
]

def T(plano, a, dur, lead, kw, anim, atraso=None, **kw2):
    """legenda da ref 3: 'lead' pequena + 'kw' GRANDE. anim: convergir | fantasma | acender (alterne).
    a = segundos depois do início do plano; atraso = quando a palavra-chave entra (no tempo da fala).
    kw2: sub="...", atraso_sub=s (sub no tempo da fala), seguro=[y0, y1] (zona do texto; padrão 300-1250),
    atras=0 (texto na frente das pessoas), y_pref=px."""
    d = {"t": round(ini[plano] + a, 3), "dur": dur, "lead": lead, "kw": kw, "anim": anim}
    if atraso is not None: d["atraso_kw"] = atraso
    d.update(kw2); return d

textos = [
    # T(0, 0.15, 2.45, "Tô nem", "ACREDITANDO", "convergir"),
]

# música: arquivo em audio/. 'inicio' = de onde a música começa; alinhe o drop/acorde a um momento-chave, ex.:
#   "inicio": round(94.34 - ini[11], 2)   (batida do refrão em 1:34,34 cai no plano 11)
#   "inicio": round(87.95 - DUR, 2)       (acorde final da música cai no fim do vídeo)
rot = {"nome": "NOME-DO-VIDEO", "voz": voz, "planos": planos, "textos": textos,
       "musica": {"arquivo": "audio/musica.mp3", "vol": 0.30, "inicio": 0.0, "fade": 2.0}}
json.dump(rot, open(os.path.join(AQUI, rot["nome"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("duração %.2f s, música a partir de %.2f s" % (DUR, rot["musica"]["inicio"]))
for i, v in enumerate(voz): print("voz %d  %.2f-%.2f" % (i, v["t"], v["t"] + v["out"] - v["in"]))
for e in textos: print("texto %.2f-%.2f %s %s" % (e["t"], e["t"] + e["dur"], e["lead"], e["kw"].replace("\n", " ")))
# confira: falas seguidas não podem se sobrepor (> 0,05 s) e cada texto tem que caber no seu plano.
for i in range(1, len(voz)):
    fim = voz[i - 1]["t"] + voz[i - 1]["out"] - voz[i - 1]["in"]
    if voz[i]["t"] < fim - 0.05: print("ATENÇÃO: voz %d começa %.2f s antes do fim da voz %d" % (i, fim - voz[i]["t"], i - 1))
for e in textos:
    dentro = [j for j in range(len(planos)) if ini[j] <= e["t"] + 1e-3 and e["t"] + e["dur"] <= ini[j] + round(planos[j]["dur"] * FPS) / FPS + 1e-3]
    if not dentro: print("ATENÇÃO: o texto %s atravessa um corte" % e["kw"].replace("\n", " "))
