# El estilo navy («navy», «azul navy», «azul marino»)

El estilo [teal](estilo-teal.md) **re-skineado a azul navy**: misma gramática y generador
(`bin/teal_video.py`), solo cambia la paleta. Se elige con `"css": "navy-wide.css"`.
Es un azul corporativo, sobrio —bueno para temas de salud, finanzas, seguros o B2B serio.

## La paleta

`plantilla/navy-wide.css`, con los **nombres de token legacy** (`--teal`, etc.):

| Token | Valor | Uso |
|---|---|---|
| `--teal` | `#1F4E79` | navy de marca: rellenos, cifras grandes, superficies |
| `--teal-ink` | `#163A5E` | navy oscuro: **texto** pequeño y acentos (pasa AA de sobra) |
| `--teal-mid` | `#86AFD6` | azul claro: bordes de círculo, barra 2 |
| `--teal-pale` | `#D6E3F2` | azul pálido: discos, chip pale, barrido |
| `--panel` | `#EDF2F8` | panel frío |
| `--ink` / `--ink-soft` | `#18212E` / `#56616F` | tinta fría / pizarra |

A diferencia del naranja, el navy de marca ya es oscuro, así que pasa AA como texto por sí
mismo; aun así la regla base `.teal` va en `--teal-ink` (navy **más oscuro**) para los
rótulos pequeños, y los rellenos y cifras grandes usan el navy de marca. El metraje lleva un
grado **frío** (un punto de `saturate` bajo y `brightness` leve) para asentarlo en la paleta.

## Lo demás

Gramática, faceless (explainer narrado con voz TTS sobre un documento o un video ajeno),
tres niveles y divisores-capítulo: ver [estilo-teal.md](estilo-teal.md). La ruta
documento → video narrada está en [pipeline-cortos.md](pipeline-cortos.md) («De un documento
a un video narrado»).
Ejemplo: el explainer de SDOH y referidos closed-loop (artículo de *Managed Healthcare
Executive*, Rakshith Yashvanth / ZeOmega), faceless, voz Kokoro `ef_dora`.
