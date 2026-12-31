# -*- coding: utf-8 -*-
"""Bruto IMG_3048: "qual a diferença do seu atendimento para uma consulta de convênio?" -> principal + 5 formatos"""
G = "convenio-x-particular"
Q, A1, A2, A34, A5 = (23.24, 26.74), (26.98, 31.26), (31.28, 37.26), (37.28, 48.94), (49.04, 58.0)
CREME, CAFE, TERRA, VERDE = "#F7F2EA", "#2B211B", "#C46A45", "#6C8240"
FORTE = ["15", "minutos", "hora", "meia,", "exames,", "metabolismo,", "história,", "particular,", "tempo", "assertivo", "convênio?", "convênio,"]
QA = [23.86, 24.36, 25.28, 25.98, 28.42, 29.26, 30.32, 32.24, 33.02, 35.44, 38.50, 39.22, 40.44, 41.14, 42.52, 44.18, 44.58, 45.58, 45.84, 46.70, 48.02, 49.56, 50.30, 51.60, 52.42, 53.82, 54.46, 55.72, 57.26]
IC = {  # ícones de linha, 120x120
 "exame": '<path d="M32 12h40l20 20v76H32z"/><path d="M72 12v20h20"/><path d="M46 56h32M46 72h32M46 88h20"/>',
 "metab": '<path d="M60 108c-24 0-38-16-38-36 0-18 14-26 18-44 10 6 14 16 13 26 8-8 13-20 11-38 20 12 34 32 34 56 0 20-14 36-38 36z"/><path d="M60 108c-10 0-16-7-16-16 0-10 9-14 14-24 8 8 18 14 18 24 0 9-6 16-16 16z"/>',
 "hist": '<path d="M16 24h88v60H62L40 104V84H16z"/><path d="M34 44h52M34 62h34"/>'}
def ic(id, n, cor="#fff", w=5): return '<svg id="%s" viewBox="0 0 120 120" width="120" height="120" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (id, cor, w, IC[n])
SOMBRA = "text-shadow:0 2px 6px rgba(30,18,10,.55),0 4px 26px rgba(30,18,10,.55)"

principal = dict(id="a0", grupo=G, arq="00-principal", bruto=3048, titulo="Convênio ou consulta particular: qual a diferença?", desc="A médica explica a diferença de tempo entre a consulta de convênio e a dela.",
 cortes=[Q, A1, A2, A34, A5], fim=34.4, recorte=[(0, 3.5)], musica=("pop-07", 0, -10, 10),
 html='''<div class="cam ch">{ELA}</div><div id="veu" class="ch"></div>
<div id="h" class="ch"><div id="h1" class="ce">Qual a</div><div id="h2" class="ce">diferença?</div></div><div class="cam ch">{REC0}</div>
<div id="hk" class="ce">Convênio ou particular</div>
<div id="b" class="ch"><div class="r" id="r1" style="top:250px"><span>Convênio</span><b><i id="n1">0</i> min</b></div><div class="tr" id="t1" style="top:366px"><div id="f1"></div></div><div class="r" id="r2" style="top:408px"><span>Nossa consulta</span><b id="n2">0 min</b></div><div class="tr" id="t2" style="top:512px"><div id="f2"></div></div></div>
<div id="k" class="ch">''' + "".join('<div class="it" id="it%d" style="left:%dpx"><div class="ci">%s</div><p>%s</p></div>' % (i, x, ic("ic%d" % i, n), l) for i, (x, n, l) in enumerate([(90, "exame", "exames"), (400, "metab", "metabolismo"), (710, "hist", "sua história")])) + '''</div>
<div id="p" class="ce">Sempre particular.</div>''',
 css='''#veu{background:linear-gradient(180deg,rgba(32,21,13,.78) 0%,rgba(32,21,13,.50) 24%,rgba(32,21,13,0) 40%,rgba(32,21,13,0) 58%,rgba(32,21,13,.42) 100%)}
#h1{top:232px;font:italic 400 108px/1 'Playfair Display';color:#fff}#h2{top:336px;font:700 200px/1 'Playfair Display';letter-spacing:-6px;color:#fff}#hk{top:176px;font:700 32px/1 'Man';letter-spacing:7px;text-transform:uppercase;color:#FFD9C2}
.r{position:absolute;left:90px;width:900px;display:flex;justify-content:space-between;align-items:baseline;color:#fff;font:600 44px/1 'Pop'}.r b{font:700 92px/1 'Playfair Display';font-variant-numeric:lining-nums;letter-spacing:-2px}.r i{font-style:normal}
.tr{position:absolute;left:90px;width:900px;height:14px;border-radius:7px;background:rgba(255,255,255,.22);overflow:hidden}.tr div{height:14px;border-radius:7px;width:900px;transform-origin:0 50%}#f1{background:#fff}#f2{background:#F0875A}
.it{position:absolute;top:236px;width:280px;text-align:center;color:#fff}.ci{width:196px;height:196px;margin:0 auto;border-radius:50%;border:4px solid rgba(255,255,255,.9);display:flex;align-items:center;justify-content:center}.it p{margin:20px 0 0;font:600 42px/1.1 'Pop'}
#p{top:300px;font:700 112px/1 'Playfair Display';letter-spacing:-4px;color:#fff}''',
 js='''camera([[0,1.0,0],[.01,1.05,3.4],[@27.0@,1.16,0],[@31.3@,1.0,0],[@35.5@,1.04,1.2],[@37.3@,1.0,.01],[@40.5@,1.12,.7],[@45.6@,1.22,.6],[@49.1@,1.0,0],[@49.2@,1.12,8.6]],'54% 40%');
gsap.set('#veu',{opacity:1}); tl.fromTo('#hk',{opacity:.6},{opacity:1,duration:.3},.05); tl.fromTo('#h1',{opacity:.7,y:14},{opacity:1,y:0,duration:.35,ease:'power3.out'},0); tl.fromTo('#h2',{opacity:.8,scale:1.09,filter:'blur(12px)'},{opacity:1,scale:1,filter:'blur(0px)',duration:.55,ease:'power3.out'},0);
some('#h,#hk',@26.45@,{d:.26}); tl.to('#veu',{opacity:.35,duration:.4},@26.5@);
tl.to('#veu',{opacity:1,duration:.4},@34.7@); gsap.set('#b',{opacity:1}); foco('#r1',@35.1@); foco('#t1',@35.1@,{y:0}); tl.fromTo('#f1',{scaleX:0},{scaleX:.1667,duration:.75,ease:'power2.out'},@35.5@); conta('#n1',0,15,@35.5@,.7,v=>Math.round(v));
foco('#r2',@38.7@); foco('#t2',@38.7@,{y:0}); tl.fromTo('#f2',{scaleX:0},{scaleX:1,duration:1.25,ease:'power2.inOut'},@39.1@); conta('#n2',0,90,@39.1@,1.2,v=>{const m=Math.round(v/5)*5;return m<60?m+' min':'1h'+(m===60?'':String(m-60).padStart(2,'0'))},'power2.inOut'); some('#b',@40.9@);
[[0,@41.6@],[1,@42.85@],[2,@44.75@]].forEach(([i,t])=>{foco('#it'+i,t-.1);traco('#ic'+i+' path',t,.55,.07)}); some('#k',@46.3@); tl.to('#veu',{opacity:.35,duration:.4},@46.4@);
tl.to('#veu',{opacity:1,duration:.3},@50.0@); foco('#p',@50.35@); some('#p',@52.3@); tl.to('#veu',{opacity:.35,duration:.5},@52.4@);''',
 leg=dict(y=1270, css="font:600 62px/1.16 'Pop';letter-spacing:-1.5px;color:#fff;" + SOMBRA, destaque="color:#FFB592", max=25, forte=FORTE, quebra=QA),
 sfx=[("wh3", 0.12, -22), ("wh", "@26.6", -22), ("tap", "@35.1", -24), ("hit", "@36.2", -19), ("wh3", "@39.5", -22), ("hit", "@40.3", -17), ("snap", "@41.6", -24), ("snap", "@42.9", -24), ("snap", "@44.8", -24), ("wh2", "@46.3", -25), ("hit", "@50.5", -20)])

caixinha = dict(id="a1", grupo=G, arq="01-caixinha-de-perguntas", bruto=3048, titulo="A pergunta que eu mais recebo no consultório", desc="Resposta em formato de caixinha de perguntas.",
 cortes=[(27.44, 31.24), A2, (37.28, 48.94), (49.5, 53.84)], fim=26.0, musica=("sleepy-cat", 0, -12, 10),
 html='''<div class="cam ch">{ELA}</div><div id="cx"><div id="cx1">A pergunta que eu recebo todos os dias</div><div id="cx2">Doutora, qual a diferença do seu atendimento para uma consulta de convênio?</div></div>''',
 css='''#cx{position:absolute;left:130px;top:250px;width:820px;border-radius:34px;overflow:hidden;box-shadow:0 18px 60px rgba(20,12,6,.35)}#cx1{background:#262626;color:#fff;text-align:center;padding:30px 30px;font:700 38px/1.15 'Inter'}#cx2{background:#fff;color:#111;text-align:center;padding:40px 46px 46px;font:700 46px/1.22 'Inter';letter-spacing:-.5px}''',
 js='''camera([[0,1.28,0,0,210],[@31.3@,1.42,0,0,290],[@37.3@,1.28,0,0,210],[@40.44@,1.42,0,0,290],[@45.5@,1.28,0,0,210],[@49.5@,1.42,0,0,290]],'54% 40%');
gsap.set('#cx',{transformOrigin:'50% 50%',rotation:-1.5}); tl.fromTo('#cx',{scale:.82},{scale:1,duration:.34,ease:'back.out(1.9)'},0); tl.to('#cx',{rotation:0,duration:.5,ease:'power2.out'},.3); tl.to('#cx',{scale:.80,y:-64,duration:.45,ease:'power3.inOut'},@30.9@);''',
 leg=dict(y=1400, modo="pop", css="font:700 58px/1.3 'Inter';letter-spacing:-1px;color:#fff;", destaque="", max=23, quebra=QA),
 sfx=[("pop", 0.03, -12), ("wh3", "@31.1", -26), ("pop", "@35.6", -20), ("pop", "@39.6", -20)])
caixinha["css"] += ".lg .w{background:#111;padding:6px 11px;margin:0 -10px}"

comparativo = dict(id="a2", grupo=G, arq="02-comparativo-tela-dividida", bruto=3048, titulo="15 minutos x 1h30 de consulta", desc="Comparativo de tempo em tela dividida.", fundo=CREME,
 cortes=[A2, A34], fim=18.2, musica=("digital-clouds", 0, -11, 10),
 html='''<div id="baixo"><div class="cam ch">{ELA}</div></div><div id="q"><div id="tt" class="ce" data-layout-allow-occlusion>O que cabe em uma consulta?</div><div class="co" id="c1" style="left:100px"><p data-layout-allow-occlusion>Convênio</p></div><div class="co" id="c2" style="left:560px"><p data-layout-allow-occlusion>Nossa consulta</p></div><div id="base"></div>
<div class="bl" id="e0" style="left:100px;top:752px;background:#85786B">15 min</div>''' + "".join('<div class="bl o" id="d%d" style="left:560px;top:%dpx">%s</div>' % (i, 752 - i * 78, l) for i, l in enumerate(["15 min", "seus exames", "seu metabolismo", "sua história", "o melhor passo", "para você"])) + '''<div id="v1">15 min</div><div id="v2">1h30</div><div id="hk"><div id="k1">Sua consulta dura</div><div id="k2">15 min</div><div id="k3">ou</div><div id="k4">1h30?</div></div></div><div id="fio"></div>''',
 css='''#baixo{position:absolute;left:0;top:940px;width:1080px;height:980px;overflow:hidden}#baixo .cam{inset:auto;left:0;top:-440px;width:1080px;height:1920px}#q{position:absolute;left:0;top:0;width:1080px;height:940px;background:#F7F2EA;overflow:hidden}#fio{position:absolute;left:0;top:934px;width:1080px;height:10px;background:#C46A45}
#hk{position:absolute;inset:0;background:#F7F2EA;z-index:5}#hk div{position:absolute;left:0;width:1080px;text-align:center}#k1{top:210px;font:600 54px/1 'Pop';letter-spacing:-1px;color:#6b5a4d}#k2{top:330px;font:800 190px/1 'Pop';letter-spacing:-9px;color:#85786B}#k3{top:516px;font:600 60px/1 'Pop';color:#2B211B}#k4{top:590px;font:800 250px/1 'Pop';letter-spacing:-12px;color:#C46A45}#tt{z-index:4;background:#F7F2EA;padding:150px 0 20px;top:0;font:700 56px/1 'Pop';letter-spacing:-1.5px;color:#2B211B}.co{position:absolute;top:846px;width:420px;text-align:center;font:700 38px/1 'Pop';color:#2B211B}.co p{margin:0}#base{position:absolute;left:80px;top:826px;width:920px;height:5px;border-radius:3px;background:#2B211B}
.bl{position:absolute;width:420px;height:70px;border-radius:14px;display:flex;align-items:center;justify-content:center;font:600 36px/1 'Pop';color:#fff}.o{background:#C46A45}#v1,#v2{position:absolute;width:420px;text-align:center;font:800 96px/1 'Pop';letter-spacing:-4px}#v1{left:100px;top:640px;color:#8B7F73}#v2{left:560px;top:252px;color:#C46A45}''',
 js='''camera([[0,1.0,0],[.1,1.05,5.6],[@37.3@,1.14,0],[@40.5@,1.14,.01],[@40.6@,1.2,8]],'54% 40%');
tl.fromTo('#k2',{scale:1.15},{scale:1,duration:.35,ease:'power3.out'},0); tl.fromTo('#k4',{opacity:0,scale:1.25},{opacity:1,scale:1,duration:.35,ease:'power3.out'},.45); tl.to('#hk',{yPercent:-100,duration:.45,ease:'power3.inOut'},@34.4@); 
const cai=(s,t)=>tl.fromTo(s,{y:-560,opacity:0},{y:0,opacity:1,duration:.42,ease:'power3.in'},t-.42); cai('#e0',@35.7@); foco('#v1',@35.9@);
cai('#d0',@38.6@); tl.fromTo('.gh',{opacity:0},{opacity:1},0); [['#d1',@41.9@],['#d2',@43.2@],['#d3',@45.1@],['#d4',@47.5@],['#d5',@48.35@]].forEach(([s,t])=>cai(s,t)); foco('#v2',@39.6@,{y:30}); gsap.set('#v2',{top:640}); tl.set('#v2',{y:0},@40.4@); [@41.5@,@42.8@,@44.7@,@47.1@,@47.95@].forEach((t,i)=>tl.to('#v2',{y:-78*(i+1),duration:.3,ease:'power2.out'},t));
tl.to('#v2',{scale:1.12,duration:.16,ease:'power2.out'},@48.5@); tl.to('#v2',{scale:1,duration:.4,ease:'power3.out'},@48.66@);''',
 leg=dict(y=1500, css="font:700 56px/1.16 'Pop';letter-spacing:-1.5px;color:#fff;" + SOMBRA, destaque="color:#FFB592", max=25, forte=FORTE, quebra=QA),
 sfx=[("hit", .5, -16), ("wh", "@34.6", -20), ("hit", "@35.7", -15), ("hit", "@38.6", -17), ("hit", "@41.9", -16), ("hit", "@43.2", -16), ("hit", "@45.1", -16), ("hit", "@47.5", -15), ("hit", "@48.35", -13)])
comparativo["js"] = comparativo["js"].replace(" tl.fromTo('.gh',{opacity:0},{opacity:1},0);", "")

cronometro = dict(id="a3", grupo=G, arq="03-cronometro", bruto=3048, titulo="Quanto tempo dura a sua consulta?", desc="O tempo da consulta visto em um cronômetro.", fundo="#1B1512",
 cortes=[A2, A34, (49.5, 53.84)], fim=22.4, musica=("stylz", 0, -11, 10),
 html='''<div id="bg" class="ch"></div><div id="tt" class="ce">Quanto tempo dura<br>a sua consulta?</div><div id="rd"><div class="cam ch">{ELA}</div></div><canvas id="cv" width="1080" height="1920"></canvas><div id="hr" class="ce">00:00</div>''',
 css='''#bg{background:radial-gradient(900px 900px at 50% 46%,#4a3527 0%,#2a1e17 48%,#1B1512 100%)}#tt{top:196px;font:700 74px/1.08 'Oswald';letter-spacing:0;color:#F7F2EA;text-transform:uppercase}#rd{position:absolute;left:240px;top:550px;width:600px;height:600px;border-radius:50%;overflow:hidden}#rd .cam{inset:auto;left:-240px;top:-430px;width:1080px;height:1920px}#cv{position:absolute;left:0;top:0}#hr{top:1272px;font:700 190px/1 'Oswald';letter-spacing:2px;color:#fff;font-variant-numeric:tabular-nums}''',
 js='''camera([[0,1.04,0],[.1,1.12,18]],'54% 40%'); tl.fromTo('#tt',{opacity:.0},{opacity:1,duration:.2},0);
const c=document.querySelector('#cv').getContext('2d'), hr=document.querySelector('#hr'), CX=540,CY=850,R=386; const M=t=>{ const a=15*prog(t,.15,@36.0@-.15,'none'); const p=t<@38.9@?0:prog(t,@38.9@,@48.4@-@38.9@,'sine.inOut'); return a+75*p; };
const MK=[[30,'exames',@41.8@],[48,'metabolismo',@43.1@],[66,'história',@45.0@],[90,'',99]];
quadro(t=>{ c.clearRect(0,0,1080,1920); const m=M(t), k=m/90; const para=prog(t,@36.0@,.12,'none')*(1-prog(t,@38.7@,.3,'none'));
 for(let i=0;i<90;i++){ const a=-Math.PI/2+i/90*6.2832, on=i<m, g=i%15===0; c.strokeStyle=on?(i<15?'#F7F2EA':'#F0875A'):'rgba(247,242,234,.20)'; c.lineWidth=g?9:5; c.lineCap='round'; const r0=R+(g?-34:-20), r1=R+(on?18:8); c.beginPath(); c.moveTo(CX+Math.cos(a)*r0,CY+Math.sin(a)*r0); c.lineTo(CX+Math.cos(a)*r1,CY+Math.sin(a)*r1); c.stroke(); }
 const a=-Math.PI/2+k*6.2832; c.fillStyle=m<=15.01?'#F7F2EA':'#F0875A'; c.beginPath(); c.arc(CX+Math.cos(a)*(R+44),CY+Math.sin(a)*(R+44),15+6*para,0,7); c.fill();
 const s=Math.floor(m*60+.01); const h=Math.floor(s/3600), mi=Math.floor(s/60)%60, se=s%60; hr.textContent=(h?h+':':'')+String(mi).padStart(2,'0')+':'+String(m>=15&&t<@38.9@?0:(m>=90?0:se)).padStart(2,'0'); hr.style.color=m<=15.01?'#F7F2EA':'#F0875A'; hr.style.transform='scale('+(1+.07*Math.sin(Math.PI*Math.min(1,prog(t,@36.0@,.4,'none')))+.07*Math.sin(Math.PI*prog(t,@48.4@,.4,'none')))+')'; },22.6);''',
 leg=dict(y=1508, css="font:700 60px/1.14 'Oswald';letter-spacing:.5px;color:#F7F2EA;text-transform:uppercase;", destaque="color:#F0875A", max=27, forte=FORTE, quebra=QA),
 sfx=[("relogio", 0.2, -19, dict(corta=3.5)), ("relogio", 3.4, -19, dict(corta=1.2)), ("sino", "@36.0", -17), ("wh3", "@38.9", -22), ("relogio", "@39.0", -25, dict(corta=3.5)), ("relogio", "@42.4", -25, dict(corta=3.5)), ("sino", "@48.4", -16)])

reuniao = dict(id="a4", grupo=G, arq="04-corte-de-reuniao", bruto=3048, titulo="Por que a consulta dela é só particular?", desc="Corte de conversa, com a pergunta na tela.", fundo="#000000",
 cortes=[Q, A2, A34, A5], fim=30.1,
 html='''<div id="jan"><div class="cam ch">{ELA}</div></div><div id="tt" class="ce">Qual a diferença da sua<br>consulta para a do convênio?</div>''',
 css='''#jan{position:absolute;left:0;top:560px;width:1080px;height:810px;overflow:hidden}#jan .cam{inset:auto;left:0;top:-470px;width:1080px;height:1920px}#tt{top:376px;font:700 56px/1.22 'Inter';letter-spacing:-1.2px;color:#fff}''',
 js='''camera([[0,1.0,0],[@31.3@,1.16,0],[@37.3@,1.0,0],[@44.18@,1.16,0],[@49.1@,1.0,0],[@54.0@,1.16,0]],'54% 38%'); gsap.set('#tt',{opacity:1});''',
 leg=dict(y=1430, modo="seco", css="font:700 50px/1.24 'Inter';letter-spacing:-.6px;color:#FFE04A;", max=34, quebra=[33.02, 40.44, 45.58, 51.60, 54.46]), sfx=[])

nativo = dict(id="a5", grupo=G, arq="05-nativo-frase-fixa", bruto=3048, titulo="Por que a minha consulta é sempre particular", desc="Vídeo nativo com frase fixa, começando pela conclusão.",
 cortes=[(49.5, 53.84), A2, (37.28, 40.36), (44.1, 48.94)], fim=18.3,
 html='''<div class="cam ch">{ELA}</div><div id="fx" class="ce"><span>por que a minha consulta<br>é sempre particular</span></div>''',
 css='''#fx{top:300px;font:700 60px/1.2 'Montserrat';letter-spacing:-1px;color:#fff;text-shadow:0 0 14px rgba(0,0,0,.65),0 2px 4px rgba(0,0,0,.8)}''',
 js='''camera([[0,1.22,0,0,120],[@31.3@,1.1,0,0,60],[@37.3@,1.22,0,0,120],[@44.1@,1.1,0,0,60]],'54% 40%'); gsap.set('#fx',{opacity:1});''',
 leg=dict(y=1390, modo="seco", css="font:700 44px/1.24 'Montserrat';letter-spacing:-.4px;color:#fff;text-shadow:0 0 10px rgba(0,0,0,.7),0 2px 3px rgba(0,0,0,.8);", max=32, quebra=[33.02, 45.58]), sfx=[])
LISTA = [principal, caixinha, comparativo, cronometro, reuniao, nativo]
