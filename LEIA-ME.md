# GYO EDIT

Ambiente para editar vídeos conversando com o Claude, no Windows e no Mac. Você precisa de uma conta do Claude com acesso ao Claude Code.

## Instalar

**1. Preparar (só na primeira vez)**

Windows, no PowerShell:
```
winget install OpenJS.NodeJS.LTS
winget install Git.Git
```
Mac, no Terminal (instale antes o Homebrew, em https://brew.sh):
```
brew install node git
```
Feche o terminal e abra outro.

**2. Instalar o ambiente**
```
npx github:luander2017lu-code/gyo-edit
```
Ele vai para a pasta `Documents/GYO EDIT`, do seu usuário, e instala o que faltar (Python, FFmpeg e outras ferramentas). A primeira vez baixa alguns GB e demora. Se algo falhar, rode o mesmo comando de novo: ele continua de onde parou.

**3. Abrir a pasta no Claude Code** e aceitar confiar nela. Para narração com voz artificial, digite `/mcp` e entre na sua conta da ElevenLabs (opcional).

**4. Escrever "oi".** Na primeira mensagem, o Claude mostra o guia de uso, que também está em [COMECE-AQUI.md](COMECE-AQUI.md).

## Atualizar
O ambiente busca a versão nova sozinho ao abrir o Claude na pasta. Se ele avisar que faltam ferramentas, rode o comando de instalação de novo.

## O que fica só no seu computador
Vídeos, referências, dados dos clientes, histórico de roteiros e suas preferências. Nada disso é enviado a este repositório.

## Se algo der errado
- **Ver o que está funcionando:** `node instalador/gyo.mjs conferir`, dentro da pasta.
- **Pasta que já existia** com o mesmo nome de uma skill vai para `.gyo-edit-backup`, na sua pasta de usuário. Nada é apagado.

As ferramentas de terceiros são baixadas dos projetos originais e seguem as licenças deles. Créditos em [CREDITOS.md](CREDITOS.md).
