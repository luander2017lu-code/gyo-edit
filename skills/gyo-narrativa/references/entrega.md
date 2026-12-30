# Escrever e entregar

Índice: estrutura por duração · fala e texto · direção de cena · prompts de IA · chamada · formato de saída.

## 1. Estrutura por duração
Ponto de partida, não régua. Encurtar é juntar partes e trocar explicação por imagem, nunca falar mais rápido.

| Duração | Perguntas abertas | Tentativas | Caminho | Maior risco |
|---|---|---|---|---|
| 15 s | 1 | 1 | 0–1 promessa · 1–4 o que está em jogo · 4–11 prova · 11–15 payoff que emenda no começo | confusão por falta de contexto |
| 30 s | 1 + 1 menor | 2 | 0–3 gancho · 3–8 quem e o quê · 8–18 tentativas, com "mas" no meio · 18–23 preço ou fundo do poço · 23–30 payoff e chamada | explicar falando |
| 45 s | 1 + 1 ou 2 menores | 2 | 0–3 gancho · 3–9 situação · 9–21 duas tentativas, com "mas" no meio · 21–32 virada mostrada · 32–37 prova (sem caso real, um passo que a pessoa consiga fazer) · 37–45 payoff e chamada | convite que parece anúncio |
| 60 s | 1 + 2 menores | 2 ou 3 | 0–3 gancho · 3–10 mundo e o que se planta · 10–15 decisão · 15–35 tentativas com pequenas entregas · 35–45 a aposta sobe · 45–52 descoberta · 52–60 prova e última imagem | meio repetido |
| 3 min | 1 + uma por bloco | 3 ou mais | 0–10 cena forte e promessa · até 30 situação · até 90 tentativas · 90 virada falsa · até 135 pressão · até 165 decisão e prova · até 180 fecho | esquecer a promessa |

**Duração no meio do caminho** (20 s, 40 s): partir da duração menor mais próxima (20 s sai da de 15 s) e dar o tempo que sobra à prova e ao silêncio, não a mais uma ideia.

**Vídeo de produto** em 30 s: 0–3 gancho com o produto já em cena · 3–12 o problema acontecendo · 12–21 a prova, de preferência sem corte · 21–25 o detalhe que surpreende ou o tamanho real · 25–30 chamada, com a imagem que volta ao começo.

## 2. Fala e texto na tela
- **Tamanho da fala:** cerca de 2,5 palavras por segundo. Tetos: 15 s = 35 palavras; 20 s = 47; 30 s = 71; 45 s = 106; 60 s = 142. O `contar.py` confere. Deixar folga para o silêncio do payoff.
- Uma ideia por frase, com palavra que o público usa. Número e nome exatos no lugar de adjetivo.
- Cada frase precisa se sustentar sozinha: "ele resolve isso" não diz nada a quem chegou agora.
- **Texto na tela:** até 7 palavras por vez. Comprime, não repete a fala. Entra junto com ela, sem entregar a resposta antes. Só a palavra-chave em destaque. Placa ou cartaz dentro da cena conta como texto: não pôr outro por cima. Conversa de celular também é cena: até 3 mensagens curtas por vez, com tempo de ler. A legenda corrida da fala é à parte e entra na montagem.
- O vídeo precisa fazer sentido sem som.
- Marca pessoal ou especialista: nome e o que faz entram uma vez, curtos, depois que o gancho já prendeu.
- Vídeo sem fala: o texto e a imagem carregam tudo; manter a coluna de fala com "(sem fala)".

## 3. Direção de cena
Cada cena diz: **quem ou o que** está no quadro, **o que acontece**, **de onde a câmera vê** (perto, longe, de cima, na altura do olho), **luz e cor**, **som**. Uma ação por cena.

- O primeiro quadro é descrito como foto: o que está no centro e o que se entende sem ler nada.
- O corte acontece porque a emoção ou a informação mudou.
- Afirmou, mostrou: a prova vem na imagem logo depois da frase.
- Deixar o som da próxima cena entrar um instante antes puxa para a frente.
- A música cai ou para antes da revelação.
- Repetir a assinatura da conta (paleta, textura, lente, ritmo).
- Rosto, produto e texto no centro do quadro 9:16, longe das bordas e da faixa de baixo, onde ficam os botões.

Dizer em cada cena como ela nasce: **[filmar]**, **[foto real]**, **[IA]** ou **[animação]**.

## 4. Prompts de IA
Só para cena marcada **[IA]**, e só depois do conceito travado. Em português (oferecer em inglês se a ferramenta pedir).

**Primeiro, as referências:** um prompt de imagem para cada coisa que se repete (personagem, lugar, objeto principal), com o nome Referência A, B, C. A pessoa gera, aprova e anexa essas imagens em todas as cenas. É isso que dá continuidade, e deixa os prompts das cenas curtos.

**Depois, um prompt por cena**, dizendo quanto gerar e quanto usar ("gerar 5 s, usar 2 s"):

> **Cena N** · 9:16 · gerar X s, usar Y s · referências A e B
> **Imagem:** sujeito e ação, com os 2 ou 3 traços que o identificam. Cenário. Enquadramento e lente. Luz. Paleta e textura da assinatura. Expressão.
> **Movimento:** o que se mexe e como a câmera anda, uma ação só. Som ambiente.
> **Evitar:** o que estraga nessa cena.

- Nas cenas, repetir só 2 ou 3 traços do personagem e uma frase da assinatura, sempre com as mesmas palavras. O resto já está na imagem de referência.
- Fala em cena de IA: preferir quem fala de costas, cortado no queixo ou fora do quadro, com a voz gravada à parte. Boca sincronizada costuma falhar. Se houver criança, deixar um plano B com adulto, porque algumas ferramentas recusam.
- O que vale para todas (sem letras, sem mãos deformadas, estilo) vai uma vez, no fim, em "Evitar em todas".
- Apontar a cena mais difícil e o plano B dela.
- Texto, preço e logo entram na montagem, nunca dentro da cena gerada.
- **Produto:** anexar foto real como referência e escrever "mesmo tamanho, cor, formato e encaixe da foto". Se a ferramenta deformar o produto, usar filmagem ou foto real no lugar. A cena que serve de prova é sempre real.
- Pessoa: criar uma que não lembre ninguém conhecido.
- Não citar nome de artista, creator, filme ou marca de terceiro.
- Lembrar a pessoa de marcar o vídeo como feito com IA ao publicar, quando parecer real.
- Gerar custa crédito: escrever o prompt é livre; gerar, só com o ok da pessoa.

## 5. Chamada
Uma, depois do payoff, ligada ao que foi entregue.

| Objetivo | Chamada |
|---|---|
| Vender em loja (Shopee, TikTok Shop, Mercado Livre) | apontar para o produto marcado, com um motivo |
| Contato ou lead no Instagram | "comenta PALAVRA que eu te mando [item exato]", só se o item existir |
| Conversa direta | "me chama no direct e me conta [algo fácil de responder]", dizendo o que a pessoa recebe de volta |
| Alcance | "manda para quem [situação]" |
| Ser salvo | "salva para quando [momento]" |
| Comentários | pergunta com dois lados, depois de tomar partido |
| Autoridade ou marca | pode não ter chamada: a última imagem fecha |

Regras de cada plataforma mudam (preço na tela, por exemplo, nem sempre é aceito): conferir quando o roteiro depender disso.

## 6. Formato de saída
Usar estes blocos, nesta ordem. Frases curtas; quem lê vai gravar.

```markdown
# [Nome do vídeo] · [duração] · [plataforma]
**Entendi assim:** objetivo, público e o que eu assumi.

## A escolha
- **Modelo:** nome. Por que ele, neste caso.
- **Gancho:** mecanismo. O que ele faz a pessoa sentir ou perguntar.
- **Contradição:** "X significa ___, mas está ___". O motivo.
- **Psicologia:** por que a pessoa fica até o fim, em uma frase.
- **Quase escolhi:** 2 modelos e por que perderam. (Se a pessoa pediu o modelo pelo nome, trocar esta linha pelo risco e pela troca possível.)
- **Sem repetir:** o que estava em descanso, ou "primeiro roteiro desta conta".

## O conceito
Emoção · Contraste · O que vende · Virada final · Assinatura · Carona (se houver). O motivo já foi dito em "A escolha"; não repetir.

## 3 aberturas
| | Mecanismo | Primeiro quadro | Fala | Texto na tela | Pergunta que fica |
**Recomendo a [nº]:** por quê.

## Roteiro
| Tempo | Fala | Texto na tela | Cena e câmera | Som |

## Prompts de IA
(só para as cenas [IA]; se não houver, dizer "nenhuma cena precisa de IA")

## Legenda, chamada e capa

## Onde pode cair
Dois pontos, com o segundo e a frase citada: por que a pessoa sairia ali e o que no roteiro segura. Só a versão final, sem contar mudanças. Se sobrou risco, dizer.

## Preciso de você
O que está entre [colchetes], o que confirmar, e quem e o que precisa estar na gravação. Se der para juntar cenas na gravação, dizer a ordem.
```

Pedido menor, saída menor: "só ganchos" leva as 3 aberturas e a recomendação.
