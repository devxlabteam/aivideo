# El estilo emporio (y el re-skin del formato charla)

> La marca Emporio tiene dos pieles. Esta es la **horizontal**: el formato charla con
> el clip dentro de un móvil. La vertical —cortos 9:16 con placa y velo, sin metraje—
> está en `estilo-emporio-vertical.md`.

El formato **charla** (`bin/full_video.py`: los puntos en tipografía a un lado y el clip
original dentro de un marco de móvil al otro, con la **voz real** del clip) **no está
casado con la piel `strategy-wide.css`** (tinta/hueso/latón). `full_video.py` lee
`plan["style"]` y resuelve `plantilla/<style>.css`, así que el mismo generador acepta
**cualquier re-skin** de sus nombres de clase. Hay dos hechas:

| Piel | Hoja | Look |
|---|---|---|
| **emporio** | `plantilla/emporio-charla-wide.css` | **fondo negro + acento mostaza** (marca Emporio). La buena para contenido de negocio/SEO de Emporio |
| **consola (charla)** | `plantilla/consola-charla-wide.css` | **terminal verde** sobre casi-negro. La misma gramática, acento verde en vez de mostaza |

> Ojo: `consola-charla-wide.css` es para `full_video.py` (charla). No confundir con
> `consola-wide.css`, que es el re-skin de **`teal_video.py`** (ver `estilo-consola.md`).
> Son generadores distintos con clases distintas.

## Qué clases reskinar (las que emite `full_video.py`)

`.scene`, `.lines` (retícula tenue de fondo), `.eyebrow` (rótulo mono en mayúscula —
la firma), `.rule`, `.accent` (el texto entre `*asteriscos*`), `.ghost`, `.col`, `.h1`
(+`.h1.giant` para title/closing), `.note` (los puntos; mono, con borde izquierdo de
acento), `.item .mark/.text`, `.qnum/.qcol/.rail` (escenas `question`), `.steps/.step`
(escenas `steps`), `.photo/.photo-scrim` (escenas con `image`), los modificadores
`.with-photo/.with-gfx/.with-device`, el marco `.device/.device-screen/.device-notch`,
y `#cover`. Copiar `emporio-charla-wide.css` como base y cambiar solo los tokens `:root`.

## La paleta emporio

Negro neutro (sin el tinte azul del terminal) + mostaza de marca. Acento de **texto** en
mostaza clara para pasar AA (~10:1 sobre negro):

| Token | Valor | Uso |
|---|---|---|
| `--paper` | `#000000` | lienzo negro |
| `--panel` | `#141414` | tarjeta / gris neutro |
| `--frame` | `#2A2A2A` | bordes / líneas |
| `--teal` | `#E3A81B` | mostaza: regla, rellenos, barra de viñeta, acento fuerte |
| `--teal-ink` | `#F0C44A` | mostaza clara: **texto**/acento sobre negro (AA) |
| `--teal-mid` | `#9C7A14` | mostaza oscura: bordes de estado |
| `--teal-pale` | `#2A2008` | fondos de estado |
| `--ink` / `--ink-soft` | `#E6E8EA` / `#8B9199` | hueso / rótulos mono |
| `--red` | `#F85149` | negativo |

Titulares **Poppins 700** con la palabra clave en mostaza; rótulos, notas y la retícula en
**monoespaciada**. `consola-charla-wide.css` es idéntica cambiando el acento a verde
(`--teal #3FB950`, `--teal-ink #56D364`) sobre `--paper #0B0D10`.

## El marco de móvil con un demo de pantalla completo

Para una **grabación de pantalla vertical** (p. ej. 392×850) que se enseña entera con su
propia voz: cada escena lleva el `video` y el generador pone `data-media-start` = inicio de
la escena, así el clip **corre continuo** y siempre va con lo que se oye. Caja probada para
el móvil a la derecha (texto a la izquierda, `with-device` ensancha la columna a 1040):

```json
"video": {"src": "assets/video/clip.mp4", "box": [1380, 80, 430, 920]}
```

- Un `<video>` por escena del mismo clip es el patrón normal de charla (lo hace también
  `matrimonio`); si el lint avisa `duplicate_media_discovery_risk` es aceptable.
- Cada punto (`notes[]`) aparece en su propia frase `at`, verbatim del transcript. Con el
  clip siempre en movimiento no hace falta llenar cada hueco, pero conviene que ninguna
  escena pase ~15 s sin que entre un punto nuevo.
- `composition_file_too_large` en el lint es solo un aviso; el video sale bien.
- Marca mal transcrita → se corrige **en pantalla** aunque la voz la diga raro (Whisper oyó
  «chargpd» por ChatGPT; el rótulo dice ChatGPT).

## La guía companion en emporio

`bin/make_guide.py` ya trae la paleta `emporio` en su dict `PAL`: **mostaza/bronce sobre
papel blanco** (no negro — el negro gasta tinta y se lee mal impreso). El `color":"emporio"`
en el `content.json` la activa. El resto del flujo es el de `guia-companion.md`.

## Una serie en una carpeta

Cuando habrá **más** videos de un mismo cliente/tema, `completos/<cliente>/` se vuelve la
carpeta de la **serie** y cada video es un sub-proyecto (`<cliente>/<slug>/` con su propio
`renders/`). Las fuentes espejan en `fuentes/<serie>/<slug>/`. Un `README.md` en la raíz de
la serie lista los videos y cómo armar el siguiente.

Ejemplo completo: `completos/emporiopr/` (serie **SEO básico**), primer video
`presencia-digital/` (charla, estilo emporio, ~7:25, demo en vivo de presencia digital en
Google y la IA). Plan en `fuentes/emporiopr-seo/presencia-digital/plan-consola.json`.
