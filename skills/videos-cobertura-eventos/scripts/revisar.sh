# Revisão de um vídeo renderizado: folha 1 quadro/s, quadros no meio de cada legenda e volume/pico.
# uso (na pasta do evento): bash revisar.sh <nome>   -> render/<nome>/folha_1s.jpg e render/<nome>/folha_textos.jpg
cd "$(dirname "$0")"; N=$1; R=render/$N
EXP="$(python -c "import json;print(json.load(open('evento.json',encoding='utf-8'))['exportacao'])")"
F="$EXP/$N.mp4"; [ -f "$F" ] || { echo "não achei $F"; exit 1; }
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F"); lin=$(python -c "import math;print(math.ceil($d/11))")
ffmpeg -v error -y -i "$F" -vf "fps=1,scale=180:320,drawtext=text='%{pts\:hms}':fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6:x=3:y=3:fontfile=fontes/fonte.ttf,tile=11x$lin" -frames:v 1 $R/folha_1s.jpg
rm -f $R/q_*.png; i=0
for t in $(python -I tempos_textos.py $R/linha_do_tempo.txt); do
  ffmpeg -v error -y -ss $t -i "$F" -frames:v 1 -vf scale=360:640 $R/q_$i.png; i=$((i+1)); done
[ $i -gt 0 ] && ffmpeg -v error -y -i $R/q_%d.png -vf tile=${i}x1 -frames:v 1 $R/folha_textos.jpg
ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
echo "$R/folha_1s.jpg  $R/folha_textos.jpg"
