# La composición

Las dos plantillas de `assets/` (`plantilla-horizontal.html` y `plantilla-vertical.html`) ya traen todo esto montado y pasan `lint` y `check` limpias. Partir de ellas.

Un video es un HTML. El DOM declara los tiempos con atributos `data-*`, GSAP anima sobre una línea de tiempo en pausa, y el framework controla la reproducción de los medios.

## Estructura mínima

```html
<div id="root" data-composition-id="main" data-start="0" data-duration="41.5"
     data-width="1080" data-height="1920">
  <div id="sc1" class="scene">…</div>
  <div id="sc2" class="scene">…</div>
  <audio src="assets/audio/clip.wav" data-start="0" data-duration="39.5"
         data-track-index="9" data-volume="1"></audio>
</div>
```

El div raíz es el único que lleva `data-composition-id`. Las escenas son divs normales apilados en absoluto.

## Atributos

| Atributo | Obligatorio | Valor |
|---|---|---|
| `data-start` | sí | Segundos, o referencia a otro clip |
| `data-duration` | en div, img y composiciones | Segundos. El medio lo deduce si es audio o video |
| `data-track-index` | sí | Entero. Dos clips en la misma pista no se solapan |
| `data-media-start` | no | Desplazamiento dentro del origen |
| `data-volume` | no | 0 a 1 |

`data-track-index` no controla el apilado visual. Eso es `z-index`.

## Visibilidad de escenas

La escena 1 se ve por defecto y **no** lleva `opacity: 0`. Las demás sí, en el contenedor. GSAP las revela en la transición. El `z-index` va ascendiendo: escena 1 en 1, escena 2 en 2, y así.

## Mapa de tiempos

Con el clip cortado en el segundo 6.85 del original:

```
tiempo_composicion = tiempo_audio - 6.85
```

Escribir la tabla completa de frases antes de tocar el HTML. `assets/beats.py` la saca del `transcript.json`:

```bash
python3 beats.py transcript.json --offset 6.85          # limites de escena
python3 beats.py transcript.json --offset 6.85 --groups # bloques de subtitulo
python3 beats.py transcript.json --offset 6.85 --word tendones
```

**En habla continua las frases salen enormes.** Una prédica o una entrevista traen poca puntuación y casi ninguna pausa larga, así que un bloque puede durar veinte segundos. Ahí los límites de escena no salen de `--groups` ni de las frases: se buscan palabra por palabra con `--word`, que da el instante exacto en que se pronuncia.

Y cuando un elemento ilustra una palabra concreta, se ancla en esa palabra, no en el arranque de la frase que la contiene.

Cada transición se coloca para que **termine** cuando arranca la frase siguiente. Con transiciones de 0.4 s y una frase que empieza en el 13.10, la transición va en el 12.70.

## Transiciones

Obligatorias entre escenas. Nunca un corte seco. `old` es la escena que sale, `new` la que entra, `T` el instante de inicio.

**Empuje horizontal**
```js
tl.to(old, { x: -1920, duration: 0.5, ease: "power3.inOut" }, T);
tl.fromTo(new, { x: 1920, opacity: 1 }, { x: 0, opacity: 1, duration: 0.5, ease: "power3.inOut" }, T);
```

**Empuje vertical** — igual con `y` y la altura del lienzo.

**Enfoque**
```js
tl.to(old, { filter: "blur(15px)", duration: 0.5, ease: "power1.in" }, T);
tl.to(old, { opacity: 0, duration: 0.3, ease: "power2.in" }, T + 0.25);
tl.fromTo(new, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, T + 0.25);
```

**Disolución con desenfoque**
```js
tl.to(old, { filter: "blur(10px)", scale: 1.03, opacity: 0, duration: 0.5, ease: "power2.inOut" }, T);
tl.fromTo(new, { filter: "blur(10px)", scale: 0.97, opacity: 0 },
  { filter: "blur(0px)", scale: 1, opacity: 1, duration: 0.5, ease: "power2.inOut" }, T + 0.1);
```

**Compresión**
```js
tl.to(old, { scaleY: 0, transformOrigin: "center top", duration: 0.34, ease: "power3.inOut" }, T);
tl.fromTo(new, { scaleY: 0, transformOrigin: "center bottom", opacity: 1 },
  { scaleY: 1, opacity: 1, duration: 0.34, ease: "power3.inOut" }, T + 0.06);
tl.set(old, { opacity: 0 }, T + 0.4);
```

**Fundido** — el `opacity` de siempre.

En vertical las transiciones van más rápidas, 0.34 a 0.4 s. En horizontal, 0.5 s.

Todo `fromTo` sobre una escena oculta tiene que llevar `opacity: 1` también en las vars de destino. Si no, el lint marca `gsap_cold_seek_hidden_fromto_missing_reveal` y el render en frío la deja invisible.

## Entradas y salidas

Cada elemento entra con su propio `gsap.from()`. Si una escena tiene cinco elementos, lleva cinco entradas.

Ninguna escena lleva salida, salvo la última. La transición es la salida. Un `gsap.to(..., {opacity: 0})` antes de la transición vacía la escena y la transición dispara sobre negro.

La última escena sí puede fundir a fondo con una tapa:

```html
<div id="tapa" style="position:absolute; inset:0; background:var(--bg); opacity:0; z-index:90"></div>
```

## Guardarraíles de animación

- La primera animación arranca en 0.1-0.3 s, nunca en cero exacto
- Al menos tres curvas distintas por escena
- Titulares de 60 px para arriba, cuerpo desde 20 px, en horizontal
- `font-variant-numeric: tabular-nums` en columnas de cifras
- Nada de degradados lineales a pantalla completa sobre fondo oscuro plano: el H.264 los escalona. Un velo sobre video sí sirve, la imagen tapa el escalonado (ver `variantes-con-imagen.md`)
- Sin `repeat: -1`. La repetición se calcula: `Math.ceil(duracion / ciclo) - 1`

## Lo que rompe el render

1. Olvidar el registro en `window.__timelines`
2. Sacar el audio del `<video>` en vez de un `<audio>` aparte
3. `data-layer` o `data-end`, que no existen
4. Animar las dimensiones de un `<video>` en vez de las de un envoltorio
5. Llamar a play, pause o seek sobre un medio
6. Construir la línea de tiempo dentro de código asíncrono
7. `gsap.set()` sobre elementos de escenas posteriores, que aún no están en el DOM. Usar `tl.set(selector, vars, tiempo)` dentro de la línea
8. `<br>` en el texto. El salto forzado no cuenta el ancho real y provoca solapes. Dejar que envuelva con `max-width`

## Capas y desbordamiento

El fondo de cada escena va en la propia escena, no en el `#root`. Un `background` en el div raíz queda limitado a su ventana de tiempo.

Los elementos que salen del lienzo a propósito (resplandores, cifras dentro de una máscara) se marcan con `data-layout-allow-overflow`, o `check` los reporta como avisos.

## Motion graphics con bloques del catálogo

`npx hyperframes catalog --json` lista cerca de 400 piezas; `npx hyperframes add <nombre>`
copia una al proyecto. Hay dos formas: **bloques** (`compositions/x.html`, se montan
con `data-composition-src`) y **componentes** (`compositions/components/x.html`,
unos se montan igual y otros, como `simulated-cursor`, se pegan en la escena).

Para videos de esta serie se usan solo los que son SVG, CSS o canvas 2D, sin 3D ni
shaders. `bin/full_video.py` los monta desde el plan:

```json
"graphics": [{"src": "compositions/components/conic-progress-ring.html",
              "box": [1060, 170, 720, 720], "at": "40 minutos",
              "vars": {"progress": 100, "label": "40"}}],
"slots": {"browser-device-stage-screen": "graficos/pantalla-llamada.html"},
"cursor": {"from": [1700, 1000], "to": [1500, 760], "move_at": "los demás", "click_at": "exactamente"}
```

`at` es la palabra que monta el gráfico, `cues` son palabras que el gráfico recibe
como segundos desde su inicio, y `cue_vars` pasa un cue a una variable propia del
componente (`"swap_at": [0, 0.6]`: medio segundo después del cue 0).

Lo que costó encontrar:

- **El contenedor necesita el mismo `data-composition-id` que el bloque**, o lint da
  `host_missing_composition_id`.
- **Los componentes traen su propia duración y no heredan la del contenedor.** El
  anillo desaparecía a los 4 s y la ventana a los 5. Hay tres sitios en la copia
  local: el `data-duration` del `#root`, el del clip interno (`data-duration="4"` en
  un div dentro del template) y el valor de respaldo del script, que es el que
  manda porque el runtime quita el `data-duration` del root al montarlo. En la
  ventana, además, `data-composition-duration` en el `<html>`.
- **Los colores salen de tokens**: `--brand`, `--surface`, `--fg`, `--border`,
  `--font-display`, `--font-body`. Se ponen en el `style` del contenedor y el
  componente queda en tinta, hueso y latón sin tocar su código.
- **El bloque `world-map` baja el mapa de internet y registra la línea de tiempo
  después.** No se usa tal cual: `bin/map_paths.mjs` proyecta la región una vez con
  d3-geo y `bin/connect_map.py` escribe un SVG fijo con los países, arcos y el punto
  común. Al encuadrar, dos esquinas (`MultiPoint`); con un polígono d3 tomó el
  complemento y encuadró el mundo entero.
- **Coordinar el clic y el cambio de pantalla.** Si ocurren en el mismo instante, el
  cuadro del clic cae en el fundido de la ventana y se ve vacía. Primero el clic,
  el cambio 0.6 s después.
- **El cursor se coloca por cálculo**: la ventana mide `min(82cqw, 126cqh)` con
  proporción 16:10 centrada en su caja; el botón está en el contenido del slot. Se
  verifica con una captura en el segundo del clic.

Después del prototipo, el video completo usó diez gráficos. Lo que se sumó:

| Escena | Pieza | Cómo |
|---|---|---|
| Opciones | `notification-stack` | montado; `cues` con las palabras de cada tarjeta; `scale` 1.7 |
| Campo con número | `input-feedback` | pegado (`paste`): textos por `replace`, colores por `css`, animación en `tl` |
| Calendario | `native-notification-pop` | montado; `scale` 1.7 |
| Audio y cámara | `toggle-flip` ×2 | montado; `tokens: {"surface": "#3a3d44"}` |
| Invitar | `chat-thread` | montado; `messages` con `sent:` y `recv:` |
| Grabar | `camcorder-hud` | montado a pantalla completa sobre la foto |

- **`bin/fit_component.py <archivo> 60`** ajusta la duración en todos los sitios de
  una vez. `chat-thread`, además, trae `var duration = 12;` escrito en el script.
- **Los componentes pegados leen sus variables del documento anfitrión**, que no
  las tiene, y vuelven a sus textos por defecto. Por eso se cambian con `replace`
  sobre la copia, que toca el marcado y los valores por defecto a la vez.
- **Muchos componentes son pequeños en una caja de 16:9.** `scale` en el gráfico
  aplica `transform: scale()` al contenedor sin tocar el componente.
- **Tokens que chocan.** En `toggle-flip` el botón y la pista usan `--surface`: con
  la paleta oscura desaparecen los dos. Se cambia el botón a `--fg` en la copia y la
  pista recibe un `--surface` más claro solo en ese gráfico.
- **Un link card de `chat-thread` se ve como miniatura de video** (degradado verde
  con botón de play). Para un enlace, mejor un mensaje `sent:` con la dirección.
- **Las anclas dependen de la voz.** Con otra narradora el mismo plan puede fallar:
  «pizarra» se transcribió «pisaba» y «grabar la reunión» como «lavar». Para el
  montaje de un gráfico se busca desde 1 s antes del límite de la escena, porque la
  frase puede empezar justo antes.

## El clip original dentro de un marco, con su propia voz

Para una charla larga que ya tiene audio, el montaje no necesita narración nueva:
a la izquierda van los puntos, a la derecha el propio clip dentro de un marco de
dispositivo. En el plan, la escena lleva:

```json
"video": {"src": "assets/video/video.mp4", "box": [1230, 250, 610, 570]}
```

`full_video.py` monta el `<video>` con `data-media-start` igual al inicio de la
escena, así que la imagen siempre va con lo que se oye, y anima el marco, nunca el
`<video>`.

- **La forma del marco la manda el material, no el gusto.** Con una grabación de
  pantalla cuadrada, un marco vertical de teléfono recorta los lados y se come
  palabras. Se muestra entera (`object-fit: contain`) y el marco se ensancha hasta
  que el contenido se lee.
- **Nada de rellenar con una copia borrosa del mismo video.** Se ve bien, pero el
  lint avisa `duplicate_media_discovery_risk` y son dos decodificaciones del mismo
  clip largo. Un fondo degradado dentro de la pantalla resuelve igual.
- **La entrada y la deriva del marco no pueden solaparse**: la deriva empieza
  cuando la entrada ha aterrizado, o salta `overlapping_gsap_tweens`.
- **Un demo de pantalla vertical completo** (grabación 9:16 de ~392×850) va en un
  móvil a la derecha con `"box": [1380, 80, 430, 920]` y el texto a la izquierda; se
  pone el `video` en **cada** escena (data-media-start = inicio de la escena → el clip
  corre continuo y siempre sincronizado).
- **La piel es intercambiable.** `full_video.py` lee `plan["style"]`, así que la charla
  no tiene por qué ser tinta/hueso/latón: hay skins oscuros/marca (`emporio-charla-wide.css`
  negro+mostaza, `consola-charla-wide.css` verde terminal). Ver `estilo-emporio.md`.

## Sonido sin biblioteca de efectos

`bin/sfx_bed.py` sintetiza los tres sonidos que hacen falta y los mezcla bajo la
voz: un barrido de ruido filtrado para las transiciones, un toque corto para cada
punto que aparece y una subida lenta antes de un cambio de sección. Todo con
semilla fija, así que dos ejecuciones dan el mismo archivo.

Los tiempos no se escriben a mano: se genera el proyecto una vez, se leen del
`index.html` los límites de escena, los `tl.from` de cada punto y los `cues` de los
componentes, y con eso se arma la lista de eventos. En una charla de once minutos
salieron 23 barridos, 36 toques y 6 subidas, a -23 dB bajo la voz.

## La paleta vive en el plan

Cambiar el color de acento no es tocar solo la hoja de estilo: los componentes del
catálogo reciben sus colores por tokens y las piezas pegadas los llevan escritos en
su CSS. `full_video.py` acepta `"tokens"` en el plan y los fusiona con los de la
serie, de modo que un cambio de paleta llega también a las tarjetas y los iconos.

**El contraste decide el color, no el gusto.** Sobre el fondo tinta `#14161a`:
oro `#c9a227` 7.5:1, fucsia `#ff4fa3` 6.0:1, rosa `#ff8ab4` 8.2:1, y vino
`#7b2a3d` solo 1.9:1, que no llega al mínimo de 4.5:1 y no sirve para texto. Un
tono oscuro como el vino sí funciona al revés, como fondo de tarjeta con texto
hueso encima (7.4:1).
