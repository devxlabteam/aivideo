# Ejemplo: `hola-mundo`

El proyecto más pequeño posible, de punta a punta. Tres escenas de texto en
16:9 (1920×1080), ancladas a `timing.json`. **Renderiza tal cual, sin claves ni
servicios de pago** — solo necesitas Node y ffmpeg (HyperFrames lo baja `npx`).

## Archivos

| Archivo | Qué es |
|---|---|
| `narracion.json` | El guion: 3 escenas con lo que dice la voz. Usa voz **local y gratis** (Kokoro). |
| `timing.json` | Las marcas de tiempo de cada escena. Aquí vienen escritas a mano para que el ejemplo renderice sin generar voz; en un proyecto real las produce `narrate.py`. |
| `index.html` | La composición HyperFrames: cada escena es un `.clip` con `data-start` / `data-duration` que salen de `timing.json`. |

## Renderizarlo (sin voz, al instante)

```bash
cd ejemplo/hola-mundo
npx hyperframes check .
npx hyperframes render . -o renders/hola-mundo.mp4
```

Sale un MP4 de ~11.6 s con las tres tarjetas y el wipe entre ellas.

## Añadirle la voz (el flujo real)

1. Genera la narración. La **marca de tiempo es el montaje**, así que esto
   reescribe `timing.json` con los tiempos reales de la voz:
   ```bash
   # desde la raíz del repo
   python3 bin/narrate.py ejemplo/hola-mundo/narracion.json ejemplo/hola-mundo
   #  -> ejemplo/hola-mundo/voice.wav + timing.json (reales)
   ```
   (Voz local Kokoro = gratis. Para la voz premium, cambia `"engine"` a
   `"elevenlabs"` en `narracion.json` y exporta `ELEVENLABS_API_KEY`.)

2. En `index.html`, **descomenta** la etiqueta `<audio id="voice" …>` y ajusta
   la `data-duration` del `#root` y los `data-start` de cada escena a los valores
   del nuevo `timing.json`.

3. Renderiza otra vez. Ahora el video lleva la voz y las escenas caen justo donde
   se pronuncian.

> Regla de oro del pipeline: los tiempos **nunca** se inventan — salen de
> `timing.json`, que a su vez sale de la transcripción de la voz.
