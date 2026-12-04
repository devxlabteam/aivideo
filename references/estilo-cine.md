# El corte cinematográfico («cine»)

Cuando el usuario dice **«cine»**, **«corte cinematográfico»** o **«como el de
mision-amazon-cine»**, pide esta gramática. No es el corto editorial de siempre —foto a
sangre, velo oscuro y columna de texto— sino un montaje por capas con textura de
película y anotación dibujada a mano.

Sale de analizar un reel de motion graphics hecho con Remotion (la historia de Netflix y
Blockbuster) el 16 sep 2026. El primero fue `cortos/mision-amazon-cine/`; el segundo,
`cortos/mision-apple-cine/`, es el que se describe aquí entero porque está mejor
resuelto y se construyó reutilizando el primero literalmente.

## Qué lo define

Cinco cosas, y si falta alguna deja de leerse como cine:

1. **Escenas por capas con paralaje.** Placa de fondo, recorte del sujeto y sombra
   proyectada, cada una moviéndose a distinta velocidad. Es lo que da profundidad a una
   imagen fija. Una escena puede ser solo placa, pero al menos dos tienen que ir en capas.
2. **Los cortes caen en los silencios medidos**, nunca donde el guion parece pedirlo.
3. **Rótulos anclados a la palabra**, sacados de la transcripción, alternando serif en
   cursiva para la frase y condensada gigante para la palabra.
4. **Marcas dibujadas a mano** —lazo, subrayado, tachado— que se trazan sobre el rótulo.
5. **Capa de película encima de todo**: sándwich de texturas, grano, líneas de barrido,
   viñeta y trepidación de puerta.

## Cómo se construye

**No se escribe desde cero.** Se copia `cortos/mision-amazon-cine/index.html`, se le
quitan los `data-hf-id` (son del Studio de ese archivo) y se conservan tal cual el
`<style>`, los tres filtros SVG y el bloque de ayudantes `hwHash` / `hwMarkPath` /
`setMark` / `markOn` / `hwOnUpdate` / `hwBoil` / `capIn` / `capOut`. Encima se escriben
las escenas nuevas. Así se hizo apple-cine y es la vía rápida y sin sorpresas.

### 1 · Los cortes

Se miden los silencios reales del clip con el umbral **anclado al suelo de ruido**,
percentil 10 de la energía en ventanas de 50 ms, más 17 dB. Un umbral fijo no sirve: en
`clips/apple.wav` el suelo estaba en −42.5 dB, el umbral salió en −25.5 y aparecieron 14
pausas; a −38 dB fijo solo salían dos.

Los cortes son **visuales**: el audio es un solo archivo continuo, así que un corte no
parte ninguna palabra. Aun así se ponen en los silencios, que es lo que da el ritmo.

### 2 · Las imágenes

ComfyUI con Juggernaut-XL v9. Las **placas** usan el estilo `scene` por defecto. Los
**sujetos a recortar** llevan `"style": "cutout"` en el spec, que los genera en clave
alta, y después `bin/cutout.py`. Ver `audio.md` y la memoria del proyecto para las dos
trampas del recorte.

Cada recorte necesita **su propia copia** para la sombra (`mac.png` y `mac-sombra.png`),
y una placa que se repita en dos escenas necesita **otra copia con otro candidato**
(`pizarra.png` y `pizarra-2.png`). Si no, el lint canta `duplicate_media_discovery_risk`.

### 3 · Las escenas de apple-cine

Clip de 38.41 s, composición de 39.6 s con el audio rellenado con `apad`.

| # | Entra | Sale | Placa | Lo que se oye |
|---|---|---|---|---|
| 1 | 0.00 | 5.58 | `oficina` | «de la misma manera Apple, comenzaron con las computadoras» |
| 2 | 5.58 | 9.40 | `sala` | «las computadoras, las mac, las mac, las mac» |
| 3 | 9.40 | 15.10 | `banco` | «pero de momento salió el iPod, el iPhone, la tablet, el iPad» |
| 4 | 15.10 | 20.62 | `pizarra` | «comenzaron a ampliarse y decían: ¿en qué negocio podríamos estar?» |
| 5 | 20.62 | 23.85 | `discos` | «en iTunes, pues vamos a abrir iTunes» |
| 6 | 23.85 | 27.20 | `libros` | «vamos a abrir iBook» |
| 7 | 27.20 | 31.65 | `servidores` | «vamos a hacer una suscripción de iCloud» |
| 8 | 31.65 | 35.30 | `pizarra-2` | «ellos siguen pensando de esa manera» |
| 9 | 35.30 | 39.60 | `brote` | «estas compañías siguen creciendo» |

Qué es cada placa, por si hay que regenerarlas:

- `oficina` — escritorio ochentero con un ordenador beige apagado, disquetes al lado.
- `sala` — fila larga de monitores idénticos en fuga, todos apagados. Es el plano que
  sostiene el martilleo de «las mac, las mac, las mac»: la repetición se ve.
- `banco` — tablero de acero vacío bajo una luz cenital. Es un escenario, no un lugar:
  sirve para que aparezcan encima los tres aparatos recortados.
- `pizarra` — sala de reuniones con una pizarra llena de diagramas tenues y una silla
  vuelta. Es la escena de la pregunta.
- `discos` — pared de fichero con miles de casillas. Lee como catálogo, que es lo que
  hace falta para iTunes. (Punto flojo: lee más a archivo de biblioteca que a tienda de
  música.)
- `libros` — lomos de libros antiguos a contraluz.
- `servidores` — pasillo entre dos racks con filas de pilotos ámbar en fuga.
- `brote` — un brote verde en tierra oscura. Reaprovechado del corto original.

Los tres recortes de la escena 3 —`reproductor`, `telefono`, `tableta`— entran **uno por
palabra**, cada uno con su sombra, apoyados los tres en la misma línea de mesa (y=1440).

### 4 · Los rótulos

Diecinueve, todos anclados a la marca de la palabra. Dos registros:

- `.line` / `.line.sm` — Playfair Display cursiva 900, para la frase hablada.
- `.giant` / `.giant.fit` — League Gothic, para la palabra que carga el sentido. Con
  `.brass` cuando es un nombre propio: APPLE, iPOD, iPHONE, iPAD, iTUNES, iBOOKS, iCLOUD.

`capIn` los entra con opacidad, `y` y escala; `capOut` los saca. Nunca se quedan quietos.

### 5 · Las marcas

| Marca | Tipo | Caja | Semilla |
|---|---|---|---|
| `#m-apple` | ellipse | 560×258 | 4 |
| `#m-mac` | underline | 560×34 | 9 |
| `#m-ampliarse` | ellipse | 900×216 | 17 |
| `#m-itunes` | underline | 400×34 | 6 |
| `#m-ibooks` | underline | 452×34 | 11 |
| `#m-creciendo` | ellipse | 940×210 | 14 |

**El tipo de marca tiene significado.** El lazo rodea lo que importa; el subrayado
enfatiza; el tachado **niega**. En apple-cine se puso primero un tachado sobre LAS MAC y
estaba mal: ahí no se niega nada, es énfasis. Es subrayado.

### 6 · La capa de película

Va encima de todo, en `.film`, con `z-index: 600`:

```
.tex-a   feTurbulence 0.011 / 3 octavas · overlay    · opacidad 0.07
.tex-b   feTurbulence 0.24  / 2 octavas · soft-light · opacidad 0.11
.grain   feTurbulence 0.62  / 1 octava  · overlay    · opacidad 0.10, inset -48px
.scan    franjas de 1.6px al 16 %
.edge    desenfoque de borde con máscara radial
.vig     viñeta radial
```

**Los tres `feTurbulence` llevan `<feColorMatrix type="saturate" values="0"/>` detrás.**
Sin eso el grano sale manchado de verde y morado y se come la imagen.

La trepidación de puerta y el hervido de las marcas salen de `hwBoil`, que reencuadra en
escalones de fotogramas en vez de interpolar:

```js
hwBoil(tl, ["#stage"],    { amp: 1.6, rot: 0.035, frameDrop: 2, seed: 21 });
hwBoil(tl, [".hw-mark"],  { amp: 1.4, rot: 0.34,  frameDrop: 3, seed: 5 });
hwBoil(tl, ["#grain"],    { amp: 30,  rot: 0,     frameDrop: 2, seed: 33 });
```

**`hwBoil` reescribe `x`, `y` y `rotation` en cada actualización de la línea de tiempo.**
Cualquier `gsap.set` sobre un elemento hervido —por ejemplo lo que inyecta el Studio al
arrastrarlo— se pierde en el render. Esas posiciones van en el CSS, en `left` y `top`.

### 7 · El sonido

`bin/sfx_bed.py` con un `sfx.json`: whoosh en cada corte, tick en cada marca que se
traza y en cada aparición de un recorte, riser entrando al giro final. En apple-cine son
18 eventos. Después se mide el MP4 con `ebur128`, nunca el WAV — ver `audio.md`.

## Verificación

Lo de siempre, `verificacion.md`, con dos cosas propias de este corte:

- `check` reporta pocas comprobaciones de texto porque los rótulos están apagados en los
  puntos de muestreo. Hay que forzarlo: `check --at` con los instantes en que hay rótulo.
- Las capturas son obligatorias. En apple-cine destaparon que el recorte de la Mac se
  superponía al ordenador que la placa ya traía y se veían dos máquinas. El lint y el
  check daban verde.
