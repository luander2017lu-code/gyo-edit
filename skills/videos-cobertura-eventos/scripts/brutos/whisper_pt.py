# 2º transcritor (grátis, local). SEM initial_prompt: em clipe sem fala o Whisper repete a dica como se fosse fala.
# uso: ~/ferramentas-video/whisper/Scripts/python.exe whisper_pt.py large-v3-turbo saida_dir IMG_x [IMG_y ...]  -> <saida>/<IMG>.json (palavras) + .txt (frases)
import sys, os, json, wave, numpy as np
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
modelo, saida = sys.argv[1], sys.argv[2]; os.makedirs(saida, exist_ok=True)
m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=6)
for n in sys.argv[3:]:
    wf = wave.open(os.path.join(AQUI, "audio", n + ".wav")); aud = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(aud, language="pt", word_timestamps=True,
                              vad_filter=False, beam_size=5, condition_on_previous_text=False)
    ws, linhas = [], []
    for s in segs:
        linhas.append("%7.2f-%7.2f  %s" % (s.start, s.end, s.text.strip()))
        ws += [{"text": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2), "p": round(w.probability, 2)} for w in s.words]
    json.dump(ws, open(os.path.join(saida, n + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    open(os.path.join(saida, n + ".txt"), "w", encoding="utf-8").write("\n".join(linhas))
    print("=== " + n); print("\n".join(linhas), flush=True)
