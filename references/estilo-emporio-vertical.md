# El estilo emporio vertical (cortos de marca con placa y velo)

El nombre `emporio` ya estaba cogido por el re-skin del formato **charla** (horizontal,
`full_video.py`, el clip dentro de un móvil — ver `estilo-emporio.md`). Esto es la
**misma marca en vertical**: 1080×1920, sin metraje y sin cara, una **placa generada por
tema bajo un velo negro** y la tipografía encima. Se pide como «estilo emporio en
vertical», «los cortos de Emporio» o «como el de Ana».

| | |
|---|---|
| Generador | `bin/generar.py` (portrait; `full_video.py` es solo 16:9) |
| Hoja | `plantilla/emporio-vertical.css` |
| Voz | **Juan** — *Friendly & Effortless* (ElevenLabs, `VvYiNBPylZtUh8Bf6u8l`, modelo `eleven_multilingual_v2`). **Es la voz por defecto de toda la serie.** Alterna local sin costo: Kokoro `ef_dora` a 0.86. |
| Ejemplo | `cortos/emporiopr/{ana,felipe,sofia}` (serie *Presencia*), fuentes en `fuentes/emporiopr-cortos/` |

## Qué se ve

Negro y mostaza de marca (los mismos tokens que `emporio-charla-wide.css`), Oswald en los
titulares y Space Mono en los rótulos. Debajo de cada escena hay una **foto a sangre con
un velo negro encima**; la foto hace un acercamiento lento de 1.0 a 1.08 durante toda la
escena, así que ninguna queda plana. Cuando una escena no lleva foto, en su lugar va la
retícula mostaza tenue.

Cinco tipos de escena: `titular` (h1 + cuerpo), `lista` (filas con marca y texto),
`gigante` (una frase enorme en mostaza), `bloque` (una caja citada) y `cierre`.

## El plan

Nunca se escribe un tiempo a mano. Tres archivos por corto en `fuentes/<serie>/<slug>/`:

| Archivo | Qué es |
|---|---|
| `narracion.json` | Lo que se dice, por escena, con su `gap` |
| `visual.json` | Lo que se ve, **con las mismas claves de escena** |
| `imagenes.json` | Las placas: un objeto simbólico por tema, con su semilla |

```bash
# Voz por defecto (ElevenLabs): la key va en el .env SIN export -> set -a.
set -a; source ~/.claude-work/.env; set +a
python3 bin/narrate.py    fuentes/<serie>/<slug>/narracion.json fuentes/<serie>/<slug>/
python3 fuentes/<serie>/centrar.py    <slug>      # reescribe las "y" de visual.json
python3 fuentes/<serie>/medir_velo.py <slug> --aplicar
python3 fuentes/<serie>/armar_plan.py <slug>      # visual.json + timing.json -> plan.json
python3 bin/generar.py fuentes/<serie>/<slug>/plan.json cortos/<serie>/<slug>
```

El bloque `voice` del `narracion.json` para la voz por defecto (**Juan**):

```json
{"engine": "elevenlabs", "id": "VvYiNBPylZtUh8Bf6u8l", "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
```

ElevenLabs es un engine de pago (el plan gratuito da HTTP 402) y cobra por carácter,
así que `narrate.py` lo trata como single-take: una toma por escena, verificada con
Whisper pero sin reintentos. Para usar Kokoro local en su lugar, `export
HYPERFRAMES_PYTHON=~/.venvs/kokoro/bin/python` y el bloque `{"engine":"kokoro","id":"ef_dora",...}`.

`narrate.py` mide el audio escena por escena y verifica cada toma con Whisper;
`armar_plan.py` pone cada corte **en mitad del silencio** entre dos escenas.

## La foto de fondo

En el plan, cualquier escena acepta:

```json
{"tipo": "titular", "h1": "Ana se casa|en *Bayamón*", "fondo": "boda.png", "velo": 0.62}
```

y en la raíz del plan, `"imagenes": "img"` — la carpeta junto al plan de donde
`generar.py` copia los PNG al proyecto. Sale como `.foto` (a sangre, `object-fit: cover`)
+ `.velo` (negro plano a la opacidad dada), y la escena se marca `.con-foto`, que sube el
cuerpo de `--apagado` a `--grafito` y le pone sombra a los titulares.

**La opacidad del velo se mide, no se elige a ojo.** `medir_velo.py` compone el 3 % más
claro de la banda de texto contra negro y sube el velo hasta que pasan **las dos tintas**:
el gris del cuerpo a 4.5:1 y el **mostaza a 3:1**, que es el que manda, porque es la tinta
más oscura de las dos. Medir solo contra el gris deja los titulares mostaza al filo sobre
una placa con una ventana encendida. Una placa usada en varias escenas lleva el mismo velo
en todas: la misma foto a dos opacidades se ve como un salto de brillo en el corte.

## Las placas

ComfyUI local, Juggernaut-XL v9, la misma receta de `portadas.md` (768×1344, dpmpp_2m
karras, 30 pasos, cfg 4.5, semilla fija, dos candidatas, ~70 s por par). `orientation:
"portrait"` deja el hueco oscuro arriba, donde van el rótulo y el titular.

- **Una placa por tema, no una por escena.** Si el tema no cambia, la foto tampoco: el
  corte lo marca el texto. Catorce escenas de Ana van con nueve placas.
- **Un objeto con carga simbólica**, no una escena literal: el ramo, la cámara, la silla
  vacía, el callejón sin salida, el llavero. La historia la cuenta la voz.
- **Sin personas.** Los modelos difusivos deforman caras y manos, y una cara inventada
  bajo un velo se nota más que ayuda.
- **Sin letras.** Van en el negativo y aun así salen palabras falsas en objetos con
  marca (una cámara con un nombre inventado). Se descarta esa candidata.

## Verificación

`check` mide el contraste del texto contra el **fondo de la escena**, que con foto es
negro: sale 21:1 y no significa nada. Sobre foto el contraste real **se mira en
captura**, siempre. Los avisos de `canvas_overflow` son las escenas ya empujadas fuera
del cuadro por la transición: son `info`. El `duplicate_media_discovery_risk` del lint
es la misma placa en varias escenas: esperado y aceptable.

La banda segura va de **y=320 a y=1520** — por debajo de 1536 la interfaz de Reels y
Shorts tapa el cuadro. De eso se encarga `centrar.py`: las `y` no se ajustan a ojo.

## Trampas

| Síntoma | Causa | Arreglo |
|---|---|---|
| El `*acento*` no se ve | `gigante` y `cierre` ya son mostaza enteros | El acento va en `h1` y en `cuerpo` |
| Sale una etiqueta impresa en pantalla | El plan escapa todo el HTML | Solo `*acento*` y `|` para saltar línea |
| El texto flota en el tercio de arriba | `visual.json` escrito a mano | `centrar.py`, que estima la altura del bloque desde las métricas de la hoja |
| El TTS lee mal una cifra o un nombre | TTS | Números en letra, y el nombre escrito como suena (solo en la narración). Con ElevenLabs suele oírse bien aunque Whisper baje el match en marcas/URLs (ej. "emporiopr punto com" → "emporio pr.com"): verificar el audio, no el score |
| El mp4 sale más alto que la voz | El render de hyperframes suma ~+1.6 dB | Dejar `voz.wav` a −14 y remuxear el audio del mp4 ya hecho: `ffmpeg -i x.mp4 -af volume=-1.6dB -c:v copy -c:a aac -movflags +faststart -y y.mp4` |

Relacionado: `estilo-emporio.md` (la misma marca en horizontal), `composicion.md`
(velos, capas y lo que rompe el render), `portadas.md` (la receta de ComfyUI).
