# El estilo mariana / deck («mariana», «menos circular», «como el deck de mi producto»)

Cuando el usuario pide un video completo con **su propio producto** —una app o un deck que
**ya está en su marca**— y quiere que se vea **rectangular, menos circular** que `teal`,
pide esta gramática. Es horizontal, 1920×1080, para el **video completo**: la voz es la
grabación entera y la imagen es, en su mayoría, **la propia grabación a pantalla completa**,
con interstitials generados que se **funden con los slides del producto**.

Nació el 22 sep 2026 con `mariana-completo` (7:13): un recorrido de concepto + prototipo de
Mariana (inversión social) donde la grabación ya intercalaba slides diseñados y la app, todo
en violeta Mariana.

## El design system NO sale de una imagen, sale del producto

A diferencia de `teal` (histograma de una plantilla), aquí la paleta y la tipografía se
**miden del propio producto**, que es la fuente de verdad:

- **Paleta:** de los tokens del proyecto. En Mariana, `elixir/propulsa/mariana/priv/static/assets/css/tokens.css`:
  violeta de marca `#6429D0`, violeta profundo `#5219B5` (texto pequeño, AA), tint `#A78BE8`,
  papel off-white `#F6F4FA`, superficie `#FFFFFF`, línea lavanda `#DFDAEA`, tinta `#1A1C1E`,
  pizarra `#6F6A7A`, ámbar `#FBBF24`.
- **Tipografía:** la del producto, cruzada con la lista de las 18 que incrusta el compilador
  (ver `tipografia.md`). Mariana usa **Public Sans + Space Grotesk**, que **no** se incrustan;
  el sustituto fiel es **Inter** (cuerpo) + **Outfit** (rótulos/kickers en mayúsculas).
- **Gramática:** lo que el deck del producto hace con las secciones, listas y datos. Aquí:
  secciones numeradas con regla, tarjetas de borde fino con header en mayúsculas violeta,
  flujos de chips rectangulares con flechas, tags tipo pill, callouts con borde izquierdo.

La hoja es `plantilla/mariana-deck.css`, **rectangular** (sin círculos). El teal queda intacto.

## La hoja se elige en el plan

El generador `bin/teal_video.py` lee la hoja de `plan["css"]` (por defecto `teal-wide.css`,
retrocompatible). Mariana usa `"css": "mariana-deck.css"`.

**La hoja nueva debe definir los alias de los tokens legacy** que los builders del generador
referencian por nombre (`--teal`, `--teal-mid`, `--teal-pale`, `--frame`, `--land`,
`--ink-soft`, `--paper`), o escenas como `closing`/`count`/`grid` salen sin pintar. En
`mariana-deck.css` están mapeados al violeta.

## Los tipos de escena nuevos

Además de los de `teal`, este estilo añadió cuatro builders (aditivos):

| Tipo | Qué es | Campos |
|---|---|---|
| `full` | La grabación **a pantalla completa** (nítida a 1920), con chip de sección opcional arriba y **caption** en tercio inferior. Es la espina del video | `media` (`screen` ± `crop`), `eyebrow`, `caption` (`{text, at?}`), `cap_w` |
| `flow` | Fila de chips redondeados unidos por **flechas** (el flujo del ciclo). Chips con `hl` resaltan en violeta | `eyebrow`, `h`, `items` (`{text, at?, hl?}`), `note` |
| `cards` | Grid de **tarjetas con borde**: header en mayúsculas violeta + cuerpo (los módulos). `dark` invierte a violeta | `eyebrow`, `h`, `cols`, `items` (`{head, body, at?, dark?}`), `note` |
| `section` | Divisor/portada: **kicker + título grande + regla**. Un kicker corto («02») va en línea; uno largo («Mari·ana») va de eyebrow arriba | `kicker`, `h`, `sub`, `sub_at`, `chips` |

Marcado del texto: `*acento*` y `|` para salto de línea, como en `teal`.

## Cómo se compone

**En su mayoría, pantalla completa.** El producto ya carga el diseño, así que la grabación
en `full` es la espina. En **los puntos** se corta a un interstitial (`section`, `flow`,
`cards`, `grid`, `count`) que **emphatiza y se funde con los slides del producto**, y se
vuelve a la pantalla. Donde el usuario **da ejemplos o cuenta una historia**, van **clips de
Pexels** (ver `metraje-de-archivo.md`) — necesita `PEXELS_API_KEY` en el entorno.

- No dupliques: si la grabación ya muestra un slide (p. ej. el grid de módulos), o lo pones a
  pantalla completa **con caption**, o lo reemplazas por tu interstitial — no las dos.
- Parte los interstitials largos (>25 s) intercalando un `full`, para no dejar un gráfico
  estático demasiado tiempo y respetar el «en su mayoría pantalla completa».

## Lo que costó tiempo

| Problema | Qué pasa | Arreglo |
|---|---|---|
| Fuente con **varias pistas de audio** | ffmpeg por defecto toma la de más canales (la estéreo del sistema, a veces muda), no la voz mono | `plan["audio_map"]="0:a:0"`. Comprobar con `ffprobe` los `channels` y la sonoridad de cada pista antes |
| `loudnorm` de una pasada sobre voz baja | El MP4 salió a −16 en vez de −14 | Dos pasadas sobre `voz.wav`: medir (`print_format=json`) y reaplicar con `measured_*` + `linear=true` a I=−17 mono → −14 en el MP4 |
| Nombres propios mal oídos | **Deal Flow** salió como «DIOFLOW»/«dioslogo»; también SELI, SUBE, social health | Verificar los nombres con el usuario; no fiarse de la transcripción para eso |
| `full` (1920) borroso | `Media.screen` cortaba a 1280 por defecto | `add_media(..., width=1920)` para las escenas a sangre; se añadió el parámetro `width` |
| Transición `full` → gráfico | El video anterior asoma ~0.3 s (el `PAD`) bajo la escena gráfica, porque el metraje va en una capa por encima del fondo de la escena | El barrido lo disimula casi siempre; si molesta, bajar el `PAD` en esas costuras |
| Kicker largo en `section` | «Mari·ana» se solapaba con el título | Kicker ≤4 chars en línea; más largo, de eyebrow arriba |
| Chips de `flow` con etiquetas largas | Se salen del cuadro | Etiquetas cortas; el ancho se calcula por caracteres y se centra |
| `closing`/`count` sin pintar en la hoja nueva | Los builders usan `var(--teal)` etc. por nombre | Definir los alias de los tokens legacy en el `:root` de la hoja |

## Dónde está cada cosa

- Generador y hoja: `bin/teal_video.py` (opciones `plan["css"]`, `plan["audio_map"]`, y los
  builders `full`/`flow`/`cards`/`section`), `plantilla/mariana-deck.css`
- Plan, transcripción y silencios: `fuentes/mariana-completo/`
- Proyecto renderizado: `completos/mariana-completo/`

Relacionado: `estilo-teal.md` (el mismo generador, design system sacado de una imagen).
