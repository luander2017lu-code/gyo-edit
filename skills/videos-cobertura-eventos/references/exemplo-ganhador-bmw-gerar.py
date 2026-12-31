# -*- coding: utf-8 -*-
"""Roteiro do vídeo do GANHADOR DA BMW X1 (premiação dos corretores de um residencial, 04/12/2026) - ele é o personagem.
Falas reais, conferidas com 2 transcritores (Parakeet + Whisper large-v3-turbo), ver ../conferencia/ganhador_bmw.md.
Não existe gravação do suspense/anúncio do sorteio da BMW: o IMG_8634 é o sorteio de um LOTE (outra pessoa) e o
IMG_8663 / IMG_8643 falam de outros ganhadores (viagem) - ficaram de fora para não atribuir falas a ele.
História:
  gancho: ele na câmera fazendo coração, "Obrigado, meu Deus!" (8633, logo depois da revelação)
  -> no palco: "Tô nem acreditando... Eu tô sonhando" (abraço no apresentador, tela BMW X1 atrás)
  -> "É dia de celebrar... Meu Deus, muito obrigado" -> o laço na BMW
  -> "Agradecer sempre a minha esposa que tá ali... vem cá, meu amor" (ela atravessa o salão)
  -> "esse carro é maravilhoso. Eu mereço" -> ela chega ao palco, abraço
  -> ela no microfone: "Você merece realmente muito. E eu também acho isso."
  -> o carro: "É só gratidão mesmo a Deus", "É uma sensação inexplicável", "Olha que painel bonito"
  -> abraços, a dança com a esposa -> "Obrigado, Jesus Cristo" (fecho)"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__)); FPS = 30

def P(clip, a, dur, vel=1.0, som=0.0, **kw):
    d = dict(clip="IMG_%d" % clip, **{"in": a}, dur=dur, vel=vel, som=som); d.update(kw); return d

planos = [
    P(8633, 36.30, 3.40),                # 0  gancho (sinc): coração para a câmera, "Aê! Obrigado, meu Deus!"
    P(8635, 7.30, 2.55),                 # 1  palco (sinc): "Tô nem acreditando."
    P(8633, 11.20, 2.85),                # 2  abraço no apresentador, tela BMW X1 ("Eu tô sonhando")
    P(8635, 13.30, 4.60),                # 3  palco (sinc): "Eu falei com o John. É dia de celebrar."
    P(8551, 1.00, 2.05, 0.5),            # 4  laço vermelho na BMW ("Meu Deus, muito obrigado")
    P(8635, 25.70, 3.50),                # 5  palco (sinc): "Agradecer sempre a minha esposa que tá ali"
    P(8635, 43.30, 5.05),                # 6  ela atravessa o salão ("vem cá, meu amor... mas vem cá")
    P(8553, 1.20, 3.45, 0.6),            # 7  a BMW com laço: "esse carro é maravilhoso. Eu mereço"
    P(8635, 58.90, 2.60, 1.0, 0.6),      # 8  ela chega ao palco, abraço (som do salão)
    P(8635, 69.00, 1.80, 1.0, 0.3),      # 9  abraçados, ele ergue o braço
    P(8635, 76.45, 4.70, crop=[1.12, 0.5, 0.0]),  # 10 ela no microfone (sinc): "Você merece realmente muito. E eu também acho isso."
    P(8615, 0.60, 1.70, 0.6),            # 11 faróis da BMW acendendo
    P(8605, 0.38, 4.60),                 # 12 no carro (sinc): "É inexplicável o que eu tô sentindo agora. É só gratidão mesmo a Deus."
    P(8626, 0.00, 2.00, 1.0, 0.5),       # 13 a esposa no carro, mão na boca
    P(8605, 9.55, 1.80),                 # 14 no carro (sinc): "É uma sensação inexplicável."
    P(8603, 0.30, 1.90, 0.6, 0.0),       # 15 sinal de paz no carro
    P(8604, 0.30, 1.40),                 # 16 ele no carro, braço para fora (voz: "Olha que painel bonito.", 8605)
    P(8613, 0.00, 3.80, 1.0, 0.45),       # 17 abraço (som: "Parabéns! ... Obrigado, irmão!")
    P(8659, 8.00, 2.60, 0.6, 0.4),          # 18 dançando com a esposa no salão
    P(8632, 1.00, 2.00, 0.6),            # 19 dança no palco
    P(8635, 84.20, 3.90),                # 20 palco (sinc): "Obrigado, Jesus Cristo!"
    P(8640, 5.00, 3.00, 0.6),            # 21 o casal no palco (fecho)
]
ini = []; t = 0.0
for p in planos:
    ini.append(t); t += round(p["dur"] * FPS) / FPS
DUR = t

def V(clip, a, b, plano, desloc=0.0, **kw):
    d = {"clip": "IMG_%d" % clip, "in": a, "out": b, "t": round(ini[plano] + desloc, 4)}; d.update(kw); return d

voz = [V(8633, 36.30, 39.70, 0),
       V(8635, 7.30, 12.70, 1),
       V(8635, 13.30, 19.95, 3),
       V(8635, 25.70, 34.25, 5),
       V(8635, 55.45, 58.90, 7),
       V(8635, 76.45, 80.55, 10),
       V(8605, 0.38, 4.25, 12),
       V(8605, 9.55, 11.25, 14),
       V(8605, 21.95, 23.20, 16),
       V(8635, 84.20, 86.10, 20)]

def T(plano, a, dur, lead, kw, anim, atraso=None, **kw2):
    d = {"t": round(ini[plano] + a, 3), "dur": dur, "lead": lead, "kw": kw, "anim": anim}
    if atraso is not None: d["atraso_kw"] = atraso
    d.update(kw2); return d

textos = [T(1, 0.15, 2.35, "Tô nem", "ACREDITANDO", "convergir"),
          T(2, 1.15, 1.65, "Eu tô", "SONHANDO", "acender"),
          T(3, 1.35, 3.00, "É dia de", "CELEBRAR", "fantasma", atraso=0.35),
          T(5, 0.05, 3.30, "Agradecer sempre a", "MINHA ESPOSA", "convergir", atraso=1.05),
          T(7, 0.70, 2.60, "esse carro é", "MARAVILHOSO", "convergir", atraso=0.60),
          T(10, 0.10, 4.20, "Você merece", "REALMENTE MUITO", "fantasma", atraso=0.80,
            sub="E eu também acho isso.", atraso_sub=2.55, seguro=[250, 1250]),
          T(12, 2.05, 2.50, "É só", "GRATIDÃO", "acender", atraso=0.30),
          T(20, 0.10, 3.60, "Obrigado,", "JESUS CRISTO", "fantasma", atraso=0.75)]

rot = {"nome": "evento-ganhador-bmw", "voz": voz, "planos": planos, "textos": textos,
       "musica": {"arquivo": "audio/ordinary_instrumental.wav", "vol": 0.23, "inicio": round(94.34 - ini[11], 2), "fade": 2.0}}
# música: "Ordinary" (Alex Warren), versão instrumental, pedido do ganhador (arquivo do usuário). A batida do refrão final
# (1:34.34 da música, depois de 1 s de pausa) cai no plano 11, os faróis da BMW acendendo; a pausa cai no beijo.
json.dump(rot, open(os.path.join(AQUI, rot["nome"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("duração %.2f s, música a partir de %.2f s" % (DUR, rot["musica"]["inicio"]))
for i, v in enumerate(voz): print("voz %d  %.2f-%.2f" % (i, v["t"], v["t"] + v["out"] - v["in"]))
for e in textos: print("texto %.2f-%.2f %s %s" % (e["t"], e["t"] + e["dur"], e["lead"], e["kw"].replace("\n", " ")))
