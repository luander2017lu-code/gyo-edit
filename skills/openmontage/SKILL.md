---
name: openmontage
description: "OpenMontage: diretor padrão de todo vídeo do usuário (decisão de 19/12/2026). Use para criar, editar, montar, cortar ou revisar qualquer vídeo; conduz o pipeline e aciona a skill definida para cada função."
---

# OpenMontage (diretor de todo vídeo)
Fica em `~/ferramentas-video/repositorios/OpenMontageInc__OpenMontage/`. Projeto inteiro, com 92 skills próprias em `.agents/skills/` e ferramentas em `tools/`. Python: `.venv/Scripts/python.exe` dessa pasta.

## Como usar em cada vídeo
1. Leia o `AGENT_GUIDE.md` dela (na primeira vez da conversa) e o processo do workspace: `<raiz do workspace>/maestro/PROCESSO-VIDEO.md`.
2. **Planejar:** `skills/meta/creative-intake.md`, `taste-direction.md`. Referência nova: `video-reference-analyst.md`. Motion: `animation-runtime-selector.md`.
3. **Ferramentas:** `tools/analysis` (análise de vídeo, detecção de cena, transcrição, energia de áudio, QA visual), `tools/audio`, `tools/subtitle`, `tools/enhancement`. Lista: `registry.discover()` e `registry.provider_menu()`. Antes de usar uma ferramenta com skill de apoio, leia a skill dela em `.agents/skills/`.
4. **Conferir:** `skills/meta/reviewer.md` antes de entregar.
5. Diga no relatório o que veio dela.

## Quem manda
Pedido do usuário na conversa > processo do workspace (`PROCESSO-VIDEO.md`) > OpenMontage. O "Rule Zero" (tudo pelo pipeline) e as pausas de aprovação **valem**. O motor de montagem já está escolhido: HyperFrames. Estilos aprovados e skills de cliente entram quando o usuário pedir.

## Limites
Sem chave paga ou crédito, use a "Troca automática" do `PROCESSO-VIDEO.md`: já está autorizada pelo usuário, sem parar para perguntar. Nunca crie conta nem compre crédito sem o usuário autorizar. Licença AGPL: não redistribua o código modificado sem conferir. No workspace `GYO EDIT`, o vídeo final vai para `exportação/<cliente>/` pelo `entregar.py`. Português do Brasil.
