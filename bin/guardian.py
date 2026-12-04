#!/usr/bin/env python3
"""Guardian de tiempos: nunca se corta donde lo dice la transcripcion.

Las marcas de palabra de Whisper se desvian hasta tres segundos en habla continua.
Cortar por ellas parte palabras o deja frases incompletas. Este modulo mide el
audio de verdad y mueve cada corte al silencio real mas cercano.

Uso como libreria:

    from guardian import Guardian
    g = Guardian("audio.wav")
    ini = g.entrar(13.8)     # borde de entrada: justo despues de un silencio
    fin = g.salir(46.2)      # borde de salida: justo cuando empieza el siguiente

Uso desde la terminal:

    python3 guardian.py audio.wav 13.8 46.2
"""
import re
import subprocess
import sys
import wave

import numpy as np

TOLERANCIA = 3.0   # segundos: mas lejos que esto, el silencio no es el nuestro
MARGEN = 0.05      # respiro que se deja dentro del silencio


class SinSilencio(Exception):
    """No hay ningun silencio real cerca del punto pedido."""


class Guardian:
    PAUSAS_MINIMAS = 3.0   # pausas por minuto por debajo de las cuales el umbral es sordo

    def __init__(self, audio, umbral=None, minimo=0.35):
        self.audio = audio
        self.duracion = 0.0
        self.umbral = umbral if umbral is not None else self._umbral_relativo(minimo)
        self.huecos = self._detectar(minimo)
        if not self.huecos:
            raise SinSilencio(f"{audio}: no se detecto ningun silencio")

    def _suelo(self, ventana=0.05):
        """Suelo de ruido: percentil 10 de la energia por ventana, en dB."""
        with wave.open(self.audio) as w:
            sr = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
            x = x.astype(np.float32) / 32768
            if w.getnchannels() == 2:
                x = x.reshape(-1, 2).mean(axis=1)
        h = int(ventana * sr)
        k = len(x) // h
        rms = np.sqrt((x[:k * h].reshape(k, h) ** 2).mean(axis=1) + 1e-12)
        self.duracion = len(x) / sr
        return float(np.percentile(20 * np.log10(rms), 10))

    def _umbral_relativo(self, minimo=0.35):
        """Parte del suelo de ruido y sube hasta que la densidad de pausas sea creible.

        Un umbral fijo da falsos positivos dentro del habla; la media del audio no
        sirve como ancla porque depende del rango dinamico. El suelo mas 17 dB
        reproduce los umbrales que funcionaron en habla real grabada, pero se queda
        corto con voz sintetica, que tiene el suelo digitalmente limpio. De ahi la
        busqueda: se sube de tres en tres hasta ver al menos PAUSAS_MINIMAS por minuto.
        """
        base = round(self._suelo())
        for salto in range(0, 40, 3):
            umbral = base + 17 + salto
            if umbral > -12:
                break
            n = len(self._detectar(minimo, umbral))
            if n / max(self.duracion / 60, 0.1) >= self.PAUSAS_MINIMAS:
                return umbral
        return base + 17

    def _detectar(self, minimo, umbral=None):
        umbral = self.umbral if umbral is None else umbral
        salida = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", self.audio, "-af",
             f"silencedetect=noise={umbral}dB:d={minimo}", "-f", "null", "/dev/null"],
            capture_output=True, text=True).stderr
        ini = [float(v) for v in re.findall(r"silence_start: (-?[\d.]+)", salida)]
        fin = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", salida)]
        return list(zip(ini, fin))

    def _acercar(self, segundo, extremo, tolerancia):
        """extremo='fin' entra tras el silencio; extremo='ini' sale al empezarlo."""
        mejor, dist = None, float("inf")
        for a, b in self.huecos:
            punto = b if extremo == "fin" else a
            if abs(punto - segundo) < dist:
                mejor, dist = punto, abs(punto - segundo)
        if dist > tolerancia:
            raise SinSilencio(
                f"sin silencio a menos de {tolerancia}s de {segundo:.2f}s "
                f"(el mas cercano esta a {dist:.2f}s)")
        return mejor, dist

    def entrar(self, segundo, tolerancia=TOLERANCIA):
        """Borde de entrada: dentro del silencio, poco antes de que arranque la voz."""
        punto, _ = self._acercar(segundo, "fin", tolerancia)
        return round(max(0.0, punto - MARGEN), 2)

    def salir(self, segundo, tolerancia=TOLERANCIA):
        """Borde de salida: dentro del silencio, poco despues de que calle la voz."""
        punto, _ = self._acercar(segundo, "ini", tolerancia)
        return round(punto + MARGEN, 2)

    def ajuste(self, segundo, extremo, tolerancia=TOLERANCIA):
        """Cuanto se movio el corte. Sirve para avisar cuando la desviacion es grande."""
        _, dist = self._acercar(segundo, "fin" if extremo == "entrar" else "ini", tolerancia)
        return round(dist, 2)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    audio, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    g = Guardian(audio)
    ini, fin = g.entrar(a), g.salir(b)
    print(f"umbral      {g.umbral} dB · {len(g.huecos)} silencios")
    print(f"pedido      {a:.2f} -> {b:.2f}  ({b-a:.1f}s)")
    print(f"corregido   {ini:.2f} -> {fin:.2f}  ({fin-ini:.1f}s)")
    print(f"ajuste      {g.ajuste(a,'entrar'):.2f}s al entrar · {g.ajuste(b,'salir'):.2f}s al salir")
