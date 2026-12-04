# La receta «anuncio»

Cuando el usuario dice **«un anuncio»**, **«un spot»** o pide algo **«como el de la
barbería»**, pide esta receta completa, no un estilo: es un **corto vertical de 40 s para
un negocio local**, con la gramática del [corte de cine](estilo-cine.md), [metraje de
archivo](metraje-de-archivo.md) donde hace falta, las fotos del propio cliente como antes
y después, y una tarjeta de cierre con la marca y la llamada a la acción.

Salió de `cortos/barberia-metraje/` el 21 sep 2026.

## Lo que hay que preguntar antes de empezar

Cuatro cosas, y ninguna se adivina:

1. **El nombre real del negocio**, porque va en la tarjeta de cierre. Si no lo dan, se
   pone un marcador y se avisa de que es una línea de código cambiarlo.
2. **Qué vende de verdad.** El anuncio no se sostiene sobre el servicio sino sobre lo que
   el servicio resuelve: la barbería no corta pelo, corta la distracción.
3. **Las fotos del cliente**, y si **comparten encuadre**. Tres de las cuatro selfies de
   la barbería están tomadas en el mismo sitio con la misma lámpara, y por eso la cara de
   antes y la de después se leen como la misma persona. Con encuadres distintos el antes y
   el después se resuelven con cortes, no con fundidos.
4. **La voz.** Por defecto `hombre2` (Kokoro `ef_dora`, `speed` 0.84). Ver
   [pipeline-cortos.md](pipeline-cortos.md).

## El esqueleto del guion

Once escenas, unas **90 palabras**, que a `speed` 0.84 con 7.6 s de respiros dan 40 s
clavados. El arco, con el ejemplo de la barbería al lado:

| # | Qué hace la frase | En la barbería |
|---|---|---|
| 1 | El espejo: el cliente se reconoce en el problema | «te miras al espejo y no te reconoces» |
| 2 | Cómo llegó ahí, sin culpa | «no fue de cantazo, fue un martes, y otro» |
| 3 | El punto de quiebre, exagerado | «hasta que prendes en fuego» |
| 4 | La decisión, en dos palabras | «se acabó» |
| 5 | **La tesis**: no es X, es Y | «no se trata del recorte de pelo, es la distracción» |
| 6 | Tres cosas concretas, una lista | «navaja, tijera, toalla caliente» |
| 7 | El tiempo que se regala | «cuarenta minutos sin que nadie te moleste» |
| 8 | El cuerpo se suelta | «te sientas, cierras los ojos» |
| 9 | La transformación | «el espejo te muestra a alguien que reconoces» |
| 10 | El remate, en la lengua del cliente | «el mismo de siempre, asicala'o» |
| 11 | La llamada a la acción | «reserva tu cita ya» |

La escena 5 es la que hace el anuncio. Las demás se pueden mover; esa no.

## Qué va en cada sitio

- **Fotos del cliente** en 1, 2, 3 y 9: el antes, el antes de cerca, la exageración y el
  después. Encuadre abierto primero y cerrado después, o el corte parece un salto.
- **Placas de ComfyUI** en 5, 7 y 10: el local, el detalle del ritual y el negro de la
  tarjeta. Ver [portadas.md](portadas.md) para el estilo `scene`.
- **Recortes con sombra** en dos escenas al menos, que es lo que da profundidad. El sujeto
  se genera con `"style": "cutout"` y se recorta con `bin/cutout.py`.
- **Clips de Pexels** en la lista de la escena 6 —un corte por palabra— y donde el guion
  pida manos trabajando.
- **Marcas a mano**: lazo en la decisión y en el tiempo, subrayado en la tesis y en el
  remate, tachado solo si algo se niega de verdad.

## El orden de construcción

No es negociable, porque cada paso depende del anterior:

1. Guion en `fuentes/<slug>/narracion.json`.
2. `bin/narrate.py` → `voice.wav` y `timing.json`. **Primero la voz**: sin ella los tiempos
   serían inventados.
3. Transcribir la pista con `--model medium` y construir `cues.json` rebasando y
   reescalando cada escena contra `timing.json`.
4. Imágenes y metraje, ya sabiendo cuánto dura cada escena.
5. La composición, copiando `cortos/mision-amazon-cine/index.html` como manda
   [estilo-cine.md](estilo-cine.md).
6. `bin/sfx_bed.py` con whoosh en cada corte, tick en cada marca y riser antes del giro.
7. `lint`, `check --at` en los instantes con rótulo, capturas, y render con
   `--video-bitrate 6M`. Comprobar el MP4 con `ebur128`: −14 LUFS.

## Lo que se entrega

Un MP4 de 1080×1920, unos 40 s, ~6 Mbps, −14 LUFS y `faststart`. Si el cliente quiere
comparar variantes, cada una va en su **carpeta nueva**: una variante nunca sustituye a la
anterior.
