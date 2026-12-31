# Campos e comandos da fábrica (cópia própria do ESTILO HANAH, 10/12/2026)

No estilo Hanah valem os números do `GUIA_DE_ESTILO.md` dela, não as regras gerais citadas abaixo.

A fábrica é uma ajuda, não um limite: o `html` e o `js` de cada vídeo são livres, e um formato que ela não cubra pode ser feito por fora (ffmpeg, HyperFrames puro).

**Começar:** `bash ~/.claude/skills/estilo-hanah/ferramentas/novo.sh "<pasta ou arquivo>" <slug>`, em segundo plano. Cria `processamento/estilos/estilo-hanah/<slug>/` com a folha de quadros, a transcrição e `brutos/<id>.info.txt` (tamanho, fps, áudio). Escreva ali o `PLANO.md`.

`PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe`, na pasta `processamento/estilos/estilo-hanah/<slug>/`:

| Comando | Faz |
|---|---|
| `$PY fab.py corte <id>` | `v/<id>/assets/ela.mp4` e `voz.wav`, já em sincronia (1 a 2 min por vídeo) |
| `$PY fab.py html <id>` | `index.html` e imprime as legendas: **leia e ajuste as quebras** |
| `bash foto.sh <id> 0.1,3,8 260` | `check` + quadros em `v/<id>/folha.jpg` |
| `$PY junta.py a0+a1 a2` | junta folhas em `folha.jpg` |
| `bash render.sh id id ...` | um por vez, em segundo plano; ver `render.log` |
| `$PY fab.py som <id>` | mix e MP4 final (`sosom` = só o áudio) |

Não rode `corte` e render juntos: o PC engasga. Nunca mate todos os `ffmpeg`, porque isso derruba o render.

## `projeto.py`
`BRUTOS["IMG_x"] = dict(arq, cor, fix)`. `fix` corrige a transcrição pelo tempo de início da palavra: `{118.08: "psílio."}`; `""` junta na palavra anterior.

## Campos de um vídeo (`videos.py`, lista `VIDEOS`)
| Campo | Uso |
|---|---|
| `id`, `grupo`, `arq`, `titulo`, `desc` | identificação, pasta e nome de saída |
| `bruto` | chave de `BRUTOS` |
| `cortes` | `[(entra, sai), ...]` em segundos do bruto, na ordem do vídeo |
| opções do corte | `(entra, sai, dict(vel=2, x=.3, y=.5, zoom=1.2, bruto="outro", mudo=True))`. `x` e `y`, de 0 a 1: para onde o quadro vertical olha num bruto horizontal. `bruto`: trecho de outro arquivo |
| `audio` | `"real"`: som do lugar (processo, ASMR, evento), sem tratar como voz nem abaixar a trilha |
| `fim` | duração: fim da fala + 0,3 a 0,5 s |
| `ini` | a fala começa depois (ex.: quiz) |
| `recorte` | `[(a, b)]`: pessoa recortada, para texto passar atrás (`{REC0}`) |
| `extras` | `[(nome, entra, duração)]`: plano mudo do bruto, `{X:nome:início:duração}` |
| `html`, `css`, `js`, `fundo` | o desenho. `{ELA}` = o vídeo já cortado, seja qual for o assunto; ponha dentro de `.cam` |
| `leg` | `y`, `css`, `destaque`, `max`, `forte`, `quebra` (tempos do bruto), `tira`, `modo`: `palavra`, `pop` ou `seco` |
| `musica` | `(arquivo, início, dB, quanto abaixa sob a voz)`. Com fala, o volume é automático e o `dB` é ignorado; ele só vale em vídeo sem fala ou com `audio="real"` |
| `musicas` | `[(faixa, início na faixa, entra no vídeo em s), ...]`: troca de faixa nas viradas, como a Hanah (substitui `musica`) |
| `voz_acima` | quantos dB a voz fica acima da trilha; padrão **10**, como nos vídeos da Hanah |
| `sfx` | `(som, tempo ou "@tempo do bruto", dB, {corta, d, pico})` |

No `html`, `css` e `js`, `@35.60@` vira o momento do vídeo em que o bruto está em 35,60 s; `@35.60#2@` é o segundo uso do mesmo trecho.

**JS pronto:** `camera([[t, escala, duração, x, y]], 'origem')`, `foco`, `some`, `conta`, `traco`, `quadro(f, fim)` para canvas, `prog`, `H(n)` (sorteio fixo).
**Sons:** wh, wh2, wh3, boom, rise, hit, tap, agua, snap, check, relogio, sino, lapis, digita, roleta, pop.

## Receitas por tipo de material
- **Sem fala:** deixe `leg` de fora; textos no `html`, com tempos em segundos do vídeo. `fim` = fim dos cortes.
- **Time-lapse:** `vel` alto com `mudo=True`; acima de 2× o som não acompanha a imagem.
- **Horizontal que não cabe em pé:** gere à parte um MP4 com a imagem inteira e use numa janela.
- **Resultado primeiro:** repita o trecho final como primeiro corte (`@tempo#2@` acha o segundo uso).
- **Ciclo sem emenda (P8):** último quadro parecido com o primeiro, `fim` sem sobra.

## Armadilhas já resolvidas
- A `cor` aplicada é a do bruto principal do vídeo, mesmo em cortes que vêm de outro arquivo.
- Em janela: `#jan .cam{inset:auto;left:..;top:..}`, com `inset:auto` **antes** de left/top.
- Deslocar a câmera para baixo sem faixa preta: `y ≤ (escala − 1) × origemY × 1920`.
- Não animar `top`, `left` ou `letterSpacing`: treme. Use `x`, `y`, `scale`.
- `font:` apaga `font-variant`; os números alinhados já são forçados no modelo.
- Depois da última fala, a imagem congela: mantenha o respiro curto.

## Aprendido no lote de 7 brutos (09/12/2026)
- **Alguém lê o texto e ela repete.** A transcrição mistura as duas vozes. Rode `$PY -I frases_dela.py <id> so` (na pasta `brutos/`, copie de `ferramentas/`): mostra frase a frase só as falas da pessoa da câmera (voz mais aguda e mais alta). Em regra, use a última tentativa.
- **Dois transcritores.** O Whisper pode pular trechos inteiros; o Parakeet (`hyperframes transcribe audio/<id>.wav --language pt --json -d pk/<id>`) pega tudo e marca melhor o tempo, mas erra nomes. Use o Parakeet em `brutos/<id>.json` e corrija nomes com `fix`.
- **Fim de corte:** `fimfala.ajusta(bruto, cortes)` estende cada corte até a voz acabar de verdade (medido no áudio) e não deixa entrar palavra de outra tomada. Palavra solta de tomada vizinha na legenda: `leg["tira"] = [início da palavra]`.
- **B-roll de fora:** `{B:nome:@t@:dur}` no html usa `broll/prep/<nome>.mp4` (vertical, 30 qps, mudo). `ferramentas/mixkit.py` busca e baixa só itens com "Stock Video Free License" e anota em `CREDITOS.txt`. O site limita acessos: uma busca por vez.
- **Gancho com título atrás da pessoa:** palavra grande com até ~120 px quando a cabeça está alta no quadro; confira o quadro 0.
