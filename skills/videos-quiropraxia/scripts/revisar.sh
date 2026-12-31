# revisar.sh NOME -> folha com quadros 1,6 s depois do início de cada texto + medição de volume
cd "$(dirname "$0")"; PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe
EXP=$($PY -I -c "import sys; sys.path.insert(0,'.'); import montar; print(montar.EXPORT)")
n=$1; F="$EXP/$n.mp4"; d=render/$n/rev; rm -rf $d; mkdir -p $d
i=0
grep '^texto' render/$n/linha_do_tempo.txt | while read _ tipo t rest; do
  a=${t%-*}; b=${t#*-}
  tt=$($PY -I -c "print(min(float('$a')+1.8, float('$b')-0.3))")
  ffmpeg -v error -y -ss $tt -i "$F" -frames:v 1 -vf "scale=270:480,drawtext=text='$tipo $tt':fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6:x=3:y=3:fontfile=fontes/fonte.ttf" $d/$(printf %02d $i).png
  i=$((i+1))
done
ffmpeg -v error -y -i $d/%02d.png -vf tile=9x1 -frames:v 1 render/$n/revisao.jpg
ffmpeg -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' | tr '\n' ' '; echo
