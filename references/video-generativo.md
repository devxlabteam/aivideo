# Generar movimiento entre dos imágenes

Cuando hace falta que una foto **se convierta** en otra —no un fundido, sino el fuego
creciendo, la mano abriéndose, el brazo volviéndose agua— hay tres caminos. Esto es lo que
costó cada uno, medido el 21 sep 2026 en un M5 Pro de 64 GB.

## Lo que no funciona: flujo óptico

`ffmpeg` trae `minterpolate`, que fabrica cuadros intermedios estimando movimiento. Con
dos retratos del mismo encuadre —uno con el pelo normal y otro con el pelo ardiendo— **no
interpoló nada**: los cuadros 10 y 15 seguían siendo la primera imagen y el 20 saltaba a la
segunda. La razón es de fondo y no se arregla ajustando parámetros: entre las dos imágenes
no hay movimiento que estimar, porque las llamas no se desplazan desde ningún sitio, nacen.
El estimador no encuentra nada que seguir y duplica cuadros.

**Un fundido simple queda mejor que el flujo óptico para este caso.** Y el derretido con
`feDisplacementMap` de [estilo-surreal.md](estilo-surreal.md) queda mejor que el fundido,
cuesta cero y sale en la misma pasada del render.

Para que `minterpolate` produzca algo hay que darle al menos cuatro cuadros de entrada
(A, A, B, B); con dos devuelve «No filtered frames for output stream» y un archivo vacío.

## Lo que funciona y no compensa: WAN en local

`wan2.1_flf2v_720p_14B` es el modelo de difusión de video con condicionamiento de **primer
y último fotograma**, que es exactamente lo que hacía la API de Kling. ComfyUI lo soporta
de serie con el nodo `WanFirstLastFrameToVideo`, sin nodos de terceros.

El juego completo, del repositorio `Comfy-Org/Wan_2.1_ComfyUI_repackaged`:

| Archivo | Dónde | Tamaño |
|---|---|---|
| `wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors` | `models/diffusion_models/` | 16.40 GB |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `models/text_encoders/` | 6.74 GB |
| `wan_2.1_vae.safetensors` | `models/vae/` | 0.25 GB |
| `clip_vision_h.safetensors` | `models/clip_vision/` | 1.26 GB |

El `clip_vision_g` que ya está instalado es de SDXL y **no** sirve. En fp16 el modelo son
32.8 GB y no cabe junto al codificador de texto en los ~41 GB que ComfyUI reporta libres,
por eso fp8 — aunque en MPS `supports_fp8_compute` devuelve `False` y los pesos se
convierten capa por capa al calcular.

**Lo medido: 3013 segundos —50 minutos— para 33 cuadros a 480×832 con 20 pasos.** Es decir,
dos segundos de video.

El resultado respeta los dos extremos, la cara se mantiene estable e **inventa movimiento de
verdad**: el fuego nace del pelo y crece. Pero el tercio central sale con manchas azules y
magenta sobre la cabeza y borrones rojos en el fondo. Sospechosos, sin descartar: el fp8
sobre MPS, el desplazamiento puesto en 8.0 cuando este modelo de 720p pide 5.0, y correr a
media resolución un modelo entrenado en otra.

No se siguió porque **cada prueba cuesta otros 50 minutos** y un clip como los de Kling
—5 s a 720×1280— se multiplica por seis largas: cinco horas para arriba.

## La conclusión

- **Transición dentro de un corto**: el derretido de `estilo-surreal.md`. Cero coste, sale
  en el render, y para dos imágenes del mismo encuadre es convincente.
- **Plano protagonista donde el efecto ES la pieza**: una API externa de pago por uso. En
  local solo tiene sentido si se puede dejar generando de noche y sin iterar.

Los modelos se borraron después del experimento. Si se repite, la tabla de arriba evita
volver a averiguar qué hace falta. Ojo al borrarlos: ComfyUI mantiene abiertos los archivos
que cargó, así que el disco no se libera hasta reiniciarlo.
