# formato novo: JOGO DA PAUSA. Convite -> roleta de biscoitos -> qual saiu? -> kit -> como corta -> chamada
c1,c2,c3,c4=p(1),p(2),p(3),p(4);sh="filter:drop-shadow(0 22px 18px rgba(60,20,90,.28));";sb="filter:drop-shadow(0 16px 12px rgba(90,45,10,.35));"
Y="#FFD23F";R0=q(TP["frases"][0][1]+.12);PQ=[2,5]
def grade(pre,a,y0,larg,gx,gy,st,num=False,nome=""):
    G=""
    for k in range(6):
        s,i=solto(f"{pre}{k+1}.png",larg*(.86 if k in PQ else 1),540+(k%3-1)*gx,y0+(k//3)*gy,a+(0 if a==0 else k*.045),dict(scale=.75,rotation=[-9,7,-6,8,-7,9][k]),.42,st);G+=s
        TL.append(f'tl.to("#{i}",{{keyframes:[{{y:-26,duration:.16,ease:"power2.out"}},{{y:0,duration:.2,ease:"bounce.out"}}]}},{a+1.0+k*.07:.3f});')
    return G
# moldura fixa da roleta: a mesma do convite até o resultado, para o fundo não piscar
def alvo(dentro): return f'<div style="position:absolute;left:120px;top:620px;width:840px;height:840px;border-radius:64px;background:#fff;border:16px solid #5A14C8;box-shadow:0 24px 0 #35107a22"></div>{dentro}'
def peca(k,vis,i,larg=640):
    w,h=tam(f"b{k+1}.png");shutil.copy(FO+f"b{k+1}.png",H+"/assets/");l=larg*(.86 if k in PQ else 1);l=min(l,680*w/h);alt=l*h/w
    return f'<img class="so" id="{i}" src="assets/b{k+1}.png" alt="" style="left:{540-l/2:.0f}px;top:{1040-alt/2:.0f}px;width:{l:.0f}px;height:{alt:.0f}px;{sb}{"" if vis else "visibility:hidden"}">'
def roda(a,passos,pre):      # troca de biscoito nos instantes de "passos"; devolve o html
    G="".join(peca(k,k==0,f"{pre}{k}") for k in range(6));at=0
    for j,t in enumerate(passos):
        nv=(at+1)%6;TL.append(f'tl.set("#{pre}{at}",{{autoAlpha:0}},{t});tl.set("#{pre}{nv}",{{autoAlpha:1}},{t});');at=nv
    return G
pa=p(0,"pausa");bi=p(0,"biscoito");ul=p(0,"primeiro")
lento=[q(t) for t in [.55+.42*k for k in range(40)] if t<R0-.2]
cena(0,R0,Y,alvo(roda(0,lento,"g")))
som(pa,U+"pause.mp3",-17);texto(0,pa,"Bora brincar?");texto(pa,bi,"Pausa<br>o vídeo!");texto(bi,ul,"O que parar<br>na tela...");texto(ul,R0,"...você faz<br>primeiro!")
v=[];t=R0+.16                 # roleta: 6 trocas por segundo, freando no fim
while t<c1-.95: v.append(q(t));t+=5/30
for d in(.2,.27,.36):
    if t<c1-.1: v.append(q(t));t+=d
cena(R0,c1,Y,alvo(roda(R0,v,"r")));texto(R0,c1,"PAUSA!",st="font-size:190px");[som(x,U+"tick.mp3" if os.path.exists(RZ+"/biblioteca/sfx/"+U+"tick.mp3") else U+"toggle-on.mp3",-20) for x in v]
cena(c1,c2,Y,grade("b",c1,860,315,325,400,sb));texto(c1,c2,"Qual saiu<br>pra você?");som(c1,U+"toggle-on.mp3",-15)
ap=p(2,"apertou");co=p(2,"corta",2);cm=p(2,"marca");td=p(2,"todos")
cena(c2,ap,"#C9B8FF",grade("k",c2,860,310,325,390,sh));texto(c2,td,"6 cortadores");texto(td,ap,"Todos<br>diferentes")
s1,i1=solto("b5.png",700,540,1080,ap,dict(scale=1),.01,sb);s2,i2=solto("k5.png",735,540,1080,ap,dict(y=-330,scale=1.12,rotation=-6),.34,sh)
TL[-1]=TL[-1].replace("back.out(1.6)","power3.in");TL.append(f'tl.to("#{i2}",{{scale:.97,duration:.1,yoyo:true,repeat:1}},{ap+.36:.3f});tl.to("#{i2}",{{x:980,y:-420,rotation:26,duration:.5,ease:"power2.in"}},{cm-.12:.3f});');som(ap+.32,U+"press.mp3",-13);som(cm-.05,WH,-22)
cena(ap,c3,"#FFB07A",s1+s2);texto(ap,co,"Apertou");texto(co,cm,"Corta...");texto(cm,c3,"e marca!");selo(ap,c3,"Imagem ilustrativa",1530)
se=p(3,"cada");U3=[("biscoito","Biscoito","b1.png",Y,sb),("pasta","Pasta<br>americana","b2.png","#FF8FB1","filter:grayscale(1) brightness(1.45) contrast(.8) drop-shadow(0 16px 12px rgba(90,45,10,.3));"),("biscuí","Biscuit","b6.png","#7FD8FF","filter:sepia(.4) hue-rotate(290deg) saturate(1.5) brightness(1.12) drop-shadow(0 16px 12px rgba(90,45,10,.3));")]
ts=[c3]+[p(3,w[0]) for w in U3[1:]]+[se]
for k,w in enumerate(U3): s,i=solto(w[2],700 if k!=2 else 620,540,1060,ts[k],dict(scale=.8,rotation=12*(-1)**k),.32,w[4]);cena(ts[k],ts[k+1],w[3],s);texto(ts[k],ts[k+1],w[1]);som(ts[k],U+"toggle-on.mp3",-20)
selo(ts[1],se,"Cores ilustrativas",1530)
s,i=solto("k2.png",640,570,1060,se,dict(scale=.85,rotation=-8),.4,sh);h=640*tam("k2.png")[1]/tam("k2.png")[0]
cena(se,c4,"#C9B8FF",s+linha(255,1470,885,1470,se+.2,"#4B12A8")+linha(185,int(1060-h/2+8),185,int(1060+h/2-8),se+.35,"#4B12A8"));texto(se,c4,"7 cm<small>cada um</small>")
cena(c4,FIM,Y,grade("k",c4,900,310,325,390,sh));texto(c4,FIM,"Garante o seu");botao(c4+.2,y=430)
fechar("#35107A","#5A14C8","hip-hop-02",12.4,Y)
