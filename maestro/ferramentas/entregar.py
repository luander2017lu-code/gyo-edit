# -*- coding: utf-8 -*-
"""Entrega: copia o render aprovado no QA para exportação/<cliente>/<nome>_vNN.ext.
  python maestro/ferramentas/entregar.py <job-id> <render> --nome <nome-base> [--previa] [--nova-versao]
Padrão (operador, 19/12/2026): SUBSTITUI a última versão do mesmo vídeo, mantendo o nome do arquivo. --nova-versao
cria v(N+1) e mantém a anterior. Só a última versão do mesmo nome é trocada, e só depois de a cópia nova ser conferida;
se a antiga não existir igual no render/ do job, ela é guardada antes em <job>/substituidas/. Regras: exige qa.json do MESMO arquivo (hash) sem bloqueios,
e as etapas do processo respondidas (job.py etapas).
--previa entrega como <nome>_PREVIA_vNN mesmo com falhas, marcado como não final."""
import argparse, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import etapas


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("job"); ap.add_argument("render"); ap.add_argument("--nome", required=True); ap.add_argument("--previa", action="store_true")
    ap.add_argument("--nova-versao", action="store_true", dest="nova")
    a = ap.parse_args(argv)
    try:
        m = manifesto(a.job); pj = pasta_job(a.job)
        nome_seguro(a.nome, "nome"); cliente = nome_seguro(m["cliente"], "cliente")
        r = os.path.abspath(a.render)
        if not os.path.isfile(r) or not dentro(r, pj):
            raise ErroMaestro("o render precisa estar dentro da pasta do job: %s" % pj)
        h = sha256(r)
        qa = None
        for cand in (os.path.join(pj, "render", os.path.basename(r) + ".qa.json"), r + ".qa.json"):
            q = ler_json(cand)
            if q and q.get("sha256") == h:
                qa = q; break
        if not a.previa:
            if not qa:
                raise ErroMaestro("sem qa.json deste arquivo exato; rode qa.py antes (ou use --previa)")
            if qa["bloqueantes"]:
                raise ErroMaestro("QA com bloqueios: %s. Corrija ou entregue como --previa" % ", ".join(qa["bloqueantes"]))
            if "etapas" in m:
                falta = etapas.pendentes(m, r)
                if falta:
                    raise ErroMaestro("etapas do processo sem resposta: %s. Faça e registre com job.py etapa (ou entregue como --previa)" % "; ".join(falta))
            else:
                print("aviso: job anterior à regra das etapas; processo não conferido", flush=True)
        dest_dir = os.path.join(EXPORT, cliente)
        os.makedirs(dest_dir, exist_ok=True)
        if tem_link(dest_dir, EXPORT) or not dentro(dest_dir, EXPORT):
            raise ErroMaestro("pasta de exportação é link/junção ou sai do workspace: %s" % dest_dir)
        ext = os.path.splitext(r)[1].lower(); base = a.nome + ("_PREVIA" if a.previa else "")
        pad = re.compile(re.escape(base) + r"_v(\d+)" + re.escape(ext) + "$", re.I)
        ult = max([int(x.group(1)) for x in map(pad.match, os.listdir(dest_dir)) if x] + [0])
        n = ult + 1; troca = None
        if ult and not a.nova:
            dest = troca = next(os.path.join(dest_dir, x) for x in os.listdir(dest_dir) if pad.match(x) and int(pad.match(x).group(1)) == ult)
            h_old = sha256(troca); rd = os.path.join(pj, "render")
            tem = os.path.isdir(rd) and any(os.path.getsize(os.path.join(rd, x)) == os.path.getsize(troca) and sha256(os.path.join(rd, x)) == h_old
                                            for x in os.listdir(rd) if x.lower().endswith(ext))
            if not tem and h_old != h:
                gd = os.path.join(pj, "substituidas"); os.makedirs(gd, exist_ok=True)
                g = os.path.join(gd, "%s_%s" % (h_old[:8], os.path.basename(troca))); shutil.copy2(troca, g)
                if sha256(g) != h_old:
                    raise ErroMaestro("não consegui guardar a versão anterior; nada foi trocado")
            tmp = dest + ".novo"
            shutil.copyfile(r, tmp)
            if sha256(tmp) != h:
                os.remove(tmp); raise ErroMaestro("cópia com hash diferente; a versão anterior foi mantida")
            os.replace(tmp, dest)
        while not troca:
            dest = os.path.join(dest_dir, "%s_v%02d%s" % (base, n, ext))
            try:
                with open(dest, "xb") as out, open(r, "rb") as src:
                    shutil.copyfileobj(src, out, 1 << 20)
                break
            except FileExistsError:
                n += 1
        if sha256(dest) != h:
            raise ErroMaestro("cópia com hash diferente: %s" % dest)
        m["saidas"].append({"em": agora(), "arquivo": dest, "sha256": h, "substituiu": bool(troca), "previa": a.previa, "qa": bool(qa), "qa_nao_verificados": (qa or {}).get("nao_verificados")})
        if not a.previa:
            m["estado"] = "entregue"; m["historico"].append({"em": agora(), "estado": "entregue", "nota": dest})
        salvar_manifesto(a.job, m)
        print("ENTREGUE:", dest, "| substituiu a versão anterior" if troca else "", "| prévia" if a.previa else "", flush=True)
        if not a.previa:
            import avisar; avisar.avisar()
        return 0
    except ErroMaestro as e:
        print("ERRO:", e, file=sys.stderr); return 2


if __name__ == "__main__":
    sys.exit(main())
