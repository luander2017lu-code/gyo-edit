// Desenhos próprios do cardápio: 3 quadros por modelo (começo, meio, fim), em 180 x 320.
const K='#1d2230',W='#fff',Y='#ffc93c',R='#e4572e',B='#3b7dd8',G='#3f9b6c',N='#8b5e3c',C='#cfd6de',D='#262c40',P1='#c98a5e',P2='#8d5a3b',P3='#f0c29a',V='#7a5fb0',O='#f3a5b8';
const r=(x,y,w,h,f=W,q=0,e='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" fill="${f}" ${e}/>`;
const c=(x,y,q,f=W,e='')=>`<circle cx="${x}" cy="${y}" r="${q}" fill="${f}" ${e}/>`;
const el=(x,y,a,b,f=W,e='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${e}/>`;
const p=(d,f='none',e='')=>`<path d="${d}" fill="${f}" ${e}/>`;
const g=(x,y,s,i,a=0)=>`<g transform="translate(${x} ${y}) rotate(${a}) scale(${s})">${i}</g>`;
const NS='stroke="none"';
const t=(x,y,s,z=16,f=K,a='middle')=>`<text x="${x}" y="${y}" font-size="${z}" fill="${f}" text-anchor="${a}">${s}</text>`;
const tag=(x,y,s,z=14,f=K,cor=W)=>{const w=s.length*z*.6+16;return r(x-w/2,y-z*.95,w,z*1.55,f,5,NS)+t(x,y+z*.18,s,z,cor)};
const chao=(y,f)=>r(-5,y,190,330-y,f);
const linha=(d,l=3,cor=K)=>p(d,'none',`stroke="${cor}" stroke-width="${l}"`);
const grosso=(d,l,cor)=>linha(d,l+6)+linha(d,l,cor);
const ok=(x,y,s=1)=>g(x,y,s,c(0,0,17,G)+linha('M-8 0L-2 7L9 -7',5,W));
const nao=(x,y,s=1)=>g(x,y,s,c(0,0,17,R)+linha('M-7 -7L7 7M7 -7L-7 7',5,W));
const balao=(x,y,w,h,ls,z=15,dir=1)=>p(`M${x+w/2-dir*4} ${y+h-3}L${x+w/2+dir*14} ${y+h+16}L${x+w/2+dir*16} ${y+h-3}`,W)+r(x,y,w,h,W,12)+r(x+w/2+(dir>0?-2:-14),y+h-6,16,5,W,0,NS)+ls.map((s,i)=>t(x+w/2,y+h/2+z*.35+(i-(ls.length-1)/2)*z*1.15,s,z)).join('');
const gotas=(...a)=>a.map(([x,y])=>p(`M${x} ${y}q-6 9 0 11q6 -2 0 -11`,'#6ec1ee')).join('');
const cara=(m,pe)=>({feliz:c(-6,-2,1.6,K)+c(6,-2,1.6,K)+p('M-7 5Q0 13 7 5',W),triste:c(-6,-1,1.6,K)+c(6,-1,1.6,K)+linha('M-6 9Q0 3 6 9')+linha('M-10 -7L-4 -9M10 -7L4 -9',2),susto:c(-6,-3,2.4,K)+c(6,-3,2.4,K)+el(0,8,3.5,4.5,K),neutro:c(-6,-1,1.6,K)+c(6,-1,1.6,K)+linha('M-5 7L5 7'),dorme:linha('M-9 -1Q-6 2 -3 -1M3 -1Q6 2 9 -1',2)+linha('M-3 7Q0 9 3 7',2),bravo:c(-6,0,1.6,K)+c(6,0,1.6,K)+linha('M-10 -8L-3 -5M10 -8L3 -5',2.5)+linha('M-5 9L5 7')})[m];
const cab=(h,cor)=>({curto:p('M-19 -3Q-21 -23 0 -23Q21 -23 19 -3Q12 -13 0 -13Q-12 -13 -19 -3Z',cor),careca:'',avo:p('M-19 1Q-25 -6 -18 -12M19 1Q25 -6 18 -12','none',`stroke="#fff" stroke-width="7"`)+p('M-8 4Q0 -1 8 4','none','stroke="#fff" stroke-width="5"'),bone:p('M-19 -6Q-17 -24 0 -24Q17 -24 19 -6Z',cor)+p('M8 -7L30 -5','none','stroke-width="6"'),coque:c(0,-26,9,cor)+p('M-19 -3Q-20 -21 0 -21Q20 -21 19 -3Q10 -13 0 -13Q-10 -13 -19 -3Z',cor),longo:p('M-19 -3Q-20 -22 0 -22Q20 -22 19 -3Q10 -13 0 -13Q-10 -13 -19 -3Z',cor)})[h];
// pessoa: x,y = pés
function P(x,y,o={}){const{s=1,pele=P1,roupa=B,calca=D,h='curto',cor=K,m='feliz',l=[-30,-58],d=[30,-58],meio=0,extra='',inc=0}=o;
 const br=(a,q)=>grosso(`M${a*19} -99Q${a*30} ${(-99+q[1])/2+6} ${q[0]} ${q[1]}`,8,roupa)+c(q[0],q[1],6,pele);
 return g(x,y,s,(h=='longo'?p('M-20 -136Q-27 -100 -22 -92L22 -92Q27 -100 20 -136Z',cor):'')+(meio?'':r(-17,-56,15,54,calca,3)+r(2,-56,15,54,calca,3)+r(-23,-7,21,9,K,4)+r(2,-7,21,9,K,4))+r(-6,-122,12,18,pele,3)+p('M-22 -98Q-20 -110 -8 -110L8 -110Q20 -110 22 -98L20 -48L-20 -48Z',roupa)+br(-1,l)+br(1,d)+g(0,-134,1,c(0,0,19,pele)+cab(h,cor)+cara(m)+extra),inc)}
// mão aberta (braço para baixo) e mão fechada
const mao=(x,y,a=0,s=1,pele=P1,manga=B,unha)=>g(x,y,s,r(-18,34,36,200,manga,6)+r(-13,18,26,24,pele,4)+g(17,4,1,r(-2,-24,11,32,pele,5.5),38)+[-18,-9,0,9].map((q,i)=>r(q,[-32,-41,-42,-34][i],10,42,pele,5)+(unha?r(q+2,[-34,-43,-44,-36][i],6,11,unha,3,'stroke-width="1.5"'):'')).join('')+r(-18,-4,37,32,pele,10)+r(-14,-6,29,10,pele,0,NS),a);
const punho=(x,y,a=0,s=1,pele=P1,manga=B)=>g(x,y,s,r(-16,18,32,200,manga,6)+r(-18,-14,36,38,pele,11)+linha('M-9 -12L-9 2M0 -13L0 2M9 -12L9 2',2.5),a);
const mesa=(y,f=N)=>r(-5,y,190,16,f)+r(-5,y+16,190,330-y,'#00000022',0,NS);
const relogio=(x,y,q,h,mi)=>c(x,y,q,W)+linha(`M${x} ${y}L${x+q*.5*Math.sin(h)} ${y-q*.5*Math.cos(h)}M${x} ${y}L${x+q*.75*Math.sin(mi)} ${y-q*.75*Math.cos(mi)}`,4);
const crono=(s,cor=K)=>r(48,18,84,32,cor,7)+t(90,41,s,21,W);
const lua=(x,y)=>p(`M${x} ${y}a16 16 0 1 0 14 24a13 13 0 0 1 -14 -24`,Y);
const noite=r(-5,-5,190,330,'#2c3560');
// objetos
const poltrona=(f,x='')=>r(-46,-62,92,64,f,16)+r(-34,-30,68,26,f,8)+r(-58,-42,24,48,f,10)+r(34,-42,24,48,f,10)+linha('M-46 6L-48 20M46 6L48 20',6)+x;
const mochila=(x='')=>linha('M-10 -56Q0 -78 10 -56',6)+r(-36,-56,72,86,R,22)+r(-26,-12,52,34,'#f07a58',9)+linha('M-24 -28L24 -28')+x;
const tijolo=(x,y,a=0)=>g(x,y,1,r(-17,-7,34,15,'#c65d3b',2)+linha('M-6 -3L-6 4M6 -3L6 4',2),a);
const lumi=(f=W)=>p('M-16 -20L-26 6L26 6L16 -20Z',f)+r(-3,6,6,20,K,0)+r(-14,24,28,7,K,3);
const caneca=(f=W)=>p('M16 -10q16 0 12 12q-3 8 -14 6')+r(-17,-16,34,34,f,5)+el(0,-15,16,5,'#5b3620');
const vapor=(x,y)=>linha(`M${x-9} ${y}q-6 -8 0 -15t0 -14M${x+6} ${y}q-6 -8 0 -15t0 -14`,3,W);
const gancho=r(-14,-34,28,28,C,5)+c(0,-20,3,K)+linha('M0 -8L0 10Q0 24 14 20L16 12',7);
const gaveta=(x,y,w,h,f)=>r(x,y,w,h,f,4);
const cama=(f)=>r(8,150,164,80,N,10)+r(18,232,144,95,f,14);
const travess=(m)=>r(-44,-30,88,58,W,22)+linha('M-40 -24L-48 -32M40 -24L48 -32M-40 22L-48 30M40 22L48 30',4)+g(0,0,1.25,cara(m));
const bolo=(tort=0)=>g(0,0,1,r(-34,-26,68,28,O,5)+g(tort,0,1,r(-24,-50,48,25,W,5)+g(tort,0,1,r(-15,-72,30,23,O,5)+c(0,-77,5,R)))+linha('M-34 -18q8 9 17 0t17 0t17 0t17 0',3,W)+r(-42,2,84,7,C,3));
const carro=(f=B)=>p('M-62 0L-60 -24Q-40 -30 -34 -48Q-30 -54 -20 -54L22 -54Q32 -54 40 -30Q62 -26 62 0Z',f)+p('M-26 -30L-20 -46L-2 -46L-2 -30ZM6 -30L6 -46L20 -46L30 -30Z','#d9efff')+c(-36,2,12,K)+c(36,2,12,K)+c(-36,2,4,C)+c(36,2,4,C);
const pao=(f)=>p('M-34 14Q-42 -18 0 -20Q42 -18 34 14Z',f)+linha('M-16 -10L-8 4M0 -12L8 2M16 -10L22 2',3);
const gato=(m='neutro',f='#e9964a')=>p('M26 40Q60 34 46 -2','none',`stroke-width="13"`)+p('M26 40Q60 34 46 -2','none',`stroke="${f}" stroke-width="7"`)+p('M-26 46Q-30 0 0 -4Q30 0 26 46Z',f)+p('M-26 -20L-24 -48L-8 -36L8 -36L24 -48L26 -20Q22 2 0 2Q-22 2 -26 -20Z',f)+g(0,-18,1,cara(m))+linha('M-16 -12L-32 -15M-16 -8L-31 -6M16 -12L32 -15M16 -8L31 -6',2);
const flor=(x,y,f,q=8)=>[0,72,144,216,288].map(a=>c(x+q*Math.sin(a/57.3),y-q*Math.cos(a/57.3),q*.7,f,'stroke-width="2"')).join('')+c(x,y,q*.55,Y,'stroke-width="2"');
const buque=(s=1)=>g(0,0,s,p('M-13 6L0 50L13 6Z',G)+flor(-20,-6,O,10)+flor(20,-6,W,10)+flor(0,-22,R,11)+flor(-1,3,O,10)+p('M-9 26L-20 40M9 26L20 40','none',`stroke="${W}" stroke-width="5"`));
const sorv=(f,x='')=>p('M-19 0L0 50L19 0Z','#e0a45c')+linha('M-10 8L6 34M10 8L-6 34',2)+c(0,-10,22,f)+x;
const pano=(x='')=>p('M-52 -46Q-20 -38 0 -46T52 -46L48 46Q20 38 0 46T-48 46Z',W)+x;
const mancha=(f,s=1)=>g(0,0,s,p('M-22 0Q-28 -18 -8 -18Q4 -30 14 -14Q32 -8 20 8Q14 26 -4 18Q-22 20 -22 0Z',f));
const tv=(i)=>r(12,86,156,108,K,9)+r(20,94,140,92,'#a23b52',4)+i+linha('M60 196L48 214M120 196L132 214',6);
const papel=(x,y,a=0,s=1,i='')=>g(x,y,s,r(-15,-20,30,40,W,2)+linha('M-9 -11L9 -11M-9 -3L9 -3M-9 5L3 5',2.5)+i,a);
const casa=(s=1)=>g(0,0,s,r(-56,-50,112,52,'#fbe3b0')+p('M-66 -50L0 -92L66 -50Z',R)+r(-10,-28,20,30,N)+[-42,26].map(q=>r(q,-36,16,18,'#d9efff')).join('')+r(-44,-52,8,54,W)+r(36,-52,8,54,W));
const barba=(q='')=>p('M-19 1Q-19 24 0 27Q19 24 19 1L15 4Q12 11 7 10Q0 5 -7 10Q-12 11 -15 4Z','#5a3420','stroke-width="2"')+linha('M-4 14L4 14',2.5,P3)+q;
const tomada=(s)=>g(0,0,s,r(-34,-50,68,100,W,10)+p('M-27 0L-15 -15L15 -15L27 0L15 15L-15 15Z','#e3e7ec')+c(-13,1,4,K)+c(13,1,4,K)+c(0,-4,4,K)+c(0,-39,2.5,C)+c(0,39,2.5,C));
const bebe=el(4,-20,25,15,Y)+c(-24,-32,17,P3)+c(-30,-33,1.8,K)+linha('M-31 -26q4 3 7 0',2)+linha('M-24 -49q4 -8 8 -1')+grosso('M-10 -10L-14 0M20 -10L26 0',7,P3);
const cobr=(o={})=>P(0,0,{roupa:'#30343f',pele:P3,h:'careca',m:'dorme',...o,extra:r(-17,-22,34,6,K,2)+r(-12,-44,24,22,K,3)+(o.extra||'')});

const FUNDO={prova:'#f6c453',simbolo:'#4f9a9c',gente:'#f39a83',ideia:'#86b6e8',ensino:'#93c99f',serie:'#e6a0c0'};
const CENAS={
'antes-depois':[
 ['Depois, já pronto',chao(238,N)+r(112,50,44,54,W)+p('M116 96L130 74L142 90L152 80L152 100L116 100Z',G)+g(90,232,1.05,poltrona(B,r(-20,-46,36,24,Y,6))) ],
 ['Antes, no mesmo ângulo',r(-5,-5,190,330,'#aab1b8')+chao(238,'#7e868e')+r(120,150,34,86,'#5c646c',6)+r(114,142,46,12,'#5c646c',4)+g(90,232,1.05,poltrona('#a08b74',p('M-30 -48l16 6l-4 12l-14 -4zM12 -22l18 2l-6 12z',W)+linha('M20 -56l8 14M26 -58l6 12')),-4)+tag(90,40,'ANTES') ],
 ['Depois de novo, com a prova',chao(238,N)+r(112,50,44,54,W)+p('M116 96L130 74L142 90L152 80L152 100L116 100Z',G)+g(90,232,1.05,poltrona(B))+P(90,250,{s:.95,roupa:Y,l:[-46,-66],d:[46,-66],h:'coque',meio:1})+grosso('M80 206L74 250M100 206L106 250',13,D)+ok(146,140)]],
'teste-extremo':[
 ['O risco já está montado',r(-5,60,190,16,C)+r(-5,-5,190,65,'#d98f3a')+[18,54,126,162].map(x=>r(x,76,7,40,C)).join('')+linha('M90 76L90 116',6)+g(90,184,1.15,mochila(tijolo(-9,-60,-14)+tijolo(12,-66,9)))+tag(90,290,'Será que aguenta?',14)],
 ['Piora até quase falhar',g(84,190,2.1,mochila())+tijolo(48,56,-20)+tijolo(90,44,8)+tijolo(126,62,24)+linha('M40 132l10 8l8 -10l10 9l9 -11l10 10',5,W)+gotas([150,118],[162,140])+linha('M8 120l12 6M4 148l14 0M168 180l12 -4',4)],
 ['O resultado, sem corte',r(-5,60,190,16,C)+r(-5,-5,190,65,'#d98f3a')+linha('M62 76L62 104',6)+g(62,168,.95,mochila(tijolo(-9,-60,-14)+tijolo(12,-66,9)))+P(132,310,{l:[-34,-128],roupa:G,h:'bone',cor:R})+ok(62,232,1.2)]],
'unboxing-pov':[
 ['Suas mãos abrindo a caixa',r(-5,-5,190,330,'#e9b23f')+p('M42 128L22 100L82 92L90 122Z','#d9a066')+p('M138 128L158 100L98 92L90 122Z','#d9a066')+r(42,126,96,84,'#c98e52',3)+p('M50 128L130 128L122 148L58 148Z',K)+c(90,140,7,Y)+punho(36,196,18,1.05)+punho(144,196,-18,1.05)],
 ['A surpresa: o tamanho real',mao(90,214,0,1.25)+g(90,146,1,lumi(R))+linha('M136 116L136 178M129 116L143 116M129 178L143 178')+t(150,152,'?',24)+tag(90,40,'Cabe na palma')],
 ['O primeiro uso prova',r(-5,-5,190,330,'#232a48')+c(90,170,120,'#ffd65a',NS+' opacity=".25"')+c(90,170,74,'#ffd65a',NS+' opacity=".4"')+mesa(228)+g(90,194,1.2,lumi(Y))+r(18,60,40,50,'#5a6390')+p('M130 226L130 200L158 200L158 226Z',G)+linha('M144 200L136 180M144 200L152 176',5,G)]],
'review-sincero':[
 ['O defeito vem primeiro',mesa(236)+g(90,178,1.35,r(-26,-40,52,18,K,5)+r(-26,-24,14,62,K,3)+r(-26,30,52,12,K,3)+r(-6,-4,28,32,'#d9efff',4)+r(-3,12,22,14,'#5b3620',2))+linha('M34 130l-16 -8M30 160l-20 0M34 190l-16 8M148 130l16 -8M152 160l20 0M148 190l16 8',5,R)+tag(90,62,'BARULHENTA',17,R)],
 ['Mesmo assim, em uso real',r(-5,-5,190,330,'#e9804f')+c(134,112,20,Y)+chao(132,'#4a5470')+r(-5,-5,190,40,K)+r(-5,-5,20,230,K)+r(165,-5,20,230,K)+chao(222,K)+P(84,318,{s:1.15,roupa:G,h:'bone',cor:B,d:[34,-104],l:[-28,-66],meio:1})+g(128,186,.8,caneca(W))+vapor(128,166)+c(52,262,30,'none','stroke="#8b93a5" stroke-width="8"')],
 ['Para quem serve e não serve',r(-5,-5,95,330,'#f3b39f')+r(90,-5,95,330,'#a9d8b8')+linha('M90 0L90 320',4)+nao(45,66,1.2)+ok(135,66,1.2)+r(20,130,50,96,C)+[0,1,2].map(i=>r(28,140+i*28,12,14,Y)+r(49,140+i*28,12,14,K)).join('')+t(45,258,'prédio',15)+g(135,204,.6,carro(R))+linha('M100 216L172 216')+t(135,258,'estrada',15)]],
'usos':[
 ['Um uso comum',g(90,110,1.8,gancho)+g(118,152,1.2,c(0,8,12,'none','stroke-width="5"')+linha('M0 20L0 58M0 46L11 46M0 57L11 57',6,K))+tag(90,280,'Chave')],
 ['Outro, mais exigente',g(90,84,1.5,gancho)+g(112,190,1.25,linha('M-20 -26Q0 -82 20 -26',6)+p('M-40 -26L40 -26L34 36L-34 36Z',V)+r(-8,-18,16,12,Y,2))+tag(90,284,'Bolsa')],
 ['O que ninguém pensou',g(84,60,1.3,gancho)+g(94,176,1.15,linha('M-34 26L-10 -20L26 -20L2 26L-34 26M-10 -20L2 26M26 -20L38 26M22 -32L36 -34',5,R)+c(-36,28,23,'none','stroke-width="5"')+c(38,28,23,'none','stroke-width="5"')+linha('M-18 -26L-4 -26',6))+tag(90,284,'Bicicleta')]],
'catalogo':[
 ['A mesma ação, uma opção',r(-5,-5,190,330,'#f7d27c')+mao(90,176,0,1.7,P1,W,R)+linha('M26 92l-10 -8M154 92l10 -8M90 76l0 -14',4)+tag(90,34,'Vermelho',15,R)],
 ['Mesmo quadro, outra opção',r(-5,-5,190,330,'#f7d27c')+mao(90,176,0,1.7,P2,W,B)+linha('M26 92l-10 -8M154 92l10 -8M90 76l0 -14',4)+tag(90,34,'Azul',15,B)],
 ['A última é a surpresa',r(-5,-5,190,330,'#f7d27c')+mao(90,180,0,2.05,P3,'#f07a2b','#ff6fb1')+linha('M70 192l5 6M84 188l4 7M98 192l5 6M112 188l3 7',2)+r(46,262,88,12,Y,0)+tag(90,34,'Rosa',15,'#d6428a')]],
'duvida':[
 ['A dúvida, na boca do cliente',r(92,60,76,104,'#d9efff')+c(136,98,18,Y)+linha('M130 60L130 164M92 112L168 112')+chao(262,N)+P(54,306,{roupa:V,h:'longo',d:[28,-98],m:'neutro'})+balao(10,34,104,46,['Escurece','mesmo?'],16,-1)],
 ['O teste direto',r(24,50,132,150,'#d9efff')+c(66,100,20,Y)+linha('M90 50L90 200')+linha('M10 44L170 44',8)+p('M92 46Q100 120 92 214L166 214L166 46Z',V)+linha('M112 48L112 212M130 48L130 212M148 48L148 212',2.5)+punho(94,150,-30,1,P1,V)+tag(60,268,'Meio-dia',15)],
 ['A resposta na tela',r(-5,-5,190,330,'#10131f')+g(66,170,1,c(-9,0,6,W)+c(9,0,6,W)+c(-8,1,2.5,K)+c(10,1,2.5,K))+g(122,186,.8,c(-9,0,6,W)+c(9,0,6,W)+c(-8,1,2.5,K)+c(10,1,2.5,K))+ok(90,96,1.4)+tag(90,266,'Quase preto',16,W,K)]],
'caso-real':[
 ['O problema em cena',P(90,268,{roupa:G,h:'longo',m:'triste',l:[-26,-110],d:[26,-110]})+mesa(222)+papel(48,178,-18)+papel(78,170,8)+papel(104,176,-6)+papel(128,184,20)+r(36,188,108,38,'#d9a066',3)+r(30,182,14,44,'#c98e52',2)+papel(24,256,30)+papel(150,266,-20)],
 ['O que mudou',P(46,270,{roupa:G,h:'longo',m:'neutro',d:[38,-62]})+P(134,270,{roupa:B,h:'coque',l:[-38,-62],m:'feliz',extra:c(-6,-2,6,'none','stroke-width="2"')+c(6,-2,6,'none','stroke-width="2"')})+mesa(222)+[R,Y,G].map((f,i)=>r(58+i*22,186,18,38,f,2)).join('')+linha('M78 74L102 74M94 66L103 74L94 82',5)],
 ['O resultado, dito por ele',r(20,130,140,110,W)+r(12,108,156,26,G)+[12,64,116].map(x=>r(x,108,26,26,W)).join('')+r(104,164,40,76,'#d9efff')+chao(240,C)+P(58,300,{roupa:G,h:'longo',l:[-32,-112]})+balao(56,30,112,48,['Hoje eu sei','o que sobra.'],15,-1)]],
'cena-estranha':[
 ['A cena já é impossível',chao(250,'#2f6466')+p('M44 150L30 236L150 236L136 150Z',K)+g(90,122,1.05,travess('bravo'))+r(18,206,144,60,N,4)+r(30,218,120,36,'#a87850',3)+g(140,196,1,r(-15,-8,30,16,'#5d3a22',3)+linha('M0 8L10 34',6),-20)+tag(90,40,'De novo 3 da manhã',14)],
 ['Um detalhe explica o símbolo',P(90,300,{roupa:O,calca:O,h:'longo',m:'triste',l:[-22,-78],d:[22,-78],cor:'#5b3620'})+[-10,6].map((q,i)=>c(90+q,216+i*14,3,W)).join('')+r(20,232,140,16,N)+[32,62,92,122,148].map(x=>r(x-5,248,10,70,N)).join('')+tag(90,60,'Ré: insônia',15)],
 ['A virada liga à ideia',noite+lua(130,34)+cama('#8fc7c9')+g(90,186,1,travess('dorme').replace(/<path d="M-9 -1Q[^>]*>/,''))+g(90,196,1.1,p('M-20 -3Q-30 30 -20 36L20 36Q30 30 20 -3Z','#5b3620')+c(0,0,19,P1)+cab('longo','#5b3620')+cara('dorme'))+r(18,234,144,90,'#8fc7c9',14)+t(136,150,'z',20,W)+t(150,132,'z',26,W)]],
'escala':[
 ['O problema, gigante',chao(252,N)+g(104,136,1.95,tomada(1))+g(44,276,1.05,g(0,0,1,bebe,0)).replace('scale(1.05)','scale(-1.05 1.05)')],
 ['Todos convivem com ele',chao(252,N)+g(120,140,1.7,tomada(1))+P(44,300,{roupa:R,h:'longo',m:'neutro',d:[16,-92],l:[-14,-92]})+r(32,196,26,18,K,3)+g(128,292,.85,bebe)],
 ['O tamanho real na mão',mao(90,220,0,1.4,P2,R)+g(90,150,1,r(-34,-9,20,6,C,3)+r(-34,5,20,6,C,3)+r(-16,-24,34,48,W,9)+r(18,-10,9,20,Y,4))+tag(90,60,'Só isso resolve',15)]],
'simbolo-vivo':[
 ['O símbolo invade a rotina',noite+lua(140,30)+cama(R)+g(40,204,.95,c(0,0,19,P1)+cab('curto',K)+cara('neutro'))+g(140,204,.95,c(0,0,19,P2)+cab('longo',K)+cara('neutro'))+g(90,200,1,c(0,0,19,P3)+r(-17,-22,34,6,K,2)+r(-12,-44,24,22,K,3)+cara('dorme'))+r(18,232,144,95,R,14)+r(76,224,28,40,'#30343f',5)+p('M86 226L94 226L92 250L88 250Z',W)],
 ['Ele cresce e cobra',noite+g(92,330,1.75,cobr({m:'bravo',l:[-34,-84],d:[36,-86]}))+papel(26,178,-10,1.25,t(0,16,'$',15,R))+g(152,290,.85,P(0,40,{roupa:W,m:'susto'}))],
 ['A rotina sem ele',r(-5,-5,190,330,'#f4d9a4')+r(116,36,44,60,'#d9efff')+c(140,60,11,Y)+cama(R)+g(58,204,1.05,c(0,0,19,P1)+cab('curto',K)+cara('dorme'))+g(122,204,1.05,c(0,0,19,P2)+cab('longo',K)+cara('dorme'))+r(18,232,144,95,R,14)]],
'esquete':[
 ['No meio da situação',chao(262,'#c4705c')+g(120,226,.85,carro(B))+P(48,306,{roupa:W,m:'susto',l:[-16,-118],d:[24,-112]})+balao(20,40,120,44,['TRÓC-TRÓC','tuf tuf'],16,-1)],
 ['O exagero sobe',chao(262,'#c4705c')+P(36,300,{roupa:D,h:'bone',cor:R,d:[24,-122],m:'neutro',s:.9})+P(144,300,{roupa:D,h:'bone',cor:R,pele:P2,l:[-24,-122],m:'neutro',s:.9})+P(90,312,{roupa:W,m:'susto',l:[-34,-130],d:[34,-130]})+tag(90,60,'Faz de novo?',17)],
 ['A frase que resume',chao(262,'#c4705c')+g(90,238,1.15,carro(B))+P(90,330,{s:.95,roupa:D,h:'bone',cor:R,l:[-30,-66],d:[40,-120]})+balao(24,52,132,46,['Já sei:','é a rebimboca'],15)]],
'dois-times':[
 ['Os dois lados no quadro',r(-5,-5,95,330,'#fbe3b0')+r(90,-5,95,330,'#a8653a')+linha('M90 0L90 320',5)+g(45,90,1,pao('#f3d28d'))+g(135,90,1,pao('#6d3d20'))+P(45,300,{roupa:B,s:.95,l:[-20,-122],d:[24,-104]})+P(135,300,{roupa:R,h:'longo',s:.95,l:[-24,-104],d:[20,-122]})+tag(45,144,'branquinho',11)+tag(135,144,'bem assado',11)],
 ['A marca escolhe um',r(-5,-5,190,330,'#c98350')+P(90,316,{s:1.3,roupa:W,m:'feliz',l:[-34,-60],d:[44,-128],pele:P2,h:'careca',extra:r(-16,-40,32,24,W,8)})+g(142,128,.95,pao('#6d3d20'))+tag(66,46,'Eu sou desse',14)],
 ['De que lado você está?',r(-5,-5,95,330,'#fbe3b0')+r(90,-5,95,330,'#a8653a')+linha('M90 0L90 320',5)+g(45,178,1.05,pao('#f3d28d'))+g(135,178,1.05,pao('#6d3d20'))+c(90,96,30,W)+t(90,110,'?',42)+tag(45,236,'A',20)+tag(135,236,'B',20)]],
'historia-risco':[
 ['O risco e o prazo',r(-5,-5,190,330,'#5b6780')+r(14,40,152,84,'#a9b8c9',10)+gotas([40,56],[70,80],[104,58],[134,84],[52,96])+r(-5,190,190,140,D,22)+g(90,226,1.35,bolo(3))+tag(118,42,'Festa: 17h',13,R)],
 ['A tentativa que falha',r(-5,-5,190,330,'#8c98ac')+gotas([22,40],[60,70],[100,36],[146,66],[166,110],[34,120])+g(90,214,1.15,carro(R),-3)+p('M-5 214q12 -12 24 0t24 0t24 0t24 0t24 0t24 0t24 0t24 0L190 330L-5 330Z','#4d83b8')+linha('M20 260q10 -8 20 0M110 280q10 -8 20 0M70 300q10 -8 20 0',3,W)+relogio(142,84,22,5.05,5)],
 ['O desfecho, com o preço',chao(256,'#c4705c')+[24,58,90,122,156].map((x,i)=>p(`M${x-11} 22L${x+11} 22L${x} 44Z`,[Y,B,W,G,R][i])).join('')+linha('M0 20L180 20')+P(46,306,{roupa:W,h:'coque',d:[34,-62],l:[-22,-60],extra:gotas([-14,-26],[12,-30])})+r(74,234,96,12,N)+r(84,246,8,72,N)+r(152,246,8,72,N)+g(122,226,1.05,bolo(6))+tag(108,118,'Torto. A tempo.',12)]],
'tese':[
 ['A frase, inteira',P(90,336,{s:1.45,roupa:K,h:'coque',m:'neutro',l:[-32,-60],d:[36,-104],pele:P2})+r(12,24,156,76,W,8)+t(90,54,'Sala grande',20)+t(90,82,'afasta a família.',18)],
 ['O exemplo que incomoda',r(-5,-5,190,330,'#dfe8f1')+p('M-5 330L40 210L140 210L185 330Z','#b99a7a')+r(40,60,100,150,W)+linha('M-5 -5L40 60M185 -5L140 60')+P(22,300,{s:.55,roupa:R,m:'triste'})+P(158,300,{s:.55,roupa:B,h:'longo',m:'triste'})+linha('M42 272L138 272M50 264L40 272L50 280M130 264L140 272L130 280',3.5)],
 ['A ideia, mais precisa',r(-5,-5,190,330,'#f4d9a4')+chao(250,'#b99a7a')+r(20,196,140,70,G,16)+P(64,290,{roupa:R,meio:1,l:[-20,-60],d:[24,-66]})+P(116,290,{roupa:B,h:'longo',meio:1,l:[-24,-66],d:[20,-60]})+r(14,228,152,50,G,14)+tag(90,64,'Perto vale mais',16)]],
'erro-comum':[
 ['A crença, com respeito',chao(264,'#4b6c92')+P(48,268,{s:.95,roupa:R,m:'triste',extra:gotas([-24,-10],[22,-14],[26,4])})+P(130,268,{s:.95,roupa:W,h:'coque',m:'feliz'})+r(18,264,62,12,K,5)+r(100,264,62,12,K,5)+grosso('M34 158L62 158',6,Y)+tag(90,52,'Quem suou mais?',15)],
 ['O teste contradiz',[45,135].map((x,i)=>p(`M${x-36} 170A36 36 0 0 1 ${x+36} 170Z`,W)+p(`M${x+12} 136A36 36 0 0 1 ${x+36} 170L${x+18} 170Z`,Y)+linha(`M${x} 168L${x+16} 142`,5,R)+c(x,168,5,K)).join('')+t(45,206,'casaco',16)+t(135,206,'camiseta',16)+t(90,258,'=',56)+tag(90,70,'Mesmo gasto',16)],
 ['A regra nova, em uma frase',P(90,338,{s:1.35,roupa:W,h:'coque',l:[-32,-60],d:[36,-108]})+r(18,30,144,72,K,8)+t(90,60,'Suor é calor,',19,W)+t(90,86,'não é esforço.',18,Y)]],
'recado':[
 ['Se você faz isso, pare',P(90,346,{s:1.5,roupa:G,h:'longo',cor:'#b9684a',m:'neutro',l:[-30,-60],d:[30,-62]})+mao(146,206,6,.95,P1,G)+tag(90,50,'Se você lava antes,',13)+tag(90,84,'PARE',20,R)],
 ['O prejuízo, mostrado',P(90,350,{s:1.55,roupa:W,h:'longo',cor:'#b9684a',m:'triste',extra:p('M-14 -14q2 14 -3 22M13 -14q-1 12 4 20','none',`stroke="#7b2f1c" stroke-width="4"`)})+gotas([40,190],[142,184],[46,220],[134,226])+tag(90,56,'A tinta não pega',14)],
 ['O passo e o resultado',P(90,350,{s:1.55,roupa:W,h:'longo',cor:'#c2331d',m:'feliz'})+linha('M40 118l-10 -8M140 118l10 -8M34 146l-14 0M146 146l14 0',4,Y)+tag(90,56,'Venha sem lavar',14)+ok(142,250,1.1)]],
'analise':[
 ['O caso e o veredito',r(-5,-5,190,330,'#86b6e8')+r(24,110,132,120,G,14)+r(34,120,112,100,W,8)+linha('M90 120L90 220M90 170L146 170')+r(46,140,32,58,'#f3c78d',5)+c(118,146,14,R)+r(104,182,30,28,V,3)+linha('M66 108Q90 78 114 108',7)+tag(90,50,'Parece saudável',16)],
 ['Ponto a ponto, com nota',[['Suco',3,R],['Pão',5,Y],['Fruta',9,G]].map(([n,v,f],i)=>r(16,60+i*78,148,58,W,8)+t(30,95+i*78,n,18,K,'start')+c(136,89+i*78,20,f)+t(136,96+i*78,v,20,f==Y?K:W)).join('')],
 ['O veredito final',P(66,330,{s:1.25,roupa:W,h:'coque',d:[38,-100],l:[-28,-58]})+linha('M116 206L128 228',8)+c(118,172,34,'#d9efff')+c(118,172,15,R)+linha('M118 157q2 -8 8 -9',4,G)+tag(90,56,'Só a fruta fica',15)]],
'lista':[
 ['1 de 3',tag(90,44,'1/3',24)+g(90,190,1.5,gato('neutro'))+linha('M52 104l-8 -10M128 104l8 -10',4)+tag(90,292,'Vira a orelha',14)],
 ['2 de 3',tag(90,44,'2/3',24)+g(90,190,1.5,gato('dorme'))+tag(90,292,'Pisca devagar',14)],
 ['O último muda os outros',tag(90,44,'3/3',24,R)+g(82,190,1.35,gato('feliz'))+g(146,232,.8,p('M-14 0L14 0L10 30L-10 30Z',W),70)+linha('M126 214l-10 -8M150 206l4 -12',4)+tag(90,292,'Derruba e olha',14)]],
'tutorial':[
 ['O efeito pronto',P(90,360,{s:1.75,roupa:W,cor:'#5a3420',m:'neutro',extra:barba()})+tag(90,50,'Em 40 segundos',15)],
 ['Passos com medida',P(74,372,{s:1.9,roupa:W,cor:'#5a3420',m:'neutro',extra:barba(c(16,6,6,Y,'stroke-width="2"'))})+g(146,150,1.1,r(-9,-34,18,68,W,3)+linha('M-9 -24L-18 -24M-9 -14L-18 -14M-9 -4L-18 -4M-9 6L-18 6M-9 16L-18 16M-9 26L-18 26'))+tag(90,44,'2. Moeda e pente',14)],
 ['O detalhe e o efeito',r(20,64,140,190,C,12)+r(30,74,120,170,'#d9efff',6)+`<clipPath id="esp"><rect x="30" y="74" width="120" height="170"/></clipPath><g clip-path="url(#esp)">`+P(90,316,{s:1.3,roupa:W,cor:'#5a3420',extra:barba()})+'</g>'+ok(146,250,1.2)+tag(90,292,'Sempre de cima',14)]],
'processo':[
 ['O que é isso?',r(16,196,148,66,C,8)+el(90,198,70,12,'#6ec1ee')+g(90,142,1,r(-12,-90,24,150,N,2)+linha('M-4 -80L-4 40M5 -70L5 50',2),16)+p('M22 198A70 12 0 0 0 158 198L158 214L22 214Z','#6ec1ee',NS)+vapor(36,170)+vapor(150,160)+tag(90,294,'Água quente',14)],
 ['Cada etapa mais perto',grosso('M34 210Q90 40 146 210',22,N)+linha('M40 204Q90 56 140 204',2)+punho(34,216,12,1.15,P2,W)+punho(146,216,-12,1.15,P2,W)+gotas([70,84],[116,90])],
 ['A peça pronta, em uso',chao(258,'#5f9a70')+grosso('M56 270L62 118M124 270L118 118',9,N)+r(56,112,68,50,Y,8)+r(48,190,84,18,Y,6)+grosso('M46 186Q30 160 60 150M134 186Q150 160 120 150',9,N)+grosso('M48 212L42 286M132 212L138 286',9,N)+linha('M148 142l14 -8M154 162l14 0',4,R)]],
'desafio':[
 ['A regra e o relógio',crono('10:00')+chao(256,'#b9708f')+p('M50 180L60 280L120 280L130 180Z',C)+el(90,180,40,9,K)+linha('M70 178L58 132M90 178L92 116M112 178L126 136',4,G)+flor(58,126,O)+flor(92,108,W)+flor(128,130,R)+tag(90,304,'Só com as sobras',14)],
 ['A regra aperta',crono('00:47',R)+mesa(246)+g(90,176,1.3,buque())+punho(66,230,40,.95,P1,G)+punho(114,230,-40,.95,P1,G)+linha('M24 250l16 -6M150 256l14 6',5,G)+gotas([28,96],[154,104])],
 ['Deu ou não deu?',P(90,316,{s:1.25,roupa:W,calca:W,h:'longo',cor:'#5b3620',l:[-10,-72],d:[10,-72],extra:p('M-19 -8Q-44 40 -36 84L-24 30ZM19 -8Q44 40 36 84L24 30Z',W,'opacity=".85"')})+p('M64 254L40 330L140 330L116 254Z',W)+g(90,210,.85,buque())+tag(90,50,'A noiva decide',15)]],
'niveis':[
 ['Nível 1: comum',tag(90,48,'Café de R$ 1',16)+mesa(232)+g(90,196,1.4,p('M-17 -26L17 -26L12 26L-12 26Z',W)+el(0,-25,16,4,'#5b3620'))+vapor(90,152)],
 ['Nível 3: exagerado',tag(90,48,'Café de R$ 100',16,V)+mesa(232)+el(90,226,52,9,Y)+g(90,190,1.6,caneca(Y))+flor(90,166,W,7)+linha('M30 130l0 18M21 139l18 0M150 116l0 18M141 125l18 0M44 96l0 12M38 102l12 0',4,W)],
 ['O último muda a regra',P(70,312,{s:1.15,roupa:G,h:'avo',pele:P3,d:[44,-104],l:[-24,-60]})+mesa(262)+p('M106 176L144 176L125 220Z',W)+linha('M106 176L98 176',5)+linha('M125 220L125 234',4,'#5b3620')+g(125,252,.75,caneca(R))+tag(90,48,'O do vô',18)]],
'serie':[
 ['O ritual que abre',r(-5,-5,190,330,'#e6a0c0')+tag(90,46,'MANCHA DO DIA',16)+g(90,164,1.4,pano(mancha(R,1.1)))+tag(90,280,'Episódio 12',14,W,K)],
 ['O culpado de hoje',g(62,160,1.2,r(-14,-14,28,62,R,6)+r(-8,-34,16,20,R,3)+r(-10,-44,20,12,K,3)+r(-14,6,28,24,W))+g(128,216,.85,pano(mancha(R,.7)))+punho(142,210,-24,.95,P2,B)+[[104,184],[96,204],[116,170]].map(([x,y])=>c(x,y,7,W,'stroke-width="2"')).join('')+tag(90,46,'Molho de tomate',14)],
 ['O próximo já fica no ar',g(90,120,1.1,pano())+ok(90,120,1.3)+g(90,244,.9,p('M-20 -40L20 -40Q22 -8 0 -4Q-22 -8 -20 -40Z','#d9efff')+p('M-20 -24L20 -24Q18 -7 0 -5Q-18 -7 -20 -24Z','#7b1e3a')+linha('M0 -4L0 26M-14 26L14 26',4))+tag(90,300,'Amanhã: vinho',14,R)]],
'carona':[
 ['O assunto do momento',r(-5,-5,190,330,'#e6a0c0')+tv(`<clipPath id="tvc"><rect x="20" y="94" width="140" height="92"/></clipPath><g clip-path="url(#tvc)">`+P(90,246,{roupa:K,m:'bravo',pele:P3,extra:linha('M-8 4Q0 0 8 4',4)})+'</g>')+tag(90,48,'Último capítulo',15)+g(90,300,1,c(-34,10,20,K)+c(34,10,20,D))],
 ['O ângulo que ninguém viu',r(-5,-5,190,330,'#b7d3ea')+chao(226,G)+g(90,226,1.2,casa())+papel(132,258,10,1.7,t(0,17,'R$',13,R))+tag(90,58,'Quem paga a mansão?',12)],
 ['A virada para a marca',r(-5,-5,190,330,'#b7d3ea')+chao(262,G)+p('M8 128Q90 20 172 128Q152 114 132 128Q112 114 90 128Q68 114 48 128Q28 114 8 128Z',R)+linha('M90 128L90 214',5)+g(122,262,.72,casa())+P(56,310,{roupa:B,h:'coque',d:[34,-100],l:[-26,-60]})]],
'votacao':[
 ['Uma opção por vez',tag(90,48,'1. Morango',17,R)+g(90,172,2,sorv(O))],
 ['A surpresa no meio',tag(90,48,'4. Milho e queijo',15,W,K)+g(90,172,2,sorv(Y,[[-10,-16],[0,-22],[10,-14],[-6,-4],[8,-3]].map(([x,y])=>el(x,y,3,4,'#f39a1f','stroke-width="1.5"')).join('')+r(-4,-14,9,9,W,1)))+linha('M24 110l-12 -8M156 110l12 -8M20 140l-14 0M160 140l14 0',4)],
 ['Qual eu faço?',[[36,O,1],[90,'#7b4a2b',2],[144,'#b8e0c2',3],[62,Y,4],[118,V,5]].map(([x,f,n],i)=>g(x,i<3?122:216,.95,sorv(f))+c(x+16,(i<3?122:216)-32,11,K)+t(x+16,(i<3?122:216)-27,n,14,W)).join('')+tag(90,48,'Vota aí',19)+tag(90,300,'O vencedor sai sábado',11)]],
};
