# aivideo — video montado por código, todo local

Toolkit para hacer videos (tutoriales, explainers, reels, shorts, cortes
subtitulados) **a partir de un guion o una grabación**, montados por código y
renderizados a MP4 — sin CapCut, Premiere ni servicios de pago.

**Principio:** la marca de tiempo es el montaje. La voz se transcribe palabra por
palabra y esas marcas entran como atributos en un HTML que se renderiza a video.
Cambiar cuándo aparece una toma es editar un número en un archivo versionado —
nunca se inventan los tiempos.

El método (los estilos, las reglas de composición, las recetas) vive en
[`SKILL.md`](SKILL.md) y [`references/`](references/). Los scripts, en
[`bin/`](bin/).

## Video

[![aivideo — video montado por código](https://img.youtube.com/vi/y-IgMCS8zgc/maxresdefault.jpg)](https://www.youtube.com/watch?v=y-IgMCS8zgc)

▶️ **Explainer (~1 min)**, hecho con el propio toolkit: [youtube.com/watch?v=y-IgMCS8zgc](https://www.youtube.com/watch?v=y-IgMCS8zgc)

---

## Coste (lo primero)

Por diseño **no usa servicios de pago**. La única excepción es ElevenLabs, y es
opcional (hay voz local gratis que la reemplaza).

| | Pieza | Coste |
|---|---|---|
| 🟢 | Render, edición, grabación de pantalla, subtítulos, b-roll, música, imágenes de fondo | **Gratis** (local o APIs gratuitas) |
| 🟡 | **ElevenLabs** (voz en la nube, alta calidad) | **De pago** (por caracteres). Opcional: Kokoro hace voz local gratis |

En la práctica: un video completo cuesta **$0** con voz local, o unos centavos de
ElevenLabs si se usa la voz premium.

---

## Quickstart

```bash
# 1. Comprobar que el equipo tiene todo (Node, ffmpeg, Chrome…)
npx hyperframes doctor

# 2. Crear un proyecto
npx hyperframes init mi-video --non-interactive --example blank --resolution landscape

# 3. Escribir narracion.json (voz + escenas con "say") y generar la voz + los tiempos
python3 bin/narrate.py mi-video/narracion.json mi-video
#   -> mi-video/voice.wav + mi-video/timing.json

# 4. Montar index.html anclado a timing.json (ver SKILL.md), y renderizar
npx hyperframes check  mi-video
npx hyperframes render mi-video -o mi-video/renders/final.mp4 -q delivery
```

Para voz **local gratis** en vez de ElevenLabs, usa `"engine": "kokoro"` en el
`narracion.json` (ver [Requisitos](#requisitos)).

¿Primera vez? Mira [`ejemplo/hola-mundo/`](ejemplo/hola-mundo/) — el proyecto más
pequeño de punta a punta, que **renderiza sin claves ni servicios de pago**.

---

## Servicios y motores externos

| Servicio | Qué hace | Coste |
|---|---|---|
| **HyperFrames** (`npx hyperframes …`) | Motor del pipeline: convierte el HTML animado en MP4. Valida, saca fotogramas y **renderiza en local**. | **Gratis** (render local) |
| **ElevenLabs** | Voz sintética en la nube, alta calidad. La usa `narrate.py` con `"engine": "elevenlabs"`. | **De pago** (cloud, por caracteres) |
| **Kokoro / Chatterbox** | Voz sintética **local** (alternativa gratis). Una voz en español (`ef_dora`). | **Gratis** (local) |
| **Whisper** | Transcribe la voz palabra por palabra con marcas de tiempo (de ahí sale el montaje). Modelo local, se baja solo la primera vez. | **Gratis** (local) |
| **Pexels** | Banco de video/foto para b-roll de archivo. Token gratuito (`PEXELS_API_TOKEN`). | **Gratis** |
| **ComfyUI** | Generador de imágenes **local** (fondos, portadas) que corre en tu máquina. | **Gratis** (local) |
| **HeyGen** | Avatar que presenta con lip-sync a la narración. La usa `make_avatar.py` con sesión OAuth. | **Gratis** (cuota del plan free; puede dejar marca de agua) |
| **ffmpeg / ffprobe** | Cortar, medir, re-mezclar audio y video. Base de casi todo. | **Gratis** (local) |
| **Playwright (Chrome)** | Graba la pantalla de una app (screencast) de forma automática para los tutoriales. | **Gratis** (local) |

> El video **generativo** (que una foto "se convierta" en otra, modelos tipo WAN
> en local) se probó y **no compensa** por lo que tarda; el pipeline prefiere
> trucos de render que cuestan cero. No se usa ningún servicio de pago para eso.

---

## Scripts (`bin/`) — todos locales y gratis

### Voz y transcripción
| Script | Qué hace |
|---|---|
| `narrate.py` | Genera la narración escena por escena desde un `narracion.json` → `voice.wav` + `timing.json`. Usa ElevenLabs (pago) o voz local (gratis) según el JSON. |
| `transcribe_chunked.py` | Transcribe un audio largo por tramos (material ya grabado). |
| `build_faceless_transcript.py` | Transcripción palabra-por-palabra + tabla de silencios de una narración. |
| `voice_reference.py` | Arma un clip de referencia de voz (para clonar timbre con Chatterbox). |
| `guardian.py` | "Guardián de tiempos": vigila que nunca se corte fuera de lo que dice la transcripción. |

### Montaje y composición
| Script | Qué hace |
|---|---|
| `generar.py` | Escribe un proyecto HyperFrames completo a partir de un plan de escenas. |
| `full_video.py` | Arma un video 16:9 largo usando el **audio propio** del video original (formato "charla"/"emporio"). |
| `teal_video.py` | Igual que el anterior, en la plantilla "teal". |
| `cortar.py` | Compone cada corto a partir de uno o varios tramos de un video largo. |
| `cribar.py` | Decide si un video sirve para cortos **antes** de transcribirlo entero. |
| `short_variants.py` / `build_corto_vino.py` | Arman cortos verticales 9:16 desde un plan de escenas. |
| `sincronizar.py` | Alinea un clip de metraje cuadro a cuadro con la voz del corto. |
| `fit_component.py` / `connect_map.py` / `map_paths.mjs` | Piezas del catálogo de bloques (duraciones, mapas de conexión, rutas). |
| `make_guide.py` | Genera una guía visual (companion) del proyecto. |

### Imagen, audio y acabado
| Script | Qué hace |
|---|---|
| `fetch_pexels.py` | Baja b-roll de Pexels según una lista de búsquedas (`queries.json`). |
| `cover.py` / `cover_image.py` | Generan la **portada** del video (spec + fondo por ComfyUI, ajustado a 1080×1920). |
| `scene_images.sh` | Genera todas las imágenes de escena de un spec vía ComfyUI local. |
| `cutout.py` | Recorta un sujeto de su fondo blanco → PNG con transparencia (antes/después). |
| `make_avatar.py` | Genera un **presentador avatar** (HeyGen) con lip-sync a la narración, para ponerlo como cam circular o recortado. Ver `references/presentador-avatar.md`. |
| `music_bed.py` | Mete una cama de música 12 LU por debajo de la voz ya mezclada. |
| `sfx_bed.py` | Sintetiza una cama sutil de sonido bajo la voz. |
| `fix_loudness.py` | Normaliza la sonoridad del MP4 final al objetivo (−14 LUFS por defecto). |
| `build_motion.sh` | Orquesta el pipeline de movimiento de punta a punta. |

---

## La CLI de HyperFrames (lo que más se usa)

Todo con `npx hyperframes <comando>` (render **local**, sin coste):

| Comando | Qué hace |
|---|---|
| `doctor` | Comprueba que el equipo tiene todo (Node, ffmpeg, Chrome, memoria, disco). |
| `init` | Crea un proyecto nuevo (landscape 16:9, portrait 9:16, square, 4k). |
| `check` | Valida la composición (tiempos, fuentes, reglas de render). |
| `snapshot` | Saca fotogramas para revisar cómo va quedando. |
| `render` | Renderiza el MP4 final (calidad `delivery`, bitrate, formato de cuadro). |
| `transcribe` | Transcribe audio con Whisper (local). |
| `tts` | Voz local (Kokoro). |
| `upgrade` | Fija/alinea la versión de HyperFrames del proyecto. |

---

## Requisitos

| Pieza | Para qué | Coste |
|---|---|---|
| Node 20+, ffmpeg/ffprobe, Chrome | Base de todo | Gratis |
| HyperFrames | Se baja solo con `npx` | Gratis |
| Kokoro + espeak-ng | Solo si se quiere voz **local** (en vez de ElevenLabs) | Gratis |
| Clave de **ElevenLabs** | Solo si se quiere la voz premium | De pago |
| Token de **Pexels** | Para el b-roll de archivo (token gratuito) | Gratis |
| ComfyUI local | Solo si se generan imágenes/portadas | Gratis |

Comprobación: `npx hyperframes doctor` debe dar todo en verde. Whisper no se
instala — el modelo se descarga al primer `transcribe`.

---

## Variables de entorno

Los scripts **leen las claves del entorno**, nunca las traen hardcodeadas. Crea
un `.env` (ya está en `.gitignore`) o expórtalas antes de correr:

```bash
export ELEVENLABS_API_KEY=...     # solo para la voz premium (ElevenLabs)
export PEXELS_API_TOKEN=...       # solo para b-roll de archivo (es TOKEN, no KEY)
# Voz local (Kokoro), opcional:
export HYPERFRAMES_PYTHON=/ruta/venv/bin/python
export ESPEAK_DATA_PATH="$(brew --prefix espeak-ng)/share/espeak-ng-data"
```

Las claves de ElevenLabs y Pexels son **de la persona que las use** — este repo no
incluye ninguna.

---

## Estructura del repo

```
aivideo/
├── SKILL.md         # el método: cuándo usarlo, los estilos, las recetas
├── references/      # una referencia por estilo + composición, audio, tipografía…
├── bin/             # los scripts del pipeline (Python / shell / mjs)
├── plantilla/       # skins CSS reutilizables
├── assets/          # plantillas HTML base + helpers
├── ejemplo/         # proyecto mínimo de punta a punta (hola-mundo)
├── README.md
└── LICENSE
```

---

## Licencia

MIT — ver [LICENSE](LICENSE).

---

Hecho en **DevXLab**.
