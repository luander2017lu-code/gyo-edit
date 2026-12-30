# Exemplo: transforma fotos de tecidos de museu (CC0 ou domínio público) em texturas para cenas-3d.js.
# Rodar na pasta do job; originais em ativos/orig/, fonte em hf/assets/fonts/. Recortes em pixels valem só para aquelas peças.
# prepara as texturas das estampas (artes de domínio público e desenhos próprios)
import cv2,numpy as np,json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
O="hf/assets/tex/";import os;os.makedirs(O,exist_ok=True)
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
# toile: só a tinta (0 papel, 1 tinta), para trocar a cor única
t=cv2.imread("ativos/orig/toile.jpg");h,w=t.shape[:2];s=h/1100
t=t[int(36*s):int(1062*s),int(34*s):int(762*s)];g=t[...,1].astype(np.float32);bg=cv2.GaussianBlur(cv2.dilate(g,np.ones((61,61))),(0,0),60)
k=1-sm(.34,.93,g/bg);k=cv2.resize(k,(1448,2048),interpolation=cv2.INTER_AREA);cv2.imwrite(O+"toile.jpg",(k*255).astype(np.uint8),[1,92])
# papel de parede chinês: recorte limpo, dois pássaros soltos e o fundo refeito sem eles
c=cv2.imread("ativos/orig/chinesa_rosa.jpg");h,w=c.shape[:2];s=h/1100
c=c[int(14*s):int(1086*s),int(8*s):int(364*s)];c=cv2.resize(c,(1360,4096),interpolation=cv2.INTER_AREA);H=4096;cv2.imwrite("tmp/c_full.jpg",c);print("chinesa",c.shape)
f=c.astype(np.float32);cv2.imwrite(O+"chinesa.jpg",cv2.resize(c,(1020,3072),interpolation=cv2.INTER_AREA),[1,92])
# damasco: máscara do desenho a partir da seda real, metade espelhada
d=cv2.imread("ativos/orig/damasco.jpg",0).astype(np.float32);h,w=d.shape;s=h/1100
d=d[int(30*s):int(1000*s),int(52*s):int(306*s)];d=cv2.GaussianBlur(d,(0,0),2.2);m=cv2.GaussianBlur(d,(0,0),45);e=np.sqrt(cv2.GaussianBlur((d-m)**2,(0,0),45))+4;z=(d-m)/e
k=sm(-.35,.45,z);k=np.hstack([k,k[:,::-1]]);k=cv2.resize(k,(1024,1955),interpolation=cv2.INTER_AREA);cv2.imwrite(O+"damasco.jpg",(k*255).astype(np.uint8),[1,93])
# tartan próprio (não é de nenhum clã): listras espaçadas em bordô, verde, creme e caramelo
N=1024;base=np.array([62,30,104],np.float32)  # BGR bordô
def fio(sett):
    v=np.zeros((N,3),np.float32)
    for a,b,cor in sett: v[int(a*N):int(b*N)]=cor
    return v
B,V,C,A=(52,28,108),(52,64,38),(206,226,238),(92,150,196)
S=[(0,1,B),(.10,.38,V),(.155,.17,C),(.31,.325,C),(.235,.245,A),(.60,.615,C),(.64,.655,C),(.80,.83,A)]
u=fio(S);yy,xx=np.mgrid[0:N,0:N];tw=(((xx+yy)//4)%2)[...,None];T=np.where(tw==0,u[None,:,:],u[:,None,:]);T=cv2.GaussianBlur(T.astype(np.float32),(0,0),.9)*.94+8
cv2.imwrite(O+"tartan.jpg",np.clip(T,0,255).astype(np.uint8),[1,94])
# trama de tecido (relevo fino, repetível)
n=256;y,x=np.mgrid[0:n,0:n];wv=.5+.25*np.sin(x*2*np.pi/8)*np.sign(np.sin(y*2*np.pi/16))+.25*np.sin(y*2*np.pi/8)*np.sign(np.sin(x*2*np.pi/16));r=np.random.default_rng(3).normal(0,.09,(n,n));cv2.imwrite(O+"trama.png",np.clip((wv+r)*255,0,255).astype(np.uint8))
# contornos do 5 em Palatino negrito
F=TTFont("hf/assets/fonts/palab.ttf");gs=F.getGlyphSet();nm=F.getBestCmap()[ord("5")];p=DecomposingRecordingPen(gs);gs[nm].draw(p);json.dump({"upm":F["head"].unitsPerEm,"ops":p.value,"w":gs[nm].width},open(O+"cinco.json","w"))
# fio do tartan (listras de um sentido só) para as fitas que se trançam
cv2.imwrite(O+"fio.png",np.clip(np.repeat(u[None],8,0)*.94+8,0,255).astype(np.uint8))
# damasco sem os vincos da peça antiga
k=cv2.imread(O+"damasco.jpg",0);H=k.shape[0];mk=np.zeros_like(k);kd=np.abs(k.astype(np.float32).mean(1)-cv2.GaussianBlur(k.astype(np.float32).mean(1)[:,None],(1,81),0)[:,0]);
for y0 in(.403,.517,.803): mk[int((y0-.007)*H):int((y0+.006)*H)]=255
mk[:,505:519]=255;k=cv2.inpaint(k,mk,5,cv2.INPAINT_TELEA);cv2.imwrite(O+"damasco.jpg",k,[1,93])
# pássaros soltos
c=cv2.imread("tmp/c_full.jpg");L=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(np.float32);cheio=np.zeros(c.shape[:2],np.uint8)
for n,(x0,y0,x1,y1) in {"p1":(800,290,1090,500),"p2":(230,1180,500,1420)}.items():
    r=L[y0:y1,x0:x1];bd=np.concatenate([r[:12].reshape(-1,3),r[-12:].reshape(-1,3)]);dist=np.sqrt((((r-np.median(bd,0))*[.6,1.5,1.5])**2).sum(2));a=(dist>17).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));q,lb,st,_=cv2.connectedComponentsWithStats(a);i=1+np.argmax(st[1:,4]);a=(lb==i).astype(np.uint8)
    ct,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);a=cv2.drawContours(np.zeros_like(a),ct,-1,1,-1);cheio[y0:y1,x0:x1]|=cv2.dilate(a,np.ones((13,13),np.uint8))
    print(n,st[i]);cv2.imwrite(O+n+".png",np.dstack([c[y0:y1,x0:x1],(cv2.GaussianBlur(cv2.erode(a,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1)*255).astype(np.uint8)]))
c=cv2.inpaint(c,cheio*255,9,cv2.INPAINT_TELEA);cv2.imwrite(O+"chinesa.jpg",cv2.resize(c,(1020,3072),interpolation=cv2.INTER_AREA),[1,92])
# damasco definitivo: metade direita da seda real, sem costura nem vincos, trecho das folhas
d=cv2.imread("ativos/orig/damasco.jpg",0).astype(np.float32);s=d.shape[0]/1500
d=d[int(735*s):int(1368*s),int(424*s):int(790*s)];rm=d.mean(1);rs=cv2.GaussianBlur(cv2.medianBlur(rm.astype(np.float32)[:,None],5),(1,61),0)[:,0];d=d-(rm-rs)[:,None]
d=cv2.GaussianBlur(d,(0,0),2.6);m=cv2.GaussianBlur(d,(0,0),70);e=np.sqrt(cv2.GaussianBlur((d-m)**2,(0,0),70))+5;k=sm(-.55,.6,(d-m)/e)
k=np.hstack([k[:,::-1],k]);k=cv2.resize(k,(1024,int(1024*k.shape[0]/k.shape[1])),interpolation=cv2.INTER_AREA);print("damasco",k.shape);cv2.imwrite(O+"damasco.jpg",(cv2.GaussianBlur(k,(0,0),.8)*255).astype(np.uint8),[1,94])
