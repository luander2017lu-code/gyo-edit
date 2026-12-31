# uso: bash folha.sh NOME [NOME...]  -> render/NOME/folha.jpg (1 quadro a cada 2 s, com tempo) para revisar o vídeo exportado
cd "$(dirname "$0")"; PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe
EXP=$($PY -I -c "import sys; sys.path.insert(0,'.'); import montar; print(montar.EXPORT)")
for n in "$@"; do mkdir -p render/$n
  ffmpeg -v error -y -i "$EXP/$n.mp4" -vf "fps=1/2,scale=135:240,drawtext=text='%{pts\:hms}':fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6:x=2:y=2:fontfile=fontes/fonte.ttf,tile=13x6" -frames:v 1 render/$n/folha.jpg && echo "render/$n/folha.jpg"
done
