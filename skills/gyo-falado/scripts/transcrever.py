# Transcreve com tempo por palavra. uso: transcrever.py <video|audio> <saida.json>   (Python do whisperx)
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding="utf-8")
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=6)
P = []
for x in m.transcribe(a, language="pt", word_timestamps=True, condition_on_previous_text=False)[0]:
    print(f"{x.start:.1f}-{x.end:.1f}{x.text}", flush=True); P += [[w.word.strip(), round(float(w.start), 2), round(float(w.end), 2)] for w in x.words]
json.dump(P, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
