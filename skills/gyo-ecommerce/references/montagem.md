# Montagem, som e conferência

## Ordem de trabalho
1. `job.py novo` cria a pasta em `processamento/`. Dentro dela: `voz/`, `hf/` (montagem), `render/`, `som.json`.
2. Gravar a narração em segundo plano. Fotos: ampliar antes de começar a voz; durante ela, só recortar, igualar luz e escrever as cenas.
3. Escolher a música em `biblioteca/musica/mixkit/` (animada, sem voz) e achar a batida.
4. Com `voz/tempos.json` pronto, marcar o começo de cada cena na fala. **A fala manda**: se sobrar silêncio, encurtar a cena; o corte cai na batida mais próxima.
5. Montar em HyperFrames (skills `hyperframes` e `hyperframes-cli`), a partir de um exemplo: `cenas.py` + `assets/exemplos/explicacao.py` (fotos com texto que troca na fala, o mais rápido de fazer) ou `catalogo.html`.
6. Mixar com `mixar.py`, colocar o `som.wav` na montagem, rodar `check` e olhar quadros.
7. Renderizar, conferir o vídeo final, passar o `qa.py`, entregar com `entregar.py`.

Comando da montagem: `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs check --json | snapshot . --at 1,2,3 | render --quality high --fps 30 --workers 1 -o ../render/<nome>.mp4`.

## Texto na tela
- Aparece junto da palavra falada e fica tempo de ler.
- Texto com 4 palavras ou mais: pelo menos 1,2 s na tela. Não juntar duas informações (peso e medida) numa cena curta.
- Palavras curtas, no máximo duas linhas, contraste forte.
- "Imagem ilustrativa" e "não incluso" pequenos, mas legíveis.

## Som
- Narração na frente, música baixando sob a fala (o `mixar.py` já faz). Volume padrão da música aprovado: `musica_db` -23.2. O antigo, -20, foi achado alto demais; não subir sem a pessoa pedir.
- Efeito só quando algo se mexe: encaixe, troca de cor, aperto. Entre -24 e -11 dB.
- Final em -14 LUFS, pico até -1 dB.

## Armadilhas já encontradas
- **Peça que some no vídeo final e aparece na prévia:** animação que começa exatamente em cima de um quadro. Colocar a visibilidade também no estado final e adiantar o corte uns 0,007 s.
- **Texto que pisca antes de entrar:** esconder o texto desde o começo, não só na hora da entrada.
- **Retângulo em volta da foto recortada:** o tom do fundo da foto não bate com o da cena; igualar antes.
- **Sobra de outra peça na beirada:** foto com duas cores lado a lado precisa deslizar até a primeira sair inteira.
- **Fala fora da cena:** depois de regravar qualquer frase, refazer os tempos.

## Conferência antes de entregar (no vídeo final, não na prévia)
- [ ] Folha com quadros a cada 0,4 s olhada inteira: nada sumindo, cortado ou piscando
  `ffmpeg -i final.mp4 -vf "select='not(mod(n,12))',scale=130:-1,tile=17x4" -frames:v 1 folha.jpg`
- [ ] Quadros um a um em cada corte
- [ ] Produto ou problema no primeiro quadro; desejo antes dos 3 s
- [ ] Medidas, cores e itens iguais aos do anúncio
- [ ] Áudio final transcrito: fala completa, sem repetição nem corte
- [ ] `qa.py --job <id> <video> --largura 1080 --altura 1920 --fps 30 --lufs -14` sem bloqueio
- [ ] Chamada certa para a plataforma
- [ ] Regras aprendidas cumpridas, uma por uma

## Entrega
`entregar.py <job> <render> --nome <plataforma>-<produto>`. Ele substitui a última versão do mesmo vídeo; usar `--nova-versao` se a pessoa quiser comparar.

Relatório curto: o que ficou pronto, o que conferir antes de publicar, caminho do arquivo e o que foi aprendido.
