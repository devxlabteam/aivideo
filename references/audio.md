# Audio

## Extraer de un video

```bash
ffmpeg -v error -i entrada.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le -y assets/audio/completo.wav
```

Mono a 16 kHz es lo que quiere Whisper. Para la pista que va en el video se usa el clip final a 48 kHz.

## Cortar el tramo

Cortar **antes** de transcribir, para que las marcas nazcan en el mismo cero que la composición.

```bash
ffmpeg -v error -ss 6.85 -t 39.50 -i completo.wav \
  -af "afade=t=in:st=0:d=0.15,afade=t=out:st=39.15:d=0.35,loudnorm=I=-16:TP=-1.5:LRA=11" \
  -ac 1 -ar 48000 -c:a pcm_s16le -y clip.wav
```

Tres cosas pasan ahí:

- `-ss` y `-t` recortan. Elegir los puntos en un silencio entre frases, no a mitad de palabra.
- Los dos `afade` evitan el chasquido del corte seco. La salida empieza 0.35 s antes del final.
- `loudnorm` a -16 LUFS con pico a -1.5 dB es el nivel que piden las plataformas sociales. **Ojo: ese número es el del WAV, no el del MP4** — ver la sección siguiente.

Comprobar el resultado:

```bash
ffmpeg -hide_banner -i clip.wav -af volumedetect -f null /dev/null 2>&1 | grep -i volume
```

## La sonoridad de entrega

Medido el 16 sep 2026 sobre `mision-amazon-cine`.

`loudnorm` deja el WAV donde se le pide, pero **el MP4 sale unos 3 LU más alto**.
HyperFrames duplica el canal mono en los dos canales del estéreo, y EBU R128 suma la
energía de ambos.

**No son 3 LU exactos**, aunque eso decía aquí antes. En `mision-apple-cine` la mezcla
a −16.6 salió a −14.4, no a −13.6: midiendo canal a canal, cada uno daba −17.4, o sea
que la etapa de audio también bajó 0.8 dB el nivel por canal. Por qué baja no está
averiguado; el pico real solo se movió de −1.5 a −1.7 dBFS, que no lo explica. Con voz
sintética (`ley-del-uso`) la suma dio los +3 clavados y con voz grabada dio +2.2, así
que el margen depende del material. **Por eso la cifra que vale es la del MP4.**

| | Integrated |
|---|---|
| `voice-mix.wav`, mono | -15.8 LUFS |
| el mismo con `-ac 2` | -15.8 LUFS |
| el mismo con `pan=stereo\|c0=c0\|c1=c0` | -12.8 LUFS |
| audio extraído del render | -12.8 LUFS |

Dos trampas ahí dentro:

- **`volumedetect` no lo ve.** El RMS por canal no cambia: -15.7 dB en el WAV y -15.7 dB
  en el render. Solo lo ve `ebur128`, porque es el único que suma canales.
- **`-ac 2` no sirve para comprobarlo.** Ese flag aplica la matriz de remezcla de ffmpeg,
  que baja 3 dB cada canal justo para conservar la sonoridad, así que da la misma medida
  que el mono y parece desmentir el efecto. Para reproducir lo que hace el render hay que
  duplicar el canal a pelo con `pan`.

El objetivo de entrega es **-14 LUFS**. Si la mezcla es mono, normalizarla a -17:

```bash
ffmpeg -i mezcla.wav -af "loudnorm=I=-17:TP=-1.5:LRA=11" \
  -ac 1 -ar 48000 -c:a pcm_s16le -y voice-mix.wav
```

O sacarla ya en estéreo normalizada a -14, que evita la aritmética. En cualquier caso la
medida que vale es la del MP4 — ver `verificacion.md`.

## La cama musical

Voz a -14 LUFS y música **12 LU por debajo de la voz**. La ganancia de la cama sale de:

```
ganancia_cama_dB = (LUFS_voz - 12) - LUFS_cama
```

Con la voz a -14, la cama queda en -26 LUFS. Se mide la cama con `ebur128`, se resta, y
eso es el `volume=` que se le aplica antes de mezclar.

Los efectos no se miden así. Un whoosh o un tick se oye por su transitorio, y medirlo en
integrado lo deja inaudible; se ajustan por **pico contra pico** con la voz.

Los dos números (-14 y los 12 LU) vienen del skill de edición de video de Erik Taveras,
revisado el 16 sep 2026. Su maquinaria es Remotion y talking-head y no aplica aquí, pero
sus cifras de mezcla y de exportación sí.

## Generar voz

```bash
npx hyperframes tts guion.txt --voice ef_dora --speed 1.0 --output narracion.wav
```

El español habla a unas 2.5 palabras por segundo. Cien palabras dan unos cuarenta segundos. Para textos largos, pasar la ruta de un `.txt` en vez del texto suelto.

Velocidad: 0.7-0.8 para material denso, 1.0 natural, 1.1-1.2 para intros. Por encima de 1.5 casi nunca funciona.

## Transcribir

```bash
npx hyperframes transcribe clip.wav --model small --language es
```

Escribe `transcript.json` junto al audio, como una lista de `{text, start, end}` por palabra.

**Nunca usar un modelo `.en` con audio que no sea inglés.** Los modelos `.en` traducen en vez de transcribir y destruyen el original en silencio. Si no se sabe el idioma, `--model small` sin `--language` y que lo detecte.

Modelos: `tiny` 75 MB, `base` 142 MB, `small` 466 MB por defecto, `medium` 1.5 GB para material importante o con ruido, `large-v3` 3.1 GB.

Para una prédica, una entrevista o cualquier cosa con vocabulario propio, `medium` compensa. Con `small` salen mal los nombres.

## La transcripción que ya trae el material

Si el video llega con subtítulos automáticos o con un `.txt` de marcas, **no fiarse**. Esas transcripciones fallan justo en lo que importa: nombres propios, citas y referencias. Volver a transcribir con Whisper y comparar.

Y al escribir en pantalla, poner **lo que la persona realmente dice**, no la versión canónica del texto que está citando. Si el texto de pantalla no coincide con la voz, el espectador lo nota de inmediato.

## Whisper o Parakeet

`hyperframes transcribe` elige el motor solo: usa Parakeet si está instalado y
Whisper si no. Su propia ayuda dice que Parakeet es más rápido y más preciso.

**Para español no lo es.** Parakeet es un modelo pensado para inglés y ante audio
en español se inventa palabras inglesas. Sobre el mismo minuto de una grabación:

| | Lo que sacó |
|---|---|
| Parakeet | "two types of the photo of initial" · "are cortos oficials" |
| Whisper medium, `--language es` | "dos tipos de opciones, la foto de inicio" |

Parakeet además se comió una frase entera del principio. Con audio en español,
forzar siempre el motor y el idioma:

```bash
npx hyperframes transcribe audio.wav --engine whisper --model medium --language es
```

Instalar `parakeet-mlx` cambia el comportamiento por defecto de todo el sistema
sin avisar. Si está instalado por otra razón, pasar `--engine whisper` explícito.

## Grabación con picos recortados (clipping)

Un audio grabado con la ganancia demasiado alta trae la onda cortada por arriba.
No es ruido: son mesetas planas en los picos, y se oyen como una aspereza o un
crujido justo en las palabras que el orador dice más fuerte. Bajar el volumen no
lo arregla, la deformación ya está grabada.

**Medirlo antes de tocar nada.** Lo que delata el recorte no es el pico (cualquier
audio normalizado llega a 0 dBFS) sino las mesetas: tres o más muestras seguidas
casi idénticas cerca del máximo.

```python
near = np.abs(x) > 0.95
plano = near[:-1] & (np.abs(np.diff(x)) <= 1.5 / 32768)
# contar las rachas de 3 o mas muestras y repartirlas por segundo
```

En «Define la misión de tu negocio» salieron 4.223 mesetas, 49.015 muestras en
total, y el minuto 6 era el peor: justo el tramo que se oía mal.

**Repararlo** con `adeclip`, que reconstruye el trozo que falta del pico:

```bash
ffmpeg -i original.wav -af "adeclip=w=55:o=75:a=8:t=6:n=1000,volume=-4dB" \
       -ac 1 -ar 48000 -c:a pcm_s24le -y audio-reparado.wav
```

- El `volume=-4dB` va **después**: `adeclip` devuelve picos por encima de 0 dBFS
  (son los que reconstruye) y sin margen se vuelven a recortar al escribir el wav.
  Atenuar antes tampoco vale: el filtro busca muestras pegadas al tope y con la
  señal bajada ya no las encuentra.
- Los 24 bits del `pcm_s24le` son para no perder nada en el paso intermedio; el
  montaje vuelve a normalizar a -16 LUFS.

**Verificar que se reparó y no se estropeó otra cosa:** las mesetas bajaron de
4.223 a 23, la correlación con el original es 0.99938 y el residuo queda 29 dB por
debajo de la señal (solo cambia dentro de los picos). El nivel por segundo no se
mueve más de 0.4 dB.

`cortar.py` usa `audio-reparado.wav` si existe, así que los cortos salen ya
reparados. En el plan del video completo se cambia `"audio"` y se vuelve a montar:
los tiempos no cambian porque el archivo dura exactamente lo mismo.

Para que se oiga la diferencia sin tener que abrir dos archivos, se corta el mismo
tramo de los dos, se normalizan igual y se pegan con un segundo de silencio en
medio: `comparacion-audio.m4a`.
