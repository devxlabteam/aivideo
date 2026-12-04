# El estilo navy documental («navy documental», «como estrategia-patrimonio»)

Ojo con el nombre: el `estilo-navy.md` ya existente es **el teal re-pintado de navy** (mismo
generador `bin/teal_video.py`). **Esto es otra cosa.** Es la gramática **documental** de
[`ley-del-uso`](estilo-documental.md) (capa de película, tres registros tipográficos) llevada a
una **paleta navy** y a **16:9 landscape**, con **footage de Pexels** a pantalla completa o
media pantalla — y **hand-authored**, no generada: el `index.html` se escribe a mano con GSAP,
como el [estilo embudo por hyperframes](../references), no sale de `teal_video.py` ni de
`generar.py`. Se pide como «navy documental», «documental en azul marino» o «como
estrategia-patrimonio».

| | |
|---|---|
| Base | `cortos/ley-del-uso` (documental) re-pielado a navy + 16:9 + metraje Pexels |
| Montaje | **Proyecto hyperframes hand-authored** (`index.html` con GSAP), no un generador |
| Formato | 1920×1080, documental, ~1:30–2:00 por episodio |
| Voz | ElevenLabs (la serie piloto usó **Brian**, `U9TSK9KHMlMU2qkeXlQP`, `eleven_multilingual_v2`) — ver [voz ElevenLabs](voz-clonada.md) y el `.env` |
| Metraje | Pexels landscape SDR, uno por escena gráfica, recortado a la duración de su escena |
| Ejemplo | Serie **Estrategia Patrimonio** (`completos/estrategia-patrimonio/{marcos,carmen,luis,rosa,angel}`), narrativa storytelling |

## Qué se ve

Navy casi negro de fondo (`--ink:#0A121C`), navy de marca `#1F4E79`, acento azul claro
`--navy-hot:#86AFD6` y texto `--bone:#EAF0F7`. Tres registros tipográficos, como el documental:
**Playfair Display italic 900** para la voz (`.line`), **League Gothic** para los golpes
(`.giant`, `.kicker`, chips y nodos) e **IBM Plex Mono** para la anotación (`.label`,
`.brandtag`, rótulos de barra). Encima, la **capa de película** siempre: dos texturas de ruido
(`overlay` + `soft-light`), grano, scanlines, viñeta, y un **weave** que mueve el escenario y el
grano a 15 fps para que lea como película proyectada. Cierre con un `flash` tenue.

Dos clases de escena se alternan:

- **Escena con footage** — `.footage` a sangre con un `<video>` dentro, grado frío
  (`filter: saturate(.70) brightness(.80) contrast(1.06)`), `.tint` navy en `mix-blend-mode:
  color` y un `.veil` degradado para que el texto pegue. El texto va abajo (`.cap` con
  `bottom`).
- **Escena abstracta** — sin metraje, navy liso, con **diagrama SVG o tipografía**: el reparto
  en abanico (un nodo → tres chips), barras que crecen, un riel que se llena (`scaleX`), un arco
  de nodos, cifras gigantes (`.figure`) y tachados (`.strike`) para lo que se descarta.

**Media pantalla:** `.footage.half-r` / `.half-l` ocupa un lado y un `.panel` navy el otro; el
`.tint.half-*` tiñe solo la mitad con metraje. Útil para «concepto + imagen» sin cortar a
pantalla completa.

## La estructura del `index.html`

El root es una composición hyperframes normal, pero **las escenas no llevan tiempo**: se
encienden por crossfade de opacidad en GSAP.

```html
<div id="root" data-composition-id="main" data-start="0" data-width="1920" data-height="1080" data-duration="118.5">
  <div id="stage">
    <div class="scene" id="s1">
      <div class="footage" id="s1-bg">
        <video src="assets/video/trabajo-a.mp4" data-start="0" data-duration="3.0"
               data-hf-media-start-basis="local" muted playsinline></video>
      </div>
      <div class="tint"></div><div class="veil"></div>
      <div class="cap" style="bottom:150px; top:auto">
        <div class="label">Estrategia Patrimonio · 1</div>
        <div class="giant mid">Marcos trabaja <span class="hot">duro.</span></div>
      </div>
    </div>
    <!-- ...21 escenas... -->
  </div>
  <div class="brandtag">Estrategia Patrimonio</div>
  <div class="flash"></div>
  <div class="film"> <!-- tex-a, tex-b, grain, scan, vig --> </div>
  <audio id="voice" src="assets/audio/voice.wav" data-start="0" data-duration="117.61" data-track-index="30" data-volume="1"></audio>
</div>
```

**El tiempo vive en el `<video>`, no en el `.footage`.** El contenedor no lleva `data-start`;
el video sí, con `data-hf-media-start-basis="local"` para que cuente desde su propio cero. El
`data-start` del video es **el inicio de su escena** (el valor de `S[i]`), y `data-duration`
cubre hasta la próxima escena; si el video es más corto, se recorta antes con ffmpeg.

El script arma una `gsap.timeline({paused:true})`, publica `window.__timelines["main"]`, y:

1. Un array `S[]` con los **inicios de narración** (de `timing.json`). Cada escena `#s(i+1)` se
   funde de 0→1 en `S[i]-0.25` y de 1→0 en `S[i+1]-0.25`.
2. Un ken-burns (`scale 1.04→1.13`) sobre **cada contenedor con footage**.
3. Helpers `cap()` (fade+y) y `lab()` (fade+x) para entrar textos, más tweens por escena para
   diagramas (stroke-dashoffset, `scaleX`/`scaleY`, stagger de chips/nodos).
4. El **weave**: en `onUpdate` mueve `#stage` y `#grain` según `Math.floor(tl.time()*15)`.

## El metraje de Pexels

Mismo camino que [metraje-de-archivo.md](metraje-de-archivo.md): `bin/fetch_pexels.py <out_dir>
<queries.json>` (con `{nombre:[consultas]}`), token `PEXELS_API_TOKEN` **sin export en el .env →
`set -a`** (ver también el aviso en [estilo-emporio-vertical.md](estilo-emporio-vertical.md)).
Un clip por escena gráfica, landscape SDR; cada uno se recorta a la duración de su escena:

```bash
ffmpeg -ss <in> -i <src> -t <dur> -an \
  -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p assets/video/<nombre>.mp4
```

El grado frío lo pone el CSS, no ffmpeg, así que el clip se guarda neutro.

## El pipeline

1. **Guion storytelling** por protagonista (ver [narrativa-storytelling.md](narrativa-storytelling.md)):
   cada episodio es la historia de **una persona distinta**, no el texto fuente tal cual.
   `narracion.json` con el bloque `voice` de ElevenLabs.
2. `set -a; source ~/.claude-work/.env; set +a` y `python3 bin/narrate.py <narracion.json> <dir>`
   → `voice.wav` + `timing.json`. Subir `voice.wav` a **−14** (el render suma, ver trampas).
3. Escribir `index.html` a mano: pegar los `S[i]` de `timing.json`, un `<video>` por escena,
   los tweens. Más `hyperframes.json`, `meta.json`, `package.json`.
4. Verificar con `npx hyperframes@0.8.34 snapshot . --at <tiempos>` → contact sheet; revisar
   que los textos no choquen y que cada `data-start` de video case con su escena.
5. Render `npx --yes hyperframes@0.8.34 render . --video-bitrate 8M -o renders/<slug>.mp4` y
   **normalizar el mp4 a −14** (remux de audio).
6. Entregables estándar: `publicacion.md` + cover 1920×1080 (ver
   [publicacion-social.md](publicacion-social.md) y [portadas.md](portadas.md)).

## Trampas

| Síntoma | Causa | Arreglo |
|---|---|---|
| Chips de una fila apilados uno encima de otro | `.chip` es `position:absolute` | En una fila flex, `.row-chips .chip { position:relative; }` |
| El video arranca en el fotograma equivocado | `data-start` del `<video>` ≠ inicio de su escena | El `data-start` del video es `S[i]`; `data-hf-media-start-basis="local"` es obligatorio |
| Tiempos de contenido corridos un cuadro | Se usó el `S` de la escena siguiente | Cada cue usa el `S[i]` de **su** escena (pasó en el episodio de Luis) |
| El mp4 sale más alto que la voz | El render de hyperframes suma ~+1.3–1.6 dB | Dejar `voice.wav` a −14 y remuxear: `ffmpeg -i x.mp4 -af volume=-1.4dB -c:v copy -c:a aac -b:a 192k -movflags +faststart -y y.mp4` |
| Whisper baja el score en cifras/siglas | TTS lee bien «401k», «Plan 106», «cinco por ciento» | Verificar el audio, no el score (ver [verificacion.md](verificacion.md)) |
| `check` da 21:1 sin sentido | Mide el texto contra el fondo de escena (navy liso) | Sobre footage el contraste real se mira en captura, siempre |

Relacionado: [estilo-documental.md](estilo-documental.md) (la gramática base), `estilo-navy.md`
(la **otra** cosa: el teal en navy, generado), [narrativa-storytelling.md](narrativa-storytelling.md),
[metraje-de-archivo.md](metraje-de-archivo.md), [voz-clonada.md](voz-clonada.md).
