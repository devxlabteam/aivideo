# El estilo carmesí («carmesí», «#E6383B»)

El estilo [teal](estilo-teal.md) **re-skineado a rojo carmesí**: misma gramática y generador
(`bin/teal_video.py`), solo cambia la paleta. Se elige con `"css": "carmesi-wide.css"`.

> **No confundir con el corte «rojo».** El estilo [rojo](estilo-rojo.md) es otra cosa: una
> variante **vertical de cortos** (documental tipo Netflix, fichas con borde rojo `#e50914`).
> `carmesí` es el re-skin **horizontal completo** del teal, en `#E6383B`. Por eso este lleva
> nombre propio: para no chocar con aquel ni con su `estilo-rojo.md`.

## La paleta

`plantilla/carmesi-wide.css`, con los **nombres de token legacy** (`--teal`, etc.):

| Token | Valor | Uso |
|---|---|---|
| `--teal` | `#E6383B` | rojo de marca: rellenos, cifras grandes, superficies |
| `--teal-ink` | `#A01B1E` | rojo oscuro: **texto** pequeño y acentos (7.9:1 sobre blanco, pasa AA/AAA) |
| `--teal-mid` | `#F29FA0` | rojo claro: bordes de círculo, barra 2 |
| `--teal-pale` | `#FBDEDE` | rojo pálido: discos, chip pale, barrido |
| `--panel` | `#FCEFEF` | panel cálido |
| `--ink` / `--ink-soft` | `#2A1C1C` / `#6A5555` | tinta cálida / pizarra |

Como en menta y anaranjado: la regla base `.teal` va en `--teal-ink` (rojo **oscuro**) para
que el texto pase AA; los rellenos y cifras grandes usan el rojo vivo. Cuidado: blanco sobre
el rojo vivo `#E6383B` da 4.2:1 — solo sirve en texto grande (chips, `.hl`, `.mark`), que es
donde se usa; el texto pequeño va siempre en `--teal-ink`. El metraje **no lleva sepia** (el
naranja sí): un grado neutro `saturate(0.9) contrast(1.03)` basta.

## Lo demás

Gramática, faceless, tres niveles, divisores-capítulo y el **closing de créditos obligatorio**:
ver [estilo-teal.md](estilo-teal.md). Ejemplo: el video de cómo construir un equipo de startup
(Harvard Innovation Labs), faceless, detallado.
