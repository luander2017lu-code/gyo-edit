# Prepara os brutos de um evento (rode em segundo plano; pula o que já existe):
#  1. quadros-chave (~1/s) de cada bruto em 270x480 -> chave/   (decodificar 4K HEVC inteiro é lento demais neste PC)
#  2. áudio 16 kHz mono -> audio/
#  3. transcrição Parakeet (hyperframes, PT) -> audio/t/<bruto>/transcript.json
#  4. folhas: mapas/mosaico_N.jpg (5 quadros por bruto) e conferencia/todas_frases.txt (falas com tempo)
#  5. 2º transcritor: Whisper large-v3-turbo nos brutos com fala -> ../conferencia/whisper/<bruto>.json/.txt
# uso: bash brutos/preparar.sh   (na pasta do evento)
cd "$(dirname "$0")"
B="$(python -c "import json;print(json.load(open('../evento.json',encoding='utf-8'))['brutos'])")"
PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe; WPY=~/ferramentas-video/whisper/Scripts/python.exe
export PYTHONUTF8=1
mkdir -p chave audio/t mapas ../conferencia/whisper
for f in "$B"/*.*; do
  [ -f "$f" ] || continue
  n=$(basename "$f"); n="${n%.*}"
  case "$n" in *" ("*) echo "pulei $n (cópia com ' (1)' no nome; o original fica nos brutos_extra)"; continue;; esac
  case "$(ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$f" | tr '\n' ' ')" in *video*) ;; *) continue;; esac
  tr=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$f")
  if [ "$tr" = "arib-std-b67" ]; then vf="zscale=min=bt2020nc:pin=bt2020:tin=bt709:rin=tv:m=bt709:p=bt709:t=bt709:r=tv,format=yuv420p,scale=270:480"; else vf="scale=270:480"; fi
  [ -f chave/$n.mp4 ] || ffmpeg -v error -y -skip_frame nokey -i "$f" -vf "$vf" -fps_mode vfr -c:v libx264 -preset veryfast -crf 24 -an chave/$n.mp4
  [ -f audio/$n.wav ] || ffmpeg -v error -y -i "$f" -vn -ac 1 -ar 16000 -c:a pcm_s16le audio/$n.wav
  echo "$n ok $(date +%T)"
done
for f in audio/*.wav; do n=$(basename "$f" .wav)
  [ -f audio/t/$n/transcript.json ] || hyperframes transcribe audio/$n.wav --language pt --json -d audio/t/$n > audio/t/$n.log 2>&1
  echo "$n transcrito $(date +%T)"
done
$PY -I mosaico.py
for n in $(ls audio/*.wav | xargs -n1 basename | sed 's/\.wav$//'); do echo "=== $n"; python -I frases.py $n 0.8; done > ../conferencia/todas_frases.txt
# Whisper só nos brutos em que o Parakeet ouviu fala (>= 3 palavras) e que ainda não foram feitos
COM=$(for n in $(ls audio/*.wav | xargs -n1 basename | sed 's/\.wav$//'); do
  [ -f ../conferencia/whisper/$n.json ] && continue
  python -c "import json,glob,sys;p=glob.glob('audio/t/$n/*.json');sys.exit(0 if p and len(json.load(open(p[0],encoding='utf-8')))>=3 else 1)" && echo $n; done)
[ -n "$COM" ] && HF_HUB_DISABLE_SYMLINKS_WARNING=1 $WPY whisper_pt.py large-v3-turbo ../conferencia/whisper $COM 2>&1 | grep -v -i warn > ../conferencia/whisper/log.txt
echo FIM
