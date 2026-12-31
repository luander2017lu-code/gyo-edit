# -*- coding: utf-8 -*-
"""Gera os 20 roteiros (JSON) do projeto quiropraxia a partir dos brutos IMG_1908–IMG_1922.  — v4 (04/12/2026)
Exemplo de um lote aprovado, sem identificar as pessoas.
Feedback do usuário (04/12): MAIS cenas dos ajustes (martelo, estalos, mãos), na ordem
problema -> ajustes -> fala do alívio/resultado; nenhuma fala cortada; sem "Me segue";
texto central que desvia da ação (y = preferência, o montador escolhe).
Tempos em segundos do bruto. A(...) = corta só silêncios longos. "cobre" = cena de ajuste
por cima de uma fala longa (som do ajuste baixo por baixo). Mapa dos ajustes: brutos/mapas/."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))

def C(clip, a, b, **kw):
    d = {"clip": "IMG_%d" % clip, "in": a, "out": b}
    d.update(kw); return d
def A(clip, a, b, **kw): return C(clip, a, b, auto=1, **kw)
def COB(clip, a, dur, ini, vol=0.35): return {"clip": "IMG_%d" % clip, "in": a, "dur": dur, "ini": ini, "vol": vol}
def G(txt, dur=3.2, cena=0, ini=0.08, y=820): return {"tipo": "gancho", "texto": txt, "cena": cena, "ini": ini, "dur": dur, "y": y}
def H(txt, cena, ini=0.3, dur=4.5, y=1000, **kw):
    d = {"tipo": "historia", "texto": txt, "cena": cena, "ini": ini, "dur": dur, "y": y}; d.update(kw); return d
def FIM(txt, dur=6.0, y=1000): return {"tipo": "continua", "texto": txt, "do_fim": dur, "y": y}

# ---------------------------------------------------------------- AJUSTES (conferidos quadro a quadro)
M_PE       = lambda: C(1915, 30.6, 40.7)        # martelo no pé
M_JOELHO   = lambda: C(1918, 158.5, 168.0)      # martelo no joelho/perna
M_QUADRIL  = lambda: C(1918, 211.5, 222.4)      # martelo no quadril (deitado de barriga pra cima)
M_QUADRIL2 = lambda: C(1917, 0.0, 8.2)          # martelo no quadril
M_TRONCO   = lambda: C(1920, 93.2, 105.8)       # martelo no tronco
M_PEITO    = lambda: C(1919, 40.0, 52.5)        # martelo no peito
M_COSTAS   = lambda: C(1920, 537.4, 546.0)      # martelo nas costas (sem camisa)
M_COSTAS2  = lambda: C(1920, 562.2, 566.6)      # martelo nas costas, close
M_LOMBAR   = lambda: C(1920, 336.8, 349.5)      # martelo na lombar (de bruços)
M_PUNHO    = lambda: C(1922, 3.0, 21.4)         # martelo no punho + "e dói agora? não. soltou, soltou"
T_BRACOS   = lambda: C(1920, 51.3, 59.0)        # braços cruzados, "respira fundo... solta"
T_BRACOS2  = lambda: C(1920, 63.3, 67.4)        # braços cruzados, outro ângulo
T_PERNA    = lambda: C(1920, 145.2, 150.9)      # perna/quadril de bruços "solta a perna... respira fundo"
T_QUADRIL  = lambda: C(1920, 234.5, 240.9)      # quadril de bruços "solta mais a perna" + estalo
T_TORACICA = lambda: C(1920, 483.9, 491.4)      # costas sem camisa "respira fundo... solta"
T_LADO     = lambda: C(1920, 610.0, 627.4)      # lombar de lado + estalo, "doeu a manipulação? não"
T_SUPINO   = lambda: C(1920, 664.0, 676.4)      # ajuste deitado "foi, pronto"
T_SENTADO  = lambda: C(1922, 74.8, 82.0)        # sentado, braços cruzados + estalo
T_MAO      = lambda: C(1922, 210.8, 228.1)      # punho/mão "solto, travado... soltou, fica levinho"
T_OMBRO    = lambda: C(1922, 231.6, 240.2)      # ombro sentado "respira fundo, solta"
T_PESCOCO  = lambda: C(1922, 317.8, 336.0)      # pescoço
T_PESCOCO2 = lambda: C(1922, 377.0, 384.6)      # pescoço "e agora dói? não"
T_TORNOZ   = lambda: C(1922, 126.8, 136.4)      # tornozelo "deixa eu ajustar aqui... viu? não tem a ver com o computador"
T_PE       = lambda: C(1914, 170.6, 177.0)      # pé "solta... a diferença já deu no pé"

R = {}

# ---------------------------------------------------------------- SÉRIE: o caso completo
R["01-caso-parte-1"] = dict(
    cenas=[C(1920, 615.2, 623.0, zoom=1),               # 0 gancho: ajuste da lombar de lado (estalo)
           C(1910, 633.5, 638.8),                        # 1 nível de dor? 8
           A(1910, 103.4, 117.0),                        # 2 escápula, ombro, pé
           A(1910, 144.5, 152.9),                        # 3 lombar travada
           A(1912, 24.3, 46.5),                          # 4 o que gera: panturrilha rotacionada
           A(1912, 118.4, 149.4),                        # 5 teste dos dedos
           A(1914, 73.4, 84.0),                          # 6 "pra mim eu tô reto"
           M_PE(),                                       # 7 AJUSTE: martelo no pé
           T_BRACOS(),                                   # 8 AJUSTE: braços cruzados
           T_PERNA()],                                   # 9 AJUSTE: perna
    textos=[G("22 ANOS E DOR NÍVEL 8"),
            H("Somente **22 anos**\ne já com dor nível 8", 1, 0.2, 5.0, y=1180),
            H("Escápula, ombro,\nlombar e **pé**", 2, 0.5, 5.0),
            H("O que gerava a dor\n**não era onde doía**", 4, 0.5, 5.5),
            H("Teste: o problema é\n**articular** ou muscular?", 5, 0.4, 5.5),
            H("Para ele, estava **reto**", 6, 0.3, 4.0),
            H("Começam os **ajustes**", 7, 0.4, 3.5),
            FIM("Continua na **parte 2**...", 4.5)])

R["02-caso-parte-2"] = dict(
    cenas=[C(1915, 194.8, 205.6, zoom=1),               # 0 gancho: "caraca, eu tava muito torto… misericórdia"
           A(1914, 12.0, 30.5),                          # 1 quadril inclinado: pernas não encontram
           A(1914, 117.5, 149.6),                        # 2 pontos de dor: "dói pra caramba"
           M_PE(),                                       # 3 AJUSTE: martelo no pé
           A(1915, 56.8, 66.4),                          # 4 "sumiu a dor", "tá leve"
           M_QUADRIL2(),                                 # 5 AJUSTE: martelo no quadril
           A(1917, 25.0, 43.9),                          # 6 aliviou muito; "não mexi na perna, só no quadril"
           M_JOELHO(),                                   # 7 AJUSTE: martelo na perna
           A(1918, 86.5, 111.0),                         # 8 "lembra que o pé não encontrava? agora encontra"
           T_QUADRIL()],                                 # 9 próximo ajuste
    textos=[G("OLHA A DIFERENÇA"),
            H("Uma perna **mais curta**\nque a outra", 1, 0.8, 5.0),
            H("Cada ponto que ele apertava...\n**doía**", 2, 0.4, 5.0),
            H("Depois do ajuste\n**no pé**", 4, 0.3, 4.5),
            H("Ele **não mexeu na perna**...\nsó ajustou o quadril", 6, 7.0, 5.5),
            H("Antes não encontrava.\nAgora **encontra**", 8, 6.0, 5.5),
            FIM("Continua na **parte 3**...", 4.5)])

R["03-caso-parte-3-resultado"] = dict(
    cenas=[C(1922, 480.6, 488.2, zoom=1),               # 0 gancho: "parece que tirou 10 quilos"
           A(1920, 14.0, 36.8),                          # 1 ombro nem encosta na maca, muita dor
           T_BRACOS(),                                   # 2 AJUSTE
           A(1920, 68.5, 85.0),                          # 3 "como é agora o ombro?… nossa, um ajuste, hein?"
           M_TRONCO(),                                   # 4 AJUSTE: martelo no tronco
           A(1920, 111.4, 127.4),                        # 5 de 4 dedos para 2
           T_TORACICA(),                                 # 6 AJUSTE: costas
           M_COSTAS(),                                   # 7 AJUSTE: martelo nas costas
           A(1922, 249.0, 264.5),                        # 8 ombros na mesma altura
           T_PESCOCO(),                                  # 9 AJUSTE: pescoço
           A(1922, 472.3, 488.2)],                       # 10 tudo encostando, 10 quilos
    textos=[G("PARECE QUE TIROU 10 KG"),
            H("O ombro dele\n**nem encostava** na maca", 1, 0.5, 5.5),
            H("De **4 dedos** para 2", 5, 3.0, 5.0),
            H("Ombros **na mesma altura**", 8, 4.0, 5.0),
            H("**Resultado incrível**", 10, 0.5, 5.0)])

# ---------------------------------------------------------------- TEMÁTICOS
R["04-estralar-dedo-engrossa"] = dict(
    cenas=[C(1920, 662.0, 676.5, zoom=1),               # 0 gancho: ajuste de lado, "nossa, maravilha"
           A(1911, 38.8, 70.4, cobre=[COB(1922, 213.5, 6.0, 12.0)]),   # 1 mito (cobre: ajuste da mão)
           A(1911, 106.0, 116.5),                        # 2 "é o corpo dizendo que tem algo errado"
           T_SENTADO()],                                 # 3 AJUSTE de verdade (estalo)
    textos=[G("ESTRALAR O DEDO ENGROSSA?", 3.4),
            H("**Mito**", 1, 3.0, 3.5, y=1250),
            H("Vive se estralando?\nÉ o corpo **pedindo ajuste**", 2, 0.4, 6.0, y=1250)])

R["05-se-estralar-sozinho"] = dict(
    cenas=[C(1922, 326.0, 336.0, zoom=1),               # 0 gancho: ajuste do pescoço
           A(1911, 0.4, 38.3, cobre=[COB(1920, 234.5, 5.5, 13.0)]),    # 1 se estralar sozinho não é bom
           T_LADO(),                                     # 2 AJUSTE feito pelo quiropraxista (estalo)
           A(1911, 70.2, 108.6, cobre=[COB(1920, 337.0, 6.0, 12.0)])], # 3 adaptação em cima de adaptação
    textos=[G("VOCÊ SE ESTRALA SOZINHO?", 3.4),
            H("Torcer a coluna\nna cama **não é ajuste**", 1, 3.0, 5.5, y=1250),
            H("Uma dor gera uma adaptação...\ne aparece **outra dor**", 3, 6.0, 6.0, y=1250)])

R["06-quiropraxia-vicia"] = dict(
    cenas=[C(1922, 423.3, 431.0, zoom=1),               # 0 gancho: "tô quase dormindo aqui"
           A(1910, 579.0, 614.6, cobre=[COB(1920, 63.3, 4.0, 9.0), COB(1920, 537.4, 6.0, 22.0)]),  # 1 vicia?
           M_PEITO(),                                    # 2 AJUSTE: martelo
           A(1919, 0.4, 21.0)],                          # 3 "relaxou completamente… quase dormindo"
    textos=[G("QUIROPRAXIA VICIA?"),
            H("Todo mundo sai **leve**...\ne quer voltar", 1, 4.0, 5.5, y=1300),
            H("Mas ajustar sem precisar\n**não é legal**", 1, 22.0, 5.5, y=1300)])

R["07-quantas-sessoes"] = dict(
    cenas=[C(1920, 67.5, 85.0, zoom=1),                 # 0 gancho: "nossa, um ajuste, hein?"
           A(1910, 441.5, 474.0, cobre=[COB(1920, 95.0, 5.5, 9.0)]),       # 1 tratamento individual
           M_COSTAS(),                                   # 2 AJUSTE: martelo nas costas
           A(1910, 478.4, 504.6, cobre=[COB(1920, 145.2, 5.5, 8.0)]),  # 3 aceitação define as sessões
           A(1910, 538.5, 575.5, cobre=[COB(1920, 484.5, 5.0, 12.0)]),     # 4 fazer a mais também não pode
           T_SENTADO()],                                 # 5 AJUSTE (estalo)
    textos=[G("PACOTE DE 10 SESSÕES?", 3.4),
            H("Cada corpo pede um\n**número de sessões**", 1, 6.0, 5.5, y=1300),
            H("O que manda é como o corpo\n**aceita o ajuste**", 3, 10.0, 6.0, y=1300),
            H("Fazer a mais **também\nnão é bom**", 4, 4.0, 5.5, y=1300)])

R["08-um-lado-mais-forte"] = dict(
    cenas=[C(1922, 154.0, 166.5, zoom=1),               # 0 gancho: "parece que agora você está mais forte desse lado"
           A(1910, 242.0, 262.0, cobre=[COB(1922, 232.5, 5.0, 8.0)]),      # 1 musculação desde os 14
           A(1910, 265.0, 312.0, cobre=[COB(1920, 539.0, 5.5, 12.0), COB(1920, 484.5, 5.0, 30.0)]),  # 2 lado preso x solto
           T_OMBRO(),                                    # 3 AJUSTE: ombro
           A(1910, 316.0, 359.5, cobre=[COB(1920, 562.2, 4.3, 14.0)]),     # 4 "malha e murcha"
           M_COSTAS2()],                                 # 5 AJUSTE: martelo nas costas
    textos=[G("UM LADO MAIS FORTE NA ACADEMIA?", 3.6),
            H("Musculação **desde os 14**\ne a escápula sempre travada", 1, 1.0, 6.0, y=1300),
            H("Um lado **preso**,\no outro **solto**", 2, 20.0, 5.5, y=1300),
            H("Para um mês...\ne parece que **murcha**", 4, 2.0, 5.5, y=1300)])

R["09-dormir-bem"] = dict(
    cenas=[C(1919, 0.4, 10.5, zoom=1),                  # 0 gancho: "relaxou completamente… ele dormindo"
           A(1910, 210.3, 226.0),                        # 1 dormir bem não é dormir a noite toda
           A(1908, 323.0, 370.5, cobre=[COB(1920, 95.0, 5.5, 10.0), COB(1920, 613.0, 6.0, 30.0)]),  # 2 por que muda o sono
           M_PEITO(),                                    # 3 AJUSTE: martelo
           A(1922, 423.5, 431.0)],                       # 4 "tô quase dormindo aqui"
    textos=[G("VOCÊ DORME BEM MESMO?"),
            H("Dormir bem é **acordar\ndescansado**", 1, 4.0, 6.0, y=1300),
            H("Corpo equilibrado,\n**menos vira pra lá e pra cá**", 2, 22.0, 6.0, y=1300)])

R["10-o-que-gera-a-dor"] = dict(
    cenas=[C(1917, 22.0, 30.0, zoom=1),                 # 0 gancho: "nossa, aí aliviou muito"
           A(1908, 30.5, 51.5, cobre=[COB(1915, 31.5, 5.5, 7.0)]),         # 1 identificar o que gera a dor
           A(1908, 94.6, 102.8),                         # 2 tratar o que gera, não o que dói
           M_QUADRIL2(),                                 # 3 AJUSTE: martelo no quadril
           A(1917, 30.0, 56.6)],                         # 4 não mexi na perna, só no quadril
    textos=[G("NÃO MEXEU NA PERNA... E ALIVIOU", 3.4, y=1350),
            H("Onde dói **nem sempre**\né onde está o problema", 1, 4.0, 6.0, y=1300),
            H("Ajustou **só o quadril**", 4, 9.0, 5.0, y=1300)])

R["11-teste-dos-dedos"] = dict(
    cenas=[C(1918, 93.0, 102.0, zoom=1),                # 0 gancho: "agora encontra. nossa"
           A(1912, 118.4, 165.6),                        # 1 teste articular e muscular
           A(1912, 166.2, 186.5),                        # 2 corpo fora do centro, volta pra frente
           M_QUADRIL2(),                                 # 3 AJUSTE: martelo no quadril
           T_PERNA(),                                    # 4 AJUSTE: perna
           A(1918, 86.5, 111.0)],                        # 5 reteste: "agora encontra", "me renovou"
    textos=[G("O TESTE DOS DEDOS", 3.0),
            H("Se os dedos **não se encontram**...\nproblema articular", 1, 6.0, 6.0),
            H("O corpo dele estava\n**fora do centro**", 2, 4.0, 5.5, y=1350),
            H("Depois do ajuste:\n**encontra**", 5, 6.0, 5.5, y=1300)])

R["12-mais-alto"] = dict(
    # fato confirmado pelo cliente: os ajustes mudaram a altura -> antes 1,83, ajustes, depois 1,85
    cenas=[C(1912, 236.4, 240.9, zoom=1),               # 0 gancho: "1,85. Caraca, eu sou alto desse jeito?"
           A(1912, 203.9, 223.8),                        # 1 a postura muda a altura, "tem que medir"
           A(1912, 227.8, 231.0),                        # 2 "quanto você tem de altura?" "1,83"
           A(1912, 198.3, 201.2),                        # 3 "depois que a gente ajustar... 100% alinhadinho"
           T_BRACOS(),                                   # 4 AJUSTE
           T_QUADRIL(),                                  # 5 AJUSTE (estalo)
           M_COSTAS2(),                                  # 6 AJUSTE: martelo
           A(1912, 231.7, 240.9),                        # 7 "vamos ver agora" 1,85 "caraca"
           A(1912, 249.2, 262.2)],                       # 8 confere de novo: 1,85
    textos=[G("ELE ACHAVA QUE TINHA 1,83", y=1350),
            H("Postura torta também\n**muda a altura**", 1, 2.0, 5.5),
            H("Antes: **1,83**", 2, 1.4, 3.0),
            H("Depois dos ajustes: **1,85**", 7, 3.0, 4.5, y=1350)])

R["13-como-sabe-onde-doi"] = dict(
    cenas=[C(1918, 119.5, 128.9, zoom=1),               # 0 gancho: "como você sabe que dói antes de eu falar?"
           A(1914, 104.0, 135.6),                        # 1 apertar pontos: dói ou incomoda
           M_PE(),                                       # 2 AJUSTE: martelo no pé
           A(1916, 0.2, 29.0),                           # 3 "lembra do quadrinho?" pressão
           M_JOELHO(),                                   # 4 AJUSTE: martelo
           A(1918, 127.0, 147.5)],                       # 5 depois: não dói
    textos=[G("COMO ELE SABE ONDE DÓI?", 3.4),
            H("Cócegas também é\num **tipo de dor**", 1, 9.0, 5.0, y=1300),
            H("Depois do ajuste:\n**não dói**", 5, 2.0, 5.0, y=1300)])

R["14-torto-na-maca"] = dict(
    cenas=[C(1914, 73.4, 84.0, zoom=1),                 # 0 gancho: "pra mim eu tô reto"
           A(1914, 34.0, 64.9),                          # 1 completamente torto na maca
           M_QUADRIL2(),                                 # 2 AJUSTE: martelo no quadril
           M_JOELHO(),                                   # 3 AJUSTE: martelo na perna
           C(1918, 0.4, 28.0),                           # 4 uma perna ajustada e a outra não
           A(1918, 95.5, 111.0)],                        # 5 agora os dois na mesma posição
    textos=[G("PARA ELE, ESTAVA RETO"),
            H("Braço, quadril e pescoço...\n**tudo torto**", 1, 12.0, 5.5),
            H("Uma perna ajustada\ne a **outra não**", 4, 6.0, 5.5),
            H("Agora os dois\n**na mesma posição**", 5, 6.0, 5.0, y=1450)])

R["15-pisada-na-ponta-do-pe"] = dict(
    cenas=[C(1922, 472.3, 481.6, zoom=1),               # 0 gancho: "tudo encostando… antes pisava na ponta do pé"
           A(1912, 0.0, 24.3),                           # 1 pisada pronada, adaptação
           A(1912, 24.3, 56.0),                          # 2 panturrilha rotacionada, ponta do pé
           T_PE(),                                       # 3 AJUSTE: pé com as mãos
           M_PE(),                                       # 4 AJUSTE: martelo no pé
           A(1915, 56.8, 72.2),                          # 5 sumiu a dor, leve
           A(1922, 444.6, 452.7)],                       # 6 pela primeira vez pisar com o pé todo
    textos=[G("22 ANOS PISANDO ERRADO"),
            H("Ele pisava com a\n**ponta do pé**", 1, 1.0, 5.0),
            H("O calcanhar **quase não\nencostava** no chão", 2, 22.0, 6.0),
            H("**Primeira vez** com o pé\ntodo no chão", 6, 0.3, 6.0, y=1300)])

R["16-ombro-nao-encostava"] = dict(
    cenas=[C(1920, 75.5, 85.0, zoom=1),                 # 0 gancho: "já baixou bem… nossa, um ajuste, hein?"
           A(1920, 14.0, 36.8),                          # 1 ombro não encosta, 4 dedos, muita dor
           T_BRACOS(),                                   # 2 AJUSTE
           T_BRACOS2(),                                  # 3 AJUSTE (outro ângulo)
           A(1920, 68.5, 74.9),                          # 4 "como é agora o ombro?"
           M_TRONCO(),                                   # 5 AJUSTE: martelo no tronco
           A(1920, 111.4, 127.4),                        # 6 4 dedos → 2 dedos, só ajustei o tronco
           A(1922, 249.0, 264.5)],                       # 7 ombros na mesma altura
    textos=[G("UM AJUSTE E O OMBRO DESCEU", 3.4, y=560),
            H("Ombro **4 dedos** acima da maca\ne muita dor", 1, 2.0, 6.0),
            H("**Só ajustou o tronco**", 6, 9.5, 4.5),
            H("Ombros **na mesma altura**", 7, 4.0, 5.0)])

R["17-escapula-e-escoliose"] = dict(
    cenas=[C(1920, 549.5, 557.0, zoom=1),               # 0 gancho: "as costas já abriu… agora na mesma altura"
           A(1920, 383.5, 420.5),                        # 1 escápula mais alta, leve escoliose
           A(1920, 445.0, 465.0),                        # 2 sem camisa: nítido
           T_TORACICA(),                                 # 3 AJUSTE: costas
           M_COSTAS(),                                   # 4 AJUSTE: martelo nas costas
           M_COSTAS2(),                                  # 5 AJUSTE: martelo, close
           A(1920, 549.5, 557.4)],                       # 6 resultado
    textos=[G("ESCÁPULA ALTA E ESCOLIOSE LEVE", 3.4),
            H("Uma escápula **mais alta**\nque a outra", 1, 3.0, 5.5),
            H("Ombro **rotacionado** e\numa leve escoliose", 2, 3.0, 6.0),
            H("Depois: **mesma altura**", 6, 0.5, 5.0)])

R["18-dor-na-mao-computador"] = dict(
    cenas=[C(1922, 118.0, 126.5, zoom=1),               # 0 gancho: "esse osso saiu… parou de doer a mão"
           A(1921, 93.0, 104.3),                         # 1 "computador interfere?" "tem mais a ver com a pisada"
           C(1922, 3.0, 11.0),                           # 2 AJUSTE: martelo no punho
           C(1922, 14.8, 21.4),                          #   "e dói agora? não. soltou, soltou"
           T_MAO(),                                      # 3 AJUSTE: mão
           A(1922, 109.4, 137.5)],                       # 4 "esse osso saiu" + ajusta o tornozelo + "não tem a ver com o computador"
    textos=[G("DOR NA MÃO É DO COMPUTADOR?", 3.4),
            H("Tem mais a ver com\na **pisada**", 1, 4.0, 6.0, y=1300),
            H("**Parou de doer** a mão", 5, 12.5, 5.0)])

R["19-martelo-e-quase-dormiu"] = dict(
    cenas=[C(1919, 0.4, 10.5, zoom=1),                  # 0 gancho: "você dando martelada e ele dormindo"
           A(1914, 87.2, 108.5),                         # 1 quiropraxia + sintai com o martelo
           C(1919, 38.0, 60.35),                         # 2 MARTELO no peito
           A(1919, 60.35, 77.4, cobre=[COB(1920, 539.0, 2.3, 0.0)]),  # 3 vai encaixando (câmera gira 60.4-62.4 no bruto: coberta com martelo nas costas)
           M_LOMBAR(),                                   # 4 MARTELO na lombar
           M_COSTAS2(),                                  # 5 MARTELO nas costas
           A(1919, 10.3, 21.0)])                         # 6 relaxou, quase dormindo
R["19-martelo-e-quase-dormiu"]["textos"] = [
            G("MARTELADA... E ELE QUASE DORMIU", 3.4),
            H("Osso no lugar com\n**vibração do martelo**", 1, 4.0, 6.0, y=1300),
            H("O osso vai **encaixando**\ne a musculatura solta", 3, 6.0, 6.0, y=1300)]

R["20-tratamento-preventivo"] = dict(
    cenas=[C(1922, 481.2, 488.2, zoom=1),               # 0 gancho: "parece que tirou 10 quilos"
           A(1908, 128.6, 178.8, cobre=[COB(1922, 322.0, 6.0, 10.0), COB(1920, 95.0, 5.5, 30.0)]),  # 1 corretivo → preventivo
           T_SENTADO(),                                  # 2 AJUSTE (estalo)
           A(1908, 179.4, 222.8, cobre=[COB(1920, 538.0, 6.0, 12.0), COB(1920, 484.5, 6.0, 28.0)]),     # 3 30, 60, 90 dias, 6 em 6 meses
           A(1908, 222.8, 236.0, cobre=[COB(1922, 377.5, 6.0, 4.0)])],   # 4 prevenção
    textos=[G("PAROU DE DOER. E AGORA?"),
            H("Primeiro o **corretivo**...\ndepois o **preventivo**", 1, 5.0, 6.0, y=1300),
            H("Revisão em 30, 60, 90 dias...\naté **6 em 6 meses**", 3, 2.0, 6.0, y=1300)])

for nome, r in R.items():
    r = dict(nome=nome, lut="bruto", **r)
    with open(os.path.join(AQUI, nome + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
print(len(R), "roteiros")
