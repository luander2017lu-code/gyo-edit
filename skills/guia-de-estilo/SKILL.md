---
name: guia-de-estilo
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. Estuda os vídeos de referência de um projeto (engenharia reversa completa - ritmo dos cortes, enquadramento, fontes, cores, animações, imagens, vídeos, legendas, som e roteiro) e escreve o GUIA_DE_ESTILO.md que os vídeos daquele projeto passam a seguir. Use automaticamente sempre que o usuário colocar vídeos em "referências" (ou mandar links de referência), pedir engenharia reversa de referências, "estuda essas referências", "quero nesse estilo", ou começar a editar um projeto que tenha referências sem guia.
---

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.
>
> **Neste ambiente:** o processo é o do `maestro/PROCESSO-VIDEO.md`; daqui vêm o estilo, a montagem e as ferramentas. O trabalho fica em `processamento/estilos/`, os vídeos prontos em `entrega/` dentro dele, e a entrega final sai pelo `maestro/ferramentas/entregar.py`. Se um guia citado em `referências/` não existir neste computador, valem os números desta skill.

# Guia de estilo a partir das referências

Tudo em português do Brasil. Pasta base: a raiz do workspace (abaixo, `$ED`).

| O quê | Onde |
|---|---|
| vídeos de referência do projeto | `$ED/referências/<projeto>/` |
| **guia do projeto** | `$ED/referências/<projeto>/GUIA_DE_ESTILO.md` |
| análises (rea-video, folhas, transcrições) | `$ED/processamento/estilos/<projeto>/analise-referencias/` |

`<projeto>` é um nome curto sem acento (ex.: `ecommerce`, `receitas`, `podcast-cortes`). Se o usuário não disse o projeto, pergunte uma vez. Arquivos soltos em `$ED/referências/` que o usuário apontou: mova para a subpasta do projeto.

## Passo a passo (faça tudo, sem esperar pedido a cada etapa)

1. **Inventário**: `ffprobe` de cada vídeo (duração, resolução, áudio). Numere como ref1, ref2… e registre o nome original de cada uma no guia.
2. **Engenharia reversa (rea-video)**, em segundo plano, uma após a outra (o PC tem 12 GB de RAM):
   ```bash
   export PYTHONUTF8=1; REA="$HOME/ferramentas-video/rea-video/.venv/Scripts/rea-video.exe"
   "$REA" decompose "<video>" -o "<analise>/refN" --lang en --workers 2
   "$REA" summary "<analise>/refN/breakdown.json"
   ```
   Leia `refN/video/look.md` (enquadramento, câmera, luz, cor, cortes por minuto), `packaging.md` (textos, legendas, stickers, efeitos nos textos), `sound.md` (voz, música, efeitos), `timeline.md` (um plano por linha). Não leia `breakdown.json` inteiro.
3. **Olhe os vídeos** (enquanto o rea-video roda): folha de 1 quadro por segundo de cada um e **olhe cada folha**:
   ```bash
   ffmpeg -i "<video>" -vf "fps=1,scale=216:384,drawtext=text='%{pts\:hms}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6:x=4:y=4:fontfile=biblioteca/fontes/Poppins-Bold.ttf,tile=8x4" -frames:v 1 "<analise>/folhas/refN.jpg"
   ```
   Depois extraia os quadros **onde aparecem textos e legendas** em tamanho bom (`-ss <t> -frames:v 1`) e junte numa folha para ler **fonte (família/peso/itálico), tamanho relativo, cor (hex aproximado), contorno, sombra, posição, quantas palavras por vez** e stickers/emojis.
4. **Som**: `mcp__earshot__timeline` em cada referência (voz ou não, música, gênero, efeitos e onde caem, loudness). Fala: transcreva para ver a estrutura do roteiro:
   ```bash
   ffmpeg -i "<video>" -vn -ac 1 -ar 16000 refN.wav; hyperframes transcribe refN.wav --language pt --json -d .
   ```
5. **Escreva o `GUIA_DE_ESTILO.md`** com as seções abaixo, com **números** (segundos, px, hex, LUFS), não adjetivos. Separe o que é **medido** (rea-video, earshot) do que é **visto** por você.
6. Mostre ao usuário um resumo curto do guia (a tabela e as 5–8 regras principais) e **siga o guia em todos os vídeos desse projeto**. Se o projeto usa um montador ou template (ex.: skill `video-ecommerce`), ajuste-o para aplicar os números do guia.

## Seções do GUIA_DE_ESTILO.md

1. **Referências**: tabela por ref (arquivo, duração, formato, cortes por minuto / duração média do plano, enquadramento e câmera, luz e cor, texto na tela, voz, música, efeitos) + conclusão em 2–3 linhas (o que elas têm em comum, se há mais de um estilo).
2. **Formato**: proporção, resolução, duração alvo, fps, zona segura da plataforma de destino.
3. **Ritmo e cortes**: duração dos planos, cortes na fala ou no ritmo, transições (corte seco, fusão, flash, zoom), punch-ins.
4. **Enquadramento e câmera**: planos (aberto, médio, fechado), câmera fixa ou na mão, movimentos, o que está em cena (pessoa, mãos, produto, tela).
5. **Imagens e vídeos**: de onde vem o material (gravação, prints, b-roll, IA, 3D), como entra (tela cheia, picture-in-picture, inserts), luz e correção de cor (natural, quente, frio, pretos levantados…).
6. **Legendas e textos**: fonte, peso, tamanho, cor (hex), contorno, sombra, caixa alta, palavras por vez, posição (y em px de 1920), animação de entrada/saída, palavras em destaque e como, stickers/emojis.
7. **Animações e gráficos**: entradas, saídas, easing, duração, elementos gráficos recorrentes.
8. **Som**: voz (**locução da ElevenLabs em PT-BR é o padrão do usuário**; descreva o tom/energia/ritmo a imitar e sugira 1–2 vozes de `mcp__elevenlabs__creative_list_voices` com `languages: ["pt"]`, `accent: "brazilian"`), música (gênero, BPM, volume relativo à voz, se existe), efeitos (quais, em que eventos, quantos), loudness final.
9. **Roteiro**: estrutura das falas (gancho, meio, fechamento), duração das frases, pessoa (eu/você), chamadas, perguntas.
10. **Checklist** do projeto: 6–10 itens para conferir antes de renderizar.

## Regras
- Não invente: o que não deu para medir ou ver, escreva "não identificado".
- Referências são para estudar o estilo: não reaproveite imagem, música, voz ou rosto de outras pessoas nos vídeos do usuário.
- Novas referências no mesmo projeto: analise só as novas e **atualize** o guia (seção 1 + o que mudou), sem apagar decisões que o usuário já tomou.
- **Estilo novo = guia novo (11/12/2026, pedido do usuário):** se as referências novas mostram um estilo **diferente** do guia que o projeto já tem, crie uma subpasta `referências/<projeto>/<NOME DAS REFS>/` com o **seu próprio `GUIA_DE_ESTILO.md`** (todas as seções acima) e deixe no guia antigo só uma linha apontando para ele. Nunca misture dois estilos num guia só. Vale também quando ele deixar os vídeos em `processamento/estilos/`: o guia vai para `referências/`.
- **Gravação real × IA × render, sempre (11/12/2026, pedido do usuário):** o `det=` do rea-video **não serve** para isso (marca gravação real como "ai_video"). Tire 1 quadro do meio de cada plano (lista de cortes do ffmpeg ou do rea-video), monte folhas e **olhe cada plano**. No guia, seção 1, ponha uma tabela por referência: planos de gravação real, planos gerados (IA ou render, com tempo e o que mostram) e efeitos de montagem sobre gravação real. Diga quando não der para ter certeza.
- **Cortes:** junte detecções a menos de 0,4 s umas das outras antes de calcular cortes por minuto; transições de efeito (rampas, falhas) disparam vários cortes falsos.
- **Faça o passo a passo inteiro** (rea-video, folhas, quadros de texto com cor/tamanho/posição medidos, earshot em todas as refs, transcrição) antes de escrever o roteiro ou editar. Se pular algum passo por tempo, diga qual.
- Decisões que o usuário tomar depois (ex.: "sem preço", "sempre tela cheia") entram no guia do projeto.
