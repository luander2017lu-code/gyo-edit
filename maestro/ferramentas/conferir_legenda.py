#!/usr/bin/env python3
"""Confere a legenda de um render contra uma 2ª transcrição (modelo diferente) do áudio do próprio render.
Uso: <python com faster-whisper e numpy> maestro/ferramentas/conferir_legenda.py <job-dir> <render.mp4> [modelo]
Não é escuta humana: aponta divergências para revisão. Saída: render/conferencia_legenda.txt"""
import difflib, os, re, subprocess, sys, wave
import numpy as np
from faster_whisper import WhisperModel

job, render = sys.argv[1], sys.argv[2]
modelo = sys.argv[3] if len(sys.argv) > 3 else "small"
tmp = os.path.join(job, "render", "_conf.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", render, "-vn", "-ac", "1", "-ar", "16000", tmp], check=True)
w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(a, language="pt", vad_filter=False, condition_on_previous_text=False)
asr = " ".join(s.text.strip() for s in segs)
w.close(); os.remove(tmp)
norm = lambda t: [re.sub(r"[^\wÀ-ÿ%]", "", x.lower()) for x in t.split() if re.sub(r"[^\wÀ-ÿ%]", "", x)]
leg = " ".join(re.sub(r"^\s*[\d.]+-\s*[\d.]+\s+p=[\d.]+\s+", "", l).strip() for l in open(os.path.join(job, "timeline", "legendas.txt"), encoding="utf8"))
A, B = norm(leg), norm(asr)
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
linhas = [f"modelo de conferência: {modelo}", f"similaridade: {sm.ratio():.3f}", "", "LEGENDA : " + " ".join(A), "2ª ASR  : " + " ".join(B), "", "DIVERGÊNCIAS (legenda -> 2ª ASR):"]
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != "equal":
        linhas.append(f"  {tag}: [{' '.join(A[i1:i2])}] -> [{' '.join(B[j1:j2])}]")
open(os.path.join(job, "render", "conferencia_legenda.txt"), "w", encoding="utf8").write("\n".join(linhas))
print("\n".join(linhas[:2] + linhas[6:]))
