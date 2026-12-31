# -*- coding: utf-8 -*-
"""Kit visual do ESTILO HANAH para a fábrica própria da skill (fabrica/fab.py).
Números medidos nas 9 referências (referências/ESTILO HANAH/GUIA_DE_ESTILO.md).

Uso, no videos.py do projeto (o novo.sh já copia este arquivo e as fontes para o projeto):
    from hanah import PALCO, CSS, JS, LEG, COR, titulo, numero, selo, chip, cartao
    v = dict(..., css=CSS + "...", js=JS + "hTitulo('#t1',@12.40@,2.2);...", leg=dict(LEG), html=PALCO + titulo(...))
Tempos no js: use @tempo do bruto@ (a fábrica converte para o tempo do vídeo).
"""

# Fontes livres (OFL): Instrument Sans e Instrument Serif, em fontes/. A fábrica copia fontes/ para assets/fonts/.
FONTES = (
    "@font-face{font-family:'HS';font-weight:400;font-style:normal;src:url('assets/fonts/InstrumentSans-Regular.ttf')}"
    "@font-face{font-family:'HS';font-weight:400;font-style:italic;src:url('assets/fonts/InstrumentSans-Italic.ttf')}"
    "@font-face{font-family:'HS';font-weight:700;font-style:normal;src:url('assets/fonts/InstrumentSans-Bold.ttf')}"
    "@font-face{font-family:'HS';font-weight:700;font-style:italic;src:url('assets/fonts/InstrumentSans-BoldItalic.ttf')}"
    "@font-face{font-family:'HF';font-style:normal;src:url('assets/fonts/InstrumentSerif-Regular.ttf')}"
    "@font-face{font-family:'HF';font-style:italic;src:url('assets/fonts/InstrumentSerif-Italic.ttf')}"
)

# Palco: .chi (chicote, filtros de cor) > .cam (câmera da fábrica) > {ELA}. Use sempre esta ordem no html.
PALCO = '<div class="chi"><div class="cam">{ELA}</div></div><div id="veu" class="veu"></div><div id="luz" class="luz"></div>'

CSS = FONTES + """
.chi,.cam{position:absolute;inset:0;will-change:transform,filter}
.veu{position:absolute;inset:0;background:rgba(18,14,12,.38);opacity:0;z-index:8;pointer-events:none}
.luz{position:absolute;inset:-10%;opacity:0;z-index:40;pointer-events:none;mix-blend-mode:screen;
 background:radial-gradient(60% 45% at 18% 30%,rgba(255,120,40,.95),rgba(255,80,20,0) 70%),radial-gradient(55% 50% at 85% 70%,rgba(255,40,30,.85),rgba(255,40,30,0) 70%),radial-gradient(40% 35% at 55% 50%,rgba(255,220,160,.9),rgba(255,220,160,0) 70%)}
.ht{position:absolute;visibility:hidden;color:#fff;z-index:20;line-height:.92;white-space:nowrap;text-shadow:0 6px 30px rgba(0,0,0,.38),0 1px 3px rgba(0,0,0,.25)}
.ht .p{display:inline-block}
.ht .s{font:400 50px/1 'HS';letter-spacing:-.01em}
.ht .g{font:italic 700 122px/.92 'HS';letter-spacing:-.05em}
.ht .gg{font:italic 700 168px/.9 'HS';letter-spacing:-.055em}
.ht .f{font:italic 400 150px/.9 'HF';letter-spacing:-.02em}
.ht .n{font:700 220px/.85 'HS';letter-spacing:-.07em}
.ht .o{font:700 96px/1 'HS';text-transform:uppercase;color:#FF8A2B;letter-spacing:-.02em;text-shadow:0 4px 0 rgba(60,20,0,.35),0 8px 30px rgba(0,0,0,.35)}
.ht .os{font:400 44px/1 'HS';color:#fff}
.ht .chipi{background:#fff;color:#111;border-radius:16px;padding:12px 26px;text-shadow:none;box-shadow:0 10px 30px rgba(0,0,0,.3);font:italic 700 46px/1 'HS';letter-spacing:-.02em}
.ht.pb{text-shadow:none}
.cart{position:absolute;inset:0;visibility:hidden;z-index:30}
.cart .card{position:absolute;left:110px;top:250px;width:860px;height:1420px;border-radius:30px;overflow:hidden;background:#111;box-shadow:0 30px 90px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.06)}
.cart .card video,.cart .card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cart.meia .card{left:0;top:0;width:1080px;height:960px;border-radius:0;box-shadow:0 12px 40px rgba(0,0,0,.45)}
"""

# Legenda da Hanah (medida em 1080x1920 na ref8): negrito, ~37 px, branca, sem caixa, sombra curta, 1 a 4 palavras,
# aparece seca. Topo em y≈945 de perto (logo abaixo do queixo); com ela afastada, acima da cabeça (ex.: y=520).
LEG = dict(y=945, max=18, modo="seco",
           css="font:700 37px/1.15 'HS';color:#fff;letter-spacing:-.01em;text-shadow:0 2px 8px rgba(0,0,0,.55),0 0 2px rgba(0,0,0,.5)")

# Cor da Hanah (medido: quente ~3000-4000 K, contraste alto, pretos normais, saturação normal a alta).
# Vai no campo cor de cada bruto em projeto.py (o novo.sh já põe). Em bruto muito frio ou escuro, ajuste e compare com as folhas.
COR = ("eq=contrast=1.12:brightness=-0.015:saturation=1.10,"
       "colorbalance=rs=0.04:bs=-0.05:rm=0.05:gm=0.01:bm=-0.05:rh=0.03:bh=-0.04,"
       "curves=master='0/0 0.25/0.21 0.75/0.79 1/1',vignette=angle=0.42")

JS = r"""
// ESTILO HANAH: entradas "elevação" (sobe com desfoque), saídas rápidas
function hTitulo(s,t,d,o={}){const ps=document.querySelectorAll(s+' .p');tl.set(s,{visibility:'visible'},t);
 tl.fromTo(ps,{opacity:0,y:o.y===undefined?48:o.y,filter:'blur(12px)'},{opacity:1,y:0,filter:'blur(0px)',duration:o.dur||.42,ease:'power3.out',stagger:o.st===undefined?.08:o.st},t);
 if(o.deriva!==false)tl.fromTo(s,{scale:1},{scale:1.04,duration:d,ease:'none'},t);
 if(d){tl.to(ps,{opacity:0,y:-20,filter:'blur(12px)',duration:.22,ease:'power2.in',stagger:.025},t+d-.22);tl.set(s,{visibility:'hidden'},t+d)}}
function hNumero(s,t,d){const ps=document.querySelectorAll(s+' .p');tl.set(s,{visibility:'visible'},t);
 tl.fromTo(ps[0],{opacity:0,scale:1.5,filter:'blur(16px)'},{opacity:1,scale:1,filter:'blur(0px)',duration:.32,ease:'power4.out'},t);
 if(ps.length>1)tl.fromTo([...ps].slice(1),{opacity:0,x:-30,filter:'blur(10px)'},{opacity:1,x:0,filter:'blur(0px)',duration:.4,ease:'power3.out',stagger:.08},t+.18);
 if(d){tl.to(ps,{opacity:0,filter:'blur(12px)',duration:.2,ease:'power2.in'},t+d-.2);tl.set(s,{visibility:'hidden'},t+d)}}
function hChip(s,t,d){tl.set(s,{visibility:'visible'},t);tl.fromTo(s,{opacity:0,scale:.8},{opacity:1,scale:1,duration:.22,ease:'back.out(2.2)'},t);
 if(d){tl.to(s,{opacity:0,scale:.9,duration:.15},t+d-.15);tl.set(s,{visibility:'hidden'},t+d)}}
// clip (print de Reels, tela do app, prova) num cartão arredondado; o fundo é ela desfocada e escura
function hCartao(s,t,d){tl.set(s,{visibility:'visible'},t);
 tl.fromTo(s+' .card',{opacity:0,scale:.84,y:80,filter:'blur(10px)'},{opacity:1,scale:1,y:0,filter:'blur(0px)',duration:.4,ease:'power3.out'},t);
 tl.fromTo('.chi',{filter:'blur(0px) brightness(1) saturate(1)'},{filter:'blur(26px) brightness(.45) saturate(.35)',duration:.3,ease:'power2.out'},t);
 tl.fromTo(s+' .card',{scale:1},{scale:1.035,duration:d,ease:'none'},t+.4);
 tl.to(s+' .card',{opacity:0,scale:.9,y:50,filter:'blur(8px)',duration:.22,ease:'power2.in'},t+d-.22);
 tl.to('.chi',{filter:'blur(0px) brightness(1) saturate(1)',duration:.22,ease:'power2.in'},t+d-.22);tl.set(s,{visibility:'hidden'},t+d)}
// tela dividida (vídeo citado em cima, ela embaixo)
function hMeia(s,t,d){tl.set(s,{visibility:'visible'},t);tl.fromTo(s+' .card',{yPercent:-100},{yPercent:0,duration:.32,ease:'power3.out'},t);
 tl.to('.cam',{y:480,duration:.32,ease:'power3.out'},t);tl.to(s+' .card',{yPercent:-100,duration:.25,ease:'power2.in'},t+d-.25);tl.to('.cam',{y:0,duration:.25,ease:'power2.in'},t+d-.25);tl.set(s,{visibility:'hidden'},t+d)}
// vazamento de luz laranja/vermelho na virada de assunto (0,7 s)
function hLuz(t,f){f=f||.95;tl.fromTo('#luz',{opacity:0,x:-120},{opacity:f,x:0,duration:.22,ease:'power2.out'},t-.12);tl.to('#luz',{opacity:0,x:120,duration:.5,ease:'power2.in'},t+.1)}
// chicote: borrão lateral rápido entre dois planos (som: wh ou wh2 no mesmo tempo)
function hChicote(t,lado){const L=(lado||1)*160;tl.to('.chi',{x:-L,filter:'blur(22px)',duration:.1,ease:'power2.in'},t-.1);tl.set('.chi',{x:L},t);tl.to('.chi',{x:0,filter:'blur(0px)',duration:.16,ease:'power3.out'},t)}
// preto e branco para pausa dramática / confissão
function hPB(a,b){tl.set('.chi',{filter:'grayscale(1) contrast(1.12) brightness(.95)'},a);tl.set('.chi',{filter:'none'},b)}
// soco de zoom no corte (alternar 1 e 1.12 a cada corte de fala)
function hSoco(t,e,ox,oy){tl.set('.cam',{scale:e||1.12,transformOrigin:(ox||'50%')+' '+(oy||'38%')},t)}
// tremidinha de câmera na mão (gancho, susto): 0,4 s
function hTreme(t,d){d=d||.4;for(let i=0;i<d*30;i++)tl.set('.chi',{x:(H(i+t*7)-.5)*14,y:(H(i+t*11)-.5)*10},t+i/30);tl.set('.chi',{x:0,y:0},t+d)}
"""


def _partes(partes):
    """partes = [("s","pra chamar"), "|", ("g","atenção")]: "|" quebra a linha."""
    out = []
    for p in partes:
        if p == "|": out.append("<br>"); continue
        c, txt = p; out.append('<span class="p %s">%s</span>' % (c, txt))
    return " ".join(out).replace(" <br> ", "<br>")


def titulo(id, partes, x=90, y=300, alinha="left", rot=0, extra=""):
    """título em camadas. Ex.: titulo("t1", [("s","pra chamar"),"|",("g","atenção")], x=200, y=150).
    Classes: s pequeno normal, g grande negrito itálico, gg maior, f serifa itálica, n número, o selo laranja em caixa alta, os texto branco do selo."""
    est = "left:%dpx;top:%dpx;text-align:%s;%s%s" % (x, y, alinha, "transform:rotate(%sdeg);" % rot if rot else "", extra)
    return '<div class="ht" id="%s" style="%s">%s</div>' % (id, est, _partes(partes))


def numero(id, n, partes, x=80, y=1180):
    """'1.' grande + nome do pilar ao lado. Ex.: numero("n1", 1, [("g","efeito"),"|",("f","jornada")])"""
    return '<div class="ht" id="%s" style="left:%dpx;top:%dpx"><span class="p n">%s.</span><span style="display:inline-block;vertical-align:bottom;margin-left:18px">%s</span></div>' % (id, x, y, n, _partes(partes))


def selo(id, linhas, x=540, y=1180):
    """estilo da série/desafio: texto branco pequeno + palavra laranja em caixa alta. linhas = [("os","que vai levar até os"),"|",("o","nichos + difíceis")]"""
    return '<div class="ht" id="%s" style="left:0;width:1080px;top:%dpx;text-align:center">%s</div>' % (id, y, _partes(linhas))


def chip(id, texto, y=150):
    """etiqueta de tempo da história ("3 dias atrás", "Mais cedo no mesmo dia:")"""
    return '<div class="ht" id="%s" style="left:0;width:1080px;top:%dpx;text-align:center"><span class="p chipi">%s</span></div>' % (id, y, texto)


def cartao(id, midia, meia=False, inicio=0.0, dur=None, t=None):
    """cartão com um clipe (assets/<midia>) ou imagem. Para vídeo, passe t (tempo no vídeo em que entra) e dur.
    Use {B:nome:@t@:dur} da fábrica quando o clipe vier de broll/prep."""
    if midia.lower().endswith((".jpg", ".jpeg", ".png", ".webp")): m = '<img src="assets/%s">' % midia
    else: m = '<video class="clip" muted playsinline data-start="%.3f" data-duration="%.3f" data-media-start="%.3f" data-track-index="7" src="assets/%s"></video>' % (t or 0, dur or 3, inicio, midia)
    return '<div class="cart%s" id="%s"><div class="card">%s</div></div>' % (" meia" if meia else "", id, m)

