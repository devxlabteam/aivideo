# El estilo prédica («prédica», «bendecidos por un pacto», «sermón con cortes»)

El estilo [carmesí](estilo-carmesi.md) **con el expositor dentro y su voz real**: la misma
gramática y generador (`bin/teal_video.py`, `"css": "carmesi-wide.css"`), pero aplicado a una
**prédica/enseñanza** condensada — se intercalan **cortes del propio predicador** (vía el media
`bible`) y **b-roll de Pexels**, y la pista es la **voz real** del mensaje, no TTS ni clon.

Nace del sermón «El Diseño de Dios» (Sammy Díaz, 51 min → 11.5 min condensado). Va en
`completos/bendecidos-por-un-pacto/<proyecto>` (ver organización de `completos/`).

> **Qué lo distingue del carmesí a secas.** `carmesí` es faceless (solo gráfica + Pexels,
> normalmente con TTS o voz clonada sobre un guion). `prédica` parte de un **video real de
> alguien predicando**: condensa el sermón, usa su **audio tal cual** como backbone, y mete
> **tomas del expositor** en los puntos fuertes. Es carmesí + footage del que habla + voz real.

## La receta

1. **Bajar el sermón completo** (`yt-dlp`) y transcribirlo con timestamps para ubicar los
   mejores tramos.
2. **Condensar a 10-15 min**: elegir N bloques (inicio-fin en segundos), cortarlos con ffmpeg
   (escala 1920×1080, `fps=30`, fundidos cortos de entrada/salida por bloque) y concatenarlos
   → `fuentes/<proj>/source.mp4`. Sacar de ahí `voz.wav` (mono 24k) como backbone.
   - `set -e` + glob de zsh: `setopt NULL_GLOB` antes de `rm -f seg_*.mp4`, o `rm` aborta el
     script cuando no hay match.
3. **Re-transcribir el condensado** (`bin/transcribe_chunked.py`, **con `cd` al repo** o no
   encuentra el archivo) → `transcript.json` con marcas por palabra sobre el cero del condensado.
4. **Silencios** (`silencedetect=noise=-33dB:d=0.3` → `silencios.tsv`) para los límites de escena.
5. **B-roll temático** de Pexels (`fetch_pexels.py`, con `set -a; source .env; set +a` para
   exportar `PEXELS_API_TOKEN`): tormenta, lluvia, madera, cielo, agua, montaña, manos… según
   el mensaje.
6. **Plan** `fuentes/<proj>/plan-teal.json` con:
   - `"css": "carmesi-wide.css"`, `"source": "…/source.mp4"`, `"transcript"`, `"silences"`,
     `"start":0`, `"end":<dur>`.
   - `"bible_crop"`: el recorte que encuadra al expositor (p.ej. `"crop=900:900:510:90"` para
     alguien de pie en un plano abierto de podio). El media `bible` recorta **la fuente a la
     hora de la escena** = el predicador en ese momento.
   - `"clips"`: los Pexels descargados.
   - `"scenes"`: `statement`/`verse`/`closing` anclados a **frases verbatim** del transcript
     (`"from"`). `media:{bible:true}` en las escenas-ancla fuertes (tesis, ejemplo, testimonio);
     `media:{clip:"…"}` en versículos y transiciones. Mezclar para que no canse.
7. **Construir, verificar, renderizar** como en teal: `python3 bin/teal_video.py <plan> <dir>`
   → arreglar cualquier `from` MISSING → `snapshot --at` (hoja de contactos) → `render --quality
   high --low-memory-mode` con `PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS=1800`.

## Cuidados propios

- **El expositor sale del tamaño que da la fuente.** Si el sermón es un plano abierto, en el
  disco circular el predicador se ve pequeño; no se puede acercar más sin upscalear. Recorte más
  cerrado = más primer plano pero menos nitidez. Es una decisión a ofrecer, no un defecto.
- **Closing demasiado corto.** Si la última frase del condensado queda pegada al final, el
  `closing` dura 2-3 s y no se lee. Anclar el `from` del closing ~12-15 s antes (a una frase
  verbatim de ese tramo) para que la tarjeta se lea mientras la narración termina encima.
- **Loudness.** Voz de predicación mono: `loudnorm I=-14` de una pasada se queda ~1.1 LU corto
  (sale a −15.1). Rematar con `volume=+1.1dB` directo y verificar con `ebur128` que caiga en −14.0.
- **Closing de créditos obligatorio**: `eyebrow` = «Basado en una prédica de <autor> · Bendecidos
  por un Pacto».

## Entrega

Como todo video completo: **MP4 a −14 LUFS** + **cover** (poster carmesí a sangre, título en
Poppins, tesis en serif itálica, 2-3 beats) + **guía companion** HTML+PDF en paleta carmesí.
Todo en `completos/bendecidos-por-un-pacto/<proyecto>/`.

Lo demás (gramática, tres niveles, divisores, media de Pexels): ver
[estilo-teal.md](estilo-teal.md) y [estilo-carmesi.md](estilo-carmesi.md).
