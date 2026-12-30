# Processo de vídeo (definido pelo operador em 19/12/2026)
Vale para **todo** pedido de criar, editar ou revisar vídeo neste workspace, sem precisar de barra ou nome de skill. Direção: OpenMontage. Siga as etapas na ordem e **leia a skill da etapa antes de usá-la**.

| # | Etapa | Skill | Entra quando | Como rodar aqui |
|---|---|---|---|---|
| 1 | Direção | `openmontage` | sempre | `AGENT_GUIDE.md` em `~/ferramentas-video/repositorios/OpenMontageInc__OpenMontage/`; escolher o pipeline em `pipeline_defs/`; as pausas de aprovação são as dele |
| 2 | Referência | `reverse-any-video` | há vídeo de referência | extrair ritmo, estrutura, texto, motion e som; não reutilizar imagem, voz ou música da referência |
| 3 | Gancho e formato | `short-form-video` | sempre | abertura, ordem, retenção, área segura |
| 4 | Textos e chamadas | `copywriting` | há texto na tela, narração ou CTA novo | legenda de fala continua fiel ao que foi dito |
| 5 | Transcrição | Whisper (faster-whisper local) | há fala | Python `~/ferramentas-video/whisperx/Scripts/python.exe`, modelo `mobiuslabsgmbh/faster-whisper-large-v3-turbo`, `int8`, com tempo por palavra; passar o áudio como array numpy (wav 16 kHz), porque abrir o arquivo direto falha |
| 6 | Corte e exportação | `ffmpeg-skill` | sempre | corte da fala e tratamento dos arquivos aqui; a exportação final usa a mesma skill no fechamento |
| 7 | Montagem | `hyperframes` + `hyperframes-cli` | sempre | motor já escolhido pelo operador: não perguntar Remotion × HyperFrames; registrar `render_runtime: hyperframes` |
| 8 | Legenda, títulos, motion e transições | `hyperframes-registry` | sempre que houver esses elementos | procurar bloco pronto antes de criar à mão |
| 9 | B-roll | `motion-broll` | a fala pede apoio visual | |
| 10 | Recorte de pessoa | `object-separation` | há troca de fundo ou texto atrás da pessoa | SAM 2 neste PC: ~20 s por quadro; avisar o tempo antes de rodar trecho longo |
| 11 | Narração | `elevenlabs:text-to-speech` | o vídeo precisa de voz que não foi gravada | usa os créditos da conta da pessoa: conferir saldo e pedir o ok antes; não repetir geração; não comprar crédito nem mudar de plano |
| 12 | Música, efeitos e imagens | música: Mixkit; efeitos: `openverse-sfx`; imagens: Openverse | sempre que houver som ou imagem de apoio | música: faixa pronta de `biblioteca/musica/mixkit/` ou nova do site, escolhida pelo clima do vídeo; efeitos: primeiro a biblioteca local `biblioteca/sfx/` (950 sons CC0); imagens: `https://api.openverse.org/v1/images/` com `license=cc0,pdm`. Tudo gratuito |
| 13 | Ritmo com a música | `beat-sync-editing` | há música | |
| 14 | Análise do áudio | `earshot` | sempre, no vídeo final | volume, pico e sincronia; e transcrever de novo o áudio final (etapa 5) para pegar fala duplicada, cortada ou fora de ordem |
| 15 | Medidas por plataforma | `video-delivery-specs` | sempre | conferir o arquivo final contra a plataforma do pedido |

## Como as etapas se encaixam
- **Skills criadas por nós** (`gyo-ecommerce`, `gyo-falado`, `gyo-narrativa`, de cliente ou de estilo) não fazem parte das etapas. Se uma parecer útil, perguntar antes de usar; sem um "sim" para aquele vídeo, seguir só este processo. Regra completa no `CLAUDE.md`.
- **Com o "sim" para a `gyo-narrativa`,** o roteiro dela ocupa as etapas 3 e 4, e o resto segue igual. Ela serve para antes de gravar; escolher e ordenar trechos já gravados continua neste processo.
- **A ordem é essa.** Etapa que o vídeo não precisa é pulada. Se uma etapa depende de algo de outra mais à frente, só esse dado é adiantado: a transcrição pode sair antes do gancho quando o gancho vem da fala gravada; a narração sai antes da montagem quando é ela que dá o tempo; formato e resolução são definidos antes de montar.
- **Paradas:** só as do OpenMontage, mais a pergunta sobre usar uma skill nossa, feita junto com a primeira delas quando der. As perguntas e aprovações próprias das outras skills entram junto nelas, sem criar paradas extras.
- **Revisão de vídeo pronto:** refazer só as etapas afetadas pelo pedido, e sempre 14 e 15.
- **Skill falhou, não serve ou está sem crédito:** trocar sozinho pela próxima da tabela abaixo, sem parar, e contar no relatório.
- **Pedido do operador naquele vídeo vence o processo.** Estilo aprovado entra quando ele pedir.
- **Arquivos:** trabalho em `processamento/`; entrega por `entregar.py`, que substitui a última versão do mesmo vídeo.
- **Relatório:** caminho do vídeo, o que foi feito, skills usadas e o que não foi conferido.

## Troca automática (operador, 19/12/2026)
**Não pare por falta de crédito, login ou ferramenta: passe para a próxima opção da linha.** Na ElevenLabs, confira o saldo antes (`account_get_usage`). Depois de uma recusa por crédito, não insista na mesma opção naquele vídeo.

| Função | 1ª | 2ª | 3ª | Última |
|---|---|---|---|---|
| Direção | `openmontage` | `motion-video-director` | | |
| Referência | `reverse-any-video` | `rea-video` | | |
| Gancho e formato | `short-form-video` | `social` | | |
| Textos | `copywriting` | `social` | | |
| Transcrição | Whisper large-v3-turbo local | Whisper `small` local | ElevenLabs Scribe (envia áudio para fora: perguntar) | |
| Corte e exportação | `ffmpeg-skill` | `ffmpeg-usage` | | |
| Montagem | `hyperframes` | Remotion (`remotion-best-practices`) | FFmpeg puro | |
| Legenda, motion, transições | `hyperframes-registry` | `caption-animation` (legenda), `kinetic-typography` (títulos), `beat-sync-editing` (transições) | HTML próprio no HyperFrames | |
| B-roll em motion | `motion-broll` | `talking-head-b-roll` | | |
| **B-roll de vídeo** | `biblioteca/broll/` (66 clipes Mixkit já baixados) | Mixkit e Coverr, gratuitos | `motion-broll` | vídeo por IA na ElevenLabs (gasta muito crédito: perguntar) |
| Recorte de pessoa | `object-separation` | RVM local (bem mais rápido aqui) | `npx hyperframes remove-background` | |
| Narração | `elevenlabs:text-to-speech` | voz local Kokoro (precisa instalar) | | parar e avisar |
| **Música** | faixa do Mixkit (12 já baixadas em `biblioteca/musica/mixkit/`, ou nova do site) | Openverse, só CC0 (`openverse-sfx`) | música da ElevenLabs, se sobrar crédito depois da narração | |
| **Efeitos** | `biblioteca/sfx/` (local, CC0) | `openverse-sfx` | `earshot` | efeitos da ElevenLabs |
| **Imagem** | Openverse (CC0 e domínio público) | Wikimedia e Cleveland Museum of Art, com licença comercial | quadro do material do cliente | arte feita em HTML |
| Ritmo com a música | `beat-sync-editing` | `sound-effects` (grade de batida) | | |
| Análise do áudio | `earshot` | FFmpeg (volume e pico) + transcrição do áudio final | | |
| Medidas por plataforma | `video-delivery-specs` | `check.py` da `ffmpeg-skill` | | |

**Na troca:**
- Banco gratuito mostra cena genérica: nunca apresentar como se fosse o imóvel, a obra, o cliente ou o resultado real.
- Não trocar a voz no meio de um vídeo: se o crédito não cobre o texto inteiro, fazer tudo na 2ª opção.
- Licença: preferir CC0 ou Mixkit (redes e anúncio online; a música Mixkit não vale para TV e rádio). CC BY só com o crédito no texto do post. Nunca NC ou ND.
- Gratuito que exige criar conta, instalar programa, comprar crédito ou enviar material do cliente para fora: aí sim perguntar.
- No Openverse, não usar User-Agent de navegador (devolve 403). Se uma skill do HyperFrames mandar buscar mídia pela `media-use`, usar a etapa 12 daqui.

## Aprendizados que valem para todo vídeo (29/12/2026)
- **Voz de quem filma nunca entra**, nem uma palavra solta no fim.
- **Legenda sai do áudio já cortado**, e a transcrição do vídeo final confirma.
- **Motion explica a frase**, na palavra em que ela é dita. Em 3D quando pedirem.
- **Antes de entregar, ampliar** bordas de recorte, mãos e pontas dos objetos que se mexem.
- **Correção pequena:** comparar com a versão anterior e confirmar que só mudou o pedido.
