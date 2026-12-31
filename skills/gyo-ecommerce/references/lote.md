# Vídeos em bloco: produtos da loja que ainda não têm vídeo

Entra quando a pessoa pedir "faz o bloco da loja", "gera os vídeos que faltam", ou mandar o link da loja em vez do link de um produto. Até **5 vídeos por bloco, um por produto**.

## 1. Ler a vitrine (sem olhar imagem)
No navegador da pessoa (ferramentas `claude-in-chrome`):
1. Abrir o link da loja e **clicar na aba "Todos os produtos"**. Abrir direto pelo endereço da lista às vezes vem vazio.
2. Rodar o conteúdo de [loja_shopee.js](../scripts/loja_shopee.js). Ele devolve loja, página, total de páginas e, por produto, vídeo, vendidos e nota.
3. Para os nomes: `window.__L.slice(0,15).join('\n')` e depois `slice(15,30)`. A resposta do navegador corta em 1.000 caracteres.
4. Próxima página: `await window.ler(true)`. Repetir até a última.

Juntar tudo num arquivo de texto em `processamento/` e importar:
```
python $S/scripts/loja.py importar <lista.txt> --loja "<nome>" --url <link> --shop <número da loja>
```
- **O sinal de vídeo** é o símbolo de play no canto inferior direito da foto. Na primeira leitura de uma loja, conferir uma tela com os olhos: se o símbolo e a lista não baterem, a Shopee mudou a página; ajustar o leitor antes de seguir.
- **0 itens ou nenhum com vídeo numa loja que tem:** a página não carregou; clicar de novo em "Todos os produtos" uma vez. Se continuar, parar e avisar: insistir pode fazer a Shopee bloquear.
- **CAPTCHA ou login:** parar e pedir para a pessoa resolver. Nunca tentar resolver.
- O total da vitrine pode ser um pouco menor que o número no topo da loja (produto esgotado ou oculto).
- Só ler. Não seguir, comprar, mandar mensagem nem mexer em anúncio. Fechar a aba no fim.
- Lista lida há menos de 3 dias pode ser reaproveitada.

## 2. Escolher o bloco
```
python $S/scripts/loja.py bloco --loja "<nome>" --n 5
```
**Os mais vendidos vêm sempre primeiro**: o vídeo potencializa o que já vende. Um produto com 10 vendas passa na frente de um com 1. Só um vídeo já começado fura essa ordem, para não ficar pela metade. No empate de vendas: a melhor nota, depois a ordem da vitrine.

**Data comemorativa que já passou não entra** (Natal em janeiro, por exemplo), mesmo com muitas vendas: a procura caiu. O comando tira sozinho só quando o nome do produto diz a data e lista quem ficou esperando; a vez volta quando a temporada abre. Na dúvida, o produto **fica** na fila. Se o anúncio aberto provar que é de uma data que passou, pular.

**Mesmo produto em dois anúncios:** olhar as fotos antes de produzir. Se já existe vídeo do mesmo kit, ele serve nos dois: `marcar --como feito`, avisar a pessoa e chamar o próximo.

Pular e explicar quando o anúncio não der base: foto ruim, foto de outro produto ou informação que se contradiz. Usar `marcar --como pular` e chamar o próximo.

Mostrar a lista em uma mensagem curta e **seguir sem esperar**, salvo se a pessoa pediu para aprovar antes.

## 3. Produzir
1. Para cada produto: `marcar --como fazendo --job <job>` e as etapas 1 a 3 do `SKILL.md`. Os 5 roteiros ficam prontos **antes** de gravar qualquer voz.
2. Gravar as vozes em segundo plano, um roteiro depois do outro, numa fila só. Nunca duas gravações juntas.
3. Enquanto a voz grava, só trabalho leve: recortar fotos e escrever as cenas. Ampliar imagem, prévia e render ficam para antes ou depois da voz; juntos, a voz trava.
4. Ficou pronto e conferido: entregar, `marcar --como feito` e avisar. Não esperar o bloco inteiro.
5. Um deu errado: anotar, seguir para o próximo e contar no fim.

**Primeiro bloco de uma pessoa:** entregar um vídeo e esperar o ok antes de fazer os outros. Refazer um é rápido; refazer cinco, não.

**Variar dentro do bloco:** não repetir gancho, música nem cor de abertura em dois vídeos do mesmo bloco. O visual pode repetir se for o melhor para o produto, mas pelo menos um vídeo do bloco sai num formato diferente dos outros, sempre com foto real. A voz segue o padrão ou o pedido.

**Tempo:** avisar no começo. Num notebook sem placa de vídeo, só a narração de 5 vídeos leva de 2 a 4 horas.

**Conferir não encolhe por ser bloco:** cada vídeo passa pela lista inteira do [montagem.md](montagem.md).

## 4. Fechar
Relatório único: vídeos prontos com caminho, o que conferir em cada anúncio, os pulados e o motivo, e quantos ainda faltam na loja (`loja.py resumo`). A skill não publica: quem coloca o vídeo no anúncio é a pessoa. Na leitura seguinte, o produto publicado já aparece com vídeo.
