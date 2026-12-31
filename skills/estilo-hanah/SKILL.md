---
name: estilo-hanah
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. ESTILO HANAH - faz vídeos IDÊNTICOS aos Reels da criadora Hanah Franklin (estudados em 10/12/2026), com ferramentas próprias e sem seguir regras de outras skills nem do manual - grande-angular perto, cor quente e contrastada, legenda branca em negrito de ~37 px com 1 a 4 palavras abaixo do queixo, títulos de palavra-chave em negrito itálico misturado com serifa itálica, pilares numerados ("1. efeito jornada"), provas de Reels em cartão arredondado sobre fundo desfocado, vazamento de luz e chicote nas viradas, ~21 cortes por minuto, batida de 120 a 170 BPM que troca de faixa nas viradas, voz ~10 dB acima da música, roteiro de gancho com número + 3 pilares + CTA de comentário. Use quando o usuário pedir "estilo Hanah", "no estilo da Hanah", "igual à Hanah", "idêntico à Hanah" ou mandar bruto pedindo esse visual; também para escrever roteiro nesse molde.
---

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.
>
> **Neste ambiente:** o processo é o do `maestro/PROCESSO-VIDEO.md`; daqui vêm o estilo, a montagem e as ferramentas. O trabalho fica em `processamento/estilos/`, os vídeos prontos em `entrega/` dentro dele, e a entrega final sai pelo `maestro/ferramentas/entregar.py`. Se um guia citado em `referências/` não existir neste computador, valem os números desta skill.

# ESTILO HANAH

**Objetivo: vídeo idêntico ao da Hanah.** O usuário decidiu em 10/12/2026: *"É para fazer idêntico tudo ao vídeo dela! Para esse estilo hanah, não precisa se basear nem seguir nenhuma regra de skill já criada. Quero ter vídeos idênticos aos dela."*

O que isso muda:
- **A única regra deste estilo é o vídeo dela**, registrado no `GUIA_DE_ESTILO.md`. Não se aplicam `PROCESSO-VIDEO.md`, a skill `formatos` nem as preferências gerais que contrariem o estilo. Exemplos do que deixa de valer:
  - a voz 24 dB acima da música (aqui é **~10 dB**, como nos vídeos dela);
  - a cor do bruto (aqui vai **a cor dela**, `hanah.COR`);
  - a legenda de 2 a 5 palavras (aqui é de 1 a 4, pequena).
- **O pedido atual do usuário** ainda vence o guia.
- **Na dúvida sobre qualquer detalhe**, abra as referências (`referências/ESTILO HANAH/`) e faça igual ao que se vê.

Valem só os limites de segurança e de lei do `CLAUDE.md`:
- **não usar imagem, voz ou música dos vídeos dela.** Mesmo estilo, outra gravação, faixas parecidas e livres;
- **não pôr na boca do cliente os nomes dos produtos dela** ("Formação Criador Criativo", "comunidade CDF"): seria se passar por ela. O jeito de falar e a estrutura podem ser iguais;
- **não inventar** prova, print, número nem depoimento;
- **pedir confirmação** antes de apagar, publicar ou gastar.

| Arquivo | Quando abrir |
|---|---|
| `referências/ESTILO HANAH/GUIA_DE_ESTILO.md` | se existir neste computador; sem ele, os números estão neste arquivo, no `ROTEIRO.md` e no `ferramentas/hanah.py` |
| `referências/ESTILO HANAH/`, se existir | para comparar o seu vídeo com o dela |
| `ROTEIRO.md` | ao escrever ou reorganizar a fala |
| `ferramentas/hanah.py` | o kit visual (CSS, animações, legenda, cor) |
| `ferramentas/fabrica/` + `fabrica/CAMPOS.md` | a fábrica própria: corte, legenda, HTML, render e mix; todos os campos de um vídeo |

## Passo a passo
1. **Ver o bruto e escolher o molde** no `ROTEIRO.md`: análise em 3 pilares, tutorial, história pessoal, esquete ou desafio. Anote os momentos de ouro e as provas que existem. Se pedirem roteiro, siga o `ROTEIRO.md`.
2. **Criar o projeto, em segundo plano:**
   ```bash
   bash ~/.claude/skills/estilo-hanah/ferramentas/novo.sh "<pasta ou arquivo do bruto>" <slug>
   ```
   Cria `processamento/estilos/estilo-hanah/<slug>/` com:
   - a fábrica, o `hanah.py` e as fontes;
   - a transcrição do Parakeet em `brutos/<id>.json`;
   - a folha de quadros;
   - a cor dela já aplicada em cada bruto.

   A saída vai para `processamento/estilos/estilo-hanah/<slug>/entrega/<grupo>/`.
3. **Plano** em `PLANO.md`, uma linha por bloco: **tempo → fala → plano (médio, fechado ou aberto) → título ou número → prova em cartão → transição → efeito → música da seção**. Mostre o resumo ao usuário e siga.
4. **Montar o `videos.py`**, com o molde abaixo, e rodar na pasta do projeto, com `PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe`:
   - `$PY fab.py corte <id>`: gera o vídeo cortado e a voz;
   - `$PY fab.py html <id>`: gera o `index.html` e imprime as legendas. Confira se cada grupo tem de 1 a 4 palavras;
   - `bash foto.sh <id> 0.1,3,8 260`: gera a folha de quadros. **Ponha ao lado da folha da referência e compare**;
   - `bash render.sh <id>`: renderiza. Usa a placa de vídeo, se o PC tiver;
   - `$PY fab.py som <id>`: faz a mixagem e grava o MP4 final.
5. **Conferir** com a revisão do `ROTEIRO.md` e as tabelas deste arquivo. Transcreva o final e compare com a fala.

Não rode `corte` e o render ao mesmo tempo. Nunca mate todos os `ffmpeg`.

## Molde do `videos.py`
```python
from hanah import PALCO, CSS, JS, LEG, COR, titulo, numero, selo, chip, cartao
VIDEOS = [dict(
    id="v1", grupo="<assunto>", arq="<assunto>", titulo="<assunto>", desc="", bruto="<id do bruto>",
    cortes=[(1.20, 4.10), (4.16, 8.30), ...],          # (entra, sai) em s do bruto; 1 plano a cada ~3 s, corte na respiração
    fim=0.0,                                           # fim da fala + 0,3 s
    leg=dict(LEG),                                     # topo y=945 (abaixo do queixo); ela afastada: dict(LEG, y=520)
    html=PALCO
        + titulo("t1", [("s", "1 milhão de"), "|", ("g", "views")], x=230, y=170)
        + numero("n1", 1, [("g", "efeito"), "|", ("f", "jornada")], x=60, y=1250)
        + cartao("c1", "prova1.mp4", t=11.92, dur=2.6),  # t = tempo no VÍDEO em que entra (igual ao hCartao); copie a mídia para v/<id>/assets/
    css=CSS,
    js=JS + "hTitulo('#t1',@2.40@,1.6);hSoco(@4.16@,1.12);hLuz(@8.48@);hChicote(@8.48@);hSoco(@8.48@,1);hNumero('#n1',@9.60@,2.0);hCartao('#c1',@11.92@,2.6);",
    musicas=[("digital-clouds", 0, 0.0), ("stylz", 0, 8.4)],  # (faixa, início na faixa, entra no vídeo em s): troca nas viradas
    sfx=[("ding", "@2.40", -10), ("ding2", "@9.60", -9), ("pop2", "@11.92", -8)],
)]
```
- `@35.60@` vira o tempo do vídeo em que o bruto está em 35,60 s.
- `voz_acima`: o padrão é 10 dB, como nela.
- Título atrás da pessoa: `recorte=[(a, b)]`, em tempo do vídeo, e no html `'<div style="position:absolute;inset:0;z-index:25">{REC0}</div>'`.
- Todos os campos (velocidade, enquadrar bruto horizontal, b-roll, tirar palavra da legenda) e as armadilhas já resolvidas: `fabrica/CAMPOS.md`.

## Peças do kit (`hanah.py`)
| Peça | Como se usa | Como ela usa |
|---|---|---|
| `LEG` | legenda: negrito 37 px, branca, sombra curta, seca | sempre, de 1 a 4 palavras, abaixo do queixo ou acima da cabeça |
| `COR` | cor quente e contrastada (já no `projeto.py`) | sempre |
| `titulo(id, partes, x, y)` + `hTitulo` | `s` pequeno, `g` grande em negrito itálico, `gg` maior, `f` serifa itálica, `o` laranja em caixa alta, `os` texto pequeno do selo; `"|"` quebra a linha | palavra-chave da frase, de 1 a 3 por bloco, no terço de cima |
| `numero(id, n, partes)` + `hNumero` | "1." enorme com o nome do pilar | início de cada pilar |
| `selo` + `hTitulo(..., {deriva:false})` | linha branca + palavra laranja | série ou desafio (ref6) |
| `chip` + `hChip` | caixa branca com texto preto em itálico | "3 dias atrás" (ref2) |
| `cartao` + `hCartao` / `cartao(..., meia=True)` + `hMeia` | prova em cartão de 860 px sobre fundo desfocado; tela dividida | toda prova: Reels, print, comentário |
| `hLuz(t)` | vazamento de luz laranja ou vermelho | virada de assunto |
| `hChicote(t, ±1)` | borrão lateral, com `wh` | virada ou mudança de lugar |
| `hSoco(t, 1.12)` / `hSoco(t, 1)` | zoom seco | alternar a cada jump cut |
| `hPB(a, b)` | preto e branco | confissão, pausa dramática |
| `hTreme(t)` | câmera na mão por 0,4 s | susto, gancho |

**Sons** (medido nas 9 referências: o mais comum é o **ding**, depois **pop** e **click**; whoosh só 2 vezes em 9 vídeos). Quase todos caem **quando entra um texto ou título**, não no corte:
- **ding** (sininho de glockenspiel, `sfx/ding.wav`): entrada de título, palavra-chave, número. É o som principal, de 5 a 9 por vídeo;
- **ding2** (duas notas subindo): número grande, revelação, "1.", "2.", "3.";
- **pop** ou **pop2**: cartão de prova, print, etiqueta;
- **clique** (`sfx/clique.wav`): toque na tela em tutorial de app;
- **wh** (whoosh): **raro**, no máximo 1 por vídeo, numa virada grande com chicote.

São de 11 a 35 por vídeo (mediana ~15). Os sons novos foram feitos com o earshot em 10/12/2026 e são livres.

**Música:** use as faixas de `fabrica/musica/LEIA-ESTILO-HANAH.md` (120 a 170 BPM), trocando de faixa a cada virada (4 a 7 seções), com batida mais pesada no CTA. Faixa nova só com licença livre.

**Cortes:** só 25 a 33% dos cortes caem em pausa da fala (medido). Corte colado, tirando a respiração, e muitas vezes no meio da frase, entre duas ideias.

## O que já se sabe
- **10/12/2026:** estilo criado com base em 9 referências. A fábrica própria foi testada de ponta a ponta com um bruto sintético (voz do Windows): corte, legenda, títulos, número, cartão, luz, chicote, música em 2 seções e mix.
- **10/12/2026:** o usuário pediu vídeos **idênticos** aos dela e livres das outras regras.
- Ainda não houve vídeo real aprovado. Correção do usuário entra **aqui** e no guia, com a data.
