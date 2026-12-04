# El estilo consola («consola», «terminal», «estilo tech», «como JavaScript Mastery»)

El estilo [teal](estilo-teal.md) **re-skineado a terminal oscuro**: mismo generador
(`bin/teal_video.py`) y mismos nombres de token/clase, pero va **más allá de una paleta** —
cambia también la tipografía (monoespaciada en rótulos y citas), esconde los círculos de
foto, y convierte los `verse`/`hl` en **bloques-cita de terminal**. Se elige con
`"css": "consola-wide.css"`.

Sale de analizar un reel tech de motion-graphics (**«The Engineering System for AI Agents»
de JavaScript Mastery**). Look: lienzo casi negro, micro-rótulos mono en mayúscula,
titulares sans en hueso frío con la palabra clave en **verde terminal**, tarjetas oscuras
con borde fino, y acento verde/rojo de estado. Bueno para temas de **software, IA, dev,
ingeniería, SaaS** — todo lo que debe «leerse como un editor de código».

**Es 2D con GSAP. No usa 3D ni shaders.** La profundidad es z-stacking de tarjetas planas
+ sombras. Si se pide fidelidad con objetos 3D reales (cámara orbitando, materiales), eso
queda **fuera de alcance** de este estilo.

## La paleta

`plantilla/consola-wide.css`, con los **nombres de token legacy** (`--teal`, etc.):

| Token | Valor | Uso |
|---|---|---|
| `--teal` | `#3FB950` | verde terminal: rellenos, cifras grandes, acento |
| `--teal-ink` | `#56D364` | verde claro: **texto** pequeño y acentos sobre oscuro (AA) |
| `--teal-mid` | `#238636` | verde medio: bordes |
| `--teal-pale` | `#14301E` | verde muy oscuro: discos / fills «pale» / estados |
| `--panel` | `#14171C` | tarjeta elevada |
| `--frame` | `#2A2F37` | bordes / nodos apagados |
| `--ink` / `--ink-soft` | `#E6E8EA` / `#8B9199` | hueso frío / rótulos mono |
| `--paper` | `#0B0D10` | lienzo casi negro (fondo del `#root` **y** de las tarjetas del generador) |
| `--red` | `#F85149` | estado roto / negativo (tachados `.strike`, cruces `.cross`) |
| `--mono` | `ui-monospace, "SF Mono", "JetBrains Mono", Menlo, monospace` | rótulos, chips, citas, cifras |

A diferencia de los reskins de color (navy, menta…), aquí `--paper` es **oscuro**: como el
generador pinta el fondo del `#root` y de las tarjetas (`.card`, `.cell`, `.window`, `.ring`)
con `var(--paper)`, todo queda oscuro «gratis»; el CSS solo sube las tarjetas a `--panel`,
les pone borde `--frame` y cambia la tipografía.

## Qué lo define

1. **Rótulos mono.** `.eyebrow` en monoespaciada, mayúsculas, `letter-spacing: .34em`,
   color `--ink-soft`. Es la firma del estilo.
2. **Titular + acento verde.** `.h1/.h2` sans bold en `--ink`; el acento de texto `.teal`
   (lo que va entre `*asteriscos*`) sale en `--teal-ink` (verde).
3. **Cita = terminal.** `.verse` y `.hl` se reestilan a mono, fondo `--panel`,
   `border-left: 3px solid` verde, radio 8px. Un `verse` se lee como un bloque de salida de
   consola — úsalo para los *one-liners* fuertes.
4. **Tarjetas oscuras, sin círculos.** `.card/.cell/.window/.ring/.disc` → `--panel` + borde
   1px `--frame`, radios 10–12px, sin sombra blanca; los círculos de foto pasan a
   rectángulos redondeados.
5. **Chips = comandos.** `.chip` mono con borde verde y radio 6px: perfecto para mostrar
   `/scope`, `/architect`, `/debug` en el `title`.
6. **Metraje oscurecido.** `.footage video { filter: saturate(.55) brightness(.62) contrast(1.08) }`
   para que el b-roll de Pexels se funda con el negro. Pedir tomas **ya oscuras/tech**.
7. **Estados.** `.cell.dark` / `.bar.b1` / `.node.on` / `.step .k` en verde oscuro con
   borde; `.cross`/`.strike` en rojo `--red`.

## Tres overrides NO obvios (si faltan, el estilo se rompe)

El generador pinta algunos fondos y colores **en línea**, que ganan a las clases. El CSS los
fuerza con selectores de atributo + `!important`:

1. **Paneles de `title`/`verse`/`closing`.** Se crean con `background: linear-gradient(…, var(--teal)…)`
   en línea → saldría un bloque **verde sólido** enorme. Fix:
   ```css
   [id$="-panel"] { background: linear-gradient(160deg, var(--panel) 0%, var(--paper) 100%) !important; border: 1px solid var(--frame); }
   ```
2. **Texto del `closing` invisible.** `build_closing` pinta su eyebrow/h/sub con
   `color: var(--paper)` en línea (blanco-sobre-acento en otros estilos); con `--paper`
   oscuro quedaría negro sobre negro. Fix:
   ```css
   .eyebrow[style*="var(--paper)"]                           { color: var(--ink-soft) !important; }
   .h1[style*="var(--paper)"], .lead[style*="var(--paper)"]  { color: var(--ink)      !important; }
   ```
3. **Wipe de transición.** En verde daba un flash fuerte entre escenas; bajarlo a gris:
   `#wipe-b { background: var(--frame) }`, `#wipe-a { background: var(--panel) }`.

Trampa menor aceptada: la foto del `title` queda con recorte circular (`add_media(round_=True)`);
lee bien sobre oscuro. Cambiarlo a rectangular tocaría el generador (cambio global).

## Vocabulario de escenas

Mismos tipos que teal; mapeo recomendado:

| Intención | Tipo | Nota |
|---|---|---|
| Título con comandos | `title` + `chips` | chips = `/scope`, `/architect`, `/debug` |
| Enunciado con b-roll | `statement` + `media.clip` | rótulo mono + titular con palabra verde |
| Punch-line / cita | `verse` (`lines`+`hl`) | se ve como **bloque-terminal** |
| Rejilla | `grid` (`cols`+`items`) | tarjetas oscuras; p.ej. «4 trabajos: verify/test/review/document» |
| Separador / remate | `statement` + `mark:"›"` | el disco `mark` se lee como prompt |
| Cierre | `closing` | `h` **sin** acento; crédito de la fuente en el `eyebrow` |

`count`, `stack`, `timeline`, `names`, `map` heredan el reskin pero **no se verificaron
visualmente** en consola — snapshotearlos y ajustar contraste antes de usarlos en serio.

## Cómo se construye

Flujo faceless narrado idéntico al teal (ver `estilo-teal.md`), resumido:
1. `narracion.json` (**voz de consola: `em_alex` / hombre3 / "alex"** — la voz por defecto de
   este estilo). **Todo en español**; los comandos
   (`/scope`…) van en los **chips**, no en la voz (Kokoro masca inglés).
2. `bin/narrate.py` → `voz/voice.wav` + `voz/timing.json`.
3. Transcribir la narración (Whisper medium es, 1 pasada si <15 min) + `silencedetect` →
   `transcript.json`, `silencios.tsv`.
4. `plan-consola.json`: `"css":"consola-wide.css"`, `source`=`voz/voice.wav`, 1 escena por
   beat, `from` anclado a palabras reales del transcript. **Declarar en `clips{}` todo clip
   referenciado** (uno sin declarar aborta el generate con `KeyError`).
5. `bin/check_from.py` (0 MISSING) → `bin/teal_video.py` → **snapshot** y mirar la
   contact-sheet (ahí se cazan los overrides de arriba) → `render` + `fix_loudness` +
   verificar con **ebur128**.

Pexels: queries **oscuras/tech** (code editor, terminal, server room, circuit board,
glitch/error rojo, blueprint, data network).

## Referencia

Ejemplo completo y renderizado: `completos/engineering-ai-agents/` (plan en
`fuentes/engineering-ai-agents/plan-consola.json`, 53 escenas; narración `em_alex` ~9:20).
La guía companion usa la paleta `consola` (verde) que ya está en el dict `PAL` de
`bin/make_guide.py`.
