#!/usr/bin/env python3
"""Saca los tiempos de escena y los grupos de subtitulo de un transcript.json.

    python3 beats.py transcript.json                 frases completas
    python3 beats.py transcript.json --offset 6.85   resta el inicio del clip
    python3 beats.py transcript.json --groups        grupos de subtitulo
    python3 beats.py transcript.json --word tendones busca una palabra

El transcript.json de HyperFrames es una lista de {text, start, end} por palabra.
"""
import argparse
import json
import sys

FIN_FRASE = (".", "?", "!")


def cargar(ruta, offset):
    with open(ruta, encoding="utf-8") as f:
        palabras = json.load(f)
    for p in palabras:
        p["start"] = round(p["start"] - offset, 2)
        p["end"] = round(p["end"] - offset, 2)
    return [p for p in palabras if p["end"] >= 0]


def frases(palabras, pausa_min=0.30):
    """Corta en fin de frase o en una pausa larga. Los limites de escena viven aqui."""
    salida, actual = [], []
    for i, p in enumerate(palabras):
        actual.append(p)
        ultima = i + 1 == len(palabras)
        pausa = not ultima and palabras[i + 1]["start"] - p["end"] >= pausa_min
        if p["text"].rstrip().endswith(FIN_FRASE) or pausa or ultima:
            salida.append({
                "text": " ".join(w["text"] for w in actual),
                "start": actual[0]["start"],
                "end": actual[-1]["end"],
            })
            actual = []
    return salida


def grupos(palabras, maximo=5, pausa_min=0.15):
    """Bloques de subtitulo de 3 a 5 palabras, sin huecos entre uno y el siguiente."""
    salida, actual = [], []
    for i, p in enumerate(palabras):
        actual.append(p)
        ultima = i + 1 == len(palabras)
        pausa = not ultima and palabras[i + 1]["start"] - p["end"] >= pausa_min
        if p["text"].rstrip().endswith(FIN_FRASE) or pausa or len(actual) >= maximo or ultima:
            salida.append({
                "text": " ".join(w["text"] for w in actual),
                "start": actual[0]["start"],
                "end": actual[-1]["end"],
            })
            actual = []
    for a, b in zip(salida, salida[1:]):
        a["end"] = min(b["start"], a["end"] + 0.25)
    return salida


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("--offset", type=float, default=0.0,
                    help="segundo del original donde arranca el clip")
    ap.add_argument("--groups", action="store_true", help="grupos de subtitulo")
    ap.add_argument("--word", help="localiza una palabra concreta")
    ap.add_argument("--json", action="store_true", help="volcado JSON, listo para pegar")
    args = ap.parse_args()

    palabras = cargar(args.transcript, args.offset)

    if args.word:
        aguja = args.word.lower()
        for p in palabras:
            if aguja in p["text"].lower().strip(".,;:¿?¡!"):
                print(f'{p["start"]:7.2f}  {p["text"]}')
        return

    bloques = grupos(palabras) if args.groups else frases(palabras)

    if args.json:
        json.dump(bloques, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return

    print(f"{len(palabras)} palabras · {len(bloques)} bloques\n")
    for b in bloques:
        print(f'{b["start"]:7.2f} -> {b["end"]:7.2f}  ({b["end"] - b["start"]:5.2f}s)  {b["text"]}')


if __name__ == "__main__":
    main()
