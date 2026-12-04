# El estilo vino («vino», «burdeos», rectangular)

Un estilo horizontal 1920×1080 en **paleta vino / burdeos** y geometría **100 % rectangular**
(cero círculos). No es un re-skin del teal: **deriva de `mariana-deck.css`** —la familia
rectangular— no de `teal-wide.css`. Se elige con `"css": "vino-wide.css"`.

Ejemplo: `vino-agentic` — «Por qué fallan las fábricas de software» (ensayo de Dex/HumanLayer
que presenta David Ondrej), faceless, completo.

## La paleta

`plantilla/vino-wide.css`, con los alias legacy que los builders referencian (`--teal`, etc.):

| Token | Valor | Uso |
|---|---|---|
| `--wine` (=`--teal`) | `#8C1D2F` | vino de marca: rellenos, cifras, superficies |
| `--wine-strong` | `#6B1120` | texto pequeño / acento (`.teal`): pasa AA |
| `--wine-tint` (=`--teal-mid`) | `#BE5C68` | medio |
| `--wine-pale` (=`--teal-pale`) | `#EBD4D8` | pálido |
| `--panel` | `#F8EEF0` | panel cálido |
| `--paper` | `#FCF8F9` | fondo off-white vinoso |
| `--ink` / `--ink-soft` | `#241419` / `#6F565C` | tinta / pizarra |

Como en menta/anaranjado: `.teal` (el acento de texto) va en `--wine-strong` para pasar AA;
los rellenos y cifras grandes usan el vino vivo. Fuentes: **Inter** cuerpo, **Outfit** títulos,
**JetBrains Mono** para kickers y rótulos (vibra «engineering»).

## Rectangular, no circular

La clave del estilo: **nada de círculos**. Se logra por dos vías juntas:

1. **Usar la familia de escenas rectangular** (las `deck-*`), no las circulares. Sí: `section`,
   `cards`, `flow`, `full`, `statement` (con o sin media), `count`, `ruler`, `verse`, `closing`.
   **Evitar** `title`, `stack` y `verse` con foto (`bible`): usan `.ring`/`.disc` y la animación
   `circle` (clip-path circular) que el CSS no puede aplanar.
2. **Esquinar en CSS** los radios que queden (`.disc`, `.node`, `.chip`, `.window`, `.footage.round`,
   `.winbar i`, dots) a `border-radius: 0`. El acento **diagonal** se hace con `transform: skewX`
   (en `.deck-card-h::before`, `.chip::before`, `.deck-rule::after`), **nunca con `clip-path`**.

## Dos reglas que rompen el render (aprendidas montando `vino-agentic`)

- **`clip-path` en muchos elementos → render negro.** Poner `clip-path` en chips/tarjetas
  (para cortes diagonales) dispara el aviso `composition_heavy_overlay_count_high`: con ~40
  elementos con clip-path el render sale **negro la primera mitad** (y `check`/`snapshot` salen
  bien). La diagonal va con `transform: skew`, que no cuenta como overlay pesado.
- **`box-shadow` en `.footage` → franja vertical fija.** El contenedor `.footage` vive **siempre
  en el DOM sin clip temporal** (solo el `<video>` interno lleva `data-start`/`data-duration`).
  Si `.footage` tiene `box-shadow`, su borde deja una **banda gris fija en el centro de todas las
  escenas** (el panel de statement está en `x:1000`). `vino-wide.css` deja `.footage` **sin
  box-shadow** a propósito.

## Metraje

Para este tipo de charla técnica, **no** funcionó recortar las gráficas crudas del video fuente
(salían con QR, watermark, bordes cortados y las burbujas de webcam). Mejor **interpretar** el
contenido en tipografía (un Venn → `cards`; un flujo → `flow`; un «1 o 0» → `flow`) y usar clips
de **Pexels** de código/servidores en paleta oscura como atmósfera. Ver `metraje-de-archivo.md`.

## Lo demás

Gramática (faceless, tres niveles, divisores-capítulo con `section` numerado), generación con
`bin/teal_video.py` y montaje anclado a la voz: ver [estilo-teal.md](estilo-teal.md) y
[estilo-mariana.md](estilo-mariana.md) (de donde sale la familia rectangular).
