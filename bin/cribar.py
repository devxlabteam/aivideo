#!/usr/bin/env python3
"""Decide si un video sirve para cortos antes de transcribirlo entero.

Baja el audio, muestrea unos minutos del centro y mide dos cosas:

- **Pausas**: si el audio se deja cortar. Pocas pausas, sin costuras donde cortar.
- **Deicticos**: aqui, este, aca, esto. Si el habla apunta constantemente a la
  pantalla, ningun tramo se entiende suelto por muy bien que se corte.

La segunda manda. Un tutorial de programacion en vivo tiene pausas magnificas
porque se para a teclear, y no sirve para nada.

    python3 cribar.py <url> [<url> ...]
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DEIX = re.compile(
    r'\b(aqu[ií]|ac[áa]|[ée]ste|[ée]sta|[ée]stos|[ée]stas|esto|eso|ah[ií]|all[áa])\b')
LIMITE_DEIX = 8.0      # por encima de esto, descartar para cortos
MUESTRA = 100          # segundos que se transcriben del centro


def ficha(url):
    salida = subprocess.run(
        ["yt-dlp", "--no-warnings", "--print", "%(title)s|%(duration)s|%(id)s", url],
        capture_output=True, text=True).stdout.strip().split("|")
    return {"titulo": salida[0], "duracion": float(salida[1]), "id": salida[2]}


def bajar(url, destino):
    subprocess.run(
        ["yt-dlp", "--no-warnings", "-q", "-f", "bestaudio", "-x",
         "--audio-format", "wav", "-o", str(destino / "a.%(ext)s"), url], check=True)
    bruto = destino / "a.wav"
    limpio = destino / "audio16.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(bruto), "-ac", "1",
                    "-ar", "16000", "-c:a", "pcm_s16le", "-y", str(limpio)], check=True)
    bruto.unlink()
    return limpio


def pausas(audio, total):
    salida = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(audio), "-af",
         "silencedetect=noise=-40dB:d=0.6", "-f", "null", "/dev/null"],
        capture_output=True, text=True).stderr
    dur = [float(d) for d in re.findall(r"silence_duration: ([\d.]+)", salida)]
    return len(dur), sum(dur) / total * 100 if total else 0


def deicticos(audio, total, carpeta):
    """Transcribe solo un tramo del centro: con cien segundos basta para medir."""
    ini = max(0.0, total / 2 - MUESTRA / 2)
    trozo = carpeta / "muestra.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(MUESTRA),
                    "-i", str(audio), "-c", "copy", "-y", str(trozo)], check=True)
    subprocess.run(["npx", "--yes", "hyperframes@0.8.34", "transcribe", str(trozo.name),
                    "--engine", "whisper", "--model", "small", "--language", "es"],
                   cwd=carpeta, capture_output=True, text=True)
    t = carpeta / "transcript.json"
    if not t.exists():
        return None, 0
    w = json.loads(t.read_text(encoding="utf-8"))
    if not w:
        return None, 0
    txt = " ".join(x["text"] for x in w).lower()
    return len(DEIX.findall(txt)) / len(w) * 100, len(w)


def main(urls):
    print(f"{'video':46} {'dur':>6} {'pausas':>8} {'muerto':>7} {'deixis':>7}  veredicto")
    print("-" * 96)
    for url in urls:
        f = ficha(url)
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            audio = bajar(url, carpeta)
            n, muerto = pausas(audio, f["duracion"])
            dx, _ = deicticos(audio, f["duracion"], carpeta)
        cada = f["duracion"] / n if n else 999
        if dx is None:
            v = "sin medir"
        elif dx > LIMITE_DEIX:
            v = "DESCARTAR · habla a la pantalla"
        elif cada > 20:
            v = "dificil · va de corrido"
        else:
            v = "SIRVE"
        print(f"{f['titulo'][:46]:46} {f['duracion']/60:5.1f}m "
              f"{n:5} ({cada:2.0f}s) {muerto:6.0f}% {dx:6.1f}%  {v}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
