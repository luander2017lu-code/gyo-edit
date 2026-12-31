# Cria a pasta de trabalho de um lote novo de vídeos de quiropraxia, com os scripts da skill.
# uso: bash novo_lote.sh "<pasta dos brutos>" <slug>
#  -> processamento/estilos/quiropraxia/<slug>/  (montar.py, scripts, fontes, brutos/, roteiros/, lote.json)
#  -> saída: processamento/estilos/quiropraxia/<slug>/entrega/
# Nunca sobrescreve: se a pasta do lote já existe, para.
set -e
SKILL="$(cd "$(dirname "$0")" && pwd)"
acha_raiz(){ local d; for d in "$GYO_RAIZ" "$PWD" "$(cd "$(dirname "$0")" && pwd -P)"; do while [ -n "$d" ] && [ "$d" != "/" ] && [ "$d" != "." ]; do [ -f "$d/maestro/PROCESSO-VIDEO.md" ] && { echo "$d"; return; }; d="$(dirname "$d")"; done; done; }
RAIZ="$(acha_raiz)"; [ -n "$RAIZ" ] || { echo "abra a pasta do GYO EDIT e rode de novo (ou defina GYO_RAIZ)"; exit 1; }
command -v cygpath >/dev/null 2>&1 || cygpath(){ echo "$2"; }
BR="$(cd "$1" && (pwd -W 2>/dev/null || pwd))"; SLUG="$2"
[ -n "$SLUG" ] || { echo "uso: bash novo_lote.sh \"<pasta dos brutos>\" <slug>"; exit 1; }
L="$RAIZ/processamento/estilos/quiropraxia/$SLUG"
[ -e "$L" ] && { echo "já existe: $L (não sobrescrevo)"; exit 1; }
mkdir -p "$L/brutos" "$L/roteiros" "$L/fontes" "$L/render" "$L/entrega"
cp "$SKILL"/{montar.py,emendas.py,render_lote.sh,pico.sh,revisar.sh,folha.sh} "$L/"
cp "$SKILL"/brutos/* "$L/brutos/"
cp "$SKILL"/fontes/* "$L/fontes/"; cp "$RAIZ/biblioteca/fontes/Poppins-Bold.ttf" "$L/fontes/fonte.ttf"
cp "$SKILL"/roteiros/gerar_roteiros.py "$L/roteiros/"
EXP="$(cd "$L/entrega" && (pwd -W 2>/dev/null || pwd))"
printf '{\n "brutos": "%s",\n "exportacao": "%s"\n}\n' "$BR" "$EXP" > "$L/lote.json"
echo "lote criado: $L"; cat "$L/lote.json"
