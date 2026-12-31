# Bem-vindo ao GYO EDIT

Aqui você edita vídeos conversando com o Claude, em português. Você coloca os vídeos na pasta, explica o que quer e ele faz os cortes, a legenda, a música e os efeitos. Não precisa decorar comandos.

## As pastas

| Pasta | Para que serve |
|---|---|
| `vídeos-brutos/<cliente>/` | Coloque aqui as gravações originais |
| `referências/<cliente>/` | Coloque aqui o vídeo que serve de inspiração |
| `exportação/<cliente>/` | Os vídeos prontos aparecem aqui |
| `processamento/` | Arquivos de trabalho do Claude. Não precisa mexer |

Crie uma pasta para cada cliente, sempre com o mesmo nome. Exemplo: `vídeos-brutos/Padaria Central/`.

## Editar com um vídeo de referência

1. Coloque as gravações em `vídeos-brutos/<cliente>/`.
2. Coloque o vídeo de referência em `referências/<cliente>/`.
3. Copie o pedido abaixo, troque o que está entre colchetes e envie:

> Edite o vídeo [nome do arquivo] do cliente [cliente], usando como referência [nome do arquivo de referência]. Gostei destes pontos da referência: [ritmo dos cortes, legenda, zooms, abertura]. Não quero: [o que evitar]. É para [Reels, TikTok, YouTube], com cerca de [30 segundos]. O objetivo é [vender, explicar, gerar contato].

O Claude estuda o ritmo, a legenda e os efeitos da referência e aplica a ideia no seu material. Ele não copia as imagens, a voz nem a música dela.

## Editar sem referência

1. Coloque as gravações em `vídeos-brutos/<cliente>/`.
2. Copie, complete e envie:

> Edite o vídeo [nome do arquivo] do cliente [cliente]. É para [Reels, TikTok, YouTube], com cerca de [30 segundos]. O público é [quem vai assistir] e o objetivo é [vender, explicar, gerar contato]. Quero um estilo [calmo, animado, sofisticado]. No final, a pessoa deve [chamar no WhatsApp, comentar, seguir].

Não sabe que estilo pedir? Escreva: "me sugira três caminhos para este vídeo antes de editar".

## Vídeo de alguém falando, com animação em 3D

Para dicas, listas e explicações. Coloque a gravação em `vídeos-brutos/<cliente>/` e envie:

> Edite o vídeo [nome do arquivo] do cliente [cliente]. Quero legenda discreta, títulos grandes e motion graphics em 3D explicando cada ponto. Use a mesma cor do vídeo [nome de um vídeo já aprovado].

## Vídeo de produto para loja (Shopee, TikTok Shop, Mercado Livre)

Envie o link do anúncio. Se tiver fotos ou gravações do produto, coloque em `vídeos-brutos/<loja>/`.

> Crie um vídeo deste produto: [link]. Loja: [nome]. Voz [feminina ou masculina].

Para fazer vários de uma vez (só Shopee), envie o link da loja. O Claude descobre quais produtos ainda não têm vídeo e faz até 5 por vez, um por produto:

> Gere o bloco de vídeos da loja [nome]: [link da loja].

A narração é feita no seu computador pelo VoiceStudio, que precisa estar instalado e aberto. Peça os ajustes normalmente: a cada retorno seu, o Claude aprende o seu gosto e usa no próximo. Para ver, pergunte "o que você já aprendeu sobre os meus vídeos de produto?".

## Criar um roteiro do zero

Para qualquer empresa, produto ou perfil pessoal, antes de gravar. A skill de roteiro da GYO (`gyo-narrativa`) entra sozinha:

> Faça um roteiro de [30 segundos] para [produto ou assunto]. A conta é [loja ou perfil]. O objetivo é [vender, alcançar gente nova, gerar contato]. Eu tenho para mostrar: [produto, fotos, nada ainda].

Você recebe três aberturas diferentes, o roteiro completo com fala, texto na tela e cenas, e os prompts de IA quando precisar. Para escolher o formato, pergunte "quais modelos de vídeo existem?": abre uma página com os 26 modelos desenhados.

## Atualizar o ambiente

O ambiente busca a versão nova sozinho ao abrir o Claude na pasta. Para atualizar na hora e completar o que faltar, digite:

> /atualizar npx GYO EDIT

Seus vídeos, clientes e preferências não são alterados.

## Levar os seus dados para outro computador (cofre)

A cada correção ou elogio seu, o Claude anota o que aprendeu e usa nos próximos vídeos. Isso fica só com você.

O cofre guarda os seus clientes, preferências e o que o Claude aprendeu com você em um projeto **privado** na sua conta do GitHub. Só abre quem entra nela. Este ambiente é público; o cofre não.

- **Criar (uma vez):** peça "crie o meu cofre com os clientes [nomes]".
- **Guardar as novidades:** peça "guarda no cofre". Faça isso antes de trocar de computador.
- **Computador novo:** instale o Node.js e o Git, rode `npx github:luander2017lu-code/gyo-edit` e responda **s** quando perguntar do cofre. Entre no GitHub na janela que abrir.
- **Já instalou e quer trazer depois:** peça "traz o meu cofre".

Os vídeos não vão para o cofre, porque são pesados. Copie `vídeos-brutos`, `referências`, `exportação` e, se quiser reabrir trabalhos antigos, `processamento` para um HD ou nuvem.

## Aviso falado

Se quiser que o computador fale em voz alta quando um vídeo ficar pronto, peça:

> Me avise em voz alta quando os vídeos ficarem prontos. Fale: "Pronto, [seu nome]!".

## Modelos prontos da GYO

O ambiente tem modelos próprios:

- **E-commerce:** vídeo de produto a partir do link do anúncio.
- **Vídeo falado:** pessoa falando, com animação em 3D que explica a fala.
- **Formatos:** várias versões do mesmo vídeo para testar qual funciona melhor.
- **Cobertura de evento:** a voz de quem está no palco conduz o vídeo.
- **Quiropraxia:** vídeos curtos de atendimento.
- **Estilo Hanah:** visual inspirado nos Reels da criadora Hanah Franklin.
- **Guia de estilo:** estuda vídeos de referência e escreve o guia para os próximos.

O Claude pode sugerir um deles, mas **só usa se você disser que sim**. Sem isso, ele segue o processo padrão. Se já souber que quer, escreva no pedido: "use o modelo de vídeo falado" ou "use o modelo de e-commerce".

## O que acontece depois do pedido

Todo vídeo segue o mesmo processo, na mesma ordem. Do zero, começa pelo roteiro (`gyo-narrativa`); já gravado, começa pela direção (`openmontage`). Depois vêm corte, montagem, legendas, motion, B-roll, som e conferência, usando todas as ferramentas que servirem ao seu vídeo. Você não precisa pedir nenhuma pelo nome.

1. O Claude assiste e transcreve o material.
2. Ele apresenta um plano e pode pedir a sua aprovação. Leia com calma: mudar o plano é mais rápido que refazer o vídeo.
3. Ele edita e confere o resultado. Pode demorar, principalmente em vídeos longos. Deixe o computador ligado e o Claude aberto.
4. Ele avisa quando terminar e mostra onde o vídeo está, em `exportação/<cliente>/`.

## Pedir ajustes

Diga **o momento** e **o que mudar**. Pode mandar tudo de uma vez:

> Aos 0:12, a legenda cobre o rosto. Aos 0:25, corte a pausa. A música está alta no vídeo todo. O resto está aprovado.

A versão nova substitui a anterior do mesmo vídeo. Se quiser ficar com as duas, peça: "guarde a versão anterior".

## Para o resultado ficar melhor

- **Explique o objetivo**, não só o efeito. "Quero que a pessoa marque uma consulta" ajuda mais que "deixe bonito".
- **Use a gravação original**, não a que chegou pelo WhatsApp, que perde qualidade.
- **Envie os fatos certos:** nome, preço, endereço, telefone e logotipo. O que não for informado não deve ser inventado.
- **Avise sobre a gravação:** qual tomada é a boa, quem pode aparecer, o que não pode ir ao ar.
- **Faça um vídeo de cada vez.** Em um lote, aprove o primeiro antes de pedir os outros.
- **Abra uma conversa nova para cada vídeo.** Para ajustes, continue na mesma conversa.
- **Assista ao vídeo inteiro com som** antes de publicar. Confira nomes, números e legenda.

## Cuidados

- Não apague nem renomeie as gravações durante a edição.
- Os vídeos ficam só neste computador. Faça cópia dos que forem importantes.
- A narração com voz artificial usa os créditos da conta da ElevenLabs que estiver conectada.
- Os dados dos clientes ficam só neste computador. Não compartilhe a pasta com eles dentro.

## Se precisar de ajuda

| Situação | O que escrever para o Claude |
|---|---|
| Quer ver este guia de novo | "como usar" |
| Parou no meio | "continue o vídeo de onde parou" |
| Algo não funciona | "confira as ferramentas deste computador" |
| Não achou o vídeo pronto | "onde está o último vídeo entregue?" |

**Para começar agora:** coloque uma gravação em `vídeos-brutos/<cliente>/` e envie um dos pedidos acima.
