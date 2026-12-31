---
name: atualizar
description: Atualiza o ambiente de vídeo GYO EDIT neste computador (baixa a versão nova pelo instalador npx e completa skills e ferramentas que faltam). Use quando a pessoa digitar /atualizar, /atualizar npx ou /atualizar npx GYO EDIT, ou pedir "atualiza o GYO EDIT", "atualiza o npx", "pega a versão nova do ambiente". Não serve para atualizar vídeo, texto, projeto de cliente ou outro programa, nem para enviar mudanças aos outros.
argument-hint: npx GYO EDIT
---

# Atualizar o GYO EDIT

A pessoa quer a versão mais nova neste computador. O que vier depois do comando ("npx", "GYO EDIT", nada) dá no mesmo. Digitar o comando já é o ok: não pergunte de novo.

## 1. Rodar
Avise em uma linha que começou e que a janela pode ficar aberta sem mexer. Rode em segundo plano, porque pode levar de 1 minuto a bem mais se faltar algo grande.

- Se existir `instalador/gyo.mjs` na pasta aberta:
  ```
  node instalador/gyo.mjs atualizar
  ```
- Em qualquer outra pasta (o instalador acha sozinho onde o ambiente está):
  ```
  npx -y github:luander2017lu-code/gyo-edit atualizar
  ```

Se o `npx` disser que o ambiente ainda não está instalado, explique e pergunte se quer instalar. Só com o ok: `npx -y github:luander2017lu-code/gyo-edit`.

## 2. Ler o resultado
| Apareceu | Fazer |
|---|---|
| "A versão mais nova já está neste computador" e "Tudo pronto." | deu certo |
| "Não consegui buscar a versão nova" | ver a internet; se houver mudança local (`git status --short` na pasta do ambiente), listar os arquivos e perguntar o que fazer |
| "Cofre particular" com "NÃO CONCLUÍDO" | o ambiente atualizou, o cofre da pessoa não; dizer o motivo que apareceu. Nada se perde |
| "Terminou com pendências" | rodar o mesmo comando mais uma vez; se repetir, dizer em português simples o que faltou |

Nunca apagar, desfazer nem sobrescrever mudança local para a atualização passar, e nunca rodar `enviar` aqui: isso publica para todos.

## 3. Contar
Curto e sem jargão: se atualizou, o que há de novo (até 4 itens, por `git log -5 --format="%ad %s" --date=short` na pasta do ambiente) e o que faltou, se faltou. Vídeos, clientes e aprendizados da pessoa não são alterados pela atualização.

Termine com: "Feche esta conversa e abra outra para usar a versão nova."
