---
name: dra-patricia
description: Edita vídeos da Dra. Patrícia (brutos em vídeos-brutos/DRA Patricia/) no estilo aprovado pelo operador em 15/12/2026: legenda branca/amarela Poppins, motion liquid glass, B-roll e fotos de banco, zooms, SFX sutis, só a voz dela. Use ao editar, refazer ou revisar qualquer vídeo dela ("vídeos da doutora", "Dra. Patrícia", "mesmo estilo dos vídeos dela"). Só vale para ela; não leve este estilo para outros clientes.
argument-hint: "[arquivo(s) bruto(s) ou pedido]"
---
# Dra. Patrícia: padrão de edição aprovado
Pedido: $ARGUMENTS. Segue `maestro/PROCESSO-VIDEO.md` (direção do OpenMontage); a **receita abaixo** entra quando o operador pedir o estilo dela. Fatos e restrições dela: `clientes/dra-patricia/FATOS.md`. Passo a passo longo, tipos de motion e armadilhas: `maestro/modelos/talking-head-remotion/README.md`. Aprendizados: `conhecimento/` (princípios, preferências, correções). Leia esses três antes de começar.

## Estilo (não negociável, aprovado)
Branco + amarelo pastel `#FCF598`; Poppins; legenda de 1-3 palavras acima da cabeça (palavra falada em amarelo), some só onde o motion repete o texto; motions em liquid glass entre y≈1000-1400 (chips à direita a partir de y≈520; fora da interface do Reels), entradas suaves com desfoque; push-in e zoom lateral (rosto de lado, título no espaço livre); B-roll Mixkit com ligação direta ao que ela diz; SFX sutis e coerentes com a imagem; música baixa; cor original. **Edição nunca "básica"**: todo vídeo tem B-roll, motion, zoom e SFX.

## Ordem de trabalho
1. **Job por bruto** (`job.py novo --cliente "DRA Patricia"`), nomes finais `video-N_assunto` (N pela ordem dos brutos).
2. **Entender a gravação antes de cortar:** transcrever (faster-whisper com palavras); ver quadros do bruto nos momentos de fala; ler a intenção que o operador deu. Anotar **para onde ela aponta/olha** e se há **take de reação silencioso ou fala de abertura** ("Gente, isso me incomoda demais.").
3. **Separar vozes** quando há ditado: `rajadas_voz.py` + `transcrever_rajadas.py` (voz aguda = ela). Último take bom de cada frase; tirar início refeito e autocorreção; blocos com as duas vozes juntas viram take manual medido na forma de onda.
4. **spec.json → base limpa:** `montar_legendado.py <job> <spec> --saida base_limpa.mp4 --limpo`; depois `transcrever_base.py` e **ler o texto da base inteira**: voz de quem grava, frase duplicada, palavra cortada, retake. Corrigir e refazer a base antes de gastar render.
5. **roteiro.json → `gerar_projeto.py`:** B-roll da biblioteca (`biblioteca/broll/CATALOGO.md`), motions (`titulo_lateral, cartao, stat, numero, comparacao, chips, pares, imagem, ondas`), **imagem de banco quando ela aponta ou cita algo visual** (`biblioteca/imagens`, do lado em que ela aponta; crédito da licença no cartão). Texto de motion só da fala dela.
6. Conferir quadros (`remotion still`), render `--concurrency=4`, `qa.py`, `conferir_legenda.py`, revisão visual de 16 quadros, `fechar_video.py` (revisão + QA + entrega).
7. Relatório curto: o que foi feito, o que **não** foi verificado (escuta, dados médicos, palavras duvidosas), pendências. Aprovação é do operador.

## Cuidados que já custaram retrabalho
Voz de quem grava no início/fim do corte; fim de palavra cortado (conferir energia do áudio); micro-pausa que descarta a última palavra; frase duplicada (ditado + repetição); esquecer abertura/reação; ignorar gesto de apontar; legenda sobre foto; motion baixo demais; "Ele" maiúsculo no meio da frase.
Vários vídeos: entregar **um primeiro** para o operador aprovar, depois os outros. Nova entrega do mesmo vídeo substitui a última versão (`entregar.py`; `--nova-versao` mantém a anterior).
Aprendeu algo novo ou levou feedback? Registre em `conhecimento/` (com data e escopo) e atualize esta skill se a receita mudar.
