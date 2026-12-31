---
name: gyo-narrativa
description: PRIMEIRA SKILL de todo vídeo do zero e de todo pedido de roteiro; entra sozinha, sem pedir autorização. GYO NARRATIVA - cria do zero o roteiro completo de vídeo curto para qualquer empresa, produto, serviço ou marca pessoal. Parte de contraste, contradição e simbolismo com motivo, escolhe sozinha entre 26 modelos de vídeo (antes/depois, teste extremo, unboxing, review, cena estranha, sketch, tutorial, frase-tese, série, carona e outros), explica a escolha e entrega 3 aberturas com mecanismos diferentes, roteiro com fala, texto na tela, direção cena a cena e prompts de IA, sem repetir o que já foi usado para aquele cliente. Use quando pedirem um vídeo sem gravação nem roteiro, roteiro, gancho, ideia de vídeo, narrativa, "como começo esse vídeo", "faz um viral", melhorar ou criticar um roteiro, ou o cardápio de modelos. Não use para escolher e ordenar takes já gravados (isso é do processo padrão) nem para montar, legendar ou renderizar vídeo.
---

# GYO Narrativa

> **Etapa 0 do processo (operador, 31/12/2026).** Entra sozinha em todo vídeo do zero e em todo pedido de roteiro, antes do OpenMontage. Não entra em vídeo já gravado, a não ser que peçam roteiro, nem reescreve roteiro pronto da pessoa sem ela pedir.

Transforma um pedido em roteiro pronto para gravar ou gerar. Se o pedido é o vídeo, e não só o roteiro, entregue o roteiro e siga para a etapa 1 do `maestro/PROCESSO-VIDEO.md` até a 15; as etapas 3 e 4 ajustam ritmo e textos sem reescrever. Registre com `job.py etapa <job> 0 --skill gyo-narrativa --uso "..."`. Pedido na conversa vence tudo o que está aqui.
`$S` = pasta desta skill. No Mac, `python3` no lugar de `python`.

**A ideia que governa tudo:** o vídeo é um contrato. O começo promete, o meio paga em parcelas, o fim cumpre. E estranheza só entra com motivo: ela precisa apontar para uma emoção que a pessoa já reconhece.

## O que a pessoa pode pedir
| Pedido | O que fazer |
|---|---|
| Roteiro, ideia de vídeo, "faz um viral para X" | Caminho completo, abaixo |
| "Só ganchos" | Passos 1 a 4; entregar as 3 aberturas e oferecer o roteiro |
| Um modelo ou gancho pelo nome ("quero teste extremo", "abre com contradição") | Obedecer, sem comparar com outros. Do arquivo de modelos, ler só o cardápio e a ficha dele. Se houver um risco real, dizer em uma linha, dar uma troca possível e fazer. "Com contradição" ou "com contraste" soltos no pedido falam do conceito; só "abre com" ou "gancho de" fixa o mecanismo |
| "Quais modelos existem?", "mostra o modelo X" | Responder na hora. Seguir "Mostrar o cardápio", abaixo |
| "Melhora" ou "critica esse roteiro" | Passo 6 sobre o texto da pessoa, sem escolher modelo nem registrar: apontar o segundo, citar a frase e reescrever. Manter a voz dela |
| Vários vídeos de uma vez | Um modelo e um mecanismo diferentes por vídeo |

## Mostrar o cardápio
Sempre as duas partes juntas, descrição e imagem:
1. **Abrir a referência visual:** `python $S/scripts/cardapio.py --abrir` (ou `--abrir teste-extremo` para ir direto a um modelo). É uma página com 3 quadros desenhados por modelo: começo, meio e fim. Se houver ferramenta de enviar arquivo, enviar também o `assets/cardapio/cardapio.html`, porque a pessoa pode estar no celular.
2. **Na conversa:** os 26 modelos, nos seis grupos do arquivo de modelos, cada um com número, nome e a frase da coluna "Como é". Dizer que as imagens abriram no navegador e pôr o link da página. Se pediram um modelo só, mostrar a ficha dele (`registro.py fichas <codigo>`) e abrir a página nele.
3. Fechar com um exemplo de pedido: "quero o modelo Teste extremo para [produto]".

Os desenhos são nossos e mostram a forma da história, não o visual que o vídeo precisa ter. Modelo novo na biblioteca precisa de desenho em `assets/cardapio/desenhos.js`; o script avisa se faltar.

## Caminho completo

### 1. Entender o pedido
Descobrir cinco coisas: **objetivo** (vender, alcançar gente nova, ganhar autoridade, gerar contato, criar relação), **produto ou tema**, **plataforma**, **duração** e **público**. E uma sexta que muda tudo: **o que existe para mostrar** (filmagem, foto, resultado real, só IA).

Assumir o que der para deduzir e dizer a suposição em uma linha. Perguntar só quando a resposta mudaria a escolha do modelo, e no máximo uma vez; se a dúvida for entre modelos, mostrar 2 ou 3 com uma frase cada. Sem duração definida: 30 s para produto, 30 a 60 s para ideia ou história.

Se um dado que falta muda a cena (como o produto prende, quanto aguenta), escrever a cena do jeito mais provável, marcar com `[colchetes]` e pedir um teste antes de gravar.

Cliente com pasta em `clientes/<cliente>/`: ler `FATOS.md` antes. Dado de um cliente nunca vai para outro.

### 2. Ver o que já foi usado
```bash
python $S/scripts/registro.py ver --conta "<cliente, loja ou perfil>"
```
**Conta** é quem publica, sempre com o mesmo nome: a loja, a empresa ou, em perfil pessoal, o nome da pessoa. Sem nome no pedido, usar o ramo e a cidade ou o tema, e pedir o nome no fim.

Mostra os últimos roteiros daquela conta e o que está em descanso: modelo e mecanismo dos 3 últimos. O modelo e o gancho **recomendados** não podem estar em descanso, a não ser que a pessoa peça; as outras duas aberturas também evitam, se houver opção boa. Isso existe porque gancho repetido cansa o público e porque, sem registro, a escolha volta sempre para os mesmos dois ou três modelos.

### 3. Travar o conceito e escolher o modelo
Ler [references/nucleo.md](references/nucleo.md) e o cardápio (até a primeira linha `---`) de [references/modelos.md](references/modelos.md). As fichas completas, só as dos finalistas: `python $S/scripts/registro.py fichas <codigo> <codigo>`.

Primeiro a trava de conceito, nesta ordem: emoção, contraste, contradição, motivo, conceito, assinatura, carona. Só depois o modelo. Se a emoção não cabe em uma palavra, a ideia ainda não está pronta.

Para o modelo, eliminar e depois pontuar:
- **Eliminar** o que está em descanso, o que cai no "não use quando" e o que pede material que não existe. Sem resultado real não há antes/depois; sem o produto na mão não há review.
- **Separar de 3 a 5 finalistas:** começar pela lista "Por objetivo" e completar com qualquer outro do cardápio que sirva ao caso, de preferência um nunca usado por esta conta. Pontuar só eles, de 0 a 2 (conta interna, não vai na entrega): encaixe no objetivo, prova que dá para mostrar, público e plataforma, cabe na duração, novidade para esta conta.
- Ficar com o maior. Em empate, o que essa conta usou há mais tempo ou nunca usou.

### 4. Escrever 3 aberturas
Uma por **família** diferente (tabela no núcleo): três frases com o mesmo truque são uma abertura só. Pelo menos uma nasce do contraste ou da contradição do conceito; ela pode abrir com outro mecanismo, e é esse que vale para a família e para o registro. Recomendar uma e dizer por quê.

### 5. Escrever o roteiro da recomendada
Ler [references/entrega.md](references/entrega.md): estrutura por duração, tamanho da fala, direção de cena, prompts de IA e o formato de saída. Conferir o tamanho da fala com `python $S/scripts/contar.py <arquivo.md>` (ou `-` para colar o texto). Entregar tudo na mesma resposta, sem esperar a pessoa escolher a abertura; se ela preferir outra, reescrever a partir dela.

### 6. Criticar antes de entregar
Escrever o roteiro inteiro primeiro e só então reler, como quem está com o dedo pronto para passar. Achar os **dois pontos onde a retenção pode cair**, corrigir no próprio roteiro e dizer o que segura a pessoa ali, na versão final. Não contar o que mudou: quem lê só conhece a versão entregue, e história de mudança acaba inventada. O que não tiver conserto vira aviso honesto. As perguntas estão no fim do núcleo.

### 7. Registrar
Junto com a entrega:
```bash
python $S/scripts/registro.py salvar --conta "<conta>" --video "<nome curto>" --modelo <codigo> --mecanismo <codigo> --emocao "<uma palavra>" --formato "<como é filmado>" --objetivo <vender|alcance|autoridade|contato|relacao> --duracao <segundos>
```
Vale a abertura recomendada. Se a pessoa pediu um modelo ou gancho que estava em descanso, acrescentar `--pedido`. Se a pessoa escolher outra ou descartar o roteiro, corrigir com `trocar` ou `descartar`. O registro fica só neste computador.

## Limites
- **Verdade:** nunca inventar número, resultado, depoimento, cliente ou preço. O que faltar entra entre `[colchetes]` e vai para a lista "Preciso de você".
- **Teste e desafio de verdade:** o roteiro prevê o resultado provável, mas quem decide é a gravação. Nunca fingir: dizer o que falar se der diferente.
- **Produto fiel:** tamanho, cor, encaixe, movimento e função iguais aos do produto real. A estranheza fica no cenário e na situação; a prova é sempre honesta. Promessa falsa gera devolução e punição da plataforma.
- **Criação própria:** usar princípios, nunca o personagem, a identidade, a frase ou o roteiro de um creator. Carona é assunto com ângulo próprio, não cópia de vídeo.
- **Pessoa real** só com autorização, e sem ridicularizar.
- **Sem promessa de viralizar.** O método melhora a chance; não garante número.
- **Português do Brasil**, frase que se fala em voz alta, sem jargão de marketing na boca do personagem.

## De onde veio
Base principal: método Abraham (contraste, contradição, simbolismo e as 3 engrenagens). Complemento: pesquisa de retenção, psicologia e cinema. Organização inspirada nas skills da Vyral (MIT, github.com/vyralcontent/content-skills), sem texto copiado. Os estudos completos estão em `conhecimento/` (`metodo-abraham-arquivo-unico.md`, `viral-retencao-narrativa-arquivo-unico.md`): abrir só para aprofundar um ponto. A parte de aplicação do primeiro (capítulo 04) fala da marca de uma pessoa: não levar a tese nem a estratégia dela para outras contas; se divergirem entre si, vale o método Abraham.
