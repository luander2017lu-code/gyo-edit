---
name: videos-quiropraxia
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. VIDEOS QUIROPRAXIA - edita os vídeos virais de atendimento de quiropraxia a partir das gravações brutas da sessão (iPhone, vários takes longos), no modelo aprovado em 04/12/2026 - vertical 1080x1920, gancho flash-forward com faixa turquesa (cor 08B3BC), problema -> AJUSTES (martelo, estalos, mãos, com o som real) -> fala do alívio/resultado, som real da sessão sem locução e sem música, cor do bruto sem grade, falas nunca cortadas, textos brancos Montserrat que desviam de rosto e ação, sem "Me segue", sem @, sem emoji, -14 LUFS. Use quando o usuário pedir vídeos de quiropraxia, "edita a sessão de quiropraxia", "corta os vídeos do atendimento", "lote de quiropraxia", mandar brutos de uma sessão de quiropraxia/ajuste/martelo, ou pedir mais vídeos no formato aprovado.
---

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.
>
> **Neste ambiente:** o processo é o do `maestro/PROCESSO-VIDEO.md`; daqui vêm o estilo, a montagem e as ferramentas. O trabalho fica em `processamento/estilos/`, os vídeos prontos em `entrega/` dentro dele, e a entrega final sai pelo `maestro/ferramentas/entregar.py`. Se um guia citado em `referências/` não existir neste computador, valem os números desta skill.

# VIDEOS QUIROPRAXIA

Transforma uma sessão gravada de quiropraxia (vários brutos longos do iPhone) num **lote de vídeos verticais curtos** no formato viral aprovado em **04/12/2026**. Os roteiros do primeiro lote aprovado (20 vídeos) estão em `references/exemplo-lote1-gerar_roteiros.py`. Guia do cliente, se existir neste computador: `referências/<cliente>/GUIA_DE_ESTILO.md`.

Tudo em **português do Brasil**. Pasta da skill: `~/.claude/skills/videos-quiropraxia` (abaixo, `$SKILL`). Python: `PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe`, que tem OpenCV e numpy; rode sempre com `-I`. Os comandos `.sh` rodam no Bash (Git Bash).

| Arquivo (copiado para o lote pelo `novo_lote.sh`) | Para quê |
|---|---|
| `scripts/novo_lote.sh "<brutos>" <slug>` | cria `processamento/estilos/quiropraxia/<slug>/` com tudo abaixo e o `lote.json` (pasta dos brutos e de saída `processamento/estilos/quiropraxia/<slug>/entrega/`); **nunca sobrescreve** |
| `brutos/preparar.sh` | proxies 12 qps, áudio 16 kHz, transcrição palavra a palavra (`hyperframes transcribe`, PT), mapas e tiras |
| `brutos/mapas/<bruto>.txt` | falas com tempo + ações fora da fala: `SEQ`/`MARTELO` (picos regulares a cada 0,4–1,0 s) e `ESTALO` (pico isolado ≥ 24 dB) |
| `brutos/mapas/ajustes_<bruto>.txt` + `mapas/tiras/` | candidatos a ajuste: movimento + som + palavras "solta/respira/relaxa/isso/foi/encaixa". Cada tira tem 4 quadros (t−1,5 / t−0,5 / t / t+1) |
| `brutos/tiras.py lista saida.jpg BRUTO:t1,t2` · `brutos/janelas.py saida.jpg ROT:BRUTO:a:b` | conferir trechos no olho (4 quadros por tempo / 10 quadros por janela) |
| `brutos/frases.py BRUTO` · `brutos/palavras.py BRUTO a b` | ler a fala (frases com tempo / trecho com as pausas) |
| `roteiros/gerar_roteiros.py` | **você escreve os roteiros aqui** (helpers C, A, COB, G, H, FIM), e ele gera `roteiros/*.json` |
| `emendas.py` | lista o fim de cada trecho com as próximas palavras do bruto e marca `<<CORTA PALAVRA` |
| `montar.py roteiros/X.json [--rascunho] [--snap t1 t2]` | monta: cortes, coberturas, textos, posição automática dos textos, áudio -14 LUFS |
| `render_lote.sh NOME...` | renderiza em série e confere o pico de cada um (`pico.sh`) |
| `folha.sh NOME...` · `revisar.sh NOME` | folha de quadros a cada 2 s / quadros na hora de cada texto + volume |
| `references/exemplo-lote1-gerar_roteiros.py` | **roteiros REAIS dos 20 vídeos aprovados**: copie a forma, os ganchos, a ordem e os textos |

## Regras do usuário (não negocie)
1. **Sem locução, sem música:** só o **som real da sessão**. É a exceção à regra geral da ElevenLabs.
2. **Cor do bruto, sem grade nenhuma** (`lut="bruto"`, que já é o padrão do gerador). O montador detecta sozinho se o bruto é HLG/BT.2020 do iPhone (faz só a conversão técnica para SDR) ou SDR (não mexe). O usuário reprovou o LUT quente e o grade "natural": não proponha grade.
3. **Mostrar os AJUSTES** (martelo, estalos, ajustes com as mãos, "sintai" com o martelo), na ordem **problema → ajustes → fala do alívio/resultado**. Em trecho longo só de fala, **cubra** com cenas de ajuste (`COB`, som do ajuste a 35% por baixo da fala).
4. **Nenhuma fala cortada** e nada de micro-cortes que picotam a fala. As cenas de fala usam `A(...)`, e o montador corta só silêncios > 0,65 s e estende até o fim da frase. Rode `emendas.py` antes de renderizar: não pode sobrar `<<CORTA PALAVRA` nem frase pela metade.
5. **Sem "Me segue", sem @, sem card de perfil, sem emoji.** O "continua" só aparece em série ("Continua na **parte 2**…").
6. **Textos:** gancho em faixa **turquesa #08B3BC**, CAIXA ALTA, nos primeiros ~3,2 s. Textos de história brancos (Montserrat Medium + **ExtraBold** no destaque), curtos (2 linhas), entrada em máquina de escrever. **Centrais, mas sem tampar rosto nem a ação** (mão no pé, martelo): o `y` é só preferência, o montador escolhe a altura livre. Confira o resultado.
7. **Duração:** 60–150 s, a maioria entre 75 e 110 s. Não deixe crescer: para pôr mais ajustes, tire fala de outro lugar.
8. **Vertical 1080×1920, 24 qps, -14 LUFS, pico ≤ -1,5 dBTP.** Sem preço. Sem prometer cura.
9. Trecho em que a câmera gira e mostra parede, chão ou **o rosto de outra pessoa** não entra: corte antes ou cubra com `COB`. Num lote, isso aconteceu no IMG_1919 entre 60,4 e 62,4 s.
10. **Todo vídeo temático tem um FINAL** (retorno do cliente, 08/12/2026): fala real que responde ao gancho ou mostra o resultado, frase de conclusão nos últimos ~4,8 s, ~1 s de respiro e fade de 0,5 s. Nunca acabe num ajuste ou numa pergunta sem resposta. O `montar.py` ainda não faz isso sozinho: acrescente o fechamento no FFmpeg depois do render.

## Fluxo

**1. Lote novo**
`bash $SKILL/scripts/novo_lote.sh "<pasta dos brutos>" <slug>`. O slug é curto, sem acento (ex. `sessao-2026-12-10`). Depois rode `bash "<lote>/brutos/preparar.sh"` em segundo plano: leva ~2–3 min por 10 min de bruto. Ele pula o que já existe.

**2. Estudar a sessão**
- Leia `brutos/mapas/<bruto>.txt` de todos os brutos (falas + ações) e veja as tiras em `mapas/tiras/` (Read).
- Monte no topo do `gerar_roteiros.py` a **biblioteca de ajustes conferidos**: `M_*` para martelo, `T_*` para mãos/estalo, com o trecho exato. Confira cada um no olho com `janelas.py`: tem que ser o ajuste acontecendo, com o rosto ou a reação quando houver.
- Liste os **momentos de ouro**: reação forte, "aliviou", "parou de doer", medida antes/depois, estalo alto, paciente quase dormindo, frases do quiropraxista que explicam em uma linha.

**3. Roteiros** (`roteiros/gerar_roteiros.py`, formato do exemplo do lote 1)
- **Série do caso** (2–3 partes: chegada/dor → testes → ajustes → resultado) + **vídeos temáticos** (uma pergunta ou mito cada: "estralar o dedo engrossa?", "quiropraxia vicia?", "quantas sessões?", "dormir bem", "torto na maca", "mais alto depois do ajuste"…).
- Cada vídeo segue esta ordem:
  - **0 — gancho flash-forward:** o melhor momento do próprio vídeo, 3–9 s, `zoom=1`, com faixa `G(...)`;
  - **problema** (fala, `A`);
  - **ajustes** (`C` ou biblioteca);
  - **alívio/resultado** (fala, `A`).
- Use 1–3 textos `H` por vídeo, no máximo.
- Respeite os **fatos da sessão**: medida, ordem e o que foi ajustado. Se o usuário corrigir um fato (ex. "o ajuste mudou a altura"), monte o vídeo para mostrar isso.
- Rode `$PY -I gerar_roteiros.py` (na pasta roteiros) e depois `$PY -I emendas.py` (na pasta do lote). Corrija os tempos até sair limpo.

**4. Render**
- Rode `bash render_lote.sh <nomes>` em segundo plano. Leva ~4–9 min por vídeo, e os trechos ficam em cache (`render/segs`).
- Para um teste rápido de um vídeo: `$PY -I montar.py roteiros/X.json --rascunho`.

**5. Revisão (obrigatória antes de entregar)**
- `bash folha.sh <nomes>` e **olhe cada folha**. Procure:
  - giro de câmera ou rosto de terceiro;
  - trecho repetido;
  - texto tampando rosto ou ação;
  - mais de ~25 s sem ajuste na tela;
  - se o gancho é forte.
- Na dúvida, dê zoom (`ffmpeg -ss t -t 4 ... fps=4,tile`).
- `render_lote.sh` já roda o `pico.sh`. Confira as linhas `PICO` e a loudness (-14 a -14,7 LUFS).
- Correção pontual: mexa só no roteiro daquele vídeo, guarde a versão anterior (`render/pre_*`) e renderize só ele.

**6. Entregar**
- **Onde:** os vídeos ficam em `processamento/estilos/quiropraxia/<slug>/entrega/`.
- **Resumo para o usuário:** quantos vídeos são, a duração de cada um, o que cada um mostra e o que foi corrigido na revisão.
- **Arquivos intermediários:** ofereça apagar `render/` (dezenas de GB) só **depois** de o usuário aprovar.

## Detalhes técnicos que já deram problema
- A transcrição às vezes "estica" uma palavra por segundos. O montador limita o fim de cada palavra a `0,35 + 0,11 × letras` s.
- Trechos contíguos do mesmo bruto (`out` == `in` do seguinte) colam sem ajuste nem fade: use isso para cortar e recomeçar no mesmo take.
- A posição automática dos textos usa rosto (Haar), movimento entre t e t+0,25 s e distância da preferência. Para fixar a altura, use `fixo=1` no `H`.
- O AAC passava do pico em ~metade dos vídeos. O `pico.sh` refaz só o áudio (limitador a 192 kHz) e copia o vídeo.
- Brutos HLG do iPhone: a conversão "direta" (`tin=bt709`) é a aprovada. A BT.2408 estourava a imagem.
