# uso: bash foto.sh <id> t1,t2,... [largura] -> v/<id>/folha.jpg
cd "$(dirname "$0")/v/$1"; rm -rf snap; hyperframes check --json > check.json 2>/dev/null; python -I -c "
import json;t=open('check.json',encoding='utf-8').read();d=json.loads(t[t.index('{'):])
def w(x):
    if isinstance(x,dict):
        if x.get('severity')=='error': print('ERRO',x.get('code'),str(x.get('message'))[:200],x.get('selector') or '')
        for v in x.values(): w(v)
    elif isinstance(x,list):
        for v in x: w(v)
w(d);print('$1 ok' if d['ok'] else '$1 FALHOU')"
hyperframes snapshot --at "$2" --no-end -o snap > snap.log 2>&1 || tail -3 snap.log; cd snap; ls frame*.png | python -c "
import sys,re
L=[l.strip() for l in sys.stdin]; L.sort(key=lambda n:int(re.findall(r'frame-(\d+)',n)[0])); print('\n'.join(\"file '%s'\"%l for l in L))" > l.txt; ffmpeg -v error -y -f concat -safe 0 -i l.txt -vf "scale=${3:-250}:-2,tile=$(wc -l < l.txt)x1" -frames:v 1 ../folha.jpg
