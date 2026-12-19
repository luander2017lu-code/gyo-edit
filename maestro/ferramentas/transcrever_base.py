"""Transcreve o áudio da base cortada (render/base_limpa.mp4) -> timeline/base_texto.txt. Ler para achar vazamento de voz, palavra cortada e retake. Uso: <python com faster-whisper> transcrever_base.py <job-dir>"""
import sys,wave,subprocess,numpy as np,os
from faster_whisper import WhisperModel
job=sys.argv[1]
wav=job+"/render/_base.wav"
subprocess.run(["ffmpeg","-v","error","-y","-i",job+"/render/base_limpa.mp4","-vn","-ac","1","-ar","16000",wav],check=True)
w=wave.open(wav);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;w.close();os.remove(wav)
m=WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo",device="cpu",compute_type="int8",cpu_threads=3)
s,_=m.transcribe(a,language="pt",condition_on_previous_text=False)
open(job+"/timeline/base_texto.txt","w",encoding="utf8").write("\n".join(f"{x.start:6.1f} {x.text.strip()}" for x in s))
