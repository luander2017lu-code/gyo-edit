# Cenas 3D que explicam a fala
Código em [../assets/exemplos/cenas-3d.js](../assets/exemplos/cenas-3d.js) (Three.js dentro do HyperFrames). Tudo é calculado pelo tempo do vídeo, então qualquer quadro se renderiza sozinho.

## Da frase para a cena
| A pessoa diz | A cena mostra | No exemplo |
|---|---|---|
| "são 5..." | o número em 3D trocando de aparência a cada item | `cinco` |
| "com uma cor só" | o tecido cai sobre a tela e a cor única muda duas vezes | `toile` |
| "listras espaçadas", "um pouco maior" | fitas caem com espaço entre elas, se trançam, fecham e a câmera aproxima | `tartan` |
| "gotinhas curvadas" | peças em relevo sobem por trás das pessoas | `paisley` |
| "tom sobre tom", "no mesmo tecido" | superfície lisa; o desenho só aparece quando a luz passa | `damasco` |
| "pássaros e árvores", "inspirado em..." | biombo se abre, os pássaros saem do papel, a câmera recua | `chino` |
| "um grande zigue-zague" | tiras entram dos dois lados e ondulam atrás das pessoas | `chevron` |
| "qual é a sua aposta?" | leque com todas as amostras, uma sobe de cada vez | `leque` |

Para outro assunto, manter o raciocínio: qual gesto físico (cair, trançar, abrir, acender, empilhar, girar) prova a frase?

## O que dá cara de material real
- Textura de peça verdadeira em domínio público (museus) no lugar de estampa inventada. Fotos antigas têm vinco, costura e etiqueta: recortar o trecho limpo e olhar a textura sozinha antes de usar.
- Relevo fino de trama, dobra suave que se mexe devagar, caixas de luz para o brilho e sombra leve.
- Seda: cor escura, brilho baixo e luz andando. Luz forte demais vira plástico.
- A própria cena faz a transição: o tecido cai, o painel fecha, as fitas cobrem. Saída em corte seco na próxima fala.

## Camadas
vídeo → escurecimento → 3D → recorte das pessoas → faixa da mesa (o próprio vídeo, da linha da mesa para baixo) → legendas e títulos.
Vídeo de base e recorte levam o mesmo movimento de câmera. O 3D fica fora desse movimento.

## Problemas já resolvidos
- **Fitas que se cortam na diagonal:** nos cruzamentos, uma precisa estar no ponto mais alto da onda e a outra no mais baixo.
- **Estampa esticada em objeto extrudado:** refazer o UV pela posição, depois de centralizar.
- **3D por cima da mesa ou braço sumido:** acrescentar a faixa da mesa, com contorno que inclua o braço.
- **Peça em leque com nome escondido:** nome curto, menos abertura e base abaixo da linha da mesa.
- **Título coberto por objeto:** descer o objeto; o título fica livre entre 230 e 450 px do topo.
- **Avisos do `check`** sobre primeiro quadro coberto e tela 3D na borda são esperados aqui; conferir na imagem.
