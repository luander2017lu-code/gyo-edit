---
name: formatos
description: PERGUNTE ANTES DE USAR, em cada vídeo; sem um "sim", siga maestro/PROCESSO-VIDEO.md. FORMATOS - pega QUALQUER vídeo bruto (pessoa falando, entrevista, produto, processo ou serviço, antes e depois, imóvel, evento, rotina, vídeo sem fala, horizontal ou vertical), diagnostica o material, identifica quais formatos de conteúdo têm mais força para aquele vídeo entre os mais de 110 do catálogo estudado e aplica cada um com a melhor execução possível. Entrega padrão - 1 principal clean + 5 variações em formatos diferentes, para Reels de teste. Use quando o usuário disser "formatos", "qual o melhor formato para esse vídeo", "faz os formatos desse bruto", "transforma esse bruto em vídeos virais", "variações para testar", mandar brutos na pasta "formatos brutos", ou pedir um formato pelo nome (tier list, caixinha, POV, clone, mitos e verdades...). Em projeto com skill própria (quiropraxia, eventos, e-commerce), use só se ele pedir formatos, respeitando a marca e as regras daquele projeto.
---

> **Antes de continuar:** a pessoa autorizou esta skill neste vídeo ou a pediu pelo nome? Se não, pare aqui, pergunte e, sem um "sim", siga `maestro/PROCESSO-VIDEO.md`.
>
> **Neste ambiente:** o processo é o do `maestro/PROCESSO-VIDEO.md`; daqui vêm o estilo, a montagem e as ferramentas. O trabalho fica em `processamento/estilos/`, os vídeos prontos em `entrega/` dentro dele, e a entrega final sai pelo `maestro/ferramentas/entregar.py`. Se um guia citado em `referências/` não existir neste computador, valem os números desta skill.

# FORMATOS

**Missão:** olhar qualquer bruto, descobrir quais formatos tiram o máximo dele e executar cada um bem. O bruto manda no formato, nunca o contrário.

O usuário, em 08/12/2026: *"é pra identificar os melhores formatos para cada vídeo e aplicar da melhor forma possível em qualquer vídeo bruto"*. A skill não pertence a nenhum cliente, nicho ou visual. `exemplos/` é só um caso resolvido: consulte para ver **como** se programa, não para decidir **o que** fazer.

| Arquivo | Quando abrir |
|---|---|
| `maestro/PROCESSO-VIDEO.md` | sempre, antes de editar |
| `FICHAS.md` | **sempre**, na escolha: o que cada formato exige do bruto, como abre, como se monta e o que estraga |
| `referências/formatos/` | catálogo com imagens e resultados de testes, **se existir neste computador**; sem ele, use o `FICHAS.md` |
| `MONTAGEM.md` | na hora de montar |
| skills de `hyperframes-registry` e `motion-broll` | se um formato pedir uma técnica que a fábrica não tem (animação, gráfico, 3D, texto) |

## Entrega
- **Padrão:** cada arquivo bruto gera 6 vídeos: o principal + 5 formatos. Principal numerado na ordem dos brutos: `1. <assunto>.mp4`, `2. <assunto>.mp4`... (ex.: 7 brutos → `1.` a `7.`), para ele mandar ao cliente. As 5 variações seguem `01-<formato>.mp4` a `05-<formato>.mp4`, sem essa numeração (pedido de 09/12/2026). Se ele pedir outra quantidade, um formato só ou apenas a recomendação, faça isso.
- Na pasta "formatos brutos", cada arquivo é um vídeo completo: não misture. Em outro material, arquivos que são takes da mesma cena, produto ou serviço podem formar um conjunto.
- Saída: `processamento/estilos/formatos/<slug>/entrega/<assunto>/`, só com os MP4 (sem `METADADOS.md` desde 09/12/2026, a pedido dele).
- Mostre o plano e siga, sem esperar aprovação.

## 1. Diagnosticar o bruto
Rode `novo.sh` (ver `MONTAGEM.md`), leia a transcrição inteira e olhe a folha de quadros. Só depois pense em formato. Responda em `PLANO.md`:

1. **Que material é?** Fala, conversa, produto, processo, transformação, lugar, evento, rotina, sem fala. Pode ser mais de um.
2. **Qual é a verdade central?** Uma frase: o que a pessoa leva deste vídeo.
3. **Momentos de ouro,** com o tempo de cada um: frase mais forte, número, revelação, reação, gesto, movimento, som bom, imagem mais bonita.
4. **Para quem é, e para quem essa pessoa mandaria?**
5. **Emoção possível:** curiosidade, alívio, identificação, surpresa, satisfação, riso, desejo, alerta.
6. **O que o bruto tem e o que falta?** Começo e fim de um processo? Dois lados? Pergunta gravada? Câmera fixa? Som aproveitável? Espaço livre no quadro?
7. **Limites:** imagem de terceiros, rosto de cliente ou criança, promessa, profissão regulamentada, marca.

## 2. Achar os formatos
1. **Lista longa:** comece pela tabela por tipo de bruto de `FICHAS.md`, percorra **todas** as famílias e anote de 10 a 15 candidatos. Não pare nos primeiros nem nos já usados.
2. **Corte eliminatório:** sai o formato cujo "precisa ter" o bruto não cumpre. Gráfico, texto e montagem podem ser criados; fala, reação, resultado, pergunta de seguidor, depoimento e dado, **não**. Se só falta uma gravação simples, vai para a lista "vale gravar".
3. **Nota de 0 a 5** para os que sobraram:

| Critério | Peso | Pergunta |
|---|---|---|
| Encaixe | 3 | O formato deixa este conteúdo **mais** claro ou mais forte do que o vídeo cru? |
| Gancho | 3 | Há imagem ou frase **real** no bruto que pare o dedo nos 2 primeiros segundos, mesmo sem som? |
| Retenção | 2 | Existe motivo para ficar até o fim (revelação, lista, placar, resultado)? |
| Ação | 2 | A pessoa mandaria, salvaria ou comentaria? Por quê? |
| Execução | 2 | Dá para ficar excelente com este material? |

   Encaixe ou gancho abaixo de 3 elimina. A nota organiza o raciocínio; não é previsão de alcance.
4. **Desempate, nesta ordem:** resultados dos testes dele (no guia) > encaixe com o bruto > dados gerais da pesquisa. Dado de anúncio não vale automaticamente para Reels orgânico.
5. **Montar o conjunto:** pegue as maiores notas, mas troque as que se parecem. Os 5 devem variar em:
   - **primeira imagem** e **tipo de gancho** (`FICHAS.md`, parte 2);
   - **ordem:** natural, conclusão primeiro, só um trecho;
   - **duração:** em geral 2 curtos e 1 mais completo;
   - **edição:** ao menos 1 quase crua e 1 conduzida por motion ou montagem, se o bruto permitir;
   - **objetivo:** alcance, envio, salvamento, comentário, confiança, venda.
6. **Se não houver 5 formatos bons,** use 2 ângulos bem diferentes do mesmo formato ou entregue menos e explique. Nunca force um formato fraco para completar a conta.

No `PLANO.md` e no resumo para ele, uma linha por escolhido: **formato → momento do bruto que sustenta → por que deve funcionar → métrica**. Registre também 2 ou 3 descartados com o motivo, e o que valeria gravar.

## 3. Aplicar da melhor forma
Para cada escolhido, antes de programar:
- **Leia a ficha e olhe a imagem do exemplo,** quando houver. O formato tem que ser reconhecido na primeira olhada: caixinha parece caixinha, reunião parece reunião.
- **Escreva os 3 primeiros segundos:** o que se vê, o que se lê, o que se ouve.
- **Defina a recompensa** e onde ela cai. O vídeo cumpre o que o gancho promete.
- **Escolha o visual pelo assunto:** fonte, paleta, trilha e ritmo próprios. Paleta da marca ou do cenário.
- **Tire o que não ajuda.** Nativo, som real e relato íntimo ficam piores com muita edição.

O **principal** é a melhor versão completa do bruto, clean e profissional. Também nasce do diagnóstico: fala vira pessoa em destaque com motion que prova; processo vira imagem e som; imóvel vira percurso.

Formato fora do catálogo é bem-vindo quando o bruto pedir. Se for aprovado, ganha uma ficha.

### Regras para qualquer bruto
- **Fala:** tire bastidor, erro e conversa com a equipe. Fala repetida: em regra a **última** tentativa é a melhor; compare. Trecho `<< CONFERIR` pode ser voz de fora: olhe a boca. Nunca mude o sentido.
- **Sem fala:** a história é feita por ação, texto curto e som real. Locução só se ajudar muito, seguindo o guia do projeto e contando apenas o que é verdade.
- **Horizontal:** escolha o ponto de interesse corte a corte. Se o corte vertical perder o essencial, use janela, tela dividida ou a imagem inteira com fundo útil.
- **Gancho** no quadro 0, entendido sem som. Lista ou quadro vazio por no máximo ~6 s.
- **Legenda** de 2 a 5 palavras, quebrada pelo sentido, fora da boca, dos olhos, das mãos que trabalham e do produto.
- **Fatos:** confira em fonte confiável o que vai para a tela; número com fonte visível. Print, conversa, avaliação, nota e pergunta só se forem reais. Simulação deve parecer simulação.
- **Duração:** a que a ideia pede. 30 a 60 s é ponto de partida; abaixo de 3 min para alcançar quem não segue.
- **Música bem baixa, a voz sobressai,** principalmente no principal. Ele pediu duas vezes: em 08/12/2026 a trilha estava alta, e em 09/12/2026, com 18 dB, **ainda** estava alta. Voz **24 dB acima** da trilha durante a fala; nas pausas a música sobe no máximo 3 dB. A fábrica já aplica isso; na dúvida, mais baixa.
- **Cor:** só correção técnica leve. **Som:** -14 LUFS, pico ≤ -1,5 dBTP, efeito no instante exato.

## 4. Conferir
Veja cada vídeo como quem nunca viu o bruto:
1. Sem som, em 2 segundos, dá para saber do que se trata e por que ficar?
2. O formato é reconhecível e a promessa foi cumprida?
3. Se eu trocasse o bruto por outro, a edição serviria igual? Então está genérica: refaça.
4. Lado a lado, os 6 parecem vídeos diferentes ou o mesmo com outra cor?
5. Algum trecho pode sair sem fazer falta? Tire.

Técnica: folha dos MP4 finais, transcrição do áudio final contra o roteiro (se houver fala), medição de volume e da distância entre voz e trilha (o comando `som` imprime).

**Lote de vários brutos:** faça e mostre **um principal pronto** antes dos outros. Em 09/12/2026, 42 vídeos foram reprovados juntos ("não gostei dos resultados"); o principal daquele lote (painel creme descendo, b-roll de banco, cartões e listas) não é modelo.

## 5. Relatório
Sem `METADADOS.md` (decisão de 09/12/2026: ele não precisa). O nome do arquivo já diz o formato.
No relatório, curto: formatos e motivos, o que cortou, o que precisa de confirmação, por quais 3 começar. **Não prometa que vai viralizar.**

## Cuidados por área
- **Profissão regulamentada** (saúde, direito, corretagem, finanças): confira a regra do conselho antes. Médicos: CFM 2.336/2023, com nome, CRM, "MÉDICO" e especialidade com RQE; sem promessa de resultado.
- **Antes e depois, cliente, paciente, criança:** autorização e regra da área.
- **Imóvel:** sem prometer valorização. **Produto:** preço e oferta só se o projeto permitir.
- **React e notícia:** direito de uso do material de terceiros.
- **Trilhas de `biblioteca/musica/mixkit/`:** Mixkit, só internet; não usar em TV nem rádio.

## Aprender
- Resultado de teste contado por ele: registre no guia (formato, nicho, tipo de bruto, gancho, tempo assistido, envios) e use no próximo desempate. Um resultado é indício; padrão, só depois de vários.
- Execução nova aprovada: melhore a ficha do formato. Gosto de um cliente fica no guia dele.
- Pesquisa do catálogo com mais de 6 meses (feita em 07/12/2026): refaça antes de usar os números.
