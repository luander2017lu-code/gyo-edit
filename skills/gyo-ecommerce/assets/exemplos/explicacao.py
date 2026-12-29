# EXEMPLO de explicação animada (21 s, aprovado). Copiar para <job>/cenas.py e trocar fotos, textos, cores e palavras.
# Roteiro deste exemplo, um bloco de gravação por linha (0 a 4):
#   0 Olha só essa toalha: pendurada, e nenhum furo na parede! Sabe como?
#   1 O gancho gruda com fita adesiva. É só limpar bem a parede, esperar secar, e apertar firme.
#   2 Pendura toalha, escova, bucha... só não exagera no peso, tá? Vai até um quilo e meio.
#   3 E aí, você escolhe: preto ou branco?
#   4 Toca aqui no produto e garante o seu!
# p(bloco,"palavra"[,vez]) = momento em que ela é falada; p(bloco) = começo do bloco; FIM = fim do vídeo
# cena(início,fim,fundo,conteúdo) | foto(arquivo,(x,y,zoom) inicial,(x,y,zoom) final,início,fim,anc=ponto da tela onde x,y fica)
# texto(início,fim,"linha 1<br>linha 2") | som(tempo,efeito,dB) | botao(início) | fechar(cor do texto,destaque,música,início da música,fundo,css)
# explicação animada: "sem furo. Sabe como?" -> resposta -> uso -> limite -> escolha
ne,sa,oc,so,ap=p(0,"nenhum"),p(0,"sabe"),p(1),p(1,"limpar"),p(1,"apertar");c1=p(2)
cena(0,sa,"#cfc2b3",foto("g5.jpg",(.27,.36,1.55),(.42,.36,1.12),0,sa,anc=(520,580)));texto(0,ne,"Olha só<br>essa toalha");texto(ne,sa,"Nenhum furo<br>na parede")
cena(sa,oc,"#c79a62",foto("g2.jpg",(.40,.37,1.35),(.40,.37,1.45),sa,oc,anc=(500,620)));texto(sa,oc,"Sabe como?",st="font-size:128px");som(sa,WH,-24)
cena(oc,so,"#e6e6e6",foto("g4a.jpg",(.5,.63,1.0),(.5,.63,1.08),oc,so,anc=(540,1290)));texto(oc,so,"Fita adesiva<br>no gancho")
cena(so,c1,"#e6e6e6",foto("g4b.jpg",(.5,.63,1.0),(.5,.63,1.0),so,ap,anc=(540,1290)))
TL.append(f'tl.to("#f{n[0]-1}",{{x:"-=54",y:"-=129",scale:"+={1080/tam("g4b.jpg")[0]*.1:.4f}",duration:.22,ease:"power3.in"}},{ap});')
es=p(1,"esperar");texto(so,es,"1. Limpa<br>a parede");texto(es,ap,"2. Deixa<br>secar");texto(ap,c1,"3. Aperta<br>firme");som(ap+.2,U+"press.mp3",-14)
ec,bu,pe,va=p(2,"escova"),p(2,"bucha"),p(2,"só"),p(2,"vai")
cena(c1,ec,"#cfc2b3",foto("g5.jpg",(.62,.36,1.4),(.40,.36,1.3),c1,ec,anc=(520,560)));texto(c1,ec,"Toalha")
cena(ec,bu,"#cfc2b3",foto("g5r.jpg",(.10,.42,1.36),(.10,.46,1.44),ec,bu,anc=(420,900)));texto(ec,bu,"Escova",cls="pl",y=1110)
cena(bu,pe,"#cfc2b3",foto("g5r.jpg",(.42,.42,1.48),(.44,.42,1.38),bu,pe,anc=(500,960)));texto(bu,pe,"Bucha",cls="pl",y=1110)
for t in(c1,ec,bu): som(t,U+"toggle-on.mp3",-20)
ei,pr=p(3),p(3,"preto")
cena(pe,ei,"#fdfdfd",foto("g6p.jpg",(.5,.5,.80),(.5,.5,.80),pe,ei,caixa=(0,520,1080,1400),anc=(600,680),ease="none"),zoom=1.06)
texto(pe,va,"Coisa leve,<br>tá?");texto(va,ei,"Até 1,5 kg")
br=p(3,"branco");tq=p(4)
cena(ei,tq,"#fdfdfd",foto("g6.jpg",(.27,.5,1.6),(.27,.5,1.6),ei,br,caixa=(0,520,1080,1400),anc=(540,680),ease="none"))
TL.append(f'tl.to("#f{n[0]-1}",{{x:-{1080*1.6*.797-540:.0f},duration:.42,ease:"power3.inOut"}},{br-.1:.3f});');som(br-.1,WH,-24)
texto(ei,pr,"Você<br>escolhe");texto(pr,br,"Preto");texto(br,tq,"ou branco?")
cena(tq,FIM,"#c79a62",foto("g2.jpg",(.42,.37,1.2),(.46,.37,1.03),tq,FIM,anc=(500,700)))
texto(tq,FIM,"Garante<br>o seu");botao(tq+.25,y=520)
fechar("#1D1714","#D9531E","r-b-vibes-1",12.668,"#cfc2b3",".pl>div{display:inline-block;background:#1D1714;color:#fff;border-radius:26px;padding:16px 34px 26px;font-size:80px}")
