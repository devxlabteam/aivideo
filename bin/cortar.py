#!/usr/bin/env python3
"""Compone cada corto a partir de uno o varios tramos del video largo.

Un corto puede juntar trozos que en el original estaban separados. Cada pieza se
extrae en crudo, se encadenan con una pausa corta entre ellas, y solo al final se
aplica el fundido de entrada y salida y la normalizacion. Hacerlo asi evita los
bajones de volumen que salen si cada pieza trae su propio fundido.

Lee cortos.json:

    [{"slug": "...", "titulo": "...",
      "piezas": [{"inicio": 13.76, "fin": 40.2}, ...]}]

Uso:  python3 cortar.py <carpeta-fuente>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ENTRADA = 0.12    # fundido de entrada, segundos
SALIDA = 0.30     # fundido de salida
PAUSA = 0.35      # respiro entre piezas encadenadas
LUFS = -16
PICO = -1.5


def crudo(origen, ini, fin, destino):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(round(fin - ini, 3)),
         "-i", str(origen), "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
         "-y", str(destino)], check=True)


def ambiente(origen, segundos, destino):
    """Hueco entre piezas con el ambiente real de la sala, no silencio digital.

    Un `anullsrc` mete ceros absolutos y en una grabacion con room tone eso se oye
    como una caida del audio. Se toma el medio segundo mas silencioso del propio
    original, que es ambiente puro, y se repite hasta cubrir el hueco.
    """
    ini = buscar_ambiente(origen)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", str(ini),
         "-t", str(segundos), "-i", str(origen),
         "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
         "-y", str(destino)], check=True)


def buscar_ambiente(origen, ventana=0.5):
    """Devuelve el segundo donde empieza el tramo mas silencioso del original."""
    global _AMBIENTE
    if _AMBIENTE.get(str(origen)) is None:
        import wave
        import numpy as np
        with wave.open(str(origen)) as w:
            sr = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
            x = x.astype(np.float32) / 32768
            if w.getnchannels() == 2:
                x = x.reshape(-1, 2).mean(axis=1)
        h = int(ventana * sr)
        k = len(x) // h
        rms = np.sqrt((x[:k * h].reshape(k, h) ** 2).mean(axis=1) + 1e-12)
        _AMBIENTE[str(origen)] = float(int(rms.argmin()) * ventana)
    return _AMBIENTE[str(origen)]


_AMBIENTE = {}


def duracion(p):
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout
    return float(salida.strip())


def nivel(p):
    salida = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(p), "-af", "volumedetect",
         "-f", "null", "/dev/null"], capture_output=True, text=True).stderr
    m = re.search(r"mean_volume: (-?[\d.]+) dB", salida)
    return float(m.group(1)) if m else None


def componer(origen, piezas, destino, tmp):
    partes = []
    for i, p in enumerate(piezas):
        trozo = tmp / f"p{i}.wav"
        crudo(origen, p["inicio"], p["fin"], trozo)
        partes.append(trozo)
        if i < len(piezas) - 1:
            hueco = tmp / f"s{i}.wav"
            ambiente(origen, PAUSA, hueco)
            partes.append(hueco)

    lista = tmp / "lista.txt"
    lista.write_text(
        "".join(f"file '{p.resolve()}'\n" for p in partes), encoding="utf-8")
    pegado = tmp / "pegado.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lista.resolve()), "-c", "copy", "-y",
                    str(pegado.resolve())], check=True)

    total = duracion(pegado)
    filtro = (f"afade=t=in:st=0:d={ENTRADA},"
              f"afade=t=out:st={round(total - SALIDA, 3)}:d={SALIDA},"
              f"loudnorm=I={LUFS}:TP={PICO}:LRA=11")
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(pegado), "-af", filtro,
                    "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
                    "-y", str(destino)], check=True)
    for p in tmp.glob("*.wav"):
        p.unlink()
    lista.unlink()
    return duracion(destino)


def main(carpeta):
    carpeta = Path(carpeta)
    cortos = json.loads((carpeta / "cortos.json").read_text(encoding="utf-8"))
    origen = carpeta / "original.wav"
    if not origen.exists():
        origen = carpeta / "audio16.wav"
    salida = carpeta / "clips"
    salida.mkdir(exist_ok=True)
    tmp = carpeta / ".tmp"
    tmp.mkdir(exist_ok=True)

    print(f"{'corto':26} {'piezas':>7} {'dur':>7} {'nivel':>9}")
    print("-" * 53)
    for c in cortos:
        destino = salida / f"{c['slug']}.wav"
        dur = componer(origen, c["piezas"], destino, tmp)
        c["audio"] = str(destino.relative_to(carpeta))
        c["duracion"] = round(dur, 2)
        print(f"{c['slug']:26} {len(c['piezas']):7} {dur:6.1f}s {nivel(destino):8.1f} dB")

    tmp.rmdir()
    (carpeta / "cortos.json").write_text(
        json.dumps(cortos, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
