"""Monta o vídeo de fotos com texto grande que troca junto com a fala (formato aprovado).
uso: cenas.py <pasta do job> [--teste]
Lê <job>/cenas.py (as cenas; exemplo em assets/exemplos/explicacao.py), <job>/fotos/ e <job>/voz/.
Escreve <job>/hf/index.html e <job>/som.json. --teste: usa tempos estimados, antes de a voz ficar pronta."""
import json,sys,glob,os,shutil,subprocess
if len(sys.argv)<2: sys.exit(__doc__)
for _s in (sys.stdout,sys.stderr): _s.reconfigure(encoding="utf-8")
RZ=os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)),"../../..")).replace("\\","/")
J=os.path.abspath(sys.argv[1]).replace("\\","/"); H=J+"/hf"; FO=J+"/fotos/"; N=os.path.basename(J)
R=json.load(open(J+"/voz/roteiro.json",encoding="utf8"))["frases"]
if "--teste" in sys.argv or not os.path.exists(J+"/voz/tempos.json"):
    p=.06;P=[];F=[]
    for f in R:
        a=p
        for w in f.split(): d=.14+.045*len(w);P.append([w,p,p+d]);p+=d
        F.append([a,p]);p+=.16
    TP=dict(duracao=p,frases=F,palavras=P)
else: TP=json.load(open(J+"/voz/tempos.json",encoding="utf8"))
ini=[0]
for f in R: ini.append(ini[-1]+len(f.split()))
FIM=round(TP["frases"][-1][1]+.95,3)
q=lambda x:max(0,round(round(x*30)/30-.007,4))        # corte no quadro, adiantado 7 ms
def p(f,pal=None,vez=1):                                     # começo da frase, ou da palavra que começa com pal
    if pal is None: return q(TP["frases"][f][0]-.08)
    for i in range(ini[f],ini[f+1]):
        if TP["palavras"][i][0].lower().strip('"')==pal or TP["palavras"][i][0].lower().strip('",.?!:').startswith(pal):
            vez-=1
            if vez==0: return q(TP["palavras"][i][1]-.05)
    raise SystemExit(f"palavra {pal} não está na frase {f}")
os.makedirs(H+"/assets/fonts",exist_ok=True);os.makedirs(H+"/lib",exist_ok=True)
shutil.copy(f"{RZ}/biblioteca/fontes/InterTight.ttf",H+"/assets/fonts/")
if not os.path.exists(H+"/lib/gsap.min.js"):
    import urllib.request; urllib.request.urlretrieve("https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js",H+"/lib/gsap.min.js")
D,TL=[],[];SFX=[];n=[0]
_t={}
def tam(src):   # largura e altura da foto
    if src not in _t: _t[src]=tuple(int(v) for v in subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",FO+src],capture_output=True,text=True,check=True).stdout.strip().strip(",").split(",")[:2])
    return _t[src]
def cena(a,b,bg,dentro="",st="",zoom=0):
    n[0]+=1;i=f"s{n[0]}"
    if zoom: dentro=f'<div class="zz" id="{i}z">{dentro}</div>';TL.append(f'tl.fromTo("#{i}z",{{scale:1}},{{scale:{zoom},duration:{b-a:.3f},ease:"none",immediateRender:false}},{a});')
    D.append(f'<div class="clip c" id="{i}" data-start="{a}" data-duration="{round(b-a,4)}" data-track-index="{n[0]%2}" style="background:{bg};{st}">{dentro}</div>');return i
def foto(src,de,para,a,b,caixa=(0,0,1080,1920),anc=None,ease="sine.inOut",raio=0,extra=""):
    """foto dentro de uma caixa; de/para=(x,y da foto em 0..1, escala relativa a cobrir a largura da caixa)"""
    w,h=tam(src);shutil.copy(FO+src,H+"/assets/");n[0]+=1;i=f"f{n[0]}";x,y,cw,ch=caixa;ax,ay=anc or (cw/2,ch/2);b0=cw/w
    def T(v): u,vv,s=v;s*=b0;X=ax-u*w*s;Y=ay-vv*h*s; return dict(x=round(min(0,max(cw-w*s,X)),2) if w*s>=cw-.5 else round(X,2),y=round(min(0,max(ch-h*s,Y)),2) if h*s>=ch-.5 else round(Y,2),scale=round(s,4))
    TL.append(f'tl.fromTo("#{i}",{json.dumps(T(de))},{{...{json.dumps(T(para))},duration:{round(b-a,3)},ease:"{ease}",immediateRender:{str(a==0).lower()}}},{a});')
    return f'<div class="cx" style="left:{x}px;top:{y}px;width:{cw}px;height:{ch}px;border-radius:{raio}px;{extra}"><img id="{i}" class="im" src="assets/{src}" width="{w}" height="{h}" alt=""></div>'
def texto(a,b,t,cls="",y=296,st=""):
    n[0]+=1;i=f"t{n[0]}";D.append(f'<div class="clip tx {cls}" id="{i}" data-start="{a}" data-duration="{round(b-a,4)}" data-track-index="{20+n[0]}" style="top:{y}px;{st}"><div id="{i}i">{t}</div></div>')
    TL.append(f'tl.fromTo("#{i}i",{{y:{0 if a==0 else 26},scale:{1.05 if a==0 else .97}}},{{y:0,scale:1,duration:.26,ease:"power3.out",immediateRender:{str(a==0).lower()}}},{a});')
def selo(a,b,t,y=1500,st=""): n[0]+=1;D.append(f'<div class="clip sl" data-start="{a}" data-duration="{round(b-a,4)}" data-track-index="{20+n[0]}" id="z{n[0]}" style="top:{y}px;{st}">{t}</div>')
def botao(a,y=1120,t="Toque no produto"):
    n[0]+=1;i=f"b{n[0]}";D.append(f'<div class="clip bt" id="{i}" data-start="{a}" data-duration="{round(FIM-a,4)}" data-track-index="{20+n[0]}" style="top:{y}px"><span id="{i}i">{t}</span></div>')
    TL.append(f'tl.fromTo("#{i}i",{{scale:.7}},{{scale:1,duration:.32,ease:"back.out(1.8)",immediateRender:false}},{a});tl.to("#{i}i",{{keyframes:[{{scale:1.06,duration:.2}},{{scale:1,duration:.24}}]}},{round(min(FIM-.6,a+.9),3)});');SFX.append([a+.02,"biblioteca/sfx/uisfx-cc0/soft/toggle-on.mp3",-19])
def solto(src,larg,x,y,a,ent=None,dur=.4,st="",ate=None,cont=None):
    """recorte solto (vai dentro de uma cena); centro em x,y"""
    w,h=tam(src);shutil.copy(FO+src,H+"/assets/");n[0]+=1;i=f"o{n[0]}";alt=larg*h/w
    e=ent or dict(scale=.7,rotation=-8); TL.append(f'tl.fromTo("#{i}",{{autoAlpha:0,...{json.dumps(e)}}},{{autoAlpha:1,x:0,y:0,scale:1,rotation:0,duration:{dur},ease:"back.out(1.6)",immediateRender:{str(a==0).lower()}}},{a});')
    if a==0: TL[-1]=TL[-1].replace("autoAlpha:0,","",1).replace("{autoAlpha:0","{autoAlpha:1")
    if ate: TL.append(f'tl.set("#{i}",{{autoAlpha:0}},{ate});')
    if cont: TL.append(f'tl.to("#{i}",{cont[1]},{cont[0]});')
    return f'<img id="{i}" class="so" src="assets/{src}" alt="" style="left:{x-larg/2:.0f}px;top:{y-alt/2:.0f}px;width:{larg}px;height:{alt:.0f}px;{st}{"" if a==0 else "visibility:hidden;"}">',i
def linha(x1,y1,x2,y2,a,cor):
    n[0]+=1;i=f"l{n[0]}";v=x1==x2;k=22;d=f"M{x1-k} {y1}H{x1+k}M{x1} {y1}V{y2}M{x1-k} {y2}H{x1+k}" if v else f"M{x1} {y1-k}V{y1+k}M{x1} {y1}H{x2}M{x2} {y1-k}V{y1+k}"
    TL.append(f'tl.fromTo("#{i}",{{autoAlpha:0,strokeDashoffset:1}},{{autoAlpha:1,strokeDashoffset:0,duration:.45,ease:"power2.out",immediateRender:false}},{a});')
    return f'<svg class="sv" viewBox="0 0 1080 1920" fill="none" stroke="{cor}" stroke-width="7" stroke-linecap="round"><path id="{i}" d="{d}" pathLength="1" stroke-dasharray="1 1" style="visibility:hidden"/></svg>'
def som(t,arq,db): SFX.append([round(t,3),"biblioteca/sfx/"+arq,db])
WH="openverse/whoosh/swipe-whoosh_b7ae7822.mp3";U="uisfx-cc0/soft/"
def fechar(cor,dest,musica,mini,fundo,css=""):
    h=f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=1080,height=1920"><title>{N}</title><style>
@font-face{{font-family:IT;src:url(assets/fonts/InterTight.ttf);font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:{fundo}}}#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:IT;color:{cor};background:{fundo}}}
.c{{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden}}.cx{{position:absolute;overflow:hidden}}.im{{position:absolute;left:0;top:0;transform-origin:0 0;display:block;max-width:none}}
.zz{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 60%}}.so{{position:absolute;display:block}}.sv{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.tx{{position:absolute;left:120px;width:800px;font-weight:820;font-size:112px;line-height:1;letter-spacing:-.045em;z-index:5}}.tx>div{{transform-origin:0 50%}}.tx small{{font-size:58px;font-weight:700;letter-spacing:-.025em;line-height:1.12;display:block;margin-top:14px}}
.sl{{position:absolute;left:120px;font-weight:650;font-size:34px;letter-spacing:-.01em;z-index:5}}
.bt{{position:absolute;left:120px;width:800px;z-index:6}}.bt span{{display:inline-block;background:{dest};color:#fff;border-radius:70px;padding:28px 54px 34px;font-weight:780;font-size:56px;letter-spacing:-.02em;transform-origin:0 50%}}
{css}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{FIM}" data-width="1080" data-height="1920">
{chr(10).join(D)}
<audio id="som" src="assets/som.wav" data-start="0" data-duration="{FIM}" data-track-index="10" data-volume="1"></audio></div><script src="lib/gsap.min.js"></script><script>const tl=gsap.timeline({{paused:true}});
{chr(10).join(TL)}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;</script></body></html>'''
    open(H+"/index.html","w",encoding="utf8",newline="\n").write(h)
    json.dump({"duracao":FIM,"voz":[[0,"voz/narracao.wav"]],"musica":f"biblioteca/musica/mixkit/{musica}.mp3","musica_inicio":mini,"efeitos":sorted(SFX),"saida":"hf/assets/som.wav"},open(J+"/som.json","w",encoding="utf8"),indent=1)
    print(N,FIM,"s",J)
exec(compile(open(J+"/cenas.py",encoding="utf8").read(),J+"/cenas.py","exec"))
