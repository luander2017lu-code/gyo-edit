# MODELO de montagem aprovado: legenda base, títulos, câmera, 3D atrás e na frente das pessoas.
# Copie para o job e troque tempos, textos e cenas. Os textos abaixo são só exemplo. Gera hf/index.html (tempos em segundos).
D = 31.25
C = [0, 3.0333, 6.5667, 11.0333, 13.8333, 18.7333, 23.5833, 26.0, D]
legs = [("frase curta, igual ao que foi dito", .02, 1.82), ("continuação da frase", 1.84, 2.95), ("nome do item", 3.08, 3.95), ("o que ele é, nas palavras da pessoa", 4.0, 6.5)]
# títulos: linha pequena, nome grande, entra, sai (um por item da lista; aqui, seis)
tits = [("item 1 de 5", "primeiro", 3.08, 4.35), ("item 2 de 5", "segundo", 6.7, 8.2), ("item 3 de 5", "terceiro", 11.08, 13.8333), ("item 4 de 5", "quarto", 14.05, 15.3), ("item 5 de 5", "quinto", 18.9, 20.2), ("e um de bônus", "sexto", 23.66, 26.0)]
h = []; tr = 20; r3 = lambda x: round(x, 4)
def clip(i, cls, a, b, inner, st=""):
    global tr; tr += 1
    h.append(f'<div id="{i}" class="clip {cls}" data-start="{a}" data-duration="{r3(b-a)}" data-track-index="{tr}" style="{st}">{inner}</div>')
for k, (t, a, b) in enumerate(legs): clip(f"l{k}", "leg esc" if any(x < (a + b) / 2 < y for x, y in ((4.4, 6.6), (8.2, 11.03), (15.6, 18.7), (20.3, 23.58))) else "leg", a, b, f"<span>{t}</span>")
for k, (p, n, a, b) in enumerate(tits): clip(f"t{k}", "tit", a, b, f'<p>{p}</p><b>{n}</b>')
clip("tf", "tit fim", 29.35, D, "<b>pergunta<br>final?</b>")
cam = lambda i, f, a, b: f'<video id="{i}" class="vd" src="assets/{f}.webm" muted playsinline data-start="{r3(a)}" data-duration="{r3(b-a)}" data-track-index="{f[1]}"></video>'
mesa = lambda n, a, b: f'<video id="ms{n}" class="vd ms" src="assets/base.mp4" muted playsinline data-start="{r3(a)}" data-duration="{r3(b-a)}" data-media-start="{r3(a)}" data-track-index="{10+n}"></video>'
css = '''@font-face{font-family:Pal;src:url(assets/fonts/pala.ttf);font-weight:400}@font-face{font-family:Pal;src:url(assets/fonts/palab.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:#000}#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Pal,serif;color:#fff}
.vd{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}.cam{position:absolute;inset:0;transform-origin:50% 42%}#tres{position:absolute;inset:0;width:1080px;height:1920px}
.ms{-webkit-mask-image:linear-gradient(transparent 1134px,#000 1148px);mask-image:linear-gradient(transparent 1134px,#000 1148px)}
#ms7{-webkit-mask-image:none;mask-image:none;clip-path:polygon(0 1141px,640px 1141px,690px 1084px,1080px 1078px,1080px 1920px,0 1920px)}
.sb{position:absolute;inset:0;opacity:0;background:linear-gradient(to bottom,rgba(14,9,8,.68),rgba(14,9,8,.5) 20%,rgba(14,9,8,0) 38%)}
.sf{position:absolute;inset:0;opacity:0;background:radial-gradient(85% 17% at 50% 71%,rgba(14,9,8,.72),rgba(14,9,8,.5) 55%,rgba(14,9,8,0))}
.leg{position:absolute;left:0;top:1287px;width:1080px;height:67px;display:flex;justify-content:center}.leg span{height:67px;line-height:63px;padding:0 21px;background:rgba(0,0,0,.45);font-size:32.7px;white-space:nowrap}.esc span{background:rgba(30,14,14,.7)}
.tit{position:absolute;left:0;top:236px;width:1080px;text-align:center;letter-spacing:-.012em;text-shadow:0 2px 26px rgba(0,0,0,.45),0 1px 4px rgba(0,0,0,.3)}.tit p{font-size:46px;line-height:1.1;letter-spacing:.01em}.tit b{display:block;font-size:138px;line-height:1.06;font-weight:700}
.fim{top:1238px}.fim b{font-size:128px;opacity:0}
#ho{position:absolute;left:372px;top:322px;font-weight:700;letter-spacing:-.015em;text-shadow:0 2px 26px rgba(0,0,0,.45),0 1px 4px rgba(0,0,0,.3)}#ho b{display:block;font-size:148px;line-height:1}#ho i{display:block;font-style:normal;font-size:76px;line-height:1.15;white-space:nowrap}'''
js = '''const tl=gsap.timeline({paused:true});const F=(s,a,b,d,t,e)=>tl.fromTo(s,a,{...b,duration:d,ease:e||"power3.out",immediateRender:false},t);
const S=(s,t,o)=>tl.set(s,o,Math.max(0,t-.004));
const cam=(t,o,a,b,d,e)=>{S(".cam",t,{transformOrigin:o,scale:a});F(".cam",{scale:a},{scale:b},d,t,e||"none")};
const tit=(k,t,sai)=>{F("#t"+k+" p",{opacity:0,y:16},{opacity:1,y:0},.35,t);F("#t"+k+" b",{opacity:0,y:30,filter:"blur(9px)"},{opacity:1,y:0,filter:"blur(0px)"},.5,t+.05);if(sai)tl.to("#t"+k,{opacity:0,duration:.2,ease:"sine.in"},sai-.2)};
const esc=(t,a,b)=>{F("#sb",{opacity:0},{opacity:1},.3,t,"sine.out");if(b)tl.to("#sb",{opacity:0,duration:.25},b-.25);S("#sb",a,{opacity:0})};
// abertura: o 5 em 3D e a promessa já estão no quadro 0
S("#sb",0,{opacity:.92});S("#sb",3.0333,{opacity:0});cam(0,"50% 40%",1.05,1,3.03,"power2.out");
cam(3.0333,"16% 40%",1.2,1.25,3.53);tit(0,3.08,4.35);esc(3.05,6.5667,4.5);
cam(6.5667,"50% 40%",1,1.06,4.46);tit(1,6.7,8.2);esc(6.6,11.0333,8.4);
cam(11.0333,"30% 42%",1.08,1.13,2.8);tit(2,11.08);esc(11.04,13.8333);
cam(13.8333,"82% 40%",1.2,1.26,4.9);tit(3,14.05,15.3);esc(13.9,18.7333,15.7);
cam(18.7333,"60% 40%",1.08,1.13,4.85);tit(4,18.9,20.2);esc(18.78,23.5833,20.35);
cam(23.5833,"28% 42%",1.1,1.14,2.41);tit(5,23.66);esc(23.6,26.0);
cam(26.0,"50% 42%",1.0,1.05,5.25);
F("#sf",{opacity:0},{opacity:1},.45,29.3,"sine.out");F("#tf b",{opacity:0,y:28,filter:"blur(9px)"},{opacity:1,y:0,filter:"blur(0px)"},.5,29.42);
// 3D
const rel={t:0};let des=null;window.__hf=window.__hf||{};const bl=window.__hf.buildReady=window.__hf.buildReady||{};
bl["main"]=criaEstampas(document.getElementById("tres")).then(f=>{des=f;f(tl.time())});
tl.to(rel,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>{if(des)des(tl.time())}},0);
window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;'''.replace("DUR", str(D))
nl = "\n"
html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=1080,height=1920"><title>Vídeo falado com 3D</title><style>{css}</style><script src="assets/lib/gsap.min.js"></script><script src="assets/lib/three.min.js"></script><script src="assets/lib/cenas-3d.js"></script></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920" data-fps="60">
<div class="cam" style="z-index:0"><video id="base" class="vd" src="assets/base.mp4" muted playsinline data-start="0" data-duration="{D}" data-track-index="0"></video></div>
<div id="sb" class="sb" style="z-index:1"></div>
<div id="hoc" class="clip" data-start="0" data-duration="3.0333" data-track-index="9" style="position:absolute;inset:0;z-index:2"><div id="ho"><b>promessa</b><i>complemento curto</i></div></div>
<canvas id="tres" width="1080" height="1920" style="z-index:2"></canvas>
<div class="cam" style="z-index:3">{cam("fr1","f1",0,C[1])}{cam("fr4","f4",C[3],C[4])}{cam("fr7","f7",C[6],C[7])}{cam("fr8","f8",C[7],D)}{mesa(1,0,C[1])}{mesa(4,C[3],C[4])}{mesa(7,C[6],C[7])}{mesa(8,C[7],D)}</div>
<div id="sf" class="sf" style="z-index:4"></div>
<div style="position:absolute;inset:0;z-index:5">{nl.join(h)}</div>
<audio id="som" src="assets/som.wav" data-start="0" data-duration="{D}" data-track-index="19" data-volume="1"></audio>
</div><script>{js}</script></body></html>'''
open("hf/index.html", "w", encoding="utf-8").write(html)
