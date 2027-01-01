# Ferramentas reais desta máquina (auditadas em 15/12/2026)

> Consulta técnica do processo em vigor, `maestro/PROCESSO-VIDEO.md`.
Rode sempre a partir da raiz `<raiz do workspace>`. Estado atual: `python maestro/ferramentas/preflight.py --rapido` (completo sem `--rapido`). Nada aqui instala, publica ou gasta.

## Ferramentas próprias (`maestro/ferramentas/`, Python padrão)
| Comando | Para quê |
|---|---|
| `python maestro/ferramentas/job.py novo --cliente "X" --entrada "<arq/pasta>" --pedido "..."` | abre o job: pasta única em `processamento/`, manifesto com hash e parâmetros de cada bruto |
| `job.py novo --cliente "X" --do-zero --pedido "..."` | abre vídeo sem gravação; a primeira etapa é a `gyo-narrativa` |
| `job.py etapa <job> <0-15> --skill x --uso "..."` (ou `--reserva x --motivo`, ou `--nao-cabe --motivo`) / `job.py etapas <job>` | registra e mostra as etapas do processo; sem todas respondidas, o `entregar.py` não entrega |
| `job.py estado <job> <estado> --nota "..."` | diagnostico → planejado → montagem → render → qa → entregue (ou bloqueado). Voltar de qa para montagem conta ciclo; >2 bloqueia |
| `job.py falha <job> --etapa render --erro "..."` | registra falha; 3ª falha na mesma etapa bloqueia o job |
| `job.py registrar <job> --tipo skill\|agente\|ferramenta\|mcp --nome x --uso "..."` | registra o recurso realmente usado |
| `job.py registrar <job> --tipo ativo --nome x --licenca "CC0" --origem "url/arquivo"` | registra música, efeito, imagem, fonte; sem licença = QA bloqueia |
| `job.py verificar <job>` / `job.py retomar <job>` / `job.py listar` | brutos intactos? / onde parou / jobs |
| `python maestro/ferramentas/qa.py <render> --job <job> --largura 1080 --altura 1920 --fps 30 --duracao-min 20 --duracao-max 60 --folha [--caixas caixas.json] [--revisao revisao.json]` | QA técnico: decodificação, trilhas, resolução, fps, duração, vídeo×áudio, tela preta, silêncio, LUFS, pico, licenças, caixas de texto declaradas; itens editoriais ficam "não verificado" até haver `revisao.json` |
| `python maestro/ferramentas/entregar.py <job> <render> --nome <nome>` | entrega em `exportação/<cliente>/<nome>_vNN.ext` substituindo a última versão do mesmo vídeo (`--nova-versao` mantém a anterior); exige QA sem bloqueio do mesmo arquivo (hash) e as etapas do processo respondidas; `--previa` entrega como `_PREVIA_vNN` |

`revisao.json` (itens: `sentido_fala`, `legenda_fiel`, `ortografia_ptbr`, `safe_area_visual`, `continuidade`, `identidade_marca`, `dados_confirmados`, `briefing`): `[{"id":"legenda_fiel","estado":"passou","evidencia":"legendas conferidas com a transcrição final, 0 divergências"}]`.

## Mídia
- **ffmpeg / ffprobe 9.0.2** no PATH. Este Windows **não** aceita padrão glob (`-pattern_type glob`): para folhas de contato use `fps=...,tile=6x4` ou PIL.
- **Folha de contato:** `ffmpeg -i v.mp4 -vf "fps=1,scale=216:-2,tile=8x4" -frames:v 1 folha.jpg`; quadro em tamanho bom: `ffmpeg -ss <t> -i v.mp4 -frames:v 1 q.png`.
- **Loudness:** medir `-af ebur128=peak=true`; normalizar em duas passadas `loudnorm=I=-14:TP=-1.5:LRA=11` (1ª com `print_format=json`, 2ª com os `measured_*`, `linear=true`), depois `alimiter` se preciso.
- **Corte sem recodificar:** `-ss <ini> -to <fim> -c copy` (corta em keyframe; para corte exato, recodifique o trecho).
- **iPhone/HEVC 10 bits e rotação:** confira `rotacao` no manifesto; o ffmpeg aplica a rotação ao recodificar.
- **GPU:** só no PC com placa (variável `VIDEOS_GYO_FFMPEG_GPU`, NVENC). Neste notebook não existe: use `libx264 -preset medium -crf 18` e prévias curtas.

## Transcrição (local, sem enviar mídia para fora)
- Python: `~/ferramentas-video/whisperx/Scripts/python.exe` (faster-whisper). Modelos em cache: `mobiuslabsgmbh/faster-whisper-large-v3-turbo` (melhor), `small`, `tiny`; wav2vec2 PT para alinhamento.
- **Armadilha conhecida:** nesta versão, passar o caminho do arquivo quebra (`av.open ... metadata_errors`). Extraia WAV 16 kHz mono com ffmpeg e passe **array numpy**:
  ```python
  import wave, numpy as np; from faster_whisper import WhisperModel
  w = wave.open("a.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
  m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
  segs, _ = m.transcribe(a, language="pt", word_timestamps=True)
  ```
  Use `HF_HUB_OFFLINE=1`. O executável `whisperx.exe` travou em 15/12 (>10 min num áudio de 6 s): prefira o snippet acima.
- Palavras no começo do take podem sair cortadas na transcrição; confirme com a forma de onda (`silencedetect`) e com o contexto. Diarização: não há modelo pyannote local; trate falantes como hipótese (contrato, seção B).
- Externos (WhisperAI, ElevenLabs Scribe, Descript) **enviam a mídia**: só com autorização para aquele cliente.

## Montagem e render
- **HyperFrames 0.10.2** (`hyperframes`): projeto com `index.html`; vídeos com `class="clip"`, `data-start`, `data-duration`, `data-media-start`; timeline GSAP pausada registrada em `window.__timelines["main"]`. Conferir: `hyperframes check --json` e `hyperframes lint`; quadros: `hyperframes snapshot <dir> --at 1.0,5.2 --no-end -o <saida>`; render: `hyperframes render --fps 30 -q delivery -o <arquivo>`. Notebook: ~4 min para 36 s 1080x1920. Skill `hyperframes` tem o contrato completo.
- Fontes: `biblioteca/fontes/` (Montserrat, Manrope, Poppins, Instrument Serif); no HTML, `@font-face` apontando para `assets/fonts/`.
- **Remotion** é a 2ª opção de montagem (licença para empresas: conferir skill `remotion-license`).
- **Three.js 0.188.0** (npm `three`, MIT, github.com/mrdoob/three.js): gráficos e cenas 3D no navegador com WebGL/WebGPU, dentro do HyperFrames. Fica em `~/ferramentas-video/kit-web/node_modules/three`; não reinstalar nem baixar cópia avulsa. O instalador coloca em todos os computadores, na versão de `instalador/fontes.json` (faltou: `node instalador/gyo.mjs atualizar`). Uso: copiar `build/three.module.js` **e** `build/three.core.js` para a pasta `lib/` do projeto do job, `import * as THREE from './lib/three.module.js'` em `<script type="module">` e desenhar no evento `hf-seek` (`e.detail.time`), sempre em função do tempo; registrar a promessa de carregamento em `window.__hf.buildReady`. Não existe mais `three.min.js` com `window.THREE`: os trabalhos que o usam estão na versão 160, não trocar o arquivo deles. Técnica: skills `threejs-*`. Testado em 31/12/2026 com `hyperframes snapshot` (WebGL; WebGPU não testado).

## Visão computacional e IA local
- Python com OpenCV/numpy/PIL/onnxruntime: `~/ferramentas-video/rea-video/.venv/Scripts/python.exe` (use `-I`).
- Engenharia reversa de referência: `ferramentas-video/rea-video/.venv/Scripts/rea-video.exe decompose <video> -o <saida> --lang en --workers 2` (um por vez; 12 GB de RAM).

## Som
- MCP **earshot**: `measure` (LUFS/pico), `timeline` (o que soa quando), `critique`, `make`/`sfx_render` (criar efeitos sem licença de terceiros). Medição não é escuta: diga isso no relatório.
- Biblioteca real: `biblioteca/sfx/` (`openverse/` e `uisfx-cc0/`, licenças em `CREDITS.csv` e `LICENSE*`). Ver `biblioteca/INDICE.md`.
- ElevenLabs (MCP e plugin): voz, música, efeitos. **Gasta créditos:** confira saldo (`account_get_usage`), peça autorização, nunca repita geração para "tentar de novo".

## Opcionais
- **OpenMontage** (164 ferramentas no registro): `~/ferramentas-video/repositorios/OpenMontageInc__OpenMontage`, Python `.venv/Scripts/python.exe`. **Diretor padrão desde 19/12/2026** (não é opcional; ver `CLAUDE.md`). O "Rule Zero" vale. Verificado em 19/12: análise, edição, legenda e tratamento de áudio locais disponíveis; nenhum provedor de narração, imagem, vídeo ou música por IA configurado nele.
- **Claude Mem**: busca em memória de sessões (`claude-mem:mem-search`). Filtre por projeto e escopo; o legado está em outro projeto e não vale como regra.
- yt-dlp: só para referência pública com licença/uso permitido.

## Vídeo de fala com B-roll, motion e legenda (padrão aprovado em 15/12/2026)
Modelo completo e passo a passo: `maestro/modelos/talking-head-remotion/README.md`. Ferramentas (rodar da raiz; as que usam numpy/whisper rodam com o Python do whisperx):
| Comando | Para quê |
|---|---|
| `montar_legendado.py <job> <spec.json> --saida base_limpa.mp4 --limpo` | corta por fala (encaixa nos silêncios reais), grava `timeline/edl.csv`, `palavras_saida.json`, `alertas.txt`; sem `--limpo` queima legenda ASS simples (versão básica) |
| `rajadas_voz.py <job> <ini> <fim>` + `transcrever_rajadas.py` | separa a voz da pessoa filmada da de quem dita/dirige, bloco a bloco, e transcreve cada um |
| `verificar_voz.py <job>` | alerta de voz grave em início/fim de corte (falsos positivos por erro de oitava: confirmar com `transcrever_base.py`) |
| `transcrever_base.py <job>` | transcreve o áudio da base cortada para ler antes do render |
| `gerar_projeto.py <job>` | lê `timeline/roteiro.json` (âncoras por frase) e monta o projeto Remotion: câmera, B-roll, motion, legendas, SFX, licenças |
| `conferir_legenda.py <job> <render>` | 2ª transcrição do render x legenda |
Biblioteca de B-roll: `biblioteca/broll/CATALOGO.md` (69 clipes Mixkit, `miniaturas.png`).
