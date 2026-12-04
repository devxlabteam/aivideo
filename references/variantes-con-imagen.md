# Variantes con imagen: cara y pantalla

El pipeline de cortos nace solo con audio y gráficos. Cuando el video original
tiene imagen que aporta (la persona hablando a cámara, una pantalla que se lee en
vertical) se hace **otra versión** del mismo corto que intercala esa imagen con
las escenas gráficas. Probado sobre cuatro cortos del mismo canal.

**Una variante nunca sustituye a la anterior.** Se escribe en un archivo nuevo
(`compositions/with-footage.html`, `with-screen.html`,
`with-screen-gradient.html`) y se renderiza con su propio nombre. El usuario
compara y elige; si se pisa la versión que ya vio, se pierde la comparación.

Tampoco se regenera el `index.html` de un proyecto que el usuario ya tocó en el
Studio: sus cortes y ajustes viven ahí.

## Bajar el video

```bash
yt-dlp -f "bv*[width<=1080][ext=mp4]+ba[ext=m4a]/b" -o video.mp4 URL      # vertical
yt-dlp -f "bv*[height<=2160]+ba/b" -o video.mp4 URL                      # pantalla 4K
```

**En un video vertical se filtra por ancho, no por alto.** `height<=1080` en un
vertical de 1080×1920 descarta la versión buena y baja 360p sin avisar.

Las descargas 4K por HLS son largas y se cortan: lanzar `yt-dlp` solo, en segundo
plano, y no encadenarlo detrás de un `rm -f video.*`. En zsh un comodín sin
coincidencias aborta la línea entera antes de que `yt-dlp` arranque.

## Sincronizar la imagen con la voz

La voz del corto la compuso `cortar.py` con varios trozos y 0.35 s de ambiente
entre ellos. La imagen tiene que seguir exactamente esos cortes:

```bash
python3 bin/sincronizar.py fuentes/<carpeta> <slug> video.mp4 clips/<slug>.wav \
  cortos/<slug>/assets/video/footage.mp4 [--tail 0.8]
```

Corta los mismos trozos del video, alarga cada uno (menos el último) con el hueco
para que la imagen no salte antes de tiempo, mide el desfase de labios de cada
trozo contra la voz por correlación cruzada y vuelve a cortar el que se desvíe más
de 20 ms. Todo en cuadros exactos a 30 fps. Escribe solo video; el audio sigue
siendo la pista de voz aparte.

A partir de unos 60 ms la gente nota que los labios no van con la voz. Validado
metiendo un desfase de +60 ms a propósito: lo detectó y lo dejó en 0.

## Estructura

Se alterna imagen y gráfico, empezando y terminando por imagen cuando la hay de
cara: `cara / gráfico / cara / gráfico / cara`. Las escenas gráficas son las del
plan original; las de imagen ocupan los tramos donde lo dicho se entiende mejor
viéndolo.

En la sub-composición, cada `<video>` lleva su tramo:

```html
<video id="v1" src="assets/video/footage.mp4" data-start="13.09" data-duration="13.47"
  data-media-start="13.09" data-hf-media-start-basis="local"
  data-track-index="2" muted playsinline></video>
```

- `data-hf-media-start-basis="local"` quita el aviso `nested_media_start`.
- Rutas desde la raíz del proyecto (`assets/...`), nunca `../assets/`. El Studio
  resuelve contra la raíz y con `../` da 404.
- La pista de audio de la variante no puede compartir `data-track-index` con una
  que el usuario ya creó en el Studio (`duplicate_audio_track`). Mirar el
  `index.html` antes de numerar.

## Recortar una pantalla a vertical

Una grabación de escritorio de 3456×2160 no se lee entera en 1080 de ancho. Se
elige una **ventana** de la zona donde pasa lo importante y se escala para que
llene el cuadro.

Ventana de 996×1770 escalada 1080/996 → el `<video>` mide 3748×2342 y se desplaza:

```css
.screen video { position: absolute; width: 3748px; height: 2342px; top: -222px; }
.crop-chat video { left: -1442px; }   /* un left por zona de la pantalla */
```

El desplazamiento se calcula en la escala final: `left = -x_origen × 1080/996`.

Cuando la zona es más ancha que la ventana (un titular centrado de una web), el
recorte estrecho la corta por los lados. Entonces se usa una ventana ancha que
solo ocupa la parte de arriba del cuadro (1600×1733 a 0.675, 1170 px de alto) y
el texto va debajo.

Si la grabación hace scroll o salta a otra zona durante la escena, el recorte fijo
se queda mirando la pared: se anima un envoltorio que siga el movimiento en el
segundo exacto en que ocurre, sacado de mirar cuadros del original.

Todo recorte lleva un paneo lento durante la escena (unos 40-60 px y escala
1→1.04). Se anima el envoltorio, nunca el `<video>`.

## El texto sobre la imagen

Dos formas probadas. Las dos se quedan en el repertorio; el usuario elige.

**Franja sólida.** Un bloque de color de la paleta en `top: 1170px` con el titular
dentro. Se lee siempre, sobre cualquier cosa, pero tapa medio cuadro y se nota
que es un rótulo pegado.

**Degradado desde abajo.** Un velo que sube desde el borde inferior, cada vez más
transparente, con el titular encima. Se ve más integrado y deja ver más imagen.

```css
.scrim { position: absolute; left: 0; right: 0; bottom: 0; height: 1120px; }
.scrim-dark  { background: linear-gradient(rgba(20,22,26,0), rgba(20,22,26,.88) 32%, rgba(20,22,26,.97) 60%); }
.scrim-light { background: linear-gradient(rgba(240,235,222,0), rgba(240,235,222,.92) 32%, rgba(240,235,222,.99) 60%); }
.lower { position: absolute; left: 84px; width: 912px; top: 1150px; }
```

### Oscuro o claro según lo que hay debajo

- **Oscuro:** persona hablando, código, pantallas oscuras.
- **Claro, del color papel de la paleta:** webs, documentos, listas, cualquier
  pantalla clara o de color.

No se decide a ojo: se mide el brillo medio de la mitad inferior del recorte, que
es lo que el velo va a tapar.

```bash
ffmpeg -hide_banner -ss 58 -i footage.mp4 -frames:v 1 \
  -vf "crop=996:885:1330:1090,signalstats,metadata=print:key=lavfi.signalstats.YAVG" \
  -f null - 2>&1 | grep -o 'YAVG=[0-9.]*' | head -1
```

Sin `-v error`: el filtro `metadata=print` escribe en el log de nivel info, y
silenciarlo deja el `grep` vacío sin ningún error.

Por debajo de ~120 es oscuro. Medir en varios puntos de la escena: una pantalla
de ChatGPT con bloques de código dio 231, 76, 79 y 109, así que la escena es
oscura aunque empiece clara. Manda lo que dura más.

### El velo tiene que estar opaco donde está el titular

Primer intento: velo de 1000 px con la opacidad fuerte al 52 % de su altura. A la
altura del titular iba al 40 % y **se transparentaba lo de debajo**: el botón de la
web asomaba detrás de la primera palabra y las líneas de la lista se colaban entre
las letras. Se leía, pero sucio.

La regla: calcular dónde cae el titular dentro del velo y que ahí ya esté por
encima del 85 %. Con 1120 px de velo en un cuadro de 1920, empieza en y=800; con
la parada fuerte al 32 % llega a opaco en y≈1160, justo donde empieza el texto.
La zona de 800 a 1160 es la que difumina.

Con esto, la advertencia de `composicion.md` sobre degradados escalonados no
aplica: el velo va sobre imagen en movimiento, que tapa el escalonado del H.264.

### Colores del texto

| | Titular | Acento | Texto pequeño |
|---|---|---|---|
| Sobre claro | `#2a2a30` | cobalto `#1f2be0` | `#3f3f4a` |
| Sobre oscuro | `#f0ebde` | azul claro `#9aa2ff` | `#cfd2ee` |

**El color de acento de la paleta no siempre sirve en los dos fondos.** El cobalto
sobre casi negro no llega al contraste mínimo: en oscuro se usa una versión
aclarada del mismo tono. Sobre oscuro, además, sombra `0 6px 36px rgba(0,0,0,.6)`.

Al pasar de franja a degradado se conservan los `id` de los bloques
(`#s2-band`, `#s2-small`) aunque cambie la clase, y así la línea de tiempo no se
toca.

## Zona segura de Shorts

La interfaz de YouTube tapa la parte de abajo (título, canal, música) y el borde
derecho (botones). Nada importante por debajo de y≈1536 ni pegado a la derecha.
El texto pequeño bajo el titular es lo primero que choca: comprobar dónde termina.

## Transiciones entre imagen y gráfico

Al pasar de una escena con texto sobre cara a una gráfica, el texto se veía doble
un instante (fantasma) porque la transición cruzaba las dos escenas. Arreglo: el
texto de la escena de imagen sale muy rápido justo antes (`power3.out`, 0.18 s) y
la escena nueva entra con desenfoque. Es la única excepción a "sin salidas".

## Verificar y enviar

Además de `lint` y `check`, sacar cuadros del render en el centro de cada escena
de imagen y en los segundos justo después de cada transición, y mirarlos en una
sola hoja:

```bash
for t in 14.6 20 51.2 58 80.4 88; do
  ffmpeg -v error -ss $t -i render.mp4 -frames:v 1 -vf scale=300:-1 -y f_$t.jpg
done
ffmpeg -i f_14.6.jpg -i f_20.jpg ... -filter_complex hstack=inputs=6 hoja.jpg
```

Lo que se busca: texto que se transparenta, el acento sin contraste, texto dentro
de la zona tapada por la interfaz, un recorte mirando a una zona vacía.

El render en calidad alta pesa 40-60 MB por minuto y medio. Para enviarlo por chat
(límite de 30 MB) se hace una vista previa a 720p:

```bash
ffmpeg -i render.mp4 -vf scale=720:1280 -c:v libx264 -crf 26 -preset slow \
  -c:a aac -b:a 128k -movflags +faststart preview.mp4
```

Las portadas están en `portadas.md`.
