---
name: gyo-falado
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. GYO FALADO - edita vídeo vertical 9:16 de uma ou duas pessoas falando (dica, lista, explicação, "qual a diferença", tendências) em estilo editorial, com legenda discreta, títulos grandes, cor igual à do vídeo já aprovado do cliente e motion graphics em 3D que explicam o que está sendo dito, na frente e atrás das pessoas. Traz modelo de montagem, cenas 3D prontas e ferramentas de transcrição, recorte, batida e conferência. Sugira quando pedirem para editar vídeo falado, vídeo de lista ("5 tendências", "3 erros"), vídeo de especialista ou de loja com alguém explicando, motion graphics em 3D sobre fala, ou "igual ao das estampas". Não use para vídeo de produto da Shopee ou TikTok Shop (gyo-ecommerce) nem para cobertura de evento.
---

# GYO Falado

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.

Complementa `maestro/PROCESSO-VIDEO.md`: a ordem das etapas e das skills continua a de lá. Aqui está **como** fazer cada uma ficar boa neste tipo de vídeo. Pedido na conversa vence; fatos, cor e preferências do cliente vêm de `clientes/<cliente>/FATOS.md`.
`$S` = pasta desta skill. `$PY` = `~/ferramentas-video/whisperx/Scripts/python.exe`. Rodar da pasta do job.

## 1. Ouvir antes de decidir
1. `$PY $S/scripts/transcrever.py <bruto> analise/p.json` e uma folha de quadros do bruto inteiro.
2. Separar as falas: tema, itens, fechamento. Entre takes repetidos, ficar com o **último completo e sem tropeço**.
3. **Quem está falando?** Conferir a boca nos quadros. Voz de quem filma ("ação", "ótimo", "pode falar") nunca entra, nem na legenda.
4. **A conta fecha?** Se a pessoa diz "5" e gravou 6, não esconder nem mudar a fala: numerar 1 a 5 e apresentar a última como bônus, e avisar no relatório.
5. Nome técnico falado errado pela transcrição: pesquisar a grafia certa para legenda e título.

## 2. Cortar a fala
- Cortar no silêncio medido no áudio, não no tempo da transcrição (erra até 0,5 s).
- Transcrever de novo o áudio já cortado **antes** de montar. Só seguir com a frase completa.
- Depois da última fala, só música.
- Cor: se o cliente já tem vídeo aprovado, aplicar o mesmo arquivo de cor (`.cube`) e comparar lado a lado.

## 3. Um motion para cada ideia
Ler [references/cenas-3d.md](references/cenas-3d.md). A regra: **o 3D mostra a definição que a pessoa está falando**, na palavra em que ela fala. Se tirar o som e a cena não explicar nada, trocar a cena.
- Alternar cena que cobre a tela com 3D **atrás das pessoas**: o rosto continua aparecendo e o vídeo respira.
- Primeiro o nome dito com o rosto na tela (cerca de 1 s) e o título; depois a cena.
- Abertura: objeto 3D e promessa escrita já no **quadro 0**. Fechamento: reunir tudo que foi mostrado e fazer a pergunta final.

## 4. Montar
Partir de [assets/exemplos/montagem.py](assets/exemplos/montagem.py) e [assets/exemplos/cenas-3d.js](assets/exemplos/cenas-3d.js). O exemplo usa a fonte Palatino do próprio computador (copiar de lá; não distribuir) e `gsap`, `three` e `cenas-3d.js` em `hf/assets/lib/`.
- **Legenda base:** uma linha, minúscula, 33 px, caixa preta a 45%, a 1287 px do topo, igual ao que foi dito. Sobre cena clara ou cheia, caixa mais escura.
- **Títulos:** serifada negrito branca, 124 a 148 px, com escurecimento suave no topo; linha pequena em cima ("item 2 de 5").
- **Câmera:** aproximação lenta, com o centro em quem fala; enquadramento diferente a cada corte.
- **3D atrás:** `$PY $S/scripts/recorte.py hf/assets/base.mp4 hf/assets/f1.webm <quadro> <quantos>` só nos trechos necessários.
- **Prévias:** `python $S/scripts/previas.py hf analise/previa.jpg 0,1.7,3.6`. Olhar cada cena no começo, no meio e no fim antes de renderizar.

## 5. Som
- `$PY $S/scripts/batida.py <cortes> <músicas>` acha a música e o ponto de início em que os cortes caem na batida. Mudar o início da música, nunca a fala. Erro abaixo de 0,05 s é ótimo.
- Mixar com `skills/gyo-ecommerce/scripts/mixar.py`: -14 LUFS, música cerca de 12 dB abaixo da voz (`musica_db` -25.7) e `"voz_natural": true`, que deixa a voz gravada como veio. Sem efeito sonoro nas transições, salvo pedido.

## 6. Conferir e entregar
1. `qa.py`; `$PY $S/scripts/pisca.py render/vN.mp4` (vazio = sem piscada); quadros antes e depois de cada corte.
2. **Ampliar os recortes**: braço, mão, cabelo e mesa. É onde o defeito passa despercebido.
3. Ver as pontas dos objetos 3D quando se mexem (textura que acaba, base solta no ar).
4. Transcrever o vídeo final. Frase estranha sobre a música, no fim, costuma ser invenção do transcritor: conferir que ali não há voz.
5. Correção pequena: comparar com a versão anterior e provar que só mudou o que foi pedido.
6. Registrar licenças em `analise/licencas.md` e entregar com `entregar.py`.

O que já deu certo e errado: [references/aprendizados.md](references/aprendizados.md).
