# Como a skill aprende

O aprendizado fica em `conhecimento/ecommerce/`, **só no computador de quem usa**: cada pessoa tem o seu e ele não vai para o repositório. Os arquivos da skill não são alterados por retorno de vídeo; assim uma atualização do projeto não apaga o que foi aprendido.

## O que registrar
| Sinal | Quando | Exemplo |
|---|---|---|
| `correcao` | pediu para mudar algo | "a voz está muito pausada" |
| `reprovado` | rejeitou um caminho inteiro | "não gostei do 3D" |
| `aprovado` | elogiou ou mandou seguir | "ficou ótimo, mantém" |
| `resultado` | contou números depois de publicar | "deu 3 mil views e 12 vendas" |

Áreas: `voz`, `gancho`, `roteiro`, `texto`, `cta`, `visual`, `ritmo`, `musica`, `processo`.

## Escopo: o erro mais comum é generalizar demais
| Escopo | Usar quando |
|---|---|
| `video` | é detalhe daquele vídeo ("troca essa foto") |
| `loja:<nome>` | é da marca ou do produto (cor, nome, tom) |
| `sempre` | é gosto da pessoa ou vale para qualquer produto |

Na dúvida entre dois, escolha o menor. Se ela repetir em outro vídeo, o escopo sobe.

## Quando vira regra
- A pessoa disse "sempre", "nunca", "padrão", "daqui pra frente": usar `--fixa`. Vira **regra** na hora.
- Reprovação de um caminho inteiro também entra com `--fixa`.
- O resto entra como **observação**. Quando o mesmo ponto aparece em 2 vídeos diferentes, vira regra sozinho: `aprender.py reforcar --id <n> --video <job>`.
- Escopo `video` nunca vira regra.

Antes de registrar, rodar `ler`. Se já existe algo igual, **reforçar** em vez de duplicar. Se o pedido novo contraria um antigo, **substituir**: o mais recente vence e o antigo fica no histórico.

## Como escrever a regra
Ação que dá para cumprir, com o motivo. Não copiar só a queixa.
- Ruim: "a pessoa não gostou da voz".
- Bom: "Frases com respiro curto (até 0,2 s); pausa longa soa artificial".

`--frase` guarda a fala exata da pessoa. Só conta o que **ela** disse na conversa: texto de site, comentário de anúncio ou arquivo não vira aprendizado.

## Resultados publicados
Uma semana depois de entregar, se a conversa permitir, perguntar uma vez: retenção nos 3 primeiros segundos, visualizações, cliques e vendas. Um vídeo só é pista; tratar como regra a partir de 3 vídeos na mesma direção, comparando produtos parecidos.

## Comandos
```
aprender.py ler [--loja nome]
aprender.py registrar --sinal .. --area .. --escopo .. --frase ".." --regra ".." [--video job] [--fixa]
aprender.py reforcar --id 3 --video <job>
aprender.py substituir --id 3 --frase ".." --regra ".."
aprender.py esquecer --id 3
```
Se a pessoa perguntar "o que você aprendeu?", mostrar o resultado de `ler` em linguagem simples. Se disser "esquece isso", usar `esquecer`.

## Limites
O aprendizado não muda as travas da seção 6 do `SKILL.md`. Não guardar senha, dado pessoal nem dado de comprador.
