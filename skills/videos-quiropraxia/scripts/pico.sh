# Confere o pico real (dBTP) de um vídeo exportado e, se passar de -1,5, refaz só o áudio
# (limitador 0.70 a 192 kHz, depois AAC 192k); o vídeo é copiado sem recompressão.
# uso: bash pico.sh entrega/NN-nome.mp4 ...   (04/12/2026)
for f in "$@"; do
  tp=$(ffmpeg -hide_banner -nostats -i "$f" -vn -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep "Peak:" | awk '{print $2}')
  if awk "BEGIN{exit !($tp > -1.5)}"; then
    tmp="${f%.mp4}.tp.mp4"
    ffmpeg -y -v error -i "$f" -map 0:v -map 0:a -c:v copy -af "aresample=192000,alimiter=limit=0.70:attack=1:release=60:level=0,aresample=48000" -c:a aac -b:a 192k -movflags +faststart "$tmp" && mv "$tmp" "$f"
    tp2=$(ffmpeg -hide_banner -nostats -i "$f" -vn -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep "Peak:" | awk '{print $2}')
    echo "PICO $(basename "$f") $tp -> $tp2 dBTP"
  else
    echo "PICO $(basename "$f") $tp dBTP ok"
  fi
done
