# El estilo consola-live («consola-live», «consola animado», «diagramas en vivo»)

El estilo [consola](estilo-consola.md) llevado de **re-skin estático** a **motion-graphics
explicativo**: mismo lienzo casi negro y tipografía mono, pero el contenido ya **no** son
tipos de escena fijos re-estilados — son **diagramas a medida que se animan y mutan** para
representar lo que dice la voz (tarjetas, flujos A→B→C, load balancer con palanca, charts,
contadores, steppers, grids que se agrietan, bloques de código que se repiten).

Sale de analizar reels tipo **@rick.theengineer** (blue/green deployment): un diagrama vivo
que no corta entre slides, sino que **transforma un estado persistente** beat a beat, y el
ojo sigue el cambio. Bueno para lo mismo que consola (software, IA, dev, ingeniería, SaaS)
cuando el contenido es **diagramático**: arquitecturas, flujos, antes/después, dashboards,
pasos de un proceso.

**Es 2D con GSAP. No usa 3D.** Igual que consola.

## Diferencia clave con `consola`

| | consola | consola-live |
|---|---|---|
| Generador | `bin/teal_video.py` + `consola-wide.css` (re-skin de tipos de escena fijos) | **Sin generador**: HTML autorado a mano, un diagrama por escena |
| Render | pipeline **hyperframes** (`hyperframes render`) | **captura CDP determinista** + ffmpeg (`assets/capture.mjs`). **No usa hyperframes todavía** |
| Paleta | verde terminal (+ rojo estado) | **semántica**: azul=actual/live, verde=nuevo/ok, morado=BD/datos, rojo=error, ámbar=en prueba/atención |
| Motion | animaciones de entrada por escena | entrada **+ mutación de estado** (contadores, palancas, barras, flips) |

> Porque no pasa por el generador, consola-live **no** hereda automáticamente las reglas de
> hyperframes (`data-*`, `window.__timelines`, lint/check/snapshot). Tiene su propio contrato
> de render (abajo). La ruta futura para integrarlo al pipeline oficial es portarlo a
> **hyperframes compositions** (`completos/<proj>/compositions/*.html`, que ya soporta HTML
> custom por escena) — ver «Integración futura».

## Contrato de render (determinista y seekable)

El HTML debe poder renderizarse **cuadro a cuadro** desde fuera. Reglas:

1. **Una sola timeline GSAP pausada**, construida síncrona. Nada de `setTimeout`, promesas ni `repeat:-1`.
2. **Exponer en `window`:**
   - `window.__dur()` → duración total en segundos.
   - `window.__seek(t)` → posiciona la timeline en `t`. **Debe devolver `undefined`** (cuerpo con llaves, `=>{ tl.time(t); }`). Si devuelve el objeto timeline, CDP falla con `Object reference chain is too long`.
   - `window.__ready = true` cuando la timeline está lista.
3. **Modo render:** leer `?render=1`. Con el flag, la timeline queda **pausada** (solo responde a `__seek`); sin él, `tl.play()` + loop para previsualizar en el navegador.
4. **Seek monótono hacia adelante:** la captura avanza `t` en pasos de `1/fps`. Los callbacks y `.set()` de la timeline se disparan al cruzarlos; estado imperativo (textContent, className) solo forward. Hay un `resetState()` que fija el estado inicial y se re-llama al hacer loop.
5. **Contadores y valores como tweens de la timeline** (`tl.to({v:0},{v:N,onUpdate})`), nunca tweens sueltos fuera de la timeline, o no serán seekables.
6. **`#stage` es un lienzo fijo** (p.ej. `1920x1080` o `1080x1920`) centrado con `position:absolute; top/left:50%; transform:translate(-50%,-50%) scale(k)`. `overflow:hidden` es intencional (es un frame de video, no una página con scroll).

## Captura → MP4

`assets/capture.mjs` (Node stdlib, sin instalar nada) maneja todo:

```bash
node capture.mjs <file.html> <outDir> [fps=30] [W=1920] [H=1080]
```

Lanza Chrome headless (`--headless=new` + `--remote-debugging-port`), se conecta por CDP
(WebSocket global de Node), navega a `file://<abs>?render=1`, espera `__ready` + fuentes,
y para cada cuadro llama `__seek(t)` y `Page.captureScreenshot` → PNG. Luego:

```bash
# sin audio
ffmpeg -framerate 30 -i frames/f_%05d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out.mp4
# con narración real (recortada a la duración del video)
ffmpeg -ss 0 -t <DUR> -i voz.wav -c:a pcm_s16le -ar 48000 -ac 2 -y audio.wav
ffmpeg -framerate 30 -i frames/f_%05d.png -i audio.wav -c:v libx264 -pix_fmt yuv420p -crf 19 \
  -c:a aac -b:a 160k -shortest -movflags +faststart out.mp4
```

Ojo: ~30 fps × duración = miles de cuadros (9 min ≈ 16.8k PNG, ~25-30 min de captura).
Correr en background. Disco: unos GB de PNG en temporal.

## Sincronizar con narración existente

Para **re-versionar** un video que ya tiene voz (p.ej. `completos/engineering-ai-agents`):

1. Transcribir `voz.wav` con whisper-cli:
   `whisper-cli -m ~/.cache/hyperframes/whisper/models/ggml-medium.bin -l es -oj -of out audio16.wav`
2. Alinear cada segmento a los límites de `timing.json` (asignar por el punto medio del segmento a la escena `[start,end]` que lo contiene).
3. **Anclar cada escena del HTML a su `start` real** (posiciones absolutas en la timeline), y poner captions cortos que sigan la frase hablada.

Así el diagrama entra exactamente cuando la voz lo menciona, sin inventar tiempos — misma
filosofía que el resto del skill.

## El kit de componentes (clases reutilizables)

`eyebrow`/`kick` (rótulos mono), `h1b`/`h2b`/`h3b` (titulares), `card` (+ `tint-*` por color),
`cmd` (pill de comando `/scope`), `listc` (checklist con `.k`), `flow` (`node` + `arr` para
A→B→C), `stat` (k + v, para contadores), `grid4` (2×2), `code` (bloque de código),
`doc` (archivo/esquema), `verseq` (cita grande con barra de acento), `gold` (regla de oro),
`srctag` (valor → fuente). Acentos de texto: `.gn .rd .bl .pu .am`, y `.strike` para tachado.
Caption karaoke abajo (`.caption .box`, con `.hl`/`.hl.r/.b/.p/.a`).

## Ejemplos

Viven en `~/REPO/gitlab/ai-videos/completos/engineering-ai-agents/consola-live/`
(junto al estilo consola base del mismo proyecto):

- `poc-diagrama-escena-viva.html` — blue/green, **una escena que muta** (la aprobada).
- `poc-diagrama-escenas-kit.html` — blue/green, escenas sueltas con el kit.
- `poc-engineering-consola-live.html` — apertura de engineering (POC de 64s).
- `engineering-consola-live-full.html` — "El sistema de ingeniería para agentes de IA"
  completo (53 escenas, 1920×1080, ~551s) con narración real anclada a `timing.json`.
- Renders (mp4) en `consola-live/renders/` (gitignored, como todo `renders/`).

## Integración futura (a hyperframes)

Cuando se quiera meter consola-live al pipeline oficial: portar cada diagrama a una
**composition** (`completos/<proj>/compositions/<escena>.html`) y dejar que
`hyperframes render` maneje el clock y el audio, en vez de la captura CDP. El kit de CSS y
la paleta semántica se reusan tal cual; lo que cambia es quién mueve el tiempo. Mientras
tanto, el método CDP es el camino rápido para cerrar el look.

## Reglas que rompen el render (específicas de consola-live)

| Error | Qué pasa | Arreglo |
|---|---|---|
| `__seek` devuelve la timeline | CDP: `Object reference chain is too long` | Cuerpo con llaves: `(t)=>{ tl.time(t); }` |
| Tween de contador fuera de la timeline | No es seekable; sale en 0 en el render | `tl.to({v..},{onUpdate})` dentro de la timeline |
| `setTimeout`/`repeat:-1` para animar | El seek no los reproduce; cuadros inconsistentes | Todo en la timeline; packet/loops como función de `t` |
| `#stage` sin tamaño fijo o mal centrado | En captura headless sale recortado/desplazado | `translate(-50%,-50%) scale(k)` sobre `position:absolute` |
| Esperar el render sin `?render=1` | La timeline corre en wall-clock, no responde a seek | Leer el flag y pausar en modo render |
