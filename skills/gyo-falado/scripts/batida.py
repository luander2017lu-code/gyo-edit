# Escolhe a música e o ponto de início em que os cortes caem na batida.
# uso: batida.py 3.03,6.57,11.03 musica1.mp3 musica2.mp3 ...   (tempos dos cortes em segundos; Python do whisperx)
import os, sys
import librosa, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); C = [float(x) for x in sys.argv[1].split(",")]
for f in sys.argv[2:]:
    y, sr = librosa.load(f, sr=22050, duration=95); bpm, b = librosa.beat.beat_track(y=y, sr=sr, units="time"); b = np.array(b); fim = max(.05, b[-1] - max(C)); R = []
    for o in np.arange(0, fim, .05):
        e = [np.abs(b - (o + c)).min() for c in C]; R.append((max(e), np.mean(e), o))
    R.sort(); print(os.path.basename(f), "bpm", round(float(np.atleast_1d(bpm)[0]), 1), "|", " ; ".join(f"início {o:.2f}s erro máx {m:.3f}s médio {k:.3f}s" for m, k, o in R[:3]))
