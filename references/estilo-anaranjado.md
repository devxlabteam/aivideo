# El estilo anaranjado («naranja», «anaranjado»)

El estilo [teal](estilo-teal.md) **re-skineado a naranja**: misma gramática y generador
(`bin/teal_video.py`), solo cambia la paleta. Se elige con `"css": "anaranjado-wide.css"`.

## La paleta

`plantilla/anaranjado-wide.css`, con los **nombres de token legacy** (`--teal`, etc.):

| Token | Valor | Uso |
|---|---|---|
| `--teal` | `#E8590C` | naranja de marca: rellenos, cifras grandes, superficies |
| `--teal-ink` | `#9A4507` | naranja oscuro: **texto** pequeño y acentos (pasa AA) |
| `--teal-mid` | `#F6A96B` | naranja claro: bordes de círculo, barra 2 |
| `--teal-pale` | `#FBE4D1` | naranja pálido: discos, chip pale, barrido |
| `--panel` | `#FCF3EC` | panel cálido |
| `--ink` / `--ink-soft` | `#2A211C` / `#6A5E55` | tinta cálida / pizarra |

Igual que en menta: la regla base `.teal` va en `--teal-ink` (naranja **oscuro**) para que el
texto pase AA; los rellenos y cifras grandes usan el naranja vivo. El metraje lleva un grado
con un poco de `sepia` para calentar hacia la paleta.

## Lo demás

Gramática, faceless, tres niveles y divisores-capítulo: ver [estilo-teal.md](estilo-teal.md).
Ejemplo: el video del episodio de agentes de IA en ventas (Jason Lemkin), faceless, detallado.
