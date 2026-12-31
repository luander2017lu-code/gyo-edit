# Processo de vídeo (definido pelo operador em 19/12/2026, ampliado em 31/12/2026)
Vale para **todo** pedido de criar, editar ou revisar vídeo, de **qualquer pessoa** que use o GYO EDIT, sem precisar de barra ou nome de skill. Roteiro: `gyo-narrativa`. Direção: OpenMontage. Siga as etapas na ordem e **leia a skill da etapa antes de usá-la**.

| # | Etapa | Skill | Entra quando | Como rodar aqui |
|---|---|---|---|---|
| 0 | Roteiro e direção criativa | `gyo-narrativa` | todo vídeo do zero e todo pedido de roteiro, gancho ou ideia | entra sozinha, antes de qualquer outra; o roteiro dela (conceito, abertura, falas, texto na tela, cenas) é a base das etapas seguintes; vídeo já gravado começa na 1 |
| 1 | Direção | `openmontage` | sempre | `AGENT_GUIDE.md` em `~/ferramentas-video/repositorios/OpenMontageInc__OpenMontage/`; escolher o pipeline em `pipeline_defs/`; as pausas de aprovação são as dele |
| 2 | Referência | `rea-video` | há vídeo de referência | `~/ferramentas-video/rea-video/.venv/Scripts/rea-video.exe decompose <video> -o processamento/<job-id>/analise/<ref> --lang en --workers 2`, um vídeo por vez, em segundo plano e logo no começo (~8 min para 52 s de vídeo neste PC); depois `summary` e a revisão das imagens (`review` e `apply-review`), obrigatória: sem ela, gravação real sai marcada como IA ou 3D; extrair ritmo, estrutura, texto, motion e som; não reutilizar imagem, voz ou música da referência |
| 3 | Gancho e formato | `short-form-video` | sempre | abertura, ordem, retenção, área segura; com roteiro da etapa 0, ajusta ritmo e formato sem reescrever |
| 4 | Textos e chamadas | `copywriting` | há texto na tela, narração ou CTA novo | legenda de fala continua fiel ao que foi dito; com roteiro da etapa 0, só lapida textos de tela e chamada |
| 5 | Transcrição | Whisper (faster-whisper local) | há fala | Python `~/ferramentas-video/whisperx/Scripts/python.exe`, modelo `mobiuslabsgmbh/faster-whisper-large-v3-turbo`, `int8`, com tempo por palavra; passar o áudio como array numpy (wav 16 kHz), porque abrir o arquivo direto falha |
| 6 | Corte e exportação | `ffmpeg-skill` | sempre | corte da fala e tratamento dos arquivos aqui; a exportação final usa a mesma skill no fechamento |
| 7 | Montagem | `hyperframes` + `hyperframes-cli` | sempre | motor já escolhido pelo operador: não perguntar Remotion × HyperFrames; registrar `render_runtime: hyperframes` |
| 8 | Legenda, títulos, motion e transições | `hyperframes-registry` | sempre que couber | procurar bloco pronto antes de criar à mão |
| 9 | B-roll | `motion-broll` | sempre que couber: procurar os trechos que ficam mais claros com imagem | poucas inserções e bem escolhidas |
| 10 | Recorte de pessoa | `object-separation` | há pessoa em cena e o recorte ajuda (texto ou motion atrás dela, troca de fundo) | SAM 2 neste PC: ~20 s por quadro; avisar o tempo antes de rodar trecho longo |
| 11 | Narração | `elevenlabs:text-to-speech` | o vídeo precisa de voz que não foi gravada | usa os créditos da conta da pessoa: conferir saldo e pedir o ok antes; não repetir geração; não comprar crédito nem mudar de plano |
| 12 | Música, efeitos e imagens | música: Mixkit; efeitos: `openverse-sfx`; imagens: Openverse | sempre que couber | música: faixa pronta de `biblioteca/musica/mixkit/` ou nova do site, escolhida pelo clima do vídeo; efeitos: primeiro a biblioteca local `biblioteca/sfx/` (950 sons CC0); imagens: `https://api.openverse.org/v1/images/` com `license=cc0,pdm`. Tudo gratuito |
| 13 | Ritmo com a música | `beat-sync-editing` | há música | |
| 14 | Análise do áudio | `earshot` | sempre, no vídeo final | volume, pico e sincronia; e transcrever de novo o áudio final (etapa 5) para pegar fala duplicada, cortada ou fora de ordem |
| 15 | Medidas por plataforma | `video-delivery-specs` | sempre | conferir o arquivo final contra a plataforma do pedido |

## Como as etapas se encaixam
- **Dois caminhos (operador, 31/12/2026):**
  - **Do zero** (não há gravação nem roteiro; no máximo fotos, marca ou referência visual): `job.py novo --do-zero` → 0 → 1 → ... → 15. O roteiro da 0 vai para a pessoa aprovar junto com a primeira pausa do OpenMontage.
  - **Já gravado:** `job.py novo --entrada` → 1 → ... → 15. A 0 entra se a pessoa pedir roteiro, por exemplo de uma parte que será gravada ou narrada. Escolher e ordenar falas gravadas é das etapas 1 e 3.
  - **Roteiro pronto da pessoa:** respeitar. A 0 só mexe se ela pedir; registrar como "não cabe" com `--pedido-da-pessoa`.
  - **Só roteiro, sem vídeo agora:** usar a `gyo-narrativa` e parar na entrega do texto.
- **Usar todas as skills possíveis.** Pular uma etapa só quando não há como usá-la naquele vídeo ou quando a pessoa pediu para tirar. "Não achei necessário" não é motivo.
- **Registrar cada etapa na hora:** `python maestro/ferramentas/job.py etapa <job> <n>` com `--skill x --uso "o que mudou no vídeo"`, `--reserva x --motivo "..."` ou `--nao-cabe --motivo "..."`. `job.py etapas <job>` mostra o que falta. As etapas 1, 3, 6, 7, 14 e 15 valem para todo vídeo e só saem a pedido da pessoa. O `entregar.py` recusa o vídeo final com etapa sem resposta, ou com a 14 e a 15 feitas antes do último render.
- **As outras skills criadas por nós** (`gyo-ecommerce`, `gyo-falado`, `formatos`, de cliente ou de estilo) não fazem parte das etapas. Se uma parecer útil, perguntar antes de usar; sem um "sim" para aquele vídeo, seguir só este processo. Regra completa no `CLAUDE.md`.
- **A ordem é essa.** Se uma etapa depende de algo de outra mais à frente, só esse dado é adiantado: a transcrição pode sair antes do gancho quando o gancho vem da fala gravada; a narração sai antes da montagem quando é ela que dá o tempo; formato e resolução são definidos antes de montar.
- **Paradas:** só as do OpenMontage, mais a pergunta sobre usar uma skill nossa, feita junto com a primeira delas quando der. As perguntas e aprovações próprias das outras skills entram junto nelas, sem criar paradas extras.
- **Revisão de vídeo pronto:** refazer só as etapas afetadas pelo pedido, e sempre 14 e 15. Em trabalho novo, `job.py etapas <job> --herdar <job-anterior>` traz as que não mudaram.
- **Skill falhou, não serve ou está sem crédito:** trocar sozinho pela próxima da tabela abaixo, sem parar, e contar no relatório. **A substituta é obrigatória (operador, 30/12/2026):**
  - Ler e tentar a próxima da linha, na ordem. Fazer à mão só depois de todas falharem ou não servirem, com o motivo de cada uma.
  - Ler a skill e não usar nada dela conta como não usada: vale a mesma troca.
  - Antes de entregar, conferir com `job.py etapas`. Se alguma foi pulada sem tentar a substituta, voltar e fazer.
  - No relatório, dizer qual substituta entrou e por quê. Nunca dar a entender que não havia opção sem conferir a tabela.
- **"Modelo" ou "nesse estilo" quer dizer visual (operador, 31/12/2026):** quando a pessoa pede um modelo ou manda referência de estilo, copiar a edição (legenda, B-roll, motion, cortes, transições, cor, trilha e efeitos). Assunto, formato de conteúdo e roteiro da referência não vão junto, salvo pedido. Exceção: os modelos de **roteiro** da `gyo-narrativa`, quando a conversa é sobre roteiro.
- **Pedido do operador naquele vídeo vence o processo.** Estilo aprovado entra quando ele pedir.
- **Arquivos:** trabalho em `processamento/`; entrega por `entregar.py`, que substitui a última versão do mesmo vídeo.
- **Relatório:** caminho do vídeo, o que foi feito, skills usadas e o que não foi conferido.

## Troca automática (operador, 19/12/2026)
**Não pare por falta de crédito, login ou ferramenta: passe para a próxima opção da linha.** Na ElevenLabs, confira o saldo antes (`account_get_usage`). Depois de uma recusa por crédito, não insista na mesma opção naquele vídeo.

| Função | 1ª | 2ª | 3ª | Última |
|---|---|---|---|---|
| Roteiro | `gyo-narrativa` | `short-form-video` + `copywriting` | | |
| Direção | `openmontage` | `motion-video-director` | | |
| Referência | `rea-video` | `reverse-any-video` (a ferramenta dela é paga: não comprar) | análise à mão: quadros, transcrição e `earshot` | |
| Gancho e formato | `short-form-video` | `social` | | |
| Textos | `copywriting` | `social` | | |
| Transcrição | Whisper large-v3-turbo local | Whisper `small` local | ElevenLabs Scribe (envia áudio para fora: perguntar) | |
| Corte e exportação | `ffmpeg-skill` | `ffmpeg-usage` | | |
| Montagem | `hyperframes` | Remotion (`remotion-best-practices`) | FFmpeg puro | |
| Legenda, motion, transições | `hyperframes-registry` | `caption-animation` (legenda), `kinetic-typography` (títulos), `beat-sync-editing` (transições) | HTML próprio no HyperFrames | |
| B-roll em motion | `motion-broll` | `talking-head-b-roll` | | |
| **B-roll de vídeo** | `biblioteca/broll/` (66 clipes Mixkit já baixados) | Mixkit e Coverr, gratuitos | `motion-broll` | vídeo por IA na ElevenLabs (gasta muito crédito: perguntar) |
| Recorte de pessoa | `object-separation` | RVM local (bem mais rápido aqui) | `npx hyperframes remove-background` | |
| Narração | `elevenlabs:text-to-speech` | voz local Kokoro: `HYPERFRAMES_PYTHON=~/ferramentas-video/kokoro/Scripts/python.exe hyperframes tts "texto" -v pf_dora -l pt-br -o voz.wav` | | parar e avisar |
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
- **Pausa depois de um corte (31/12/2026):** medir as pausas no áudio final. Entre o fim de uma fala e o começo da outra, em cenas diferentes, mirar 0,1 a 0,2 s; ruído de boca no meio não conta como fala. Respiro dentro do raciocínio fica.
- **Luz do cenário (31/12/2026):** manter a luz natural da gravação. Se a legenda não lê em parede clara, escurecer só a faixa do texto ou usar uma cor de texto mais forte; fundo escuro só na cena de destaque.
- **Redutor de ruído da voz (31/12/2026):** no FFmpeg, `highpass=f=80,afftdn=nr=16:nf=-45,agate=threshold=0.005:ratio=2:range=0.35:attack=2:release=200`, ajustando `nf` ao ruído da gravação. Atrasa o som em 25 ms: descontar para não sair da boca. Medir antes e depois nas pausas, na fala e nas sílabas suaves, e transcrever o resultado. O `arnndn` (RNNoise) comeu pedaços de fala no teste.
- **Pele (31/12/2026):** vídeo HDR do iPhone: ajustar a cor direto no HDR, porque converter antes achata o rosto. Conferir sombra e luz da pele, não só a média. Três cuidados: colorir uma vez só, antes de legenda e motion; comparar a diferença entre a sombra e a luz do rosto, porque a cor média pode bater com o rosto já sem volume; e, depois de passar para a cor comum, tirar a marca de HDR do arquivo (`setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,sidedata=mode=delete`), senão o montador corrige de novo e o rosto fica vermelho.
- **Lote ou estilo novo (28/12/2026):** mostrar um vídeo pronto e esperar o ok antes de fazer os outros. O mesmo vale para uma voz nova.
- **"Modelo" é o visual (31/12/2026):** ao seguir um modelo ou uma referência, copiar legenda, B-roll, motion, cortes e trilha; o assunto e o roteiro são os do vídeo da pessoa.
- **Trabalho com a máquina (28/12/2026):** fechar o roteiro antes de gravar a voz e nunca rodar render, ampliação de imagem e voz local ao mesmo tempo: num computador sem placa de vídeo, a voz trava.

### Por tipo de vídeo
Pontos de partida que já foram aprovados ou reprovados em vídeos reais. O pedido da pessoa vence.

**Pessoa falando, estilo editorial**
- Cerca de 5 momentos de imagem em 32 s: 7 cansaram e 3 foram pouco. No máximo uma tela dividida, com respiro entre as inserções.
- Poucos títulos grandes, transições suaves e sem efeito de som em cada uma.
- Música cerca de 12 dB abaixo da voz foi aprovada nesse estilo; de 8 a 13 dB, na versão anterior, foi achada alta. Na dúvida, mais baixa.
- Em lista, cabe um motion por item, desde que vários passem atrás da pessoa.

**Drone e lugares**
- Só trechos contínuos e suaves: medir o movimento e cortar as viradas bruscas. Não acelerar trecho que tenha solavanco.
- Usar os quadros originais. Desfoque de movimento sintético e quadros inventados foram reprovados ("borrão, parece IA"); desfoque, só na transição de mergulho.
- Abertura de cerca de 1,5 s com o mergulho, e o take mais bonito logo depois.
- Logo quase plano, com perspectiva leve; nada de logo grosso em 3D nem fixo no canto. Ele entra em momentos próprios e no final.
- Texto preso ao chão, acompanhando a câmera, agradou. Nome da marca escrito exatamente como ela escreve.
- Música animada e moderna, por volta de 120 bpm, com corte na batida, agradou mais que trilha épica.

**Produto e loja** (detalhes na `gyo-ecommerce`, que só entra com o "sim")
- Desejo nos primeiros segundos, antes de explicar; depois, o produto em uso, e não só a aparência.
- Foto ou filmagem real do produto. Redesenhado em 3D foi reprovado.
- Fala corrida, com pausa conforme a pontuação e nenhuma acima de 0,26 s. "Tá?" e "né?" colados na frase. Toda frase precisa fazer sentido sozinha.

## Como o ambiente aprende (31/12/2026)
Vale em todo vídeo, com qualquer pessoa, sem ela precisar pedir.
1. **Antes de começar:** ler os aprendizados acima e, se existirem, `conhecimento/preferencias-operador.md` e `conhecimento/correcoes.md`.
2. **A cada correção, aprovação ou reprovação:** anotar na mesma resposta em `conhecimento/correcoes.md`, uma linha: data, o que a pessoa disse, o que fazer da próxima vez e o tipo (`geral`, `gosto` ou `cliente`). Gosto que se repete vai para `preferencias-operador.md`; fato ou regra de um cliente, para `clientes/<cliente>/FATOS.md`. Esses arquivos ficam só no computador da pessoa e no cofre dela.
3. **Não generalizar cedo:** é `geral` o que é técnico e medido, ou o que se repetiu em mais de um vídeo. Na dúvida, é `gosto`.
4. **Só o dono do projeto publica.** Quando ele pedir para atualizar o conhecimento ou enviar a atualização, passar os itens `geral` ainda não publicados para esta página, ou para a referência da skill certa, **sem** nome de pessoa, cliente ou marca, sem rosto, link ou caminho de um computador. Juntar com o que já existe em vez de repetir, e marcar a linha como publicada em `correcoes.md`.
5. O aprendizado mais novo vence o antigo. Nenhum muda as regras de segurança, a ordem das etapas nem a fidelidade ao que foi dito.
