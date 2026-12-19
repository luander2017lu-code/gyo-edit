"""Separa blocos de fala por voz: ELA (aguda, a pessoa filmada) x dita (grave, quem dita/dirige). Saída: tempo, duração, fração de quadros vozeados agudos."""
import json,glob,sys,wave,numpy as np
# Uso: <python com numpy> rajadas_voz.py <sufixo-do-job|pasta> <t_ini> <t_fim>  (precisa de analise/silencios.json: rode montar_legendado.py --seco antes)
suf=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3])
import os
J=suf if os.path.isdir(suf) else glob.glob('processamento/*'+suf)[0]
sil=json.load(open(J+'/analise/silencios.json'))
w=wave.open(J+'/analise/audio16k.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
sr=16000
# fala = complemento dos silêncios
fala=[];cur=0
for s0,s1 in sil:
    if s0>cur: fala.append([cur,s0])
    cur=s1
fala=[f for f in fala if f[1]>t0 and f[0]<t1 and f[1]-f[0]>=0.3]
def hn(x):
    n=int(0.04*sr);h=int(0.02*sr);lo=int(sr/400);hi=int(sr/180);c=0;tot=0
    for k in range(0,len(x)-n,h):
        f=x[k:k+n]-x[k:k+n].mean();tot+=1
        if np.sqrt(np.mean(f**2))<0.004: continue
        ac=np.correlate(f,f,'full')[n-1:]
        if ac[0]<=0: continue
        ac=ac/ac[0];p=lo+np.argmax(ac[lo:hi])
        if ac[p]>0.5:c+=1
    return c/max(tot,1)
for f in fala:
    x=a[int(f[0]*sr):int(f[1]*sr)]
    r=hn(x); print(f"{f[0]:7.2f}-{f[1]:7.2f} ({f[1]-f[0]:4.1f}s) H={r:.2f} {'ELA' if r>0.35 else 'dita'}")
