# -*- coding: utf-8 -*-
"""Roteiro: EQUIPE na premiação (05/12/2026). 
Voz: o líder da equipe falando para a câmera (IMG_8545), conferida com Parakeet + Whisper (../conferencia/equipe.md).
Fora: nomes de convidados que divergiram; o suspense do apresentador (IMG_8648/8649, de outro prêmio - o 2º
e o 3º são de outras empresas, sem a equipe).
História: "hoje é dia de CELEBRAÇÃO" -> "O residencial vendeu tudo no mesmo dia" (tela 100% VENDIDO) -> "um sorteio, premiar
as imobiliárias e os corretores que venderam mais" (a equipe nas urnas) -> "Nós estamos entre as cinco aí, CAMPEÃS"
-> "Torcer aí para que a turma saia MAIS FELIZ do que chegou" (brinde em câmera lenta) -> festa no ritmo da música
-> "É ISSO AÍ" (fecho)."""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__)); FPS = 30

def P(clip, a, dur, vel=1.0, som=0.0, **kw):
    """plano de imagem: bruto IMG_<clip> a partir de 'a' s, 'dur' s na tela, velocidade, som próprio.
    kw: crop=[escala, cx, cy] (ex. [1.12, 0.5, 0.0] amplia ancorado no topo = desce as cabeças), espelho=1."""
    d = dict(clip="IMG_%d" % clip, **{"in": a}, dur=dur, vel=vel, som=som); d.update(kw); return d

planos = [
    # --- abertura + fala do líder (takes escolhidos pela análise de câmera: brutos/mapas/mov_*.txt / .jpg)
    P(8535, 3.00, 2.20, 0.7),            # 0  o salão: câmera avança e sobe até o palco (só música)
    P(8545, 0.00, 2.45),                 # 1  líder (sinc): "Ô gente, hoje é um dia de celebração aqui, né?"
    P(8566, 0.10, 2.75, 0.6),            # 2  tela "100% VENDIDO EM APENAS 6 HORAS" ("O residencial vendeu tudo no mesmo dia")
    P(8594, 2.00, 2.60),                 # 3  a equipe na urna com os cupons, câmera estável ("E hoje aqui, um sorteio...")
    P(8595, 9.30, 1.70, 0.6),            # 4  as mãos colocando o cupom na urna
    P(8545, 13.80, 4.65),                # 5  líder (sinc): "...que venderam mais. Nós estamos entre as cinco aí, campeãs."
    P(8541, 1.30, 3.60, 0.6),            # 6  brinde com os copos erguidos, câmera lenta ("Torcer aí... mais feliz do que chegou")
    # --- a festa (entra a parte animada da música)
    P(8592, 1.00, 2.00, trans={"tipo": "fadewhite", "dur": 0.30}),   # 7  bateria (o "drop" da música)
    P(8593, 15.00, 1.90),                # 8  guitarra
    P(8569, 5.40, 2.00, 0.6),            # 9  drink: servindo a dose (bem perto)
    P(8565, 15.30, 1.60, 0.6),           # 10 drink: a luva finalizando os copos
    P(8564, 1.30, 2.60),                 # 11 drink: a moça recebe o drink pronto, sorri e brinda
    P(8542, 3.50, 2.00, 0.6),            # 12 a turma de branco bebendo
    P(8544, 8.60, 2.00),                 # 13 o líder rindo com o amigo
    P(8595, 0.50, 2.40, 1.0, 0.4),       # 14 a equipe toda na urna jogando os cupons
    P(8595, 18.00, 1.60),                # 15 dois da equipe comemorando com os cupons
    P(8662, 6.00, 2.20, 1.0, 0.4),       # 16 a turma batendo palma (expectativa)
    P(8596, 0.00, 4.20),                 # 17 mãos juntas: "Um, dois, três... EQUIPE!" e as mãos para o alto
    P(8653, 0.60, 2.20, 0.7),            # 18 o salão cheio (câmera subindo)
    P(8545, 21.40, 1.85),                # 19 líder (sinc): "É isso aí." (o bruto acaba em 23,26 s)
]
ini = []; t = 0.0
for p in planos:
    ini.append(t); t += round(p["dur"] * FPS) / FPS
DUR = t

def V(clip, a, b, plano, desloc=0.0, **kw):
    """fala: bruto IMG_<clip> de a até b, entra no início do 'plano' (+desloc). kw: vol=1.0 (cada fala é nivelada em -17 LUFS)."""
    d = {"clip": "IMG_%d" % clip, "in": a, "out": b, "t": round(ini[plano] + desloc, 4)}; d.update(kw); return d

voz = [V(8545, 0.00, 2.40, 1),
       V(8545, 6.20, 8.95, 2),
       V(8545, 9.50, 21.55, 3),          # atravessa os planos 3-6; o plano 5 está em sincronia (13.80)
       V(8596, 1.30, 4.45, 17, 1.30),    # o grito "Um, dois, três... EQUIPE!" (não cortar)
       V(8545, 21.60, 22.45, 19, 0.20)]

def T(plano, a, dur, lead, kw, anim, atraso=None, **kw2):
    """legenda da ref 3: 'lead' pequena + 'kw' GRANDE. anim: convergir | fantasma | acender (alterne).
    a = segundos depois do início do plano; atraso = quando a palavra-chave entra (no tempo da fala).
    kw2: sub="...", atraso_sub=s (sub no tempo da fala), seguro=[y0, y1] (zona do texto; padrão 300-1250),
    atras=0 (texto na frente das pessoas), y_pref=px."""
    d = {"t": round(ini[plano] + a, 3), "dur": dur, "lead": lead, "kw": kw, "anim": anim}
    if atraso is not None: d["atraso_kw"] = atraso
    d.update(kw2); return d

textos = [T(1, 0.60, 1.85, "dia de", "CELEBRAÇÃO", "convergir", atraso=0.55),
          T(5, 2.15, 2.50, "Nós estamos entre as cinco", "CAMPEÃS", "fantasma", atraso=1.25),
          T(6, 0.90, 2.70, "a turma saia", "MAIS FELIZ", "acender", atraso=1.10, sub="do que chegou.", atraso_sub=1.70),
          T(17, 3.08, 2.40, "", "EQUIPE!", "fantasma", atraso=0.0, atras=0, y_pref=330),   # no grito; passa o corte de propósito
          T(19, 0.30, 1.50, "", "É ISSO AÍ", "convergir", atraso=0.02)]

# música: arquivo em audio/. 'inicio' = de onde a música começa; alinhe o drop/acorde a um momento-chave, ex.:
#   "inicio": round(94.34 - ini[11], 2)   (batida do refrão em 1:34,34 cai no plano 11)
#   "inicio": round(87.95 - DUR, 2)       (acorde final da música cai no fim do vídeo)
rot = {"nome": "equipe-premiacao", "voz": voz, "planos": planos, "textos": textos,
       "transicao": {"tipo": "fade", "dur": 0.30},     # dissolve leve entre todos os planos (pedido do usuário)
       "musica": {"arquivo": "audio/musica_beach-sun_eq.wav", "vol": 0.34, "inicio": round(30.71 - ini[7], 2), "fade": 0.8}}
# música: "Beach Sun" - Felixjd (CC BY 3.0, Jamendo), tech house 125 BPM, clima de praia/pôr do sol. A parte animada
# (0:30,71) entra no plano 7, quando o líder termina de falar e começa a festa.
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
