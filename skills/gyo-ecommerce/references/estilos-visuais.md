# Os 3 estilos visuais

Tudo em 1080 x 1920, 30 quadros por segundo, 15 a 24 s. Texto e produto dentro de x 120–888 e y 288–1248 (área livre dos botões do aplicativo). Um título por vez, grande, no alto.

## 1. Catálogo com contador
Para kit ou várias peças. Exemplo pronto para adaptar: [catalogo.html](../assets/exemplos/catalogo.html).

| Tempo | Cena | Função |
|---|---|---|
| 0 a 2 s | o kit inteiro, peças saltando na tela | prender |
| 2 a 4,5 s | uma peça por vez, fundo de cor diferente, contador 1/6 | quantidade |
| 4,5 a 7,5 s | a peça em uso | prova |
| 7,5 a 10,5 s | onde serve, uma situação por palavra falada | ampliar o uso |
| 10,5 a 13 s | medidas desenhadas sobre a peça | tirar dúvida |
| 13 a 16 s | kit de novo e chamada | clique |

- Mesmo enquadramento em todas as peças; só a cor do fundo muda.
- Trocas no ritmo da música, 0,4 s por peça; entrada com leve giro e assentamento suave.
- Contador grande, igual do começo ao fim. Guardar a peça mais bonita para o final.

## 2. Evolução por etapas
Para mostrar a peça melhorando ou sendo feita.

| Tempo | Cena | Função |
|---|---|---|
| 0 a 2,5 s | a peça pronta, no melhor ângulo | desejo |
| 2,5 a 4 s | corte para o começo: a ideia, o desenho ou o problema | choque |
| 4 a 15 s | uma etapa a cada 2 a 3 s, com nome curto e barra de progresso | curiosidade |
| 15 a 18 s | começo e fim lado a lado, mesmo enquadramento | prova |
| 18 a 22 s | chamada | clique |

- Título em bloco no alto: nome da etapa grande, efeito embaixo, pequeno.
- A barra anda a cada etapa e completa só no fim. Uma etapa "ainda falta..." antes da última.
- Só mostrar etapa que existe de verdade na produção.

## 3. Explicação animada
Para tamanhos, modelos ou dúvida de uso. Exemplo pronto e aprovado: [explicacao.py](../assets/exemplos/explicacao.py).

**Versão curta aprovada (21 s):** produto em uso e o benefício → "Sabe como?" → como funciona, em 3 passos → onde usar, uma palavra por foto → limite honesto ("só não exagera no peso, tá?") → escolha da cor → chamada.

| Tempo | Cena | Função |
|---|---|---|
| 0 a 3 s | a pergunta grande na tela, com a peça já em movimento | prender |
| 3 a 7 s | "parece igual, mas não é": a diferença que importa | tensão |
| 7 a 17 s | opção por opção, com rótulo apontando a parte e para quem serve | ensinar |
| 17 a 20 s | o erro que faz comprar errado e como evitar | utilidade |
| 20 a 24 s | resposta da pergunta e chamada | clique |

- Câmera contínua, quase sem corte seco; um dado novo a cada 3 s.
- **Uma** cor de destaque para o que importa. Número grande com unidade.
- Legenda de uma linha com a palavra falada destacada, ou uma palavra por vez.
- Selo "Imagem ilustrativa" onde for animação.

## Formatos extras
Entram só como variação. A primeira escolha continua sendo explicação animada ou evolução por etapas, os dois mais bem avaliados.

**O objeto fala** (aprovado como variação) · exemplo: [objeto-fala.py](../assets/exemplos/objeto-fala.py). O objeto que sofre o problema conta a história em primeira pessoa: "Oi, eu sou o seu celular. E toda noite você me perde..." → o produto chega → alívio → aviso honesto → cores → chamada dita por ele. Rosto simples (olhos que piscam e boca) só no objeto que não é o produto; texto em balão de fala; expressão muda de triste para feliz.

**Jogo da pausa** (não usar na Shopee: avaliado como fraco para conversão lá; em outra rede, só se a pessoa pedir) · exemplo: [jogo-da-pausa.py](../assets/exemplos/jogo-da-pausa.py). Para kit: "Pausa o vídeo, e o que parar na tela é o primeiro que você vai fazer!" → 2,5 s de roleta → "qual saiu pra você?" → o kit → como usa → chamada. Fundo e moldura fixos, só a peça troca, no máximo 6 vezes por segundo. O silêncio da roleta entra no roteiro.json: `"espera": {"1": 2.6}` (segundos depois do bloco 1).

## Produto sempre realista
- Usar a foto ou a filmagem real, recortada e limpa. Movimento leve por cima: aproximar, girar pouco, sombra, encaixe.
- Não redesenhar nem modelar o produto em 3D digital: isso já foi reprovado. Animação é para fundo, texto, medida e cenário.
- Peça e fundo com a mesma luz e o mesmo tom; borda de recorte sem halo.
- Cor pintada por cima da foto: avisar no relatório para a pessoa conferir com a peça real.
- Pessoa de banco de vídeo não é cliente: nunca apresentar como depoimento.
