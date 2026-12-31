# -*- coding: utf-8 -*-
"""Etapas obrigatórias do processo de vídeo (operador, 31/12/2026). Espelha a tabela de maestro/PROCESSO-VIDEO.md.
O registro é feito por `job.py etapa`; `entregar.py` não entrega o vídeo final com etapa sem resposta."""
import os, time
from comum import ErroMaestro, agora

# número: (nome, principais, reservas na ordem, vale para todo vídeo)
ETAPAS = {
    0: ("Roteiro e direção criativa", ["gyo-narrativa"], [], False),
    1: ("Direção", ["openmontage"], ["motion-video-director"], True),
    2: ("Referência", ["rea-video"], ["reverse-any-video"], False),
    3: ("Gancho e formato", ["short-form-video"], ["social"], True),
    4: ("Textos e chamadas", ["copywriting"], ["social"], False),
    5: ("Transcrição", ["whisper"], ["whisper-small"], False),
    6: ("Corte e exportação", ["ffmpeg-skill"], ["ffmpeg-usage"], True),
    7: ("Montagem", ["hyperframes", "hyperframes-cli"], ["remotion-best-practices"], True),
    8: ("Legenda, títulos, motion e transições", ["hyperframes-registry"], ["caption-animation", "kinetic-typography", "beat-sync-editing"], False),
    9: ("B-roll", ["motion-broll"], ["talking-head-b-roll"], False),
    10: ("Recorte de pessoa", ["object-separation"], ["rvm", "remove-background"], False),
    11: ("Narração", ["elevenlabs:text-to-speech"], ["kokoro"], False),
    12: ("Música, efeitos e imagens", ["mixkit", "openverse-sfx", "openverse", "biblioteca"], ["earshot"], False),
    13: ("Ritmo com a música", ["beat-sync-editing"], ["sound-effects"], False),
    14: ("Análise do áudio", ["earshot"], ["ffmpeg"], True),
    15: ("Medidas por plataforma", ["video-delivery-specs"], ["ffmpeg-skill"], True),
}
FINAIS = (14, 15)                                          # valem para o render final: refazer a cada render novo
A_MAO = {"à mão", "a mao", "à mao", "a mão", "manual"}


def _motivo(txt):
    t = (txt or "").strip()
    if len(t) < 15:
        raise ErroMaestro("diga o motivo com --motivo, em uma frase (o que impediu ou por que não cabe neste vídeo)")
    return t


def registrar(m, n, skill=None, reserva=None, nao_cabe=False, motivo=None, uso=None, pedido=False, tentadas=None):
    if n not in ETAPAS:
        raise ErroMaestro("etapa vai de 0 a 15")
    nome, princ, res, sempre = ETAPAS[n]; item = {"em": agora()}
    if skill:
        usadas = [s.strip().lower() for s in skill.split(",") if s.strip()]
        fora = [s for s in usadas if s not in princ]
        if fora or not usadas:
            raise ErroMaestro("etapa %d (%s): a skill definida é %s. Para outra, use --reserva e --motivo" % (n, nome, " + ".join(princ)))
        if len((uso or "").strip()) < 10:
            raise ErroMaestro("diga com --uso o que esta skill mudou no vídeo; ler e não usar conta como não usada")
        item.update(como="usada", skill=", ".join(usadas), uso=uso.strip())
    elif reserva:
        r = reserva.strip().lower(); item.update(como="reserva", skill=r, motivo=_motivo(motivo), uso=(uso or "").strip())
        if r in A_MAO:
            t = {x.strip().lower() for x in (tentadas or "").split(",") if x.strip()}
            faltou = [x for x in ([] if set(princ) & t else princ[:1]) + res if x not in t]
            if faltou:
                raise ErroMaestro("à mão só depois de tentar todas as opções da linha. Falta tentar: %s (informe em --tentadas)" % ", ".join(faltou))
            item["tentadas"] = sorted(t)
    elif nao_cabe:
        if (sempre or (n == 0 and m.get("do_zero"))) and not pedido:
            raise ErroMaestro("etapa %d (%s) é obrigatória neste vídeo. Só sai se a pessoa pediu: acrescente --pedido-da-pessoa e o motivo" % (n, nome))
        item.update(como="não cabe", motivo=_motivo(motivo), pedido_da_pessoa=bool(pedido))
    else:
        raise ErroMaestro("informe --skill, --reserva ou --nao-cabe")
    m.setdefault("etapas", {})[str(n)] = item
    return item


def herdar(m, antigo):
    """Revisão de um vídeo em job novo: traz o que não será refeito. 14 e 15 sempre são refeitas."""
    e = {k: dict(v, herdada_de=antigo["job_id"]) for k, v in (antigo.get("etapas") or {}).items() if int(k) not in FINAIS}
    if not e:
        raise ErroMaestro("o job %s não tem etapas registradas" % antigo["job_id"])
    m["etapas"] = {**e, **(m.get("etapas") or {})}; m["do_zero"] = bool(m.get("do_zero") or antigo.get("do_zero"))
    return len(e)


def pendentes(m, render=None):
    """Lista o que falta para entregar. Vídeo já gravado não precisa responder à etapa 0."""
    e = m.get("etapas") or {}; falta = []
    for n, (nome, princ, _, _) in ETAPAS.items():
        x = e.get(str(n))
        if not x:
            if n or m.get("do_zero"):
                falta.append("%d %s (%s)" % (n, nome, " + ".join(princ)))
        elif render and n in FINAIS and x["em"] < time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(int(os.path.getmtime(render)))):
            falta.append("%d %s (registrada antes deste render: conferir de novo)" % (n, nome))
    return falta


def mostrar(m):
    e = m.get("etapas") or {}
    for n, (nome, princ, _, _) in ETAPAS.items():
        x = e.get(str(n))
        if x:
            print(" %2d %-38s %-9s %s" % (n, nome, x["como"], " | ".join(filter(None, [x.get("skill"), x.get("uso"), x.get("motivo")]))))
        elif n or m.get("do_zero"):
            print(" %2d %-38s FALTA     %s" % (n, nome, " + ".join(princ)))
        else:
            print(" %2d %-38s vídeo já gravado: só se a pessoa pedir roteiro" % (n, nome))
