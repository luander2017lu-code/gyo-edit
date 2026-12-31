---
name: videos-cobertura-eventos
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. VIDEOS COBERTURA DE EVENTOS - edita vídeos verticais 9:16 de cobertura de evento (premiação, convenção, lançamento, festa de empresa, culto, palestra) a partir dos brutos do iPhone, no modelo aprovado em 05/12/2026 - a VOZ REAL de quem está no palco conduz o vídeo inteiro contando uma "historinha", intercalada com cenas do evento (plateia, abraços, detalhes, salão); legendas no padrão da ref 3 (frase pequena + palavra-chave GRANDE Montserrat Black que passa ATRÁS da cabeça da pessoa, recorte RVM), só falas conferidas com 2 transcritores; trilha que cresce sob a voz; SEM mexer na cor; até 1min30; entrega MP4 + MOV limpo para colorir + MOV das legendas com alfa. Também faz o "vídeo do personagem" (só uma pessoa do evento, ex. o ganhador do carro, com a família). Use quando o usuário pedir vídeo de cobertura de evento, "edita o evento", "vídeo da premiação/convenção/festa", "um vídeo só do ganhador/do palestrante", mandar brutos de um evento, ou pedir "igual ao modelo da premiação".
---

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.
>
> **Neste ambiente:** o processo é o do `maestro/PROCESSO-VIDEO.md`; daqui vêm o estilo, a montagem e as ferramentas. O trabalho fica em `processamento/estilos/`, os vídeos prontos em `entrega/` dentro dele, e a entrega final sai pelo `maestro/ferramentas/entregar.py`. Se um guia citado em `referências/` não existir neste computador, valem os números desta skill.

# VIDEOS COBERTURA DE EVENTOS

Transforma os brutos de um evento (dezenas de clipes do iPhone, curtos e longos) em vídeos verticais curtos e emocionantes, no modelo aprovado em **05/12/2026**.

**Material de referência:**
- **Primeiro evento:** premiação dos corretores de um residencial.
  - Projeto em `processamento/estilos/cobertura-eventos/`.
  - Vídeos em `processamento/estilos/cobertura-eventos/<slug>/entrega/`:
    - `evento-premiacao-corretores`, com o evento inteiro;
    - `evento-ganhador-bmw`, só com o ganhador do carro (o usuário: "ficou perfeito").
- **Guia do cliente**, se existir neste computador: `referências/<cliente>/GUIA_DE_ESTILO.md`.
- **Regra permanente:** antes de editar, leia `maestro/PROCESSO-VIDEO.md`.

**Convenções:**
- Tudo em **português do Brasil**.
- Pasta da skill: `~/.claude/skills/videos-cobertura-eventos/scripts` (abaixo, `$SKILL`).
- Python com OpenCV, onnxruntime e numpy: `PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe`, sempre com `-I`.
- Whisper: `WPY=~/ferramentas-video/whisper/Scripts/python.exe`.
- Os `.sh` rodam no Bash (Git Bash).

| Arquivo (copiado para o evento pelo `novo_evento.sh`) | Para quê |
|---|---|
| `novo_evento.sh "<brutos>" <slug>` | cria `processamento/estilos/cobertura-eventos/<slug>/` e o `evento.json` (brutos + entrega em `processamento/estilos/cobertura-eventos/<slug>/entrega/`); **nunca sobrescreve** |
| `brutos/preparar.sh` | quadros-chave, áudio 16 kHz, **Parakeet**, mosaicos (`brutos/mapas/mosaico_N.jpg`), `conferencia/todas_frases.txt` e, nos brutos com fala, o **Whisper large-v3-turbo** (`conferencia/whisper/`) |
| `brutos/analisa_movimento.py [IMG_x ...]` | **escolher takes bonitos:** movimento de câmera (pan, parada, tremor) e nitidez a cada 0,5 s, os "TRECHOS BONS" de cada bruto e uma folha de 2 quadros/s com seta de movimento (`brutos/mapas/mov_*.txt/.jpg`). Roda em segundo plano (4K HEVC é lento: ~25 min para 3,5 min de bruto) |
| `brutos/tiras.py saida.jpg IMG_x ...` | uma linha por bruto com todos os quadros-chave e o tempo (achar os momentos) |
| `brutos/quadros.sh IMG_x a b [passo]` | folha do bruto ORIGINAL num trecho, com o tempo real: **quem está em cena, quem segura o microfone, de quem o apresentador fala** |
| `brutos/frases.py IMG_x` | falas do Parakeet com tempo |
| `conferencia/conferir.py IMG_x a b` | palavras dos **2 transcritores** lado a lado, com tempo (escolher cortes e legendas) |
| `conferencia/whisper_trecho.py IMG_x a b` | Whisper num trecho difícil (voz baixa, plateia), com confiança por palavra; roda com `$WPY` |
| `roteiros/gerar_modelo.py` | **você escreve o roteiro aqui** (helpers P / V / T), e ele gera `roteiros/<nome>.json` e avisa voz sobreposta ou texto atravessando corte |
| `montar.py roteiros/X.json [--sem-texto]` | monta: planos (cache em `render/segs`), voz nivelada, música com sidechain, -14 LUFS, recorte RVM, legendas atrás das pessoas e os 3 entregáveis |
| `so_audio.py roteiros/X.json` | refaz **só o áudio** (troca de música, volume do som de um plano) e remonta MP4 + MOV limpo em ~1 min |
| `revisar.sh <nome>` | folha de 1 quadro/s, quadros de cada legenda e volume/pico |
| `$SKILL/../references/` | `exemplo-premiacao-gerar.py` (evento todo), `exemplo-ganhador-bmw-gerar.py` (vídeo de uma pessoa), `exemplo-equipe-gerar.py` (vídeo de uma empresa/equipe, com o grito "EQUIPE!"), `exemplo-conferencia*.md` |

## Regras do usuário (não negocie)
1. **A voz real conduz tudo.** As falas de quem está no palco (e das pessoas da história) vêm uma atrás da outra e contam uma "historinha", intercaladas com cenas do evento. **Sem locução da ElevenLabs**: neste formato a voz é a do evento.
2. **NÃO mexer na cor.** O bruto SDR passa como está. O HLG do iPhone recebe só a troca técnica para SDR, que o montador faz sozinho. O usuário colore à mão depois, por isso a entrega tem **3 arquivos**:
   - `<nome>.mp4`;
   - `<nome>_sem-legenda.mov` (ProRes 422 HQ com áudio);
   - `<nome>_legendas-alfa.mov` (ProRes 4444, só as legendas, já com os furos das pessoas).
3. **Vertical 1080×1920, em pé, para Reels**, mesmo que as referências sejam horizontais. **30 qps, até 1min30**: o evento inteiro entre 60 e 90 s, o vídeo de uma pessoa entre 55 e 75 s.
4. **Legendas no padrão da ref 3, com excelência e sem erro:**
   - **lead** pequena (Montserrat SemiBold 40) + **PALAVRA-CHAVE** grande (Montserrat Black 132, encolhe até 940 px) + sub opcional, em branco com sombra suave;
   - a palavra-chave passa **atrás da cabeça** (RVM);
   - entradas convergir / fantasma / acender, alternando; saída com desfoque e fade;
   - ~1 a cada 7–10 s, cada uma com 2,3–4,5 s;
   - **texto literal**: só vai para a tela o que **Parakeet e Whisper ouviram igual**. Número ou palavra divergente fica sem legenda, e você pergunta ao usuário (ex.: "9 milhões" × "nove bilhões");
   - sem emoji, sem @, sem "me segue".
5. **Só fala verdadeira sobre quem aparece.** Antes de usar a fala de um apresentador, confira na imagem (`quadros.sh`) **de quem** ele está falando. Numa premiação, cada sorteio tem um ganhador diferente; no primeiro evento, três clipes do apresentador eram de outros ganhadores. Não junte a fala sobre um com a cena de outro. Se o momento pedido não foi gravado (ex.: o suspense do sorteio), diga isso ao usuário em vez de inventar.
6. **Som:**
   - cada fala nivelada em -17 LUFS;
   - trilha que cresce, abaixo da voz (sidechain);
   - som do evento (aplauso, grito, abraço) a 0,3–0,6 nos planos sem fala;
   - mix final em **-14 LUFS, pico ≤ -1,5 dBTP**;
   - conferir com o earshot (`critique`) até dar **launch-grade**.
7. **Música:** se o usuário mandar uma música (ex. a que o homenageado pediu):
   - use a **instrumental** quando a voz está presente em quase todo o vídeo;
   - escolha o trecho pela estrutura dela (`earshot timeline`): o **drop** cai num momento-chave da imagem, a **pausa** logo depois de uma fala forte;
   - iguale o volume ao da trilha anterior (meça o LUFS do trecho);
   - avise que **música comercial pode ser silenciada no Instagram**: para o Reels, o caminho seguro é postar o MOV sem trilha e escolher a música na biblioteca do app.

   Sem música do usuário, gere uma trilha instrumental "inspiracional" de 90–95 BPM na ElevenLabs Music (~900 créditos por 90 s). **Antes, veja os créditos** (`account_get_usage`).
   Se não houver créditos, ou se o usuário pedir algo "mais animado", busque no **Openverse** (`api.openverse.org/v1/audio/?q=...&category=music&license_type=commercial`), só CC0 ou CC BY:
   - baixe 3–4 candidatas numa pasta própria (`audio/candidatas/`);
   - escolha com `earshot rank` + `timeline`;
   - registre o crédito em `audio/CREDITOS.txt` e diga ao usuário a linha de crédito para a legenda do post.
   - **Gosto do usuário:** ele achou "Upbeat Corporate" (corporativa, violão e glockenspiel) **"artificial"**. Ele prefere eletrônica mais animada, "sunset" (tropical/tech house, 120–128 BPM).
   - Aprovada: "Beach Sun" (Felixjd, CC BY 3.0, tech house 125 BPM), com grave +4 dB a 70 Hz e -2 dB a 2,5 kHz (`musica_beach-sun_eq.wav`), vol 0,34.
   - Ponha a entrada animada da música (o drop) no plano em que a festa começa: `"inicio": 30.71 - ini[plano]`.
8. **Grito, contagem ou bordão do grupo** ("um, dois, três… EQUIPE!"): **o plano vai até o fim do grito**, com a imagem do grupo gritando e não só o áudio sobre outra cena. Ponha o grito como voz `V(...)`, para a música abaixar, e o nome na legenda grande no instante do grito. Ele pode passar o corte com `atras=0, y_pref=330`. Procure esses momentos de propósito: o usuário os quer no vídeo.
9. **Takes bonitos e com sentido** (pedido do usuário, 05/12/2026):
   - **nada de gente olhando para a câmera e falando sem som**: boca mexendo sem áudio fica sem sentido. Fala só em sincronia com a voz dela;
   - use os **TRECHOS BONS** do `analisa_movimento.py` (câmera parada estável ou pan suave, sem borrão) e olhe a folha `mov_*.jpg` antes de escolher;
   - escolha o **momento de pico** de cada take: copos erguidos no brinde, o sorriso, a mão no cupom, e não o antes ou o depois;
   - **ações em sequência com lógica**, como mini-histórias. Drink: servindo a dose → finalizando → a pessoa recebe o drink pronto e brinda. Sorteio: a equipe na urna → as mãos no cupom → comemoração;
   - movimento de um plano combinando com o do próximo (fim parado → começo parado; pan para a esquerda → plano que continua para a esquerda ou para);
   - abertura cinematográfica: plano do salão com a câmera avançando ou subindo, antes da primeira fala.
10. **Transições leves:** o usuário pediu. No roteiro, use `"transicao": {"tipo": "fade", "dur": 0.30}` (dissolve curto entre todos os planos) e no "drop" da música `trans={"tipo": "fadewhite", "dur": 0.30}`. O montador dá cauda ao plano que sai, e a voz em sincronia não desalinha. Para corte seco num plano: `trans=None`.
11. Nada de giro de câmera, chão, bolso (o IMG_8584 é 4 min de tela preta), tela preta ou rosto cortado. Corte seco, sem transição de efeito.

## Fluxo

**1. Evento novo**
- Rode `bash $SKILL/novo_evento.sh "<pasta dos brutos>" <slug>`. O slug é curto, sem acento (ex. `convencao-2027-03`).
- Depois rode `bash "<evento>/brutos/preparar.sh"` em segundo plano.
  - Leva ~1 min por clipe, mais o Whisper nos clipes com fala.
  - Na primeira vez o modelo do Whisper (1,6 GB) já está em cache.
  - O script pula o que já existe.

**Brutos em mais de uma pasta** (ex.: o usuário manda "novos brutos" e diz que pode usar os antigos): ponha as outras pastas em `"brutos_extra": [...]` no `evento.json`, e o montador procura nelas também.
- Cópias com " (1)" no nome são puladas pelo `preparar.sh`. Se forem iguais a um bruto antigo (`cmp`), copie para o evento o áudio e a transcrição que já existem.
- O montador **para com erro** se um plano pedir mais do que o bruto tem (`PLANO MAIOR QUE O BRUTO`): ajuste `in`/`dur` (no fim de um bruto, comece antes e use `desloc` na voz).

**2. Estudar o material**
- Veja os mosaicos e leia `conferencia/todas_frases.txt` inteiro.
- Faça um mapa: o que é cada clipe (palco, sorteio, plateia, carro, banda, pista), quem fala, de quem fala, e quais clipes são 60 qps (servem para câmera lenta).
- Use `tiras.py` para achar os momentos e `quadros.sh` para conferir **quem** está com o microfone, quem é a esposa ou o filho, e quem foi sorteado.
- Liste os **momentos de ouro**:
  - a reação mais forte para a câmera;
  - a frase de efeito do palco;
  - a fala da família;
  - o prêmio (carro, cheque, viagem);
  - a frase de fé ou gratidão (boa para fechar).

**3. Roteiro** (copie `roteiros/gerar_modelo.py` para `roteiros/gerar_<nome>.py`). Mostre ao usuário a história em 5–6 linhas e siga sem esperar aprovação (independência máxima).
- **Evento inteiro** (ex. `exemplo-premiacao-gerar.py`):
  1. gancho com a frase mais forte em sincronia;
  2. contexto (o que é o evento, um número forte da tela ou do palco);
  3. a festa;
  4. os momentos em ordem crescente de emoção;
  5. clímax (o sorteio, o ganhador);
  6. fecho com a frase de efeito e um plano aberto.
- **Vídeo de uma empresa/equipe no evento** (ex. `references/exemplo-equipe-gerar.py`): quando só há uma fala boa (o líder falando para a câmera), ela abre o vídeo (contexto + frase forte, 15–20 s, com cortes em L sobre a equipe). Depois vem a festa da equipe no ritmo da música, ~25–30 s, com o som do evento nos planos (gritos, contagem). Fecha com a última frase dele ("É isso aí").
- **Vídeo de uma pessoa** (ex. `exemplo-ganhador-bmw-gerar.py`):
  1. gancho com a reação dela para a câmera;
  2. as falas dela no palco;
  3. a pessoa mais próxima (ele chama a esposa, ela atravessa o salão, a fala dela);
  4. o prêmio;
  5. abraços e dança;
  6. fecho com a frase de fé ou gratidão.
- Pegue os tempos das palavras com `conferir.py`.
  - As falas começam e terminam em pausas.
  - Trecho ambíguo vira só áudio (sem legenda) ou sai do vídeo.
  - Registre a conferência em `conferencia/<nome>.md`, no formato do exemplo.

**4. Render**
- Rode `$PY -I montar.py roteiros/<nome>.json` em segundo plano.
  - Na primeira vez leva ~15–20 min por minuto de vídeo: o 4K HEVC e o RVM são lentos.
  - Depois, os planos e recortes ficam em cache.
- O log mostra `texto N ... cobre= pior=`. Se `pior` > 0,6, a legenda foi para a frente da pessoa: **olhe esse quadro**.

**5. Revisão** (obrigatória, antes de entregar)
- Rode `bash revisar.sh <nome>` e **olhe as duas folhas** com Read:
  - cada legenda: está legível? cobre rosto? ficou fora da zona segura?
  - cada plano: mostra a pessoa certa? tem giro de câmera ou moça errada?
- Rode o `mcp__earshot__critique` no MP4 e corrija até dar launch-grade:
  - grito de abraço alto demais → `som` 0,45;
  - buraco quieto → som do salão no plano;
  - final morrendo → `fade` menor.
  - Mudança só de áudio: `so_audio.py`.
- **Correções de legenda que já funcionaram:**
  - **plano fechado cheio de gente:** palavra-chave em 1 linha + `crop=[1.12, 0.5, 0.0]` no plano (desce as cabeças) + `seguro=[250, 1250]` no texto;
  - **sub no tempo da fala:** `sub=..., atraso_sub=s`.

**6. Entrega e aprendizado**
- **Relatório curto em PT-BR:**
  - os 3 arquivos e a duração;
  - a história em tópicos, com as legendas em CAIXA ALTA;
  - o que **não** existia no material ou ficou fora (e por quê);
  - a pergunta sobre o que divergiu;
  - créditos gastos;
  - o earshot.
- Ofereça versões (só de uma pessoa, teaser de 15 s, sem trilha para o Reels).
- **Registre o aprendizado:**
  - o que for do projeto vai no `GUIA_DE_ESTILO.md` (nova seção por evento);
  - o que valer para todos os vídeos vai no `PROCESSO-VIDEO.md`.
- Os intermediários de `render/` podem ser apagados depois da aprovação, **só com o ok do usuário**.

## Medidas que já deram certo (primeiro evento, 05/12/2026)
- **Modelos aprovados:**
  - `evento-premiacao-corretores` (evento inteiro);
  - `evento-ganhador-bmw` ("ficou perfeito");
  - `equipe-premiacao`, vídeo de empresa:
    - v1 ("gostei bastante"; a única correção foi não cortar o grito "EQUIPE!");
    - **v2 (48,5 s): "melhorou pra caramba"**, com takes escolhidos pela análise de movimento, sequências de ação com lógica, dissolve de 0,3 s e música eletrônica "sunset". Esse é o padrão a seguir; o roteiro está em `references/exemplo-equipe-gerar.py`.
- **Revisão que pega erro de verdade:**
  - a duração do MP4 tem que bater com a do roteiro (plano curto = bruto acabou antes);
  - todo grito ou contagem tem que ir até o fim, com a imagem do grupo.
- **Voz:** -17 LUFS por fala, pan do canal esquerdo para os dois lados, EQ de -2 dB em 2 kHz (o iPhone deixa a voz estridente).
- **Música:** volume 0,30–0,32 para trilha a ~-12,5 LUFS; 0,23 para pop a ~-9,7 LUFS. Sidechain com threshold 0,03, ratio 6.
- **Câmera lenta:** 60 qps a 0,5–0,6×.
- **Duração dos planos:** detalhes de 1,7–2,5 s; falas em sincronia de 2,5–5,5 s.
- **Tempo de render** neste PC: ~16–21 min para 65–75 s de vídeo. Uma troca só de áudio leva ~1 min.
