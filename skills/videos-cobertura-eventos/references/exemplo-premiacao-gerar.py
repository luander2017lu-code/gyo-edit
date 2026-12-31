# -*- coding: utf-8 -*-
"""Roteiro do 1º vídeo de cobertura: premiação dos corretores de um residencial (100% vendido em 6 horas).
História (falas reais, conferidas com 2 transcritores, ver ../conferencia/conferencia_legendas.md):
  gancho: o ganhador da BMW "Tô nem acreditando... Eu tô sonhando"  ->  o carro, a tela "100% VENDIDO", o salão
  -> o apresentador: "esse pessoal que tá aqui tá com 9 [milhões] de reais em comissão" (sem legenda: número divergente)
  -> a festa (pista, banda) -> os sorteios (urna, viagem, cheques)
  -> "Esse cara é sensacional. É merecido demais" -> o ganhador: "É dia de celebrar. Meu Deus, muito obrigado"
  -> "Nossa Senhora, esse carro é maravilhoso" -> no carro: "É inexplicável... É só gratidão mesmo a Deus"
  -> abraços, esposa, cheques, salão -> "Obrigado, Jesus Cristo" (fecho)
Planos: (clip, in, dur, vel, som). As falas em sincronia ficam presas ao início do plano delas."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); FPS = 30

def P(clip, a, dur, vel=1.0, som=0.0, **kw):
    d = dict(clip="IMG_%d" % clip, **{"in": a}, dur=dur, vel=vel, som=som); d.update(kw); return d

planos = [
    P(8635, 7.30, 5.40),                 # 0  ganhador no palco (sinc): "Tô nem acreditando... Eu tô sonhando"
    P(8551, 1.00, 2.80, 0.5),            # 2  laço vermelho na BMW (câmera lenta)
    P(8566, 0.10, 2.40, 0.6),            # 3  tela "100% VENDIDO EM APENAS 6 HORAS"
    P(8587, 2.00, 2.40, 0.6),            # 4  pista de LED e palco
    P(8654, 0.20, 3.20),                 # 5  salão cheio (sinc com a fala do apresentador)
    P(8652, 1.00, 2.40, 0.75),           # 6  corretores sorrindo
    P(8644, 15.00, 2.50, 0.75),          # 7  plateia vibrando
    P(8585, 2.80, 2.30),                 # 8  casal dançando
    P(8583, 0.40, 2.20),                 # 9  celular filmando a banda
    P(8589, 6.40, 2.40),                 # 10 pista
    P(8638, 2.00, 2.40, 0.6, 0.35),      # 11 urna girando
    P(8636, 2.40, 1.90, 1.0, 0.5),       # 12 ganhadores da viagem pulando
    P(8647, 2.20, 1.70, 0.8, 0.35),      # 13 cheques no palco
    P(8663, 29.95, 5.05),                # 14 apresentador (sinc): "Esse cara é sensacional. É merecido demais"
    P(8635, 14.62, 5.55),                # 15 ganhador (sinc): "É dia de celebrar... Meu Deus, muito obrigado"
    P(8553, 1.20, 3.65, 0.6),            # 16 a BMW com laço: "esse carro é maravilhoso"
    P(8603, 0.30, 1.90, 1.0, 0.5),       # 17 no carro, sinal de paz
    P(8602, 5.40, 1.90, 1.0, 0.4),       # 18 no carro, selfie
    P(8605, 0.38, 5.00),                 # 19 no carro (sinc): "É só gratidão mesmo a Deus"
    P(8613, 1.00, 2.40, 0.6),            # 20 abraço
    P(8635, 60.40, 2.40, 0.6),           # 21 esposa no palco
    P(8640, 4.20, 1.70),                 # 22 casal no palco
    P(8635, 84.25, 3.90),                # 23 ganhador e esposa, braços erguidos (sinc): "Obrigado, Jesus Cristo"
    P(8628, 6.50, 3.00, 0.7),            # 24 corretores com os cheques
    P(8653, 1.00, 2.40, 0.7),            # 25 salão
    P(8641, 0.30, 1.70),                 # 26 foto geral com os cheques
]
ini = []; t = 0.0
for p in planos:
    ini.append(t); t += round(p["dur"] * FPS) / FPS
DUR = t

def V(clip, a, b, plano, desloc=0.0):
    return {"clip": "IMG_%d" % clip, "in": a, "out": b, "t": round(ini[plano] + desloc, 4)}

voz = [V(8635, 7.30, 12.70, 0),
       V(8654, 0.18, 8.30, 4, -0.02),
       V(8663, 29.95, 34.95, 13),
       V(8635, 14.62, 20.17, 14),
       V(8635, 55.45, 59.10, 15),
       V(8605, 0.38, 4.45, 18),
       V(8635, 84.25, 90.20, 22)]

def T(plano, a, dur, lead, kw, anim, atraso=None, **kw2):
    d = {"t": round(ini[plano] + a, 3), "dur": dur, "lead": lead, "kw": kw, "anim": anim}
    if atraso is not None: d["atraso_kw"] = atraso
    d.update(kw2); return d

textos = [T(0, 0.15, 2.45, "Tô nem", "ACREDITANDO", "convergir"),
          T(0, 3.40, 1.95, "Eu tô", "SONHANDO", "acender"),
          T(13, 0.45, 4.50, "Esse cara é sensacional.", "MERECIDO\nDEMAIS", "fantasma", atraso=2.75),
          T(14, 0.05, 3.50, "É dia de", "CELEBRAR", "fantasma", atraso=0.35),
          T(15, 0.55, 3.00, "esse carro é", "MARAVILHOSO", "convergir", atraso=0.65),
          T(18, 1.90, 3.00, "É só", "GRATIDÃO", "acender", atraso=0.40),
          T(22, 0.05, 3.80, "Obrigado,", "JESUS CRISTO", "fantasma", atraso=0.60)]

rot = {"nome": "evento-premiacao-corretores", "voz": voz, "planos": planos, "textos": textos,
       "musica": {"arquivo": "audio/musica.mp3", "vol": 0.32, "inicio": round(87.95 - DUR, 2), "fade": 2.0}}
json.dump(rot, open(os.path.join(AQUI, rot["nome"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("duração %.2f s, música a partir de %.2f s" % (DUR, rot["musica"]["inicio"]))
for i, v in enumerate(voz): print("voz %d  %.2f-%.2f" % (i, v["t"], v["t"] + v["out"] - v["in"]))
for e in textos: print("texto %.2f-%.2f %s %s" % (e["t"], e["t"] + e["dur"], e["lead"], e["kw"].replace("\n", " ")))
