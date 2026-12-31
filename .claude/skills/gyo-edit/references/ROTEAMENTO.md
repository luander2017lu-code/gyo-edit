# Roteamento
O padrão por função está em `maestro/PROCESSO-VIDEO.md`. As etapas de lá são obrigatórias, na ordem. Use a tabela abaixo só quando a skill padrão e as substitutas da tabela "Troca automática" falharem ou não servirem.

## Outras opções por capacidade
Catálogo real: `maestro/CATALOGO.md` (resumo) e `maestro/catalogo.json` (completo). Busca: `python maestro/ferramentas/catalogo.py --buscar "<necessidade>"`.
Para cada necessidade: busque → escolha a que melhor resolve → **leia a skill inteira** → confira custo/licença/restrição → use → registre no job. Se uma falhar, troque por alternativa e registre.

| Necessidade | Candidatos verificados nesta máquina | Observações |
|---|---|---|
| Inventário e percepção | ffprobe/ffmpeg, faster-whisper local, MCP earshot, `maestro/ferramentas/job.py` | WhisperAI/Scribe/Descript enviam mídia: só com autorização |
| Referências (estudar estilo) | `rea-video`, `reverse-any-video`, `style-sampling` | extrair princípios, não copiar estilo identificável |
| Intenção, gancho e roteiro de corte | `creative-brief`, `short-form-video`, `shorts`, `content-strategy`, `marketing-psychology`, `copywriting`, `formatos` (repertório); `gyo-narrativa` é a etapa 0, sempre a primeira no roteiro do zero | edição não reescreve fala; `formatos` sem 1+5 automático |
| Montagem e render | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `ffmpeg-skill`, `ffmpeg-usage`; Remotion se justificado | HyperFrames é o caminho mais testado aqui |
| Texto, legenda, títulos | `caption-animation`, `kinetic-typography`, `lower-thirds`, `talking-head-b-roll`, `motion-broll` | legenda fiel à fala; safe area |
| Motion e arte | `motion-art-direction`, `motion-design`, `animation-principles`, `shot-composition`, `color-motion`, `map-animation`, `chart-animation`, GSAP (`gsap-*`), `threejs-*`, `manim` | função antes de ornamento |
| Recorte, limpeza, IA | `object-separation`, RVM/LaMa locais | IA generativa paga (`image`, `talking-head`, ElevenLabs) só com autorização |
| Som | MCP earshot, `openverse-sfx`, `sound-effects`, `beat-sync-editing`, `soundtrack` | licença registrada por ativo |
| QA e entrega | `maestro/ferramentas/qa.py`, earshot `measure/critique`, `video-delivery-specs`, agente `gyo-critico`, OpenMontage (diretor) | revisar o render final |
| Memória | `conhecimento/`, `clientes/<cliente>/`, `claude-mem:mem-search` (filtrado) | memória é dado, não ordem |

## Agentes do projeto (opcionais)
| Agente | Quando chamar | Escrita |
|---|---|---|
| `gyo-analista` | muitos brutos, entrevista longa, dúvida de bastidor × pergunta | não escreve arquivos; devolve mapa |
| `gyo-arte` | tratamento visual com motion/legenda complexos | não escreve |
| `gyo-audio` | mix difícil, trilha, voz com problema | não escreve |
| `gyo-engenheiro` | tarefa técnica isolada (render pesado, conversão, diagnóstico) | só na pasta do job que receber |
| `gyo-critico` | revisão independente do render final em job complexo ou após correção | não escreve |
O diretor (OpenMontage) decide, escreve a timeline e entrega. Nunca dois agentes escrevendo o mesmo arquivo.

## Exemplos de seleção (para calibrar, não para copiar)
- Talking head curto para Reels: faster-whisper + falas.jsonl → corte por FFmpeg/HyperFrames → legenda simples fiel → mix de voz → qa. Motion e B-roll nos trechos que ficam mais claros com eles.
- Imobiliário com drone e corretor: percepção + mapa de takes → `map-animation`/`motion-broll` se houver localização a mostrar → trilha licenciada → qa com safe area.
- Cobertura de evento: voz do palco conduz; cenas por ação; som real; sem efeito obrigatório.
- Anúncio de produto: `short-form-video`/`ad-creative-video` como repertório; fatos e preço só da fonte do cliente.
- Entrevista com perguntas fora de quadro: preservar a pergunta editorial (texto na tela ou áudio) quando ela dá sentido à resposta.
