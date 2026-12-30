# formato novo: O OBJETO FALA. O celular conta a história; olhos na tela apagada da foto real e balão de fala.
B="#141A3A";c1,c2,c3,c4=p(1),p(2),p(3),p(4)
def olhos(cx,cy,s,a,b,humor):
    n[0]+=1;i=f"e{n[0]}"
    boca={"triste":"M-34 92Q0 62 34 92","feliz":"M-40 66Q0 116 40 66"}[humor]
    for t in ([a+.55+k*1.35 for k in range(int((b-a-.4)/1.35)+1)]):
        if t+.2<b: TL.append(f'tl.to("#{i}",{{keyframes:[{{scaleY:.1,duration:.07}},{{scaleY:1,duration:.1}}],transformOrigin:"50% 50%"}},{t:.3f});')
    if humor=="triste": TL.append(f'tl.to("#{i}o",{{keyframes:[{{x:-14,duration:.25}},{{x:-14,duration:.4}},{{x:14,duration:.3}},{{x:14,duration:.4}},{{x:0,duration:.25}}]}},{a+.75:.3f});')
    sob='<path d="M-66 -52L-26 -66M66 -52L26 -66" stroke-width="9"/>' if humor=="triste" else ""
    return f'<g transform="matrix(.994 .108 -.165 .986 {cx} {cy}) scale({s})" fill="none" stroke="#BFF3FF" stroke-linecap="round"><g id="{i}o"><g id="{i}" fill="#BFF3FF" stroke="none"><rect x="-66" y="-36" width="38" height="64" rx="19"/><rect x="28" y="-36" width="38" height="64" rx="19"/></g>{sob}</g><path d="{boca}" stroke-width="10"/></g>'
def viva(html,src,g):     # põe o desenho no mesmo movimento da foto
    import re
    w,h=tam(src);i=re.search(r'<img id="(f\d+)"',html).group(1)
    return re.sub(r'<img id="f\d+"[^>]*>',f'<div id="{i}" class="im" style="width:{w}px;height:{h}px"><img src="assets/{src}" width="{w}" height="{h}" alt="" style="display:block"><svg viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px">{g}</svg></div>',html)
OC=(705,1046)      # centro da tela em qc.jpg
def fala(a,b,t,y=292,st=""): texto(a,b,t,cls="bl",y=y,st=st)
# 1. perdido na cama
to=p(0,"toda");pe=p(0,"perde")
for f in("lencol.jpg","manta.png","fone.png"): shutil.copy(FO+f,H+"/assets/")
w,h=tam("fone.png")
cena(0,c1,B,f'''<img src="assets/lencol.jpg" alt="" style="position:absolute;left:0;top:0;width:1080px;height:1920px">
<div id="fone" style="position:absolute;left:170px;top:640px;width:{w}px;height:{h}px;transform-origin:50% 100%"><img src="assets/fone.png" alt="" style="display:block;filter:drop-shadow(-10px 26px 26px rgba(20,20,50,.45))"><svg viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;overflow:visible">{olhos(348,330,2.0,0,c1,"triste")}</svg></div>
<img id="manta" src="assets/manta.png" alt="" style="position:absolute;left:-1250px;top:700px;width:2600px;max-width:none"><div style="position:absolute;inset:0;background:linear-gradient(#0b1030a8,#0b103055 40%,#0b103070)"></div>''',zoom=1.05)
TL.append('tl.fromTo("#fone",{rotation:-5,y:0},{rotation:4,y:-14,duration:.8,ease:"sine.inOut",yoyo:true,repeat:5},0);')
TL.append(f'tl.to("#fone",{{y:330,duration:{c1-pe:.3f},ease:"power2.in",overwrite:"auto"}},{pe});tl.to("#manta",{{y:-150,duration:{c1-pe:.3f},ease:"power2.in"}},{pe});')
fala(0,to,"Oi! Eu sou o<br>seu celular");fala(to,pe,"Toda noite<br>é isso...");fala(pe,c1,"Cadê eu?")
# 2. chegou o suporte
el=p(1,"ele");ec=p(1,"eu")
cena(c1,ec,B,foto("qb.jpg",(.5,.5,1.12),(.5,.52,1.0),c1,ec));fala(c1,el,"Até chegar<br>o suporte");fala(el,ec,"Ele pendura<br>na cama");som(c1,WH,-22);som(el+.35,U+"snap.mp3",-15)
Z=lambda a,b,de,pa,mais="",f="qc.jpg",dy=0:viva(foto(f,de,pa,a,b),f,olhos(OC[0],OC[1]+dy,1.5,a,b,"feliz")+mais)
cena(ec,c2,B,Z(ec,c2,(.5,.5,1.0),(.5,.46,1.07)));fala(ec,c2,"E eu fico<br>em pé!");som(ec+.05,U+"drop.mp3",-16)
# 3. cabo e aviso
so=p(2,"só");bo=p(2,"borda")
cb=p(2,"cabo");an2='<ellipse id="ca" cx="590" cy="1850" rx="105" ry="185" fill="none" stroke="#FF7A2F" stroke-width="15" pathLength="1" stroke-dasharray="1 1" style="visibility:hidden"/>';TL.append(f'tl.fromTo("#ca",{{autoAlpha:0,strokeDashoffset:1}},{{autoAlpha:1,strokeDashoffset:0,duration:.6,ease:"power2.out",immediateRender:false}},{cb});')
cena(c2,so,B,Z(c2,so,(.5,.5,1.0),(.47,.53,1.09),an2));fala(c2,so,"O cabo passa<br>por baixo")
cena(so,c3,B,foto("q6.jpg",(.5,.5,1.0),(.5,.5,1.0),so,c3,ease="none")+'<svg class="sv" viewBox="0 0 1080 1920" fill="none" stroke="#FF7A2F" stroke-width="13" stroke-linecap="round"><path id="an" d="M120 800C120 660 230 600 330 600C450 600 510 690 500 800C490 930 400 990 300 985C190 980 120 920 120 800Z" pathLength="1" stroke-dasharray="1 1" style="visibility:hidden"/></svg>')
TL.append(f'tl.fromTo("#an",{{autoAlpha:0,strokeDashoffset:1}},{{autoAlpha:1,strokeDashoffset:0,duration:.6,ease:"power2.out",immediateRender:false}},{bo});')
fala(so,bo,"Só olha antes,<br>tá?");fala(bo,c3,"Sua cama<br>tem borda?")
# 4. cores
qs=[p(3,x) for x in("preto","branco","cinza","laranja")];G=""
for k,t in enumerate(qs):
    s,i=solto(f"cor{k+1}.jpg",400,330+(k%2)*420,800+(k//2)*370,c3+k*.05,dict(scale=.85),.3,"border-radius:40px;");G+=s;som(t,U+"toggle-on.mp3",-19)
    TL.append(f'tl.to("#{i}",{{keyframes:[{{scale:1.1,duration:.14}},{{scale:1,duration:.22}}]}},{max(t,c3+.5):.3f});')
cena(c3,c4,"#2A3470",G);fala(c3,qs[0],"Escolhe<br>a cor")
for k,x in enumerate(("Preto","Branco","Cinza","Laranja")): fala(qs[k],qs[k+1] if k<3 else c4,x)
# 5. chamada
cena(c4,FIM,B,Z(c4,FIM,(.5,.5,1.05),(.5,.5,1.0),"","qd.jpg",112));fala(c4,FIM,"Me tira do lençol!",st="font-size:80px");botao(c4+.3,y=462)
selo(0,c1,"Imagem ilustrativa",1690,"color:#fff");selo(ec,so,"Celular e cabo não inclusos",1760,"left:560px;color:#fff;text-shadow:0 1px 10px #000a");selo(c4,FIM,"Celular e cabo não inclusos",1760,"left:560px;color:#fff;text-shadow:0 1px 10px #000a")
fechar("#141A3A","#F0601A","lo-fi-01",12.03,B,".bl{font-size:92px}.bl>div{display:inline-block;background:#fff;border-radius:46px;padding:22px 44px 32px;position:relative}.bl>div:after{content:'';position:absolute;left:90px;bottom:-30px;border:18px solid transparent;border-top:18px solid #fff;border-left:18px solid #fff}")
