# -*- coding: utf-8 -*-
"""Aviso falado no alto-falante quando um vídeo fica pronto. O entregar.py chama sozinho na entrega final.
  python maestro/ferramentas/avisar.py                    fala a frase configurada
  python maestro/ferramentas/avisar.py --frase "..."      fala outra frase (teste)
Só funciona se existir conhecimento/aviso.json (fica só neste computador): {"frase": "Pronto!", "volume": 100, "vezes": 3}
Usa a saída de som ativa na hora: tira do mudo, sobe o volume, fala e devolve o volume de antes."""
import argparse, json, os, shutil, subprocess, sys, tempfile, wave

RAIZ = os.path.abspath(os.environ.get("MAESTRO_RAIZ") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CONFIG = os.path.join(RAIZ, "conhecimento", "aviso.json")

PS = r'''
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
$v=$s.GetInstalledVoices() | Where-Object {$_.Enabled -and $_.VoiceInfo.Culture.Name -eq 'pt-BR'} | Select-Object -First 1
if($v){$s.SelectVoice($v.VoiceInfo.Name)}
$s.Volume=100; $s.Rate=-1
if($env:AVISO_ETAPA -eq 'gerar'){ $s.SetOutputToWaveFile($env:AVISO_WAV); $s.Speak($env:AVISO_FRASE); $s.Dispose(); exit 0 }
$s.Dispose()
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] public interface IVol{
 int a();int b();int c();int d(); int SetScalar(float v,ref Guid g); int e(); int GetScalar(out float v);
 int f();int g();int h();int i(); int SetMute([MarshalAs(UnmanagedType.Bool)] bool m,ref Guid g); int GetMute([MarshalAs(UnmanagedType.Bool)] out bool m);}
[Guid("D666063F-1587-4E43-81F1-B948E807363F"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] public interface IDev{ int Activate(ref Guid id,int ctx,IntPtr p,[MarshalAs(UnmanagedType.IUnknown)] out object o);}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] public interface IEnum{ int a(); int GetDefault(int flow,int role,out IDev d);}
[ComImport,Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] public class Enumerador{}
[Guid("C02216F6-8C67-4B5B-9D00-D008E73E0064"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] public interface IMed{ int Pico(out float v);}
public static class Som{ static Guid z=Guid.Empty;
 static IVol V(){ IDev d; Marshal.ThrowExceptionForHR(((IEnum)new Enumerador()).GetDefault(0,1,out d)); Guid g=typeof(IVol).GUID; object o; Marshal.ThrowExceptionForHR(d.Activate(ref g,23,IntPtr.Zero,out o)); return (IVol)o;}
 static IMed med; public static float Pico(){ if(med==null){ IDev d; Marshal.ThrowExceptionForHR(((IEnum)new Enumerador()).GetDefault(0,1,out d)); Guid g=typeof(IMed).GUID; object o; Marshal.ThrowExceptionForHR(d.Activate(ref g,23,IntPtr.Zero,out o)); med=(IMed)o;} float v; med.Pico(out v); return v;}
 public static float Ler(){float v; Marshal.ThrowExceptionForHR(V().GetScalar(out v)); return v;} public static void Por(float v){Marshal.ThrowExceptionForHR(V().SetScalar(v,ref z));}
 public static bool Mudo(){bool m; Marshal.ThrowExceptionForHR(V().GetMute(out m)); return m;} public static void PorMudo(bool m){V().SetMute(m,ref z);} }
"@
$antes=[Som]::Ler(); $mudo=[Som]::Mudo()
try{ [Som]::PorMudo($false); [Som]::Por([float]$env:AVISO_VOLUME/100); $p=New-Object System.Media.SoundPlayer $env:AVISO_WAV; $p.Load(); $p.Play(); $fim=(Get-Date).AddSeconds([double]$env:AVISO_SEG); $m=0; $n=0; while((Get-Date) -lt $fim){ $k=[Som]::Pico(); if($k -gt $m){$m=$k}; if($k -gt 0.05){$n++}; Start-Sleep -Milliseconds 50 }; "som medido na saida: $([math]::Round($m*100))% de pico, $([math]::Round($n*0.05,1)) s com som"; "volume na fala: $([math]::Round([Som]::Ler()*100))" }
finally{ [Som]::Por($antes); [Som]::PorMudo($mudo) }
"volume devolvido: $([math]::Round([Som]::Ler()*100)) mudo: $([Som]::Mudo())"
'''


def seg(wav):
    try:
        with wave.open(wav) as w: return w.getnframes() / w.getframerate() + .4
    except Exception: return 5


def falar(frase, volume=100, vezes=1):
    volume = max(10, min(100, int(volume)))
    if sys.platform == "darwin":
        antes = subprocess.run(["osascript", "-e", "output volume of (get volume settings)"], capture_output=True, text=True).stdout.strip()
        subprocess.run(["osascript", "-e", "set volume output volume %d without output muted" % volume])
        try:
            for _ in range(vezes):
                if subprocess.run(["say", "-v", "Luciana", frase]).returncode: subprocess.run(["say", frase])
        finally:
            if antes.isdigit(): subprocess.run(["osascript", "-e", "set volume output volume " + antes])
        return "falado"
    pasta = tempfile.mkdtemp(prefix="gyo-aviso-")
    try:
        bruto, alto, ps = (os.path.join(pasta, n) for n in ("a.wav", "b.wav", "a.ps1"))
        with open(ps, "w", encoding="utf-8-sig") as f: f.write(PS)
        def rodar(etapa, wav):
            amb = dict(os.environ, AVISO_ETAPA=etapa, AVISO_WAV=wav, AVISO_FRASE=frase, AVISO_VOLUME=str(volume), AVISO_SEG="%.2f" % seg(wav))
            return subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", ps], env=amb, capture_output=True, text=True, timeout=60)
        r = rodar("gerar", bruto)
        if r.returncode: raise RuntimeError(r.stderr[-300:])
        # sinal + fala repetida; ruído bem baixo no começo acorda a caixa de som antes da primeira palavra
        sinal = os.path.join(RAIZ, "biblioteca", "sfx", "uisfx-cc0", "soft", "success.mp3"); fmt = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono"
        if not os.path.exists(sinal): sinal = bruto
        f = ("[0]%s,volume=0.02,atrim=0:1.5[r];[1]%s,atrim=0:1.2,alimiter=limit=0.9:level=1,apad=pad_dur=0.25[s];"
             "[2]%s,highpass=f=120,acompressor=threshold=-24dB:ratio=6:attack=3:release=80:makeup=8,alimiter=limit=0.95:level=1,apad=pad_dur=0.7,asplit=%d%s;"
             "[r]%sconcat=n=%d:v=0:a=1" % (fmt, fmt, fmt, vezes, "".join("[v%d]" % n for n in range(vezes)), "[s]" + "".join("[v%d]" % n for n in range(vezes)), vezes + 2))
        c = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=1.5:r=48000", "-i", sinal, "-i", bruto, "-filter_complex", f, "-c:a", "pcm_s16le", alto]
        if not (shutil.which("ffmpeg") and subprocess.run(c).returncode == 0): alto = bruto
        r = rodar("tocar", alto)
        if r.returncode: raise RuntimeError(r.stderr[-300:])
        return " | ".join(r.stdout.split("\n")).strip(" |")
    finally: shutil.rmtree(pasta, ignore_errors=True)


def avisar():
    """Chamado pelo entregar.py. Nunca derruba a entrega."""
    try:
        if not os.path.exists(CONFIG): return
        with open(CONFIG, encoding="utf-8") as f: c = json.load(f)
        if c.get("ligado", True): print("AVISO FALADO:", falar(c["frase"], c.get("volume", 100), max(1, min(5, int(c.get("vezes", 3))))))
    except Exception as e: print("aviso falado não tocou:", str(e)[:200])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--frase"); p.add_argument("--volume", type=int, default=100); a = p.parse_args()
    print(falar(a.frase, a.volume, 2)) if a.frase else avisar()
