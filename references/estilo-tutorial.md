# El estilo tutorial («tutorial», «paso a paso», «screencast», «screencapture»)

Un **screencast** (grabación de pantalla de alguien usando una herramienta) convertido en
tutorial publicable: se usa el video **tal cual**, se le antepone un **slide de inicio** y se
mete una **tarjeta de título antes de cada parte**. Paleta y tipografía **teal**.

A diferencia de los demás estilos, aquí **el contenido es la grabación** — no se genera gráfica
que represente la voz. Las tarjetas solo estructuran: dan el título de cada paso y un respiro
entre partes. Ejemplo: `anadir-qr-canva` (cómo añadir un código QR en Canva).

> No confundir con `pantalla` (de la lista de cortos verticales): aquél recorta la grabación a
> 1080×1920 **bajo** un titular, para Reels. `tutorial` es **horizontal 16:9 completo**: la
> grabación a pantalla llena con tarjetas de capítulo intercaladas.

## El flujo

1. **Inspeccionar la fuente** (`ffprobe`): dimensiones, fps, duración y **si trae audio**
   (`volumedetect` — ojo, muchos screencast salen **mudos**, `mean=-91 dB`). **Confirmar con el
   usuario cuál es el archivo bueno**: suele haber una versión muda (grabación cruda) y otra
   **editada/narrada** (p.ej. export de CapCut en `~/Movies/CapCut/`). La narrada es la base.
2. **Si está narrada:** transcribir con Whisper (`whisper-cli -m ggml-medium.bin -l es -osrt`) y
   sacar los **silencios** (`silencedetect=noise=-30dB:d=0.6`). Las tarjetas se insertan **en las
   pausas**, nunca encima de una palabra. **Adaptar los títulos al flujo REAL de la narración**,
   no a una lista genérica de pasos (si el usuario repite una acción 3 veces, es una sola parte
   «Repite para cada…», no tres tarjetas).
   **Si está muda:** ubicar cada paso muestreando frames (hoja de contactos
   `fps=1/12,scale=…,tile=4x6`), y **ofrecer** narración TTS (voz default = dora) o música — no
   asumir; un tutorial mudo es válido si el usuario lo quiere así.
3. **Diseñar las tarjetas** (ver abajo) y renderizarlas a PNG con Chrome headless.
4. **Montar con ffmpeg** (ver abajo): cortar la base en los puntos elegidos, intercalar las
   tarjetas, concatenar, y rematar con `loudnorm`.
5. **Cover** = el slide de inicio. **Guía companion**: es tutorial corto → se **ofrece**, no se
   impone (ver `guia-companion.md`).

## Las tarjetas (teal, pantalla completa)

HTML → PNG (Chrome `--headless=new --window-size=1920,1080`). Fondo **teal sólido** (no el papel
blanco del teal normal): `radial-gradient(#4098B0 → #36849C → #245B6D)`, texto blanco. Elementos:

- `eyebrow` arriba-izquierda, mayúsculas espaciadas, blanco 72% («Código QR con Canva»).
- **Watermark** del número gigante (`font-size:520px`, blanco 10%) arriba-derecha.
- `Paso NN` + **título** en Poppins 800, y **subtítulo** en EB Garamond itálica, blanco.
- Regla blanca corta + `@ai-videos` abajo-derecha.
- **Intro:** igual pero con el título grande, subtítulo, y una fila de **dots numerados** (uno
  por parte). Sirve además de cover/miniatura.

Generador de referencia: `completos/.../anadir-qr-canva/gen_qr_cards.py` (parametriza intro + N
tarjetas y las escribe como HTML).

## El montaje (ffmpeg)

Script de referencia: `completos/.../anadir-qr-canva/build_qr.sh`. Claves:

- **Encode uniforme en todas las piezas** o el `concat -c copy` falla: `libx264 -pix_fmt yuv420p
  -r <fps de la fuente>`, audio `aac -ar 48000 -ac 2`.
- **La grabación casi nunca es 16:9 exacto** (p.ej. 1750×1080, 1916×1182): escalar con
  `scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0E2A33`
  (letterbox teal-oscuro).
- **Tarjetas:** `-loop 1 -i card.png` + `anullsrc` de audio silencioso, `fade=in/out`, duración
  intro ~3.6 s / pasos ~2.0 s.
- **Tramos:** cortar la base en los puntos de inserción (`-ss`/`-t`), **conservando su audio**
  (`-map 0:v -map 0:a`). Cortar siempre dentro de un silencio.
- **Concat** por demuxer (`-f concat -safe 0 -i list.txt -c copy`), orden
  `intro, card1, seg1, card2, seg2, …`.
- **Loudness final:** `loudnorm=I=-14:TP=-1.5:LRA=11`. **⚠ `loudnorm` sube el sample rate a
  96/192 kHz** → terminar SIEMPRE con **`-ar 48000 -ac 2`**, o en **macOS Catalina/QuickTime el
  audio sale mudo** aunque exista. Verificar `sample_rate` con `ffprobe` (=48000) y el loudness
  con `ebur128`; si queda corto por los silencios de las tarjetas, rematar con `volume=+N dB` +
  `alimiter`.

## Dónde va

Según el tema (ver organización de `completos/`): una herramienta de negocio/productividad va en
`completos/devxlab-business-intelligence/<slug>/` con `renders/<slug>.mp4`, `cover.png`,
`cards/`, y los scripts (`gen_*_cards.py`, `build_*.sh`) para reproducirlo.
