# Folha de quadros de um trecho do bruto ORIGINAL (1 quadro a cada PASSO s, com o tempo REAL do bruto),
# para conferir quem está em cena / com o microfone / de quem o apresentador fala.
# uso (na pasta do evento): bash brutos/quadros.sh IMG_8635 64 88 [PASSO=1]  -> brutos/mapas/q_IMG_8635_64_88.jpg
cd "$(dirname "$0")"; n=$1; a=$2; b=$3; p=${4:-1}
B="$(python -c "import json;print(json.load(open('../evento.json',encoding='utf-8'))['brutos'])")"
f=$(ls "$B"/$n.* | head -1); mkdir -p mapas
tr=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$f")
hdr=""; [ "$tr" = "arib-std-b67" ] && hdr="zscale=min=bt2020nc:pin=bt2020:tin=bt709:rin=tv:m=bt709:p=bt709:t=bt709:r=tv,format=yuv420p,"
nq=$(python -c "print(int(($b-$a)/$p)+1)"); col=8; lin=$(( (nq + col - 1) / col ))
ffmpeg -v error -y -ss $a -t $(python -c "print($b-$a)") -i "$f" -vf "${hdr}fps=1/$p,scale=270:480,drawtext=text='%{eif\:t+$a\:d}s':fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6:x=4:y=4:fontfile=../fontes/fonte.ttf,tile=${col}x${lin}" -frames:v 1 "mapas/q_${n}_${a}_${b}.jpg"
echo "brutos/mapas/q_${n}_${a}_${b}.jpg"
