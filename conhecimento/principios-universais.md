# Princípios universais (valem em todo job; o briefing atual pode ajustar o que não for de segurança)

> **Desde 19/12/2026:** consulta. O processo em vigor é `maestro/PROCESSO-VIDEO.md`.
Princípios que valem para qualquer vídeo.

| # | Princípio | Condição / exceção |
|---|---|---|
| U1 | Português do Brasil em fala, legenda, textos e relatórios | sempre |
| U2 | **Nunca cortar fala antes de a frase terminar, nem mudar o sentido** (negações, ressalvas, números, nomes) | sempre |
| U3 | Nunca inventar preço, data, nome, medida, depoimento, pergunta, resultado ou promessa; números na tela vêm de fonte do cliente | sempre |
| U4 | Licença compatível com uso comercial para tudo que não é do cliente (CC0/PDM por padrão; CC-BY com crédito; nunca NC/ND); não reaproveitar imagem, voz, música ou rosto de referências | sempre |
| U5 | A voz sobressai: inteligibilidade acima da trilha | valor de partida ~24 dB voz/música em vídeo de fala; medir e ajustar ao material |
| U6 | Loudness de entrega ~ -14 LUFS integrado, pico ≤ -1,5 dBTP | redes sociais; outra plataforma = outra spec (`video-delivery-specs`). Se a pessoa pedir voz mais alta, até -12,5 LUFS com pico ≤ -1 dBTP funcionou (31/12/2026) |
| U7 | Cor do bruto preservada; só correção técnica | salvo pedido |
| U8 | Acabamento limpo vale mais que quantidade de efeitos | as etapas do processo são obrigatórias; quantidade de efeitos, não |
| U9 | Texto dentro da área segura e longe das bordas (corte do Instagram); não tampar rosto, ação ou textos que já estão na imagem | vertical 1080x1920: texto em ~110–970 px de largura e acima de ~1450 px de altura foi o limite prático validado em 14/12 |
| U10 | Correção pontual: mexer só no que foi pedido e preservar o resto; nova entrega substitui a última versão do mesmo vídeo | sempre |
| U11 | Conferir o render final (quadros e áudio) antes de entregar; dizer o que não foi conferido | sempre |
| U14 | Créditos pagos (ElevenLabs etc.): conferir saldo, pedir antes, nunca repetir geração "para tentar de novo" | sempre |
- **Área segura do Reels/TikTok (15/12/2026, operador):** motion e texto importante fora dos ~22% inferiores (foto de perfil, legenda do post) e da coluna direita inferior (ícones). Em 1080x1920: conteúdo-chave entre y≈220 e y≈1450, e longe de x>950 abaixo de y≈1000.
- **Limpeza dentro do take (15/12/2026, operador):** além de escolher o melhor take, ler o texto final do corte procurando início refeito ("busque aqui, busque atendimento"), palavra repetida e autocorreção ("pode ser o seu problema, pode ser a sua solução" → fica só a versão certa). O `montar_legendado.py` grava `timeline/alertas.txt` com repetições e cortes no meio da fala: tratar cada alerta antes do render.
- **Fim de palavra:** a transcrição costuma comprimir a última palavra da frase ("antidepressivo" marcado 0,3 s, real 0,8 s). Conferir a energia do áudio no ponto de corte (queda real para silêncio) antes de fechar o take.
- **Voz de quem grava/dita no corte (15/12/2026, operador + 2 casos meus):** (1) o operador relatou que sua voz vazou no início ("A gente corta, né?"); (2) "Excelente." vazou entre duas frases; (3) frase duplicada (quem dita + a pessoa filmada no mesmo bloco). Rotina: separar vozes por tom (`rajadas_voz.py`), conferir a energia da forma de onda nas bordas, e **ler a transcrição da base cortada** (`transcrever_base.py`) antes do render. A transcrição erra o INÍCIO de palavra para mais cedo (anexa ruído antes) e o FIM em 0,1-0,5 s.
- **Encaixe de corte (15/12/2026):** início/fim de cada take vai para o silêncio real do áudio mais próximo (janela início [-0,3, +0,7] s; fim [-0,3, +0,45] s); micro-pausas dentro da frase (>=0,15 s) não podem descartar a última palavra ("o tempo todo"). Takes manuais medidos na forma de onda não levam folga.
- **Estilo aprovado para vídeo de fala:** ver `preferencias-operador.md` e `maestro/modelos/talking-head-remotion/`.
- **Gesto e fala que pedem imagem:** se a pessoa aponta para algo ou diz que vai mostrar, a imagem certa precisa aparecer naquele momento e daquele lado.
- **Gravação com ditado:** começar pela primeira fala de quem apresenta; a voz de quem dita não pode vazar.
- **Resultado passado** (valorização, ganho): avaliar com a pessoa uma nota de que ele não garante resultado futuro.
- **Número falado x itens mostrados (29/12/2026):** se a fala diz "5" e há 6 gravados, manter a fala e apresentar o excedente como bônus, avisando a pessoa. Nunca deixar a tela contradizer a voz.
- **Motion limpo (30/12/2026, operador):** um gesto claro por cena; o título sai por completo antes do próximo entrar; nenhum objeto cruza texto ou logo; preferir a ilustração inteira a recorte colado em outro fundo; transições de 0,55 a 0,7 s, com aceleração e freio; margens laterais iguais. Rever quadro a quadro antes da primeira entrega.
- **Narrativa (30/12/2026):** o começo promete e o fim cumpre do mesmo jeito; cena estranha só com motivo, ligada a uma emoção que cabe em uma palavra; algo em jogo aparece na tela, não só na fala; uma chamada só, depois da entrega. Base: `metodo-abraham-arquivo-unico.md` e `viral-retencao-narrativa-arquivo-unico.md`.
- **Resultado de teste ou desafio (30/12/2026):** o roteiro prevê, a gravação decide. Nunca fingir.
- **Palavra solta no começo ou no fim (29/12/2026):** só usar se a boca de alguém em cena confirmar quem falou.
- **Contraste antes de velocidade (31/12/2026, estudo de 9 vídeos):** o que segura é mudar algo a cada poucos segundos (câmera, luz, cor, tamanho da letra, assunto), não só cortar mais. Tirar a cor funciona quando marca a dificuldade, não como enfeite.
- **Comparação "sem e com" (31/12/2026):** no trecho da prova, tirar trilha e efeitos para a pessoa julgar sozinha; mesmo trecho e mesmo volume nos dois lados, sem piorar o "sem".
- **Ideia abstrata vira coisa (31/12/2026):** trocar o conceito por um objeto que se vê (peso, caixa, porta, luz) explica mais rápido que texto na tela.
