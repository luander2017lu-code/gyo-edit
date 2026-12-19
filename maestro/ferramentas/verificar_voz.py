#!/usr/bin/env python3
"""Aponta cortes em que entra a voz de quem grava/dita (grave) em vez da voz da pessoa filmada (aguda).
Uso: <python com numpy> maestro/ferramentas/verificar_voz.py <job-dir> [--aguda]   # --aguda: a pessoa filmada tem voz aguda (>180 Hz)
Lê timeline/edl.csv e analise/audio16k.wav. Para cada trecho: fração de quadros vozeados na faixa aguda x grave,
e o mesmo nos primeiros/últimos 0,4 s (onde vazam "gravando", "corta", "né?"). Saída: timeline/alertas_voz.txt"""
import csv, os, sys, wave
import numpy as np

job = sys.argv[1]
sr = 16000
w = wave.open(os.path.join(job, "analise", "audio16k.wav"))
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def pitch_frames(x):
    n = int(0.04 * sr); h = int(0.02 * sr); alta = baixa = tot = 0
    for k in range(0, len(x) - n, h):
        f = x[k:k + n] - x[k:k + n].mean(); tot += 1
        if np.sqrt(np.mean(f ** 2)) < 0.012:
            continue
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        pa = int(sr / 400) + int(np.argmax(ac[int(sr / 400):int(sr / 180)]))      # 180-400 Hz
        pb = int(sr / 170) + int(np.argmax(ac[int(sr / 170):int(sr / 70)]))       # 70-170 Hz
        if ac[pa] > 0.5 and ac[pa] >= ac[pb] - 0.05:
            alta += 1
        elif ac[pb] > 0.55:
            baixa += 1
    return alta, baixa, tot


alertas = []
for r in csv.DictReader(open(os.path.join(job, "timeline", "edl.csv"), encoding="utf8")):
    ini, fim = float(r["entrada"]), float(r["saida"])
    x = a[int(ini * sr):int(fim * sr)]
    al, ba, tot = pitch_frames(x)
    ini_al, ini_ba, _ = pitch_frames(a[int(ini * sr):int((ini + 0.45) * sr)])
    fim_al, fim_ba, _ = pitch_frames(a[int((fim - 0.45) * sr):int(fim * sr)])
    linha = f"#{r['ordem']} {ini:.2f}-{fim:.2f}: aguda={al} grave={ba} | início aguda={ini_al} grave={ini_ba} | fim aguda={fim_al} grave={fim_ba}"
    if ba > al * 0.5 and ba >= 6:
        alertas.append("TRECHO PODE SER DE QUEM GRAVA: " + linha)
    elif ini_ba >= 3 and ini_ba > ini_al:
        alertas.append("INÍCIO COM VOZ GRAVE (vazamento de quem grava?): " + linha)
    elif fim_ba >= 3 and fim_ba > fim_al:
        alertas.append("FIM COM VOZ GRAVE (vazamento de quem grava?): " + linha)
open(os.path.join(job, "timeline", "alertas_voz.txt"), "w", encoding="utf8").write("\n".join(alertas) + "\n")
print("\n".join(alertas) if alertas else "voz ok: nenhum corte com voz grave suspeita")
