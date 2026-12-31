# uso: bash render_lote.sh NOME1 NOME2 ...   (nomes = roteiros/NOME.json)  -> OK/ERRO por vídeo + pico real
cd "$(dirname "$0")"
PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe
EXP=$($PY -I -c "import sys; sys.path.insert(0,'.'); import montar; print(montar.EXPORT)")
mkdir -p render
for f in "$@"; do
  s=$(date +%s)
  if $PY -I montar.py roteiros/$f.json > render/log_$f.txt 2>&1; then
    echo "OK $f $(( $(date +%s)-s ))s $(date +%T)"
    bash pico.sh "$EXP/$f.mp4"
  else
    echo "ERRO $f $(date +%T) (ver render/log_$f.txt)"
  fi
done
echo FIM
