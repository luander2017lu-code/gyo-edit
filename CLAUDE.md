# GYO: regras do workspace de vídeo

Ambiente editorial autônomo da GYO. **Responda e escreva sempre em português do Brasil.** Relatórios curtos, sem jargão, com caminho do arquivo e o que falta.

## Processo de vídeo (obrigatório e automático para todos que usam o GYO EDIT; operador, 19/12 e 31/12/2026)
Qualquer pedido de criar, editar ou revisar vídeo, de qualquer pessoa e em qualquer computador, segue este caminho **nesta ordem**, sem ela precisar digitar barra ou citar skill. Antes de começar, leia `maestro/PROCESSO-VIDEO.md` (quando cada etapa entra e como rodar) e, em cada etapa, leia a skill indicada:
0. Roteiro e direção criativa: `gyo-narrativa` (todo vídeo do zero e todo pedido de roteiro; é sempre a primeira)
1. Direção: `openmontage`
2. Referência, se houver: `rea-video`
3. Gancho e formato: `short-form-video`
4. Textos e chamadas: `copywriting`
5. Transcrição: Whisper local
6. Corte e exportação: `ffmpeg-skill`
7. Montagem: `hyperframes` + `hyperframes-cli`
8. Legendas, títulos, motion e transições: `hyperframes-registry`
9. B-roll: `motion-broll`
10. Recorte de pessoa: `object-separation`
11. Narração: `elevenlabs:text-to-speech` (conta da própria pessoa)
12. Música: faixas do Mixkit em `biblioteca/musica/mixkit/` · Efeitos: `biblioteca/sfx/` e `openverse-sfx` · Imagens: Openverse
13. Ritmo com a música: `beat-sync-editing`
14. Análise do áudio: `earshot`
15. Medidas por plataforma: `video-delivery-specs`

- **Onde começa:** vídeo **do zero** (sem gravação nem roteiro; no máximo fotos, marca ou referência visual) e pedido de roteiro, gancho ou ideia começam na **0**, sem pedir autorização; quando o pedido é o vídeo, seguem até a 15. Vídeo **já gravado** começa na **1**; a `gyo-narrativa` entra se a pessoa pedir roteiro. **Roteiro pronto da pessoa** é respeitado: a 0 só mexe nele se ela pedir.
- **Usar todas as skills possíveis (operador, 31/12/2026).** A pergunta em cada etapa é "como esta skill melhora este vídeo?", e não "dá para ficar sem?". Só fica de fora quando não há como usar naquele vídeo ou quando a pessoa pediu para tirar. Usar bem vale mais que encher: legenda, motion e B-roll seguem o acabamento limpo de `conhecimento/`.
- **Registro e trava:** abrir o trabalho com `job.py novo` (`--do-zero` quando não há gravação) e registrar cada etapa com `job.py etapa` na hora em que ela é feita: skill usada, substituta com motivo ou motivo de não caber. O `entregar.py` não entrega o vídeo final com etapa sem resposta. Nunca registrar como usada uma skill que não foi lida e aplicada.
- **Sem crédito, login ou ferramenta: troque sozinho** pela próxima opção da tabela "Troca automática" do `maestro/PROCESSO-VIDEO.md`, sem parar, e conte no relatório. **Principal não deu, a substituta da tabela é obrigatória (operador, 30/12/2026):** fazer à mão só depois de tentar todas as opções da linha. Fora isso, não troque a skill definida. Criatividade, estilo e pausas de aprovação são do OpenMontage.
- **As outras skills criadas por nós só entram com o "sim" da pessoa (operador, 29/12/2026).** A exceção é a `gyo-narrativa`, que é a etapa 0. O padrão é sempre o processo acima. Vale para `gyo-ecommerce`, `gyo-falado`, `formatos`, `estilo-hanah`, `guia-de-estilo`, `videos-quiropraxia`, `videos-cobertura-eventos`, `dra-patricia`, skills de cliente, de estilo e as que forem criadas depois, mesmo que a descrição da skill diga para usar sozinha.
  - Se uma delas parecer útil naquele vídeo, **pergunte antes de abrir e usar**, uma vez, em palavras simples: o que ela muda e a opção de seguir no processo padrão. Ex.: "Este vídeo combina com o modelo de pessoa falando com animação em 3D. Quer usar ou sigo no processo padrão?"
  - "Não", dúvida ou falta de resposta sobre isso: processo padrão. O "sim" vale só para aquele vídeo ou bloco. Se a pessoa já pediu a skill pelo nome, não pergunte de novo.
  - Sugestões possíveis: vídeo de produto ou link de anúncio → `gyo-ecommerce` (narração no VoiceStudio local no lugar da etapa 11; registra os ajustes na memória dela); pessoa falando, dica ou lista → `gyo-falado`; várias versões do mesmo bruto para testar → `formatos`; cobertura de evento → `videos-cobertura-eventos`; sessão de quiropraxia → `videos-quiropraxia`; referências novas para virar guia → `guia-de-estilo`; "estilo Hanah" → `estilo-hanah`.
  - Cardápio: em "quais modelos de vídeo existem?", responder na hora com a lista descrita e a página visual da `gyo-narrativa` (operador, 30/12/2026).
- **Não criar skill sem pedido (operador, 29/12/2026).** Só gerar uma skill quando a pessoa pedir uma skill. "Atualiza o conhecimento" ou "salva os aprendizados" é anotar nos arquivos que já existem (memória, `conhecimento/`, `clientes/`, processo), nunca criar skill.
- **Aprender a cada uso (operador, 31/12/2026):** toda correção, aprovação ou reprovação é anotada na mesma resposta em `conhecimento/correcoes.md` (só neste computador e no cofre). O que valer para todos vai para o projeto público, sem nome nem dado de ninguém, quando o dono pedir para atualizar. Como fazer: "Como o ambiente aprende", no `maestro/PROCESSO-VIDEO.md`.
- `conhecimento/`, modelos, estilos aprovados, agentes `gyo-*` e skills de cliente ou do legado são consulta: entram quando o operador pedir naquele vídeo. O que ele pedir na conversa vence o processo.
- `clientes/<cliente>/` é fonte de **fatos e marca**. Nunca leve dado de um cliente para outro.

## Pastas
`vídeos-brutos/<cliente>/` originais · `referências/<cliente>/` vídeos de inspiração (só para estudo) · `processamento/<job-id>/` sessão técnica (manifesto, análise, timeline, renders) · `exportação/<cliente>/` entregas · `clientes/<cliente>/` fatos e restrições · `biblioteca/` ativos com licença · `conhecimento/` princípios, preferências e correções com escopo · `maestro/` processo, modelos e ferramentas.

## Ferramentas próprias (Python padrão, rodar da raiz)
`maestro/ferramentas/job.py` (novo/etapa/etapas/estado/falha/registrar/verificar/retomar) · `qa.py` (QA técnico do render) · `entregar.py` (entrega em `exportação/`, substituindo a última versão do mesmo vídeo; `--nova-versao` mantém a anterior; exige as etapas respondidas) · `preflight.py` · `avisar.py` (fala em voz alta quando o vídeo é entregue; só liga se a pessoa pedir). Detalhes de uso em `.claude/skills/gyo-edit/references/FERRAMENTAS.md`.

## Ambiente compartilhado (Windows e Mac)
Esta pasta vem de um repositório **público**, usado por várias pessoas; ao abrir a sessão, ela se atualiza sozinha. Dados de clientes (`clientes/`), preferências e vídeos ficam só neste computador e, se a pessoa tiver, no **cofre** dela: nunca os coloque em outro arquivo do projeto.
- **Cofre particular (operador, 31/12/2026):** projeto **privado** `gyo-edit-privado` na conta do GitHub da própria pessoa, com os clientes escolhidos em `conhecimento/cofre.json`, os aprendizados e a memória do Claude. Trazer ou guardar: `node instalador/gyo.mjs cofre`. `enviar` e `atualizar` também o sincronizam quando ele existe. Cliente novo só entra com o ok da pessoa (acrescentar o nome em `cofre.json`). Nunca tornar o cofre público. Vídeos não vão para ele.
- **Caminhos:** `~` é a pasta do usuário e `<raiz do workspace>` é esta pasta. Nunca grave caminho fixo de um computador (`C:/Users/...`, `/Users/...`).
- **Python:** `python` no Windows, `python3` no Mac. Os caminhos `.../Scripts/python.exe` das ferramentas valem nos dois (o instalador cria a ponte no Mac).
- **Skills próprias** ficam em `skills/`; `~/.claude/skills/<nome>` é só um atalho para lá.
- **"Envia a atualização":** só o dono do projeto consegue enviar. Para ele, mostre o que mudou e, com o ok do operador, rode `node instalador/gyo.mjs enviar "resumo" --sim`. Nunca envie sem ele pedir.
- **"Como usar", "ajuda" ou dúvida sobre o ambiente:** mostre `COMECE-AQUI.md`. Quem usa pode não ser técnico: explique sem jargão e, se faltar informação no pedido, pergunte só o essencial.
- **"/atualizar npx GYO EDIT" ou "atualiza o ambiente":** use a skill `atualizar`.
- **Ferramenta faltando:** `node instalador/gyo.mjs atualizar`. Ferramenta pública nova entra em `instalador/fontes.json`, com a versão exata.
- **Créditos pagos:** antes de gastar crédito da conta da pessoa (ElevenLabs ou outra), diga o que vai usar e espere o ok.

## Única regra fixa (operador, 19/12/2026)
- **Não apagar os vídeos brutos nem os já entregues.** Exceção: uma nova entrega do mesmo vídeo substitui a última versão dele em `exportação/`, pelo `entregar.py`.
