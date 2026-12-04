# Metraje de archivo (Pexels)

Cuando al corto le faltan planos que ni la cámara ni ComfyUI van a dar —manos trabajando,
una máquina de cortar, una toalla puesta— se traen clips de **Pexels**. Son gratis, de uso
comercial y **sin atribución**, así que no hay que poner crédito en pantalla.

Probado el 21 sep 2026 en `cortos/barberia-metraje/`, con cuatro clips dentro de un corte
de cine.

## Buscar

La clave está en el `.env` del usuario (`~/.claude-work/.env` o `~/.claude-personal/.env`
según la máquina) como **`PEXELS_API_TOKEN`** — es un token, no `PEXELS_API_KEY`; el header
es `Authorization: <token>`. Para que la vea un proceso hijo hay que exportarla, no basta con
`source`:

```bash
set -a; source ~/.claude-personal/.env 2>/dev/null; set +a
```

**Pedir con `curl`, no con `urllib`**: la misma petición que `curl` resuelve con 200,
`urllib.request` la recibe con **403**. Desde Python, `subprocess.run(["curl", ...])`.

```
https://api.pexels.com/videos/search?query=<q>&orientation=portrait&per_page=12
Authorization: <token>
```

Se lanzan **varias consultas** y se deduplica por `id`: una sola palabra devuelve el mismo
puñado de vídeos. Para la barbería fueron ocho («barbershop», «barber cutting hair»,
«beard trim razor», «hair clipper close up», «straight razor shave», «barber chair»,
«scissors cutting hair», «hot towel barber») y salieron 62 candidatos.

Se filtra por duración (3 a 25 s) y se elige el `video_files` de mayor altura que no pase
de 1920. Luego se bajan diez y **se miran**: de esos 62, la mitad eran peluquerías de
señora o locales con luz de día que no entran en una paleta oscura. **El descarte es por
aspecto, no por palabra clave** — una hoja de contactos con un fotograma de cada uno
resuelve en un vistazo.

## Recortar antes de montar

Cada clip se corta a su duración exacta **antes** de entrar al proyecto, así no hay que
buscar el punto de entrada en el render y el proyecto no carga 23 MB para usar 1.5 s:

```bash
ffmpeg -ss 3.0 -i origen.mp4 -t 2.0 -an \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -y toalla.mp4
```

`-an` porque el clip trae su propio sonido y la pista de voz manda.

## Meterlo en la composición

**El tiempo va en el `<video>` o en su contenedor, nunca en los dos.** Con `data-start` en
ambos, el extractor de cuadros resuelve el del vídeo y la visibilidad sigue la del
contenedor: el clip muestra fotogramas equivocados y desaparece a media ranura. Lo canta
el lint como `video_nested_in_timed_element`.

El reparto que funciona: **el contenedor sin tiempo** —es la caja que se anima— y el vídeo
con el suyo y **con `id`**, porque sin `id` el renderizador no lo descubre y lo deja
congelado (`media_missing_id`).

```html
<div id="s6c-bg" class="footage">
  <video id="v-s6c" src="assets/video/toalla.mp4" data-start="20.83" data-duration="1.52"
         data-hf-media-start-basis="local" muted playsinline></video>
</div>
```

**El velo vuelve como elemento propio.** Al quitarle el tiempo al contenedor, el velo que
vivía dentro se quedaba encendido todo el vídeo. Va aparte, con su propio `data-start` y
`background: transparent`, después del vídeo:

```html
<div id="s6c-veil" class="scene clip" data-start="20.83" data-duration="1.52"
     data-track-index="23" style="background: transparent">
  <div class="scrim" data-layout-allow-occlusion></div>
</div>
```

No es opcional: dos de los cuatro clips eran claros justo donde caía el rótulo.

## Que no se note que es de archivo

Dos cosas, las dos baratas:

- **El grado, en CSS.** `filter: saturate(0.74) contrast(1.07) brightness(0.84) sepia(0.16)`
  mete el clip en la paleta y se ajusta sin recodificar nada.
- **La deriva.** Un clip quieto dentro de un corto donde todas las placas se mueven se ve
  pegado. Cada uno lleva su `scale` lenta, como una placa más.

Y encima siguen la capa de película y la trepidación, que es lo que acaba de unificar el
metraje ajeno con las fotos propias.

## Dónde ponerlos

Donde el guion los pide solo. En la barbería, la enumeración «navaja, tijera, toalla
caliente» se convirtió en **tres cortes anclados a las tres palabras** (19.72, 20.26,
20.83), que es el sitio donde un clip vale más que una placa. Y hay un contrapunto que
funciona: la máquina cortando pelo mientras la voz dice que **no** se trata del pelo.
