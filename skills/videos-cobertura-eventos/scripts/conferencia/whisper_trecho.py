# Whisper num trecho curto (ex.: fala baixa de alguém da plateia), com e sem limpeza de ruído, e confiança por palavra.
# uso (na pasta do evento): ~/ferramentas-video/whisper/Scripts/python.exe conferencia/whisper_trecho.py IMG_8635 64 86
import sys, os, wave, subprocess, numpy as np
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding="utf-8")
EV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
src = os.path.join(EV, "brutos", "audio", n + ".wav"); os.makedirs(os.path.join(EV, "brutos", "audio", "seg"), exist_ok=True)
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=6)
for nome, af in (("bruto", "anull"), ("limpo", "highpass=f=120,lowpass=f=6000,afftdn=nf=-25,dynaudnorm")):
    out = os.path.join(EV, "brutos", "audio", "seg", "%s_%g_%g_%s.wav" % (n, t0, t1, nome))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-af", af, "-ar", "16000", "-ac", "1", out], check=True)
    wf = wave.open(out); a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language="pt", word_timestamps=True, beam_size=8, condition_on_previous_text=False)
    print("==", nome)
    for s in segs:
        print("%7.2f-%7.2f %s | %s" % (s.start + t0, s.end + t0, s.text.strip(), " ".join("%s(%.2f)" % (w.word.strip(), w.probability) for w in s.words)))
