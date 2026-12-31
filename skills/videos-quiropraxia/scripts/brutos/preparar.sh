# Prepara os brutos do lote: proxy 12 qps (270x480), áudio 16 kHz mono, transcrição palavra a palavra (PT),
# mapa de falas + ações (martelo/estalo) e candidatos a ajuste. Roda uma vez por lote; pula o que já existe.
# uso: bash brutos/preparar.sh        (a pasta dos brutos vem do lote.json)
cd "$(dirname "$0")"; PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe
B=$($PY -I -c "import json; print(json.load(open('../lote.json',encoding='utf-8'))['brutos'])")
mkdir -p proxy audio/t mapas
nomes=""
for f in "$B"/*; do
  case "${f,,}" in *.mov|*.mp4|*.m4v) ;; *) continue;; esac
  n=$(basename "$f"); n="${n%.*}"; nomes="$nomes $n"
  [ -f proxy/$n.mp4 ] || ffmpeg -v error -y -threads 2 -i "$f" -vf "fps=12,scale=270:480" -c:v libx264 -preset veryfast -crf 26 -c:a aac -b:a 64k -ac 1 proxy/$n.mp4
  [ -f audio/$n.wav ] || ffmpeg -v error -y -i "$f" -vn -ac 1 -ar 16000 -c:a pcm_s16le audio/$n.wav
  [ -f audio/t/$n/transcript.json ] || hyperframes transcribe audio/$n.wav --language pt --json -d audio/t/$n > audio/t/$n.log 2>&1
  [ -f audio/t/$n/transcript.json ] && echo "$n pronto $(date +%T)" || echo "$n SEM TRANSCRIÇÃO (ver audio/t/$n.log)"
done
$PY -I mapa.py $nomes > /dev/null && echo "mapas/<bruto>.txt: falas + ações"
$PY -I ajustes.py $nomes > /dev/null && echo "mapas/ajustes_<bruto>.txt: candidatos a ajuste"
for n in $nomes; do $PY -I tiras.py $n; done
