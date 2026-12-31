# Cria o trabalho de um lote de brutos: copia as ferramentas, transcreve e faz a folha de cada vídeo. Nunca sobrescreve.
# uso: bash novo.sh "<pasta ou arquivo de vídeo>" <slug>     (rode em segundo plano: a transcrição demora)
set -e
F="$(cd "$(dirname "$0")" && pwd)"; 
acha_raiz(){ local d; for d in "$GYO_RAIZ" "$PWD" "$(cd "$(dirname "$0")" && pwd -P)"; do while [ -n "$d" ] && [ "$d" != "/" ] && [ "$d" != "." ]; do [ -f "$d/maestro/PROCESSO-VIDEO.md" ] && { echo "$d"; return; }; d="$(dirname "$d")"; done; done; }
RAIZ="$(acha_raiz)"; [ -n "$RAIZ" ] || { echo "abra a pasta do GYO EDIT e rode de novo (ou defina GYO_RAIZ)"; exit 1; }
command -v cygpath >/dev/null 2>&1 || cygpath(){ echo "$2"; }
P="$RAIZ/processamento/estilos/formatos/$2"; [ -n "$2" ] || { echo 'uso: bash novo.sh "<pasta ou arquivo>" <slug>'; exit 1; }
[ -e "$P/projeto.py" ] && { echo "já existe: $P"; exit 1; }
mkdir -p "$P"/brutos/audio "$P/entrega"; cp -r "$F"/{fab.py,foto.sh,render.sh,junta.py,quem_fala.py,fimfala.py,sfx,fontes} "$P/"; mkdir -p "$P/musica"; cp "$RAIZ"/biblioteca/musica/mixkit/*.mp3 "$P/musica/" || echo "sem músicas: rode node instalador/gyo.mjs atualizar"; cp -r "$RAIZ/biblioteca/sfx" "$P/sfx-biblioteca"; cp "$F/whisper_pt.py" "$P/brutos/"
PY=~/ferramentas-video/rea-video/.venv/Scripts/python.exe; W=~/ferramentas-video/whisper/Scripts/python.exe; export PYTHONUTF8=1 HF_HUB_DISABLE_SYMLINKS_WARNING=1
{ echo '# -*- coding: utf-8 -*-'; echo "SAIDA = r\"$(cygpath -m "$P/entrega")\""; echo 'BRUTOS = {   # cor = filtro leve do ffmpeg ("" = cor do bruto); fix = {início da palavra no bruto: "texto certo"} ("" junta na palavra anterior)'; } > "$P/projeto.py"
cd "$P"; if [ -d "$1" ]; then L="$(find "$1" -maxdepth 1 -type f | sort)"; else L="$1"; fi
echo "$L" | while IFS= read -r f; do case "$(printf %s "$f" | tr A-Z a-z)" in *.mov|*.mp4|*.m4v|*.mkv) ;; *) continue;; esac
  n="$(basename "$f")"; n="${n%.*}"; n="$(printf '%s' "$n" | tr -c 'A-Za-z0-9_
' '_')"; echo "  \"$n\": dict(arq=r\"$(cygpath -m "$f")\", cor=\"\", fix={})," >> projeto.py
  AU=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$f" | grep -m1 '[0-9]'); [ -z "$AU" ] || ffmpeg -nostdin -v error -y -i "$f" -map 0:a:0 -ac 1 -ar 16000 "brutos/audio/$n.wav"; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" | tr -d '
')
  ffmpeg -nostdin -v error -y -skip_frame nokey -i "$f" -map 0:v:0 -vf "fps=48/$d,scale=250:-2,drawtext=text='%{pts\:hms}':fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.7:x=4:y=4:fontfile=fontes/Poppins-Bold.ttf,tile=10x5" -frames:v 1 "brutos/$n.jpg"
  if [ -n "$AU" ]; then (cd brutos; [ -f "$n.json" ] || $W whisper_pt.py large-v3-turbo . "$n" < /dev/null 2>&1 | grep -vi warn > /dev/null || true); $PY quem_fala.py "brutos/audio/$n.wav" "brutos/$n.json" < /dev/null > "brutos/$n.falas.txt" || true; fi
  ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,color_transfer:stream_side_data=rotation:format=duration -of default=nw=1 "$f" > "brutos/$n.info.txt"; echo "$n pronto$([ -n "$AU" ] || echo ' (sem áudio)')"
done
echo '}' >> projeto.py; printf '# -*- coding: utf-8 -*-
# um dicionário por vídeo (campos e exemplos: skill formatos, MONTAGEM.md e exemplos/)
VIDEOS = []
' > videos.py; echo "criado: $P"
