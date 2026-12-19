# Modelo: vídeo de fala com B-roll, motion, zoom e legenda animada (Remotion, modo atelier do OpenMontage)
Aprovado pelo operador em 15/12/2026 (vídeo da perimenopausa, "aprovadíssimo"). Visual: branco + amarelo `#FCF598`, Poppins, liquid glass, entradas suaves com desfoque, SFX sutis e coerentes.
Ponto de partida, não molde: cada vídeo ganha B-roll, motion e câmera próprios do assunto.

## Fluxo rápido (de bruto a vídeo)
Tempo medido neste notebook (4 núcleos): preparar 10-20 min de autoria + base 3-5 min + render ~0,25× a duração do vídeo em minutos (73 s ≈ 15 min).
1. **Job e análise.** `job.py novo` → transcrição local com palavras (faster-whisper large-v3-turbo; ver FERRAMENTAS.md) em `analise/transcricao.json`.
2. **Quem fala.** Se há ditado/direção na gravação: `rajadas_voz.py` (voz aguda = a pessoa filmada; grave = quem dita) e `transcrever_rajadas.py`. Em gravação com ditado, quem dita lê a frase e a pessoa repete. **Só entra a voz de quem apresenta**, o último take bom de cada frase.
3. **`timeline/spec.json`** (takes por tempo, por frase `{"de","ate","apos"}` ou manuais `{"t":[a,b],"texto":...}`) → `montar_legendado.py <job> <spec> --saida base_limpa.mp4 --limpo`.
   - O montador encaixa início e fim de cada take nos **silêncios reais** do áudio (a transcrição erra o fim de palavra em 0,1-0,5 s) e corta pausas longas.
   - Lê `timeline/alertas.txt` (repetição/autocorreção/corte no meio da fala) e roda `transcrever_base.py`; **ler o texto da base inteira** antes de seguir (início refeito tipo "busque aqui, busque atendimento", autocorreção, voz de quem grava no começo: "A gente corta, né?").
4. **`timeline/roteiro.json`** (âncoras por frase; ver `gerar_projeto.py` no topo do arquivo) → `gerar_projeto.py <job>`. Gera `remotion/` com câmera automática (push-in alternado por trecho + zoom lateral 1,55× em títulos laterais e listas), B-roll, motion, legendas e SFX; registra licenças no job.
5. **Conferir quadros** (`npx remotion still src/index.ts Gyo out.png --frame=N --scale=0.3`) nos pontos com motion e B-roll.
6. **Render:** `npx remotion render src/index.ts Gyo ../render/x.mp4 --codec=h264 --crf=18 --audio-bitrate=192k --concurrency=4`.
7. **QA** (`qa.py`), `conferir_legenda.py`, revisão visual de 16 quadros, `revisao.json`, `entregar.py`.

## Tipos de motion (`roteiro.json` → `motion[].tipo`)
`titulo_lateral` (frase branca + palavra-chave amarela em caixa alta; rosto vai para o lado) · `cartao` (kicker, destaque, barra/linha do tempo, rodapé) · `stat` (número contando) · `numero` (item numerado de lista) · `comparacao` (2 colunas) · `imagem` (foto de banco com rótulo e crédito: lateral, no lado em que a pessoa aponta, ou no topo; zoom lateral automático) · `chips` (pílulas de vidro à direita, entram no tempo da fala) · `pares` (linhas em cartão, entram no tempo da fala) · `ondas` (ilustrativo).
Regras: texto do motion sai da fala (nunca inventar número ou dado); legenda some só onde o motion repete o texto (`oculta_legenda`); motions entre y≈1000 e y≈1400 (fora da interface do Reels), chips a partir de y≈520 à direita; 3-6 motions e 4-6 B-rolls por minuto; B-roll só com ligação direta ao que é dito.

## Imagens de banco (conteúdo que o operador pediu ver)
`biblioteca/imagens/` (Wikimedia Commons; `LEIA-ME.md` explica busca, licença e crédito). Motion `imagem`: `{"tipo":"imagem","lado":"left|right|topo","imgs":[{"id","label","quando","pos"}],"legenda_top":490}`. Gesto de apontar = imagem do lado dela. Antes de montar: ver quadros do bruto nos momentos de fala.

## B-roll
`biblioteca/broll/CATALOGO.md` (+ `miniaturas.png`): 69 clipes Mixkit (licença comercial livre, sem atribuição). Escolher por número em `broll[].clip`. Acervo cresce com OpenMontage `direct_clip_search` (`sources=["mixkit"]`; o venv do OpenMontage precisa de `beautifulsoup4`; Coverr pede chave; Pexels/Pixabay pedem chave gratuita).
SFX: `sfx/*.wav` (gerados no earshot, livres): `whoosh_suave`, `titulo`, `chip`, `contador`, `pilulas`, `caneta`, `vidro`, `relogio`. Novos efeitos: `earshot make`.

## Armadilhas já resolvidas
- Dois falantes colados no mesmo trecho: a transcrição junta o ditado e a repetição e erra os tempos; usar takes manuais medidos na forma de onda.
- Zoom lateral: escala 1,55 com deslocamento ≤ 290-310 px (maior mostra borda preta).
- `backdropFilter` de vidro sobre blusa branca some: vidro escuro (`brightness(0.62)` + fundo `rgba(22,20,24,.40)`).
- Render: `--concurrency=4` é ~20% mais rápido que o padrão; não rodar ffmpeg pesado ao mesmo tempo.
- node_modules: junction para `OpenMontage/remotion-composer/node_modules` (o gerador cria).
