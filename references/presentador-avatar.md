# El presentador avatar

Agrega una persona que presenta dentro del video: un avatar generado por
[HeyGen](https://heygen.com) que hace **lip-sync a la narración que el video ya
reproduce**. El estilo de la casa es un **"cam" circular** abajo a la izquierda
—un anillo blanco con el avatar dentro, como una videollamada—, pero también se
puede recortar sin fondo.

El avatar lee el mismo audio que el video, así que en la composición va `muted`
y suena la narración original: la boca calza exacto y no hay audio doble.

## Coste

HeyGen con sesión **OAuth** (plan free) no cobra por video dentro de su cuota
mensual —puede dejar marca de agua—. La **API key** sí cobra un wallet aparte;
por eso el script fuerza OAuth. El recorte sin fondo es local y gratis.

## Requisitos (una vez)

```bash
curl -fsSL https://static.heygen.ai/cli/install.sh | bash   # deja heygen en ~/.local/bin
heygen auth login --oauth                                    # plan free; NO uses --api-key
```

## Flujo

1. **Narración**: usa el mismo `.wav` que el video reproduce (p. ej.
   `cortos/<slug>/assets/audio/voz.wav`), para que el lip-sync calce.

2. **Genera el clip** del avatar:

   ```bash
   python3 bin/make_avatar.py cortos/<slug>/assets/audio/voz.wav /tmp/avatar \
       --avatar Luca_public --aspect 9:16
   ```

   Produce `/tmp/avatar/avatar.mp4` (720×1280). Con `--cutout` saca además
   `avatar.webm` transparente (vía `hyperframes remove-background`) para el estilo
   recortado full-bleed.

3. **Copia** el clip a los assets del video:
   `cp /tmp/avatar/avatar.mp4 cortos/<slug>/assets/video/presentador.mp4`.

4. **Compón** el cam circular justo antes del fundido de cierre:

   ```html
   <div id="cam" style="position:absolute; left:64px; bottom:150px; width:430px; height:430px;
        border-radius:50%; overflow:hidden; background:#fff; border:12px solid #fff; z-index:850;
        box-shadow:0 14px 44px rgba(0,0,0,.6)">
     <video id="presentador" src="assets/video/presentador.mp4"
       data-start="0" data-duration="21.34" data-media-start="0" data-hf-media-start-basis="local"
       data-track-index="20" muted playsinline
       style="width:100%;height:100%;object-fit:cover;object-position:center 38%;display:block"></video>
   </div>
   ```

   - `data-duration` = duración de la narración. El `<video>` va **muted**.
   - `object-position:center 38%` encuadra bien la cara (más % = sube el sujeto,
     menos fondo arriba; 18 % quedaba muy bajo).
   - Entrada/salida opcional en la línea de tiempo:

     ```js
     tl.from("#cam", { opacity:0, scale:0.6, transformOrigin:"center center",
                       duration:0.5, ease:"back.out(1.6)" }, 0.2);
     tl.to("#cam", { opacity:0, duration:0.4, ease:"power2.in" }, <fin-narración-0.4>);
     ```

5. **Valida y renderiza**:

   ```bash
   cd cortos/<slug> && npx hyperframes check && npx hyperframes render -o /tmp/preview.mp4
   ```

## Estilo recortado (alternativa)

Para el presentador recortado sobre las escenas en vez del círculo: genera con
`--cutout` y usa el `avatar.webm` (con alpha) como `<video>` full-bleed abajo a la
izquierda, sin el contenedor circular. Es más lento (matting por frame).

## Panel horizontal (avatar CON su propio fondo, sin recorte)

Cuando el avatar **conserva su fondo de estudio** (no se removió el bg) y el
formato es vertical/limpio, en vez del círculo queda muy bien un **panel
horizontal a lo ancho, pegado al fondo** (de media pantalla hacia abajo), con
esquinas superiores redondeadas, borde blanco y sombra. El clip ancho llena el
panel por altura y el texto va arriba, sin solaparse.

```html
<div id="cam">
  <video id="presentador" src="assets/video/presentador.mp4"
    data-start="0" data-duration="<narración-s>" data-media-start="0"
    data-hf-media-start-basis="local" data-track-index="20" muted playsinline></video>
</div>
```

```css
#cam { position:absolute; left:0; right:0; bottom:0; width:1080px; height:860px;
  overflow:hidden; background:#fff; border:16px solid #fff; border-bottom:none;
  border-radius:52px 52px 0 0; box-shadow:0 -16px 54px rgba(36,42,48,.16); z-index:850; }
#cam video { width:100%; height:100%; object-fit:cover; object-position:center 50%;
  display:block; border-radius:38px 38px 0 0; }
```

Entrada/salida: deslizar desde abajo
(`tl.from("#cam",{yPercent:100,opacity:0,duration:0.6,ease:"power3.out"},0.25)`
y el inverso al final). Ajusta `height` para que el panel empiece después del
centro y nunca tape los titulares.

**⚠ Antes de usar el 9:16 crudo: recórtalo.** El mp4 `9:16` de HeyGen viene
**letterboxed**: el video real es solo una franja horizontal centrada (~720×408
en y≈436 dentro del 720×1280) con **relleno blanco arriba/abajo y marca de agua**.
Si haces `object-fit:cover` del archivo crudo verás una franja clara vacía. Recorta
la franja real primero:

```bash
# detecta la franja (filas no casi-blancas) y recorta
ffmpeg -i /tmp/avatar/avatar.mp4 -vf "crop=720:408:0:436" -an \
  -c:v libx264 -pix_fmt yuv420p -crf 18 cortos/<slug>/assets/video/presentador.mp4
```

Los offsets exactos varían por avatar: mide las filas cuyo píxel más oscuro es
>235 y desviación <12 (relleno) y toma la mayor franja contigua que no sea el
watermark. Tras el recorte, el panel llena de borde a borde sin franja clara.

## Notas de HeyGen

- `avatar_id` en `video create` es un **look id** (p. ej. `Luca_public`), no el id
  de grupo de `heygen avatar list`. Looks: `heygen avatar looks list --group-id <g>`.
- Los avatares studio públicos solo aceptan **`engine: avatar_iii`**; el default
  del CLI y Avatar IV/V los rechazan.
- `audio_asset_id` es de nivel superior y excluye `script`/`voice_id`.
- Elige la cara con `heygen avatar list --ownership public` y su `preview_video_url`.
