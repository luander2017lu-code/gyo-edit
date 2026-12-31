# Cria a pasta de trabalho de um evento novo, com os scripts da skill.
# uso: bash novo_evento.sh "<pasta dos brutos>" <slug>
#  -> processamento/estilos/cobertura-eventos/<slug>/ (montar.py, legendas.py, so_audio.py, revisar.sh, fontes/, brutos/, conferencia/, roteiros/, audio/, evento.json)
#  -> entrega: processamento/estilos/cobertura-eventos/<slug>/entrega/
# Nunca sobrescreve: se a pasta do evento já existe, para.
set -e
SKILL="$(cd "$(dirname "$0")" && pwd)"
acha_raiz(){ local d; for d in "$GYO_RAIZ" "$PWD" "$(cd "$(dirname "$0")" && pwd -P)"; do while [ -n "$d" ] && [ "$d" != "/" ] && [ "$d" != "." ]; do [ -f "$d/maestro/PROCESSO-VIDEO.md" ] && { echo "$d"; return; }; d="$(dirname "$d")"; done; done; }
RAIZ="$(acha_raiz)"; [ -n "$RAIZ" ] || { echo "abra a pasta do GYO EDIT e rode de novo (ou defina GYO_RAIZ)"; exit 1; }
command -v cygpath >/dev/null 2>&1 || cygpath(){ echo "$2"; }
BR="$(cd "$1" && (pwd -W 2>/dev/null || pwd))"; SLUG="$2"
[ -n "$SLUG" ] || { echo "uso: bash novo_evento.sh \"<pasta dos brutos>\" <slug>"; exit 1; }
L="$RAIZ/processamento/estilos/cobertura-eventos/$SLUG"
[ -e "$L" ] && { echo "já existe: $L (não sobrescrevo)"; exit 1; }
mkdir -p "$L/brutos" "$L/roteiros" "$L/fontes" "$L/render" "$L/audio" "$L/conferencia/whisper" "$L/entrega"
cp "$SKILL"/{montar.py,legendas.py,so_audio.py,revisar.sh,tempos_textos.py} "$L/"
cp "$SKILL"/brutos/*.py "$SKILL"/brutos/*.sh "$L/brutos/"
cp "$SKILL"/conferencia/*.py "$L/conferencia/"
cp "$SKILL"/fontes/* "$L/fontes/"; cp "$RAIZ/biblioteca/fontes/Poppins-Bold.ttf" "$L/fontes/fonte.ttf"
cp "$SKILL"/roteiros/gerar_modelo.py "$L/roteiros/"
EXP="$(cd "$L/entrega" && (pwd -W 2>/dev/null || pwd))"
printf '{\n "brutos": "%s",\n "exportacao": "%s"\n}\n' "$BR" "$EXP" > "$L/evento.json"
echo "evento criado: $L"; cat "$L/evento.json"
