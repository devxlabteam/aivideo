# El estilo menta («menta», «verde menta»)

Es el estilo [teal](estilo-teal.md) **re-skineado a verde menta**: misma gramática, mismo
generador (`bin/teal_video.py`), solo cambia la paleta. Se elige con
`"css": "menta-wide.css"` en el plan.

## La paleta

`plantilla/menta-wide.css` define los tokens con los **nombres legacy** (`--teal`, etc.) para
que el generador funcione sin cambios; solo cambian los valores:

| Token | Valor | Uso |
|---|---|---|
| `--teal` | `#17A177` | menta de marca: rellenos, cifras grandes, superficies |
| `--teal-ink` | `#0F7052` | menta oscuro: **texto** pequeño y acentos (pasa AA) |
| `--teal-mid` | `#7ED0B4` | menta claro: bordes de círculo, barra 2 |
| `--teal-pale` | `#CFEDE1` | menta pálido: discos, chip pale, barrido |
| `--panel` | `#EAF4EF` | panel |
| `--ink` / `--ink-soft` | `#1E2A25` / `#54615A` | tinta verdosa / pizarra |

Detalle clave: la regla base `.teal` apunta a `--teal-ink` (menta **oscuro**), no a `--teal`,
para que cualquier acento de texto pase contraste AA. Los rellenos y las cifras grandes
(`.chip`, `.mark`, `.bignum`, discos, barras) sí usan el menta vivo directamente.

## Lo demás

Gramática, modo faceless, tres niveles (corto/completo/detallado) y divisores-capítulo: todo
igual que en teal — ver [estilo-teal.md](estilo-teal.md). Ejemplo: `escalar-enterprise` (el
playbook de 1M a 10M de Jen Abel, faceless, 9 capítulos con divisor numerado, ~7:30).
