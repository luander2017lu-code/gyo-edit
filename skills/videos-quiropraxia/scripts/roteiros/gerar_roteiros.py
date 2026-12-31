# -*- coding: utf-8 -*-
"""Roteiros do lote (JSON para o montar.py). Modelo aprovado em 04/12/2026 — exemplo completo e real:
~/.claude/skills/videos-quiropraxia/references/exemplo-lote1-gerar_roteiros.py (20 vídeos).

Tempos em segundos DO BRUTO. O bruto é o nome do arquivo sem extensão ("IMG_1919") ou só o número (1919 -> IMG_1919).
  C(bruto, a, b)   trecho como está (gancho, ação, ajuste)
  A(bruto, a, b)   trecho de FALA: corta só silêncios > 0,65 s, nunca no meio da palavra/frase
  COB(bruto, a, dur, ini)  cena de ajuste POR CIMA da fala (dentro de uma cena A), começando `ini` s depois do
                   início da cena; o som do ajuste entra a 35% por baixo da fala
  G(texto)         faixa do gancho (CAIXA ALTA, turquesa #08B3BC), 1ª cena
  H(texto, cena, ini, dur, y)  texto de história; **palavra** = destaque; y = preferência (o montador desvia de rosto e ação)
  FIM("Continua na **parte 2**...")  só em série; nada de "Me segue", @ ou emoji
Ordem de cada vídeo: gancho (flash-forward do melhor momento) -> problema -> AJUSTES (martelo, estalo, mãos)
-> fala do alívio/resultado. 60–150 s. Ajustes da biblioteca abaixo: conferidos quadro a quadro com brutos/tiras.py."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))

def _b(x): return "IMG_%d" % x if isinstance(x, int) else x
def C(clip, a, b, **kw):
    d = {"clip": _b(clip), "in": a, "out": b}
    d.update(kw); return d
def A(clip, a, b, **kw): return C(clip, a, b, auto=1, **kw)
def COB(clip, a, dur, ini, vol=0.35): return {"clip": _b(clip), "in": a, "dur": dur, "ini": ini, "vol": vol}
def G(txt, dur=3.2, cena=0, ini=0.08, y=820): return {"tipo": "gancho", "texto": txt, "cena": cena, "ini": ini, "dur": dur, "y": y}
def H(txt, cena, ini=0.3, dur=4.5, y=1000, **kw):
    d = {"tipo": "historia", "texto": txt, "cena": cena, "ini": ini, "dur": dur, "y": y}; d.update(kw); return d
def FIM(txt, dur=6.0, y=1000): return {"tipo": "continua", "texto": txt, "do_fim": dur, "y": y}

# ---------------------------------------------------------------- AJUSTES deste lote (conferidos nas tiras)
# M_* = martelo, T_* = ajuste com as mãos / estalo. Ex.:
# M_COSTAS = lambda: C("IMG_2001", 537.4, 546.0)   # martelo nas costas

R = {}
# R["01-nome-do-video"] = dict(
#     cenas=[C("IMG_2001", 10.0, 16.5, zoom=1),                 # 0 gancho: melhor reação/resultado
#            A("IMG_2002", 30.0, 52.0, cobre=[COB("IMG_2003", 100.0, 5.5, 8.0)]),  # 1 problema (fala) com ajuste por cima
#            M_COSTAS(),                                         # 2 AJUSTE
#            A("IMG_2004", 60.0, 72.0)],                         # 3 alívio / resultado
#     textos=[G("GANCHO CURTO EM CAIXA ALTA"),
#             H("Frase curta com\n**destaque**", 1, 2.0, 5.0, y=1300)])

for nome, r in R.items():
    r = dict(nome=nome, lut="bruto", **r)
    with open(os.path.join(AQUI, nome + ".json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
print(len(R), "roteiros")
