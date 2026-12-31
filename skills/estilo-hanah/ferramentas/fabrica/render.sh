# uso: bash render.sh id id ...  (um por vez; grava v/<id>/imagem.mp4). No PC com placa de vídeo (VIDEOS_GYO_FFMPEG_GPU), usa --gpu.
cd "$(dirname "$0")"; G=""; [ -n "$VIDEOS_GYO_FFMPEG_GPU" ] && G="--gpu"
for i in "$@"; do s=$(date +%s); rm -f v/$i/imagem.mp4; (cd v/$i && hyperframes render $G --fps 30 -q delivery -o imagem.mp4 > render.log 2>&1); echo "$i $(( $(date +%s)-s ))s $(ls -la v/$i/imagem.mp4 2>/dev/null | awk '{print $5}')" >> render.log; done; echo FIM >> render.log
