"""Transcreve cada bloco de fala (com ganho) para saber o que ELA diz em cada um; usar o texto para montar takes manuais."""
import json,glob,sys,wave,numpy as np,re
from faster_whisper import WhisperModel
# Uso: <python com faster-whisper> transcrever_rajadas.py <sufixo|pasta> <saida de rajadas_voz.py>
import os
suf,arq=sys.argv[1],sys.argv[2]
J=suf if os.path.isdir(suf) else glob.glob('processamento/*'+suf)[0]
w=wave.open(J+'/analise/audio16k.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo",device="cpu",compute_type="int8",cpu_threads=4)
for l in open(arq):
    mm=re.match(r"\s*([\d.]+)-\s*([\d.]+) .*H=([\d.]+)",l)
    if not mm: continue
    i,f,h=float(mm[1]),float(mm[2]),float(mm[3])
    if f-i<0.5: continue
    x=a[int(max(0,i-0.15)*16000):int((f+0.15)*16000)]*3
    s,_=m.transcribe(np.clip(x,-1,1),language="pt",beam_size=5,condition_on_previous_text=False)
    print(f"{i:7.2f}-{f:7.2f} H={h:.2f} {'ELA ' if h>0.35 else 'dita'} | "+' '.join(t.text.strip() for t in s),flush=True)
