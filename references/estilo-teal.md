# El estilo teal («teal», «presentación»)

Cuando el usuario dice **«teal»**, **«el de la plantilla»**, **«como fe con fundamentos»** o trae
**una imagen de una plantilla de presentación** y pide un video con ese diseño, pide
esta gramática. Es horizontal, 1920×1080, y sirve para el **video completo**: la voz
es la grabación original entera y la imagen se reemplaza por paneles de la plantilla
con la toma original dentro, clips de Pexels y gráficos animados.

Sirve para dos cosas distintas: una charla larga (el estudio bíblico) y **un tutorial
de pantalla** (`completos/limpiar-cache/`, cómo limpiar el caché del navegador). En el
tutorial la escena que más trabaja es `howto`: los pasos entran uno a uno cuando se
nombran, junto a la pantalla ya acercada a lo que se está enseñando.

Nació el 22 sep 2026 con un estudio bíblico de 19 minutos grabado en vertical: la
cámara sobre las páginas de la Biblia, 478×850 y subtítulos morados quemados. El
piloto de 75 s está en `completos/la-cena-piloto/` y el video completo en
`completos/fe-con-fundamentos/`.

## Un design system sacado de una imagen

No hace falta Claude Design ni Figma. De la imagen salen tres cosas y las tres se
miden, no se adivinan:

- **Paleta: por histograma, no por píxel suelto.** Muestrear coordenadas a mano falla
  porque cae en texto o en degradados. Lo que funciona es contar los píxeles
  saturados redondeados a pasos de 6 y quedarse con los más frecuentes:

  ```python
  c = Counter()
  for r, g, b in im.getdata():
      if b - r > 30:                  # el tono de la plantilla; ajustar al acento
          c[(r//6*6, g//6*6, b//6*6)] += 1
  ```

  La tinta sale igual, recortando el titular y contando los píxeles con `max < 90`.
  El resultado de esta plantilla: `#36849C`, `#78BAD2`, `#96CCD8`, gris de panel
  `#F3F4F4`, gris de marco de foto `#CACACA` y tinta `#242A30`.
- **Tipografía:** se identifica a ojo y se busca en la lista de las 18 que se
  incrustan (ver `tipografia.md`). Esta plantilla era Poppins. Para el texto citado
  se cruzó con EB Garamond en cursiva, que pide un texto bíblico.
- **Gramática:** qué hace la plantilla con las fotos, las cifras y las listas. Aquí:
  círculos con aro blanco como marco de foto, paneles que parten el cuadro, bloques de
  color apilados, cifras grandes y tarjetas numeradas.

**Un teal de marca no sirve para texto pequeño.** `#36849C` sobre blanco da 4.2:1 y
no llega al 4.5 que pide `check` para texto normal. Se añade una variante oscura del
mismo tono (`--teal-ink: #2A6D82`) para rótulos y notas, y el teal de marca se reserva
para titulares y superficies.

## El generador

`bin/teal_video.py <plan.json> <proyecto>` escribe el proyecto entero: el
`index.html`, un clip cortado a medida por cada escena y la pista de voz. La hoja de
estilo es `plantilla/teal-wide.css`.

Con `DRY=1` solo resuelve los tiempos, sin codificar nada. Hay que usarlo mientras se
escribe el plan: un plan de 65 escenas tarda un segundo en resolverse y 45 en
codificarse.

**Teal también sirve faceless**, sin grabación original: para un explainer narrado con
voz TTS (`hombre2`) sobre un video ajeno (p. ej. destilar un podcast). Ahí el `source` del
plan es el propio `voice.wav` que sale de `bin/narrate.py` —el generador le saca la pista y
la vuelve a normalizar— y las escenas usan **solo `clip` (Pexels) y gráficos**
(`count`, `stack`, `grid`, `timeline`, `statement`, `verse`), nunca `screen` ni `bible`.
Conviene una escena teal por escena de narración (1:1), con el `from` en las primeras
palabras de cada beat. Ojo: Whisper transcribe los números en cifras («ochenta» → «80») y
fusiona la Y inicial («Y no» → «Yno»), así que los `from`/`at` se anclan en palabras que
existan tal cual en el transcript, no en números ni en la Y de arranque. Ejemplo:
`ventas-enterprise` (18 escenas, 10 con Pexels, 8 gráficos).

Para el `transcript.json` de una voz TTS **no se transcribe el `voice.wav` entero** (Whisper
deriva en pistas largas — ver la tabla de abajo). Como `narrate.py` deja un `voz/scenes/<id>.wav`
por beat y un `voz/timing.json` con el `start` de cada uno, se transcribe **cada escena por
separado** (corta, sin deriva) y se le suma el `start` de su beat a cada palabra; el
`silencios.tsv` sale de un `silencedetect` sobre el `voice.wav` completo. Así el anclaje por
`from` cae exacto aunque el video dure diez minutos. Ejemplo: `agentes-ia-ventas` (53 escenas,
11 capítulos con divisor numerado, ~7:10, estilo anaranjado).

**Tres niveles de una misma fuente.** De un mismo material salen tres cortes distintos, y
cada uno va en su propia carpeta (una variante nunca pisa a la otra):

- **corto / teaser** — un tramo, ~3 min. Vende, no enseña.
- **completo** — condensado, cubre el arco en un punto por sección, ~7 min.
- **detallado / full detail** — cubre **todas** las etapas de la fuente a fondo, ~10-14 min.
  Ojo: **el largo lo dicta el contenido, no la estimación** —64 beats a `speed` 0.84 dieron
  10:14, no los 13 estimados; contar palabras (≈ 3.6 palabras/seg con las pausas) da mejor.

En el **detallado**, para que un video de diez minutos respire, cada etapa entra con un
**divisor-capítulo**: una escena `statement` **sin media** con el número de la etapa en el
`mark` (el disco), `eyebrow` «PASO N», el título de la etapa en `h`, y el primer punto como
nota. Así los pasos se leen como capítulos numerados. Entre divisores, alternar `clip`
(Pexels) en los beats de acción/ejemplo y gráficos (`count`, `verse`, `mark`) en cifras y
one-liners. Antes de narrar, reformular los términos en inglés que Kokoro masca
(*due diligence, forward-deployed, checkbox, redlines, sandbox, enterprise, pincer*).

El detallado se acompaña de forma natural con la **guía / playbook en HTML** (paso por paso,
con preguntas y respuestas): ver `guia-companion.md`. Ejemplos: `ventas-enterprise-full`
(47 escenas, 7:32, completo) y `ventas-enterprise-detallado` (64 escenas, 10:14, los 15 pasos
con divisor numerado).

**Todo video largo (completo y detallado) cierra SIEMPRE con un slide de créditos.** Es la
última escena, tipo `closing`, y da crédito a la fuente en el `eyebrow`
(«Basado en <autor> · <organización> · <programa>», p. ej. «Basado en Jason Lemkin · SaaStr ·
Lenny's Podcast»); el `h` lleva la frase que se queda y el `sub` el resumen accionable. No es
opcional: da crédito al autor original y credibilidad al video. Ancla su `from` en el último
beat de la narración (no hay audio extra después), así que el cierre monta sobre esa última
frase. Ejemplos: `agentes-ia-ventas` (Jason Lemkin) y `escalar-enterprise` (Jen Abel).

Cada escena empieza en una frase (`from`) y cada elemento aparece en otra (`at`). El
generador busca las dos en la transcripción y **coloca el corte dentro del silencio
medido** justo antes de la frase, sin fiarse del instante que da Whisper. Las listas
(versículos, notas, barras, paradas del mapa) se buscan **en orden**: cada frase
después de la anterior, para que «conforme a las Escrituras», que se dice tres veces,
caiga en la aparición correcta. Si una frase no aparece tal cual, se ancla en su
palabra más larga y avisa con `note`. Si tampoco aparece esa palabra, avisa con
`MISSING`.

| Tipo | Qué es | Campos |
|---|---|---|
| `title` | Portada de sección: titular grande, flecha y chips, panel en degradado y círculo con metraje | `eyebrow`, `h`, `sub`, `sub_at`, `chips` |
| `verse` | Texto citado frase a frase en Garamond; `hl` lo pone en bloque teal. Con `bible` va en círculo sobre panel teal, con `clip` en media pantalla, sin `media` como cita con comillas | `ref`, `lines`, `tag` |
| `names` | Dos o tres círculos unidos por `=` (o por `sym`) | `h`, `items` (`text`, `cap`), `note` |
| `card` | Metraje a sangre y tarjeta blanca; cada línea puede traer su propio `clip`, que entra con un barrido | `eyebrow`, `lines` |
| `timeline` | Línea con nodos numerados y huecos «?» para lo que aún no se ha dicho | `h`, `nodes`, `slots` |
| `count` | Cifra que cuenta hacia arriba y una rejilla de puntos, con una fracción que se apaga | `number`, `pre`, `post`, `dots` |
| `ruler` | Año tachado y una regla de tiempo entre dos fechas; la regla vive a la derecha (x0=1000). **Dale siempre `media`**: sin ella la mitad izquierda (0–900) queda en blanco | `media`, `big`, `ticks`, `gap`, `box` |
| `stack` | Bloques de color apilados (los «objetivos» de la plantilla) junto a un círculo | `h`, `bars` |
| `statement` | Titular con notas y un recuadro. Con `media` lleva metraje; sin ella, un disco con `mark` | `h`, `notes`, `mark` |
| `grid` | Cuadrícula de celdas; `strike_at` tacha una | `h`, `items`, `cols`, `note` |
| `map` | Mapa real con paradas que se encienden y una ruta que se dibuja entre ellas | `h`, `stops`, `notes` |
| `howto` | Pasos numerados a la izquierda y la grabación de pantalla en una ventana de navegador a la derecha | `h`, `steps` |
| `closing` | Cierre en degradado teal; **slide de créditos obligatorio al final** de los videos largos, con la fuente en el `eyebrow` | `eyebrow`, `h`, `sub` |

Marcado del texto: `*acento*` y `|` para salto de línea. Nada más.

## El metraje

- **La grabación de pantalla, en una ventana.** `{"screen": true}` corta el original
  en los mismos segundos de la escena. Con `"crop": [x, y, w, h]` se acerca a una zona
  concreta —un menú, un diálogo— en coordenadas del original. Para medirlas, se saca el
  fotograma y se le dibuja encima una rejilla con PIL cada 240×135 px; a ojo no salen.
  Un recorte tiene que ser 16:9, porque la ventana lo es. Sin `crop`, un 1920 entero
  dentro de una ventana de 960 deja los menús al 50 %: legible, pero justo.
- **El marco solo cuando es pantalla.** Un clip de Pexels dentro de una ventana de
  navegador con sus tres botones se lee como si fuera una captura. Va en la misma caja,
  pero sin la barra.
- **La toma original, en círculos.** `{"bible": true}` corta el original en los mismos
  segundos de la escena, así que el círculo enseña justo la página que se está leyendo.
  El recorte es cuadrado y **por encima de los subtítulos quemados**: `crop=478:478:0:30`
  en un vertical de 478×850 cuyos subtítulos caen hacia el 68 % de la altura. Ampliar
  esa toma a media pantalla la deja blanda; en un círculo de 540 px aguanta.
- **Pexels, cortado a medida.** El generador estira o repite cada clip hasta la
  duración exacta de su escena: si el clip alcanza, lo corta; si alcanza con hasta
  2.4× de cámara lenta, lo ralentiza; si no, lo encadena hacia delante y hacia atrás.
  Cachea por nombre y duración, así que regenerar solo recodifica lo que cambió.
- **Mirar el clip, no solo la miniatura.** Un clip de «coins in hand» traía monedas
  con el logo de Bitcoin y otro, a los seis segundos, un niño con un frasco. La hoja
  de contactos no lo enseña. Antes de renderizar, una captura por escena.
- **Los mapas, con geografía real.** `bin/map_paths.mjs` proyecta la región y el
  generador la pinta en gris claro, sin fronteras marcadas, para que no se lea como
  un mapa político de hoy. Las dependencias (`d3-geo`, `topojson-client`,
  `world-atlas`) no están en el repositorio: se instalan en un directorio temporal y se
  copia el script allí.

## Transiciones

Dos barras, una teal pálida y otra teal, barren el cuadro en cada corte. La dirección
rota entre izquierda, derecha y abajo para que 65 cortes no se vean iguales. El corte
cae con el cuadro cubierto, así que las escenas pueden cambiar de fondo sin fundido.

## Lo que costó tiempo

| Problema | Qué pasa | Arreglo |
|---|---|---|
| Transcribir 19 minutos de una vez | Whisper se saltó los primeros 20 s enteros y hacia el minuto 3 iba un segundo tarde | Cortar en tramos de ~60 s por silencios medidos, transcribir cada uno y sumar su desplazamiento |
| Titular de portada a 150 px | «resurrección» parte en tres líneas y pisa los chips | Tamaño calculado por la línea más larga; titular, subtítulo y chips en una sola columna que fluye |
| Pasos de dos o tres líneas con separación fija | Se montan unos encima de otros | La separación se calcula por líneas: ~28 caracteres por línea en la columna de 616 px |
| Texto dentro de un círculo | «José Barsabás» o «Manos y pies» se salen | Tamaño calculado por el diámetro |
| Emoji como marca (✋, 👁) | El renderizador no garantiza la fuente | Palabras: «Manos y pies», «Lo vieron» |
| `color` añadido a un `style` sin `;` | Regla inválida: rótulo blanco que sale teal sobre teal | Unir con `; ` |
| Acento teal dentro de una celda teal | Invisible | Blanco subrayado |
| Voz mono normalizada a −17 | El MP4 salió a −17.6, no a −14 | Medir el MP4 con `ebur128` y pasar `loudnorm=I=-14` al audio con `-c:v copy` |
| Una sola pasada de `loudnorm` sobre el MP4 | Se queda corta (−15.0 en el tutorial) y, al corregir a ojo con `volume`, el pico sube a −0.2 dBFS | Dos pasadas: medir con `print_format=json` y volver a pasar `loudnorm` con los `measured_*` y `linear=true` |
| **Un solo clip de Pexels en HDR** (`ruinas.mp4` venía en HLG, `arib-std-b67` / bt2020, aunque fuese de 8 bits) | El render entero cambia a la ruta de composición HDR por capas (`hasHdrContent: true`, `useLayeredComposite: true` en el registro). Resultado: teal lavado desde el primer fotograma, rótulos de cada escena que se quedan encima de las siguientes, y 2 h de render para 19 min. `check` y `snapshot` salen perfectos, porque no pasan por esa ruta | Comprobar `color_transfer` de cada fuente con `ffprobe`; el generador ahora se niega a usar un clip HDR y lo nombra. Sin `zscale` ni `libplacebo` en el ffmpeg local no hay mapeo de tonos decente: se cambia el clip. Las salidas llevan `-color_primaries bt709 -color_trc bt709 -colorspace bt709` |
| `immediateRender: false` en las propiedades de **origen** de un `fromTo` | GSAP lo ignora ahí: cada barrido pinta su estado inicial al construirse. En un render que empieza en el 0 salió el cuadro tapado de teal en el primer segundo | Va en las propiedades de **destino**: `tl.fromTo(el, from, { ..., immediateRender: false }, t)` |
| Clips con el GOP por defecto de x264 (un fotograma clave cada 8.3 s) | El compilador avisa `sparse keyframes` y advierte de fotogramas congelados | `-g 30 -keyint_min 30` al codificar cada clip |

## Verificación

`check` pasa con esto, pero no basta. Lo que encontró los fallos fue **una captura por
escena al 75 % de su duración**, sacada de `timing.json`:

```bash
AT=$(python3 -c "import json;t=json.load(open('timing.json'));print(','.join('%.1f'%(x['start']+0.75*(x['end']-x['start'])) for x in t))")
npx hyperframes snapshot --at $AT
```

**Leer la ruta de captura antes de esperar dos horas.** El registro del render trae una
línea `capture_strategy` a los ~30 s. Si dice `hasHdrContent: true` o
`useLayeredComposite: true` y el video no tiene HDR a propósito, se cancela y se busca
el clip culpable.

**Las capturas no bastan para un video largo.** `snapshot` busca cada instante desde
cero en una página nueva; el render reparte el video entre workers que avanzan fotograma
a fotograma. Un estado que se filtra entre tweens solo aparece en el render. Antes del
render completo se renderiza una copia recortada a unos 200 s (misma página,
`data-duration` del root cambiado, `HF_VIDEO_COVERAGE_THRESHOLD=0` porque los clips
posteriores quedan fuera) y **se miran fotogramas del MP4**, no del Studio. Después del
completo, lo mismo: una hoja con un fotograma cada 30 s.

Para un video largo, el render necesita
`PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS=1500` y memoria para los
trabajadores: `NODE_OPTIONS=--max-old-space-size=8192`.

**Ojo con el disco.** El caché de extracción de frames de hyperframes
(`$TMPDIR/hyperframes-extract-cache-*`) crece hasta un par de GB en un render de
~7-8 min con muchos clips, y si el disco se llena el render **falla al cerrar el MP4**
(`No space left on device`, «Conversion failed») después de haber gastado los 11 min.
En un disco justo, renderizar con `--frames-cache-dir off` (los frames se extraen al
workdir y se limpian al terminar) o vaciar el caché antes. Y si un render se cae a la
mitad, deja procesos `hyperframes`/`producer` huérfanos y un `renders/work-*`: matarlos
y borrar ese work-dir antes de reintentar.
