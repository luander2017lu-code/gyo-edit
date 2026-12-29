# Narração com o VoiceStudio

**Modelo:** VoxCPM2 (`openbmb/VoxCPM2`, Apache 2.0): fala português, clona e cria vozes e pode ser usado em anúncio. O motor padrão do programa, OmniVoice, tem licença **não comercial**: não usar. A Kokoro soou artificial e pausada num teste real.

**Desempenho "equilibrado"** no programa só muda o OmniVoice. No VoxCPM2 o que manda é `passos` no `vozes.json`: 8 é o padrão aprovado.

**Tempo:** num notebook sem placa de vídeo, de 3 a 8 minutos por frase curta (cerca de 1 min e meio por segundo de fala). Por isso:
- escrever o roteiro inteiro e revisar **antes** de gravar;
- gravar em segundo plano, com programas pesados fechados (o modelo precisa de uns 5 GB de memória livres);
- mudou uma frase, só ela é refeita;
- não gravar duas coisas ao mesmo tempo, nem ampliar imagem, tirar prévia ou renderizar durante a gravação: num teste real a frase passou de 15 minutos e o programa desistiu. Durante a voz, só escrever e recortar;
- o script abre o VoiceStudio sozinho no Windows, sem a janela (menos memória); ao terminar, fechar com `voicestudio.exe stop` se foi ele que abriu. No Mac, pedir para a pessoa abrir.

Erro "closed pipe" ou 500 costuma ser falta de memória. O script tenta 3 vezes; depois, pedir para a pessoa fechar programas.

## Voz padrão
- `assets/vozes/vozes.json`: padrão da skill, com o áudio de referência para recriar a voz em outro computador.
- `conhecimento/ecommerce/vozes.json`: escolha da pessoa, vence a da skill.
- **Feminina** e **masculina** já definidas e aprovadas. Sem pedido da pessoa, usar a feminina; a masculina entra quando ela pedir ou o público do produto combinar mais.
- A mesma voz do começo ao fim do vídeo.

**Trocar ou definir uma voz:** gravar a mesma frase em 2 ou 3 opções (descrição em inglês no campo `description` de `/v1/audio/speech`, com semente fixa), mandar para a pessoa ouvir e só salvar depois do ok. Salvar o áudio aprovado como perfil no VoiceStudio e apontar no arquivo local. Voz de pessoa real: só com autorização dela.

## Ritmo e interpretação (o que mais denuncia voz de robô)
- **Sem direção de interpretação.** O campo `direcao` existe, mas muda o timbre: a voz ficou mais aguda, com pausas longas, e foi reprovada. A voz aprovada é a do perfil puro, com `passos` 8. Só usar `direcao` se a pessoa pedir outro jeito de falar.
- **Gravar em bloco, não frase por frase.** Cada item de `frases` leva 1 a 3 frases que se emendam. Vídeo de 15 a 20 s: 3 ou 4 blocos. Assim dá para regravar só um trecho.
- **Pergunta precisa de contexto:** "E aí, preto ou branco?" ficou sem sentido; "E aí, você escolhe: preto ou branco?" funciona. Ler cada frase sozinha antes de gravar.
- **A pausa segue a pontuação do texto.** O `juntar` acerta sozinho e lista cada mudança: vírgula 0,07 a 0,14 s; ponto, interrogação e reticências 0,18 a 0,26 s; "tá?", "né?", "viu?" coladas na frase (até 0,06 s); pausa solta no meio da frase, no máximo 0,08 s. Não igualar todas: a voz foi reprovada por isso.
- **"sem pausa na gravação"** na lista: a voz emendou ali. Ouvir o trecho; se fizer falta, regravar só aquele bloco com a frase quebrada em duas.
- **Escrever para ser falado:** pergunta curta ("Sabe como?"), reação ("Olha só"), aviso de amiga ("tá?"), frase longa seguida de uma curtinha. Lista de três no máximo, e só uma por vídeo.
- **Chamada final gravada separada.** Colada na pergunta anterior, o "Toca" saiu sussurrado e soou "foca". Se a transcrição trocar uma palavra, ouvir o trecho isolado antes de montar; dá para reaproveitar uma chamada igual já aprovada, da mesma voz.
- **Medir antes de montar:** nenhuma pausa acima de 0,26 s, e a da vírgula menor que a do ponto.

## Roteiro modelo (aprovado; um bloco de gravação por linha)
1. "Olha só essa toalha: pendurada, e nenhum furo na parede! Sabe como?"
2. "O gancho gruda com fita adesiva. É só limpar bem a parede, esperar secar, e apertar firme."
3. "Pendura toalha, escova, bucha... só não exagera no peso, tá? Vai até um quilo e meio."
4. "E aí, você escolhe: preto ou branco?"
5. "Toca aqui no produto e garante o seu!"

Copiar o jeito de falar, não as frases: cada produto tem o seu gancho.

## Texto que soa natural
- Escrever como se fala: "pra", "dá pra", "olha", "tá?".
- Vírgula vira respiro; ponto vira pausa. Poucas reticências.
- Número por extenso: "sete por sete centímetros".
- Frases de 5 a 15 palavras. Duas curtas podem ir juntas na mesma gravação: soa mais corrido.
- Palavra estrangeira que sair torta: escrever pelo som ou trocar.

O `juntar` deixa 0,20 s entre blocos, acerta as pausas pela pontuação, aplica a `velocidade` do `vozes.json`, nivela e transcreve. Olhar o campo **conferir**: se a transcrição não reconheceu uma palavra importante, regravar. Diferença só de grafia (6 e seis) não é erro.
