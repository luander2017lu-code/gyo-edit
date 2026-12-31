---
name: gyo-ecommerce
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. GYO E-COMMERCE - cria vídeos verticais 9:16 de produto para Shopee, TikTok Shop, Mercado Livre e Reels a partir do link do anúncio, das fotos ou de filmagens - lê o anúncio, escolhe entre 3 estilos visuais (catálogo com contador, evolução por etapas, explicação animada), escreve gancho, roteiro e chamada com táticas de conversão, narra com o VoiceStudio no próprio computador (voz feminina ou masculina padrão), monta, confere e entrega. Também lê a loja inteira, descobre quais produtos ainda não têm vídeo e gera um bloco de até 5, um por produto. Aprende com cada ajuste, aprovação e resultado de quem usa. Sugira quando pedirem vídeo de produto, vídeo para Shopee, TikTok Shop ou Mercado Livre, "vídeo de e-commerce", "vídeo desse anúncio", mandarem link de produto ou da loja, "faz o bloco da loja", "gera os vídeos que faltam", ou pedirem ajuste, voz nova ou nova versão de um vídeo desses.
---

# GYO E-commerce

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.

Do link do produto ao vídeo pronto. Escreva sempre em português do Brasil, simples e curto.
`$S` = pasta desta skill. Rode tudo da raiz do workspace. `python` no Windows, `python3` no Mac.

## 0. Antes de tudo: o que já foi aprendido
```
python $S/scripts/aprender.py ler --loja "<nome da loja>"
```
As **regras** que aparecem valem mais que os padrões desta skill. As **observações** são pistas: use quando couber. Se o comando mostrar algo que muda o vídeo, siga sem perguntar de novo.

Ordem de quem manda: pedido na conversa > regras aprendidas > esta skill > `maestro/PROCESSO-VIDEO.md`.
As travas da seção 6 não mudam por aprendizado.

## Um produto ou a loja inteira?
- **Link de um produto, fotos ou filmagem:** seguir as etapas abaixo.
- **Link da loja, "bloco" ou "os que faltam":** seguir [references/lote.md](references/lote.md), que acha os produtos sem vídeo e passa cada um pelas etapas abaixo.

## 1. Entender o produto
1. Ler o anúncio inteiro: título, descrição, medidas, cores, o que vem no pacote, avaliações. CAPTCHA ou login: pedir para a pessoa resolver.
2. Separar **fato** (escrito no anúncio ou visível na foto) de propaganda. Só fato entra no vídeo.
3. Anotar a reclamação que mais se repete: ela vira um aviso honesto no vídeo.
4. Descartar foto que mostra outro produto. Avisar a pessoa sobre erro no anúncio.
5. Pedir filmagem de celular se houver, sem travar o trabalho: 3 cenas de 10 s (na mão, em uso, encaixando).

Criar o trabalho com `maestro/ferramentas/job.py novo`.

## 2. Escolher o visual (só estes 3)
| O produto é... | Visual |
|---|---|
| kit ou várias peças | **Catálogo com contador** |
| peça que vale mostrar melhorando ou sendo feita | **Evolução por etapas** |
| peça com tamanhos, modelos ou dúvida de uso | **Explicação animada** |

A tabela é o ponto de partida; **quem decide é a conversão**. Escolher sozinho, sem perguntar: qual é a maior dúvida ou desejo de quem compra isto, e qual visual responde mais rápido? Dá para usar o gancho de um visual com as cenas de outro. Dizer o porquê em uma linha no relatório. No mesmo bloco, não repetir a mesma estrutura por comodidade.

Como montar cada um: [references/estilos-visuais.md](references/estilos-visuais.md). Se a pessoa pedir outro visual, faça o que ela pediu e registre.

## 3. Escrever
O roteiro começa na `gyo-narrativa`, que é a etapa 0 do processo e entra sozinha: ela dá o conceito, o modelo e a abertura. As regras aprendidas e os limites abaixo (tamanho, dúvidas do comprador, chamada) ajustam o resultado. Se a pessoa mandou o roteiro pronto, usar o dela.

Ler [references/conversao.md](references/conversao.md) e definir, nesta ordem: 1 gancho, 1 estrutura, 3 ou 4 dúvidas do comprador para responder, 1 chamada.
- 15 a 22 s; 4 ou 5 blocos de fala; uma ideia por frase; fala de conversa, não de locutor.
- Cada frase precisa fazer sentido sozinha; ler em voz alta (na cabeça) antes de gravar.
- Modelo de roteiro aprovado: [references/narracao.md](references/narracao.md), "Roteiro modelo".
- Produto ou problema na tela já no primeiro quadro; desejo antes dos 3 s.
- Na Shopee e no TikTok Shop a chamada aponta para o produto marcado.

Mostrar o roteiro só se a pessoa pediu para aprovar antes; senão, seguir.

## 4. Narrar
Vozes padrão em [assets/vozes/vozes.json](assets/vozes/vozes.json); a escolha local da pessoa, em `conhecimento/ecommerce/vozes.json`, vence. Como funciona, tempos e problemas: [references/narracao.md](references/narracao.md).
```
python $S/scripts/voz.py conferir
python $S/scripts/voz.py gravar  <job>/voz/roteiro.json
~/ferramentas-video/whisperx/Scripts/python.exe $S/scripts/voz.py juntar <job>/voz/roteiro.json
```
A gravação leva minutos por frase num computador sem placa de vídeo: rodar em segundo plano e escrever as cenas enquanto isso (nada pesado junto). Frase já gravada não é refeita.

## 5. Montar, conferir e entregar
Montador do formato aprovado (fotos do anúncio em tela cheia, título grande trocando com a fala):
```
python $S/scripts/cenas.py <job>          # lê <job>/cenas.py e <job>/fotos/; --teste antes de a voz ficar pronta
```
Partir de [assets/exemplos/explicacao.py](assets/exemplos/explicacao.py).

Passo a passo, som e lista de conferência: [references/montagem.md](references/montagem.md).
Mixagem: `~/ferramentas-video/whisperx/Scripts/python.exe $S/scripts/mixar.py <job>/som.json`.
Nunca entregar sem olhar os quadros do **vídeo final** e transcrever o áudio final.
Entrega só por `maestro/ferramentas/entregar.py`.
Primeiro vídeo de um bloco ou voz nova: entregar **um**, esperar o ok e só então fazer os outros.

## 6. Travas (aprendizado nenhum muda)
- Não inventar medida, preço, desconto, prazo, avaliação, depoimento nem "mais vendido".
- Demonstração fiel ao produto real; montagem feita no computador leva "Imagem ilustrativa".
- Não copiar cena, frase, música, voz ou rosto das referências ou de outros criadores.
- Só usar voz, música, imagem e clipe com licença para uso comercial.
- Gastar crédito pago, publicar ou apagar: só com o ok da pessoa.
- Dado de uma loja não vai para outra.

## 7. Aprender (obrigatório em todo retorno)
Toda vez que a pessoa corrigir, aprovar, reprovar ou contar um resultado, registrar **na mesma resposta**, sem ela precisar pedir. Regras de como classificar: [references/aprendizado.md](references/aprendizado.md).
```
python $S/scripts/aprender.py registrar --sinal correcao --area voz --escopo sempre \
  --frase "fala exata da pessoa" --regra "o que fazer da próxima vez" --video <job>
```
No fim do relatório, dizer em uma linha o que foi aprendido, para a pessoa poder corrigir.
