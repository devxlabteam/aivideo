# Cortos en serie desde un video largo

Sacar varios cortos verticales de un video largo sin montarlos a mano. Probado
sobre un tutorial de once minutos y medio; salieron dos cortos de 94 y 38 s.

## Las piezas

| Script | Qué hace |
|---|---|
| `bin/guardian.py` | Decide dónde se **puede** cortar. Nadie corta sin pasar por aquí |
| `bin/cortar.py` | Compone un corto con uno o varios trozos del original |
| `bin/generar.py` | Convierte un plan de escenas en un proyecto HyperFrames completo |
| `plantilla/estilo.css` | La identidad visual de la serie |
| `bin/sincronizar.py` | Corta la imagen del original a la medida de la voz, con los labios a menos de 20 ms |
| `bin/short_variants.py` | Un plan con frases `at` → `index.html` solo gráficos y `compositions/with-footage.html` con cara |
| `bin/full_video.py` | Video completo en 16:9 con el audio entero y los puntos en tipografía |
| `bin/teal_video.py` | Video completo en 16:9 en el estilo teal: paneles, metraje original, Pexels y gráficos. Ver `estilo-teal.md` |
| `bin/cover_image.py` | Pide a ComfyUI local la foto de fondo de la portada |
| `bin/cover.py` | Compone la portada vertical o la miniatura horizontal con el título |
| `plantilla/strategy-tall.css`, `strategy-wide.css` | Tinta, hueso y latón para vertical y horizontal |

## El flujo

0. **Cribar antes de nada.** Bajar el audio, muestrear dos o tres minutos, medir
   deícticos y pausas, y descartar ahí lo que no sirve. Ver la sección siguiente.
   Saltarse este paso cuesta transcribir veinte minutos para tirarlos.
1. `yt-dlp -f bestaudio -x --audio-format wav` baja **solo el audio**. La primera
   versión de cada corto es audio más gráficos. Si la imagen aporta (cara a cámara,
   una pantalla que se lee recortada) se hace después otra versión con ella. Ver
   `variantes-con-imagen.md`.
2. Transcribir el video entero una vez, con Whisper y `--language es`.
3. Leer la transcripción y proponer tramos al usuario: inicio, fin, duración, la
   frase gancho literal y por qué cada uno se sostiene solo.
4. El usuario aprueba, tacha o reordena. **Este es el único paso con criterio humano.**
5. `cortar.py` compone los clips de audio.
6. Escribir el plan de escenas de cada corto.
7. `generar.py` o `short_variants.py` escribe el proyecto; `check`, `snapshot` y `render`.
8. Portada con `cover_image.py` y `cover.py`. Ver `portadas.md`.

Cuando el usuario ya dijo «monta el video como sueles hacer, yo edito después», el
paso 4 lo decide Claude y el usuario corrige en el Studio.

Cada carpeta de fuente lleva un `origen.json` con la URL, los comandos que la
reconstruyen y el perfil medido. **Los descartes también se anotan ahí, con su
motivo.** Un video rechazado es información: evita que alguien vuelva a medirlo
dentro de seis meses.

## Cuánto material da un video largo

La señal que predice si un video se deja cortar es la **densidad de pausas**, no
la duración. Dos videos de la misma persona, ambos de unos once minutos:

| | Tutorial grabado de corrido | Tutorial pausado |
|---|---|---|
| Pausas de más de 0.6 s | 7 | 81 |
| Tiempo muerto | 1 % | 11 % |
| Una pausa cada | 89 s | 9 s |

El primero es casi imposible de cortar: no hay costuras. El segundo dio cuatro
tramos limpios. Medirlo antes de elegir el video ahorra la sesión entera:

```bash
ffmpeg -hide_banner -i audio.wav -af "silencedetect=noise=-40dB:d=0.6" \
  -f null /dev/null 2>&1 | grep -c silence_start
```

De once minutos y medio salieron 128 segundos aprovechables, un 18 %. Para un
tutorial es una proporción normal: el recorrido por el código no da nada que se
entienda suelto, y todo lo bueno está al principio y al final.

### Las pausas no bastan: mide también los deícticos

**La densidad de pausas mide si el audio se deja cortar, no si lo que se dice se
entiende suelto.** Son dos cosas distintas y confundirlas cuesta una sesión entera.

Un tutorial de programación en vivo tiene pausas magníficas, una cada cinco
segundos, porque se para a teclear. Y no sirve para nada: cada frase apunta a algo
que solo existe en la pantalla. "Aquí le colocamos los constructores", "éste no es
el que me falta".

La medida que sí predice es la proporción de **deícticos**: aquí, acá, éste, ésta,
esto, eso, ahí. Palabras que solo significan algo viendo la pantalla.

```python
DEIX = r'\b(aqu[ií]|ac[áa]|[ée]ste|[ée]sta|[ée]stos|[ée]stas|esto|eso|ah[ií]|all[áa])\b'
```

Tres videos del mismo canal:

| | Pausas | Deícticos | ¿Sirve? |
|---|---|---|---|
| Tutorial con introducción hablada | una cada 9 s | 4.4 % | Sí, cuatro tramos |
| Programación en vivo | una cada 5 s | 9.6 % | No, ninguno |
| Ensayo de 2:29 sobre un libro | una cada 6 s | 2.0 % | Sí, un corto completo |

**Por encima del 8 % hay que descartar el video para este formato.** Y conviene
medirlo antes de transcribir entero: basta muestrear dos o tres minutos.

Un video descartado no es material perdido, es material para otro formato: recorte
vertical de la pantalla con subtítulos grandes, que es una ruta distinta donde la
imagen sí importa.

## Componer un corto con varios trozos

Los tramos buenos suelen estar separados en el original. Juntar problema, dolor y
solución en ese orden da mejor corto que los tres sueltos.

Dos reglas al encadenar:

- **Un solo fundido, al final.** Si cada pieza trae el suyo, se oye un bajón de
  volumen en cada costura. Se extraen en crudo, se pegan, y solo entonces se
  aplican fundido y normalización sobre el conjunto.
- **Ambiente real en los huecos, nunca silencio digital.** Un `anullsrc` mete ceros
  absolutos y en una grabación con ambiente se oye como una caída del audio.
  `cortar.py` busca el medio segundo más callado del propio original y lo usa de
  relleno. La costura pasa de -120 dB a -47, que es el cuarto de la persona.

## El plan de escenas

Un JSON por corto. Aquí no se decide ningún tiempo: los cortes ya vienen
verificados contra el guardián.

```json
{"slug": "...", "audio": "clips/x.wav", "duracion": 92.14, "imagenes": "img",
 "escenas": [
   {"tipo": "titular", "fin": 13.51, "rotulo": "El problema",
    "h1": "Te piden|una web", "cuerpo": "Y no saben *qué preguntar*.",
    "t_cuerpo": 8.6, "imagen": {"src": "a.png", "y": 1120, "alto": 560, "t": 10.2}}]}
```

Tipos: `titular`, `lista`, `gigante`, `bloque`, `cierre`.

**Marcado del plan: solo dos símbolos.** `*texto*` pinta en azul y `|` salta de
línea. Todo lo demás se escapa. Nunca se escriben etiquetas HTML en el plan: si se
pasan, salen impresas tal cual en el video. El salto explícito es para titulares
cortos, donde cada línea es una decisión; el texto corrido se deja envolver solo.

**El texto en pantalla se corrige a mano.** La transcripción trae errores justo en
lo que más se nota: nombres de producto, marcas y citas. Si el rótulo dice lo que
sacó la máquina, se publica el error.

## Imágenes

Las etiquetas `img` no se animan nunca: se anima el envoltorio. Y ninguna imagen se
deja plana, siempre lleva un acercamiento lento durante toda su escena.

Antes de bajar un modelo de imagen, preguntarse si el estilo se dibuja por código.

**Se probaron las dos vías sobre la misma placa y ganó el código.** FLUX hizo
exactamente lo que se le pidió y el estilo risográfico salió bien, pero el color no
era el de la paleta: crema `#FEF6D0` amarillento contra el `#F0EBDE` gris cálido de
la página, y un azul acero contra el cobalto `#1F2BE0`. Dentro de la composición el
plato parecía un papel distinto pegado encima, y los dos azules cantaban donde se
tocaban. Un modelo difusivo no sabe cuál es tu hexadecimal: te da un color parecido,
y en una paleta de dos tintas planas parecido es equivocado.

La placa dibujada usa los mismos tokens CSS que el resto de la página, así que encaja
por construcción, y es vectorial. Un modelo difusivo se reserva para cuando haga falta
fotorrealismo o textura, que es donde el código no llega.

**Las placas viven en el generador, no en el plan.** Se piden por nombre:

```json
"imagen": {"dibujo": "vaiven", "y": 1190, "alto": 490, "pie": "..."}
```

Así el plan sigue sin contener marcado, que es la regla. Un catálogo de cuatro o cinco
dibujos cubre bastante: un formulario en blanco, flechas de ida y vuelta, una lista de
puntos, cajas anidadas.

Si se usa FLUX con `mflux`: el repositorio está **restringido** y exige cuenta de
Hugging Face, aceptar los términos y `hf auth login`. Y `--quantize 4` cuantiza al
cargar, no al descargar: bajan los 24 GB completos igual.

En el prompt, pedir explícitamente que **no ponga texto**. Los modelos difusivos
escriben letras deformes. Los rótulos los pone la composición, que es donde se
controla la tipografía. Y usar semilla fija, para que regenerar un corto mañana dé
exactamente el mismo resultado.


## Varias identidades en un mismo generador

Cada plan elige su hoja de estilo:

```json
{"slug": "...", "estilo": "estilo-estrategia.css", "escenas": [...]}
```

La hoja define los mismos nombres de clase siempre (`rotulo`, `h1`, `gigante`,
`cuerpo`, `fila`, `plato`, `fantasma`), así que el generador no cambia: cambia la
piel. Añadir una identidad nueva es escribir un CSS más.

Conviene que cada tipo de contenido tenga la suya. Programación y estrategia no se
ven igual, y usar la misma piel para todo delata que hay una plantilla detrás.
Tres probadas hasta ahora: papel crema con cobalto y rejilla para contenido
técnico; verde profundo con crema y serif para texto citado; tinta casi negra con
hueso y latón y condensada para reflexión.


## Rutas: contra el plan, nunca contra el proceso

El plan vive junto a sus clips, así que sus rutas son relativas **a él**. Si el
generador las resuelve contra el directorio desde el que se lanza, funciona solo
mientras uno esté parado en el sitio exacto y revienta en cuanto se llama desde
la raíz del repositorio.

```python
generar(plan, destino, css, base=ruta_plan.parent)
```

Es una clase de error que no da la cara en las pruebas, porque durante el
desarrollo uno suele estar ya dentro de la carpeta correcta.


## Videos grabados de corrido

Una reseña de libro de tres a cinco minutos, hablada sin guion, trae pocas pausas
de 0.35 s o más, y casi ninguna cae donde termina una idea. En cinco videos
seguidos ninguna frase elegida tenía un silencio a menos de tres segundos.

Lo que funcionó:

1. **Bajar el mínimo de pausa a 0.18 s** (`Guardian(audio, minimo=0.18)`). Una
   respiración corta sigue siendo un corte limpio si la energía cae bajo el umbral,
   y aparecen dos o tres veces más costuras.
2. **No aceptar el silencio que propone el guardián sin mirar el lado.** Elige el
   más cercano, esté antes o después de la palabra. Pedir el final de «algo» en
   101.53 devolvió 100.45, que corta la palabra.
3. **Las marcas por palabra de un archivo largo se corren alrededor de las pausas.**
   Whisper sobre cinco minutos pone el hueco una palabra antes o después de donde
   está. Para cada costura dudosa se transcribe **solo una ventana de seis
   segundos** alrededor, que da marcas mucho más finas, y se cruza con la energía
   en ventanas de 10 ms: el corte va dentro del valle, no en la marca.
4. **Verificar cada clip transcribiéndolo ya cortado** y leer la primera y la
   última palabra de cada pieza. Así salieron un «escalar» colado al principio de
   una pieza y un «vas a destruir» sin «la creatividad».

Al transcribir el clip, Whisper a veces **inventa una palabra al arranque** («Porque
yo creo…» cuando el clip empieza en silencio y la primera palabra es «yo»). Si la
energía dice que ahí hay silencio, manda la energía.

## Un plan, dos versiones

`bin/short_variants.py` escribe las dos versiones de un corto desde un solo plan:
`index.html` solo con gráficos y `compositions/with-footage.html`, que alterna la
cara sincronizada con los gráficos. Cada escena lleva `face: true/false`; las de cara
muestran su titular como texto inferior sobre el degradado oscuro.

```json
{"face": true, "at": "si a ti te dieron", "h1": "Si te dieron el|don de *cantar*",
 "notes": [{"text": "Puedes ministrarlo y generar ingresos con eso.", "at": "generar ingresos"}]}
```

**Ningún tiempo va escrito en el plan.** Cada escena y cada elemento llevan una frase
`at` que se busca palabra por palabra en la transcripción del clip, a partir del
inicio de la escena. Si la frase cae después de que la escena termina, avisa.
`index.html` no se reescribe si ya existe, salvo con `--force`: puede tener cambios
hechos en el Studio.

## Video completo en 16:9

`bin/full_video.py` monta un video largo entero con su propio audio y los puntos en
tipografía, sin la imagen original. Mismo sistema de frases `at`; escenas `title`,
`statement`, `list`, `question` (numeral grande y barra de progreso de las
preguntas), `steps` (cadena horizontal para ejemplos) y `closing`.

Dos cosas que solo aparecen en duración larga:

- **Whisper se salta el arranque** si el video empieza hablando sin pausa. El log
  lo dice: `speech detected at 5.5s`. Transcribir aparte los primeros diez segundos
  para saber qué hay ahí antes de recortarlo.
- **El render en disco no cabe.** Nueve minutos a 1080p piden unos 132 GB de cuadros
  temporales y el render falla antes de empezar. Con
  `PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS=900` codifica en streaming, sin
  disco, y además fue rápido: 8:51 en cuatro minutos. `--low-memory-mode` también
  evita el disco pero fija un solo worker.

## Resumen narrado con voz sintética

Un video largo resumido a tres minutos, **sin la voz original**: guion nuevo, voz
local, imágenes generadas cada 15-30 s y los puntos en tipografía. Probado con un
tutorial de Zoom de 9:52 resumido a 2:54.

El orden importa: **primero la voz, después el montaje.** La duración de cada
escena la decide la narración, así que no se puede montar antes.

1. Guion en `narracion.json`, una entrada por escena. El campo `say` es lo que lee
   la voz y se escribe **como se pronuncia**; lo que se ve en pantalla va en el plan.
2. `bin/narrate.py` genera cada escena con Chatterbox, la transcribe con Whisper, la
   compara con el guion y repite la toma si no coincide (hasta cuatro). Recorta los
   bordes, iguala el nivel y las une con 0.9 s de respiro. Escribe `voice.wav` y
   `timing.json`.
3. Los límites de escena salen de `timing.json` (inicio de cada escena menos 0.25 s,
   para que la transición caiga en el respiro) y se pasan como `start` a
   `full_video.py`. Los elementos dentro de la escena se anclan con frases `at` en
   la transcripción de la voz.
4. Imágenes: `"image": "assets/img/x.png"` en la escena la pone a pantalla completa
   con un velo desde la izquierda y el texto encima.

**Ritmo.** Chatterbox habla rápido: unas 3.7 palabras por segundo. Si el usuario la
quiere más pausada, no se regenera: `"tempo": 0.9` en `narracion.json` aplica
`atempo` al unir las escenas, baja la velocidad sin cambiar el tono y conserva las
tomas ya verificadas. Whisper la sigue entendiendo entera (626 de 628 palabras). Al
cambiar el tempo hay que rehacer `timing.json`, la transcripción y el plan: algún
ancla puede caer al final de su escena y hay que adelantarla una palabra. Tres minutos piden
unas 630 palabras con respiros de 0.9 s. El primer guion, de 372 palabras, habría
dado dos minutos.

**El respiro es por escena.** `gap` en la raíz de `narracion.json` es el silencio que
va detrás de cada escena, y **cualquier escena puede sobrescribirlo** con su propio
`"gap"`. Ahí está el ritmo: se sostiene después de la frase que tiene que aterrizar y se
corre donde no debe respirar. En `ley-del-uso` el general era 0.6 s con `idea` a 1.0,
`ley` a 1.2, `frase` a 1.1 y `musculo` a 0.35. Sin override, todas usan el del guion.

**Pronunciación.** Probar cada nombre propio antes de dar la voz por buena:

| Escrito | Se oyó | Solución |
|---|---|---|
| zum punto u ese | «un punto USB» | no leer la dirección; decir «la página de Zoom» y mostrarla en pantalla |
| plan pago | «gran pago» | «plan de pago» |
| López Pagán punto com | «lopezpavan.com» | «la página López Pagán punto com» |
| Zoom (en Kokoro) | «Tom» | Chatterbox lo dice bien; en Kokoro, escribir «Zum» |

Si varias tomas duran exactamente lo mismo no es un corte: la duración depende del
texto, no de la toma. Se comprueba transcribiendo y comparando, no por la duración.

**Datos viejos.** Un tutorial de hace años trae datos que cambiaron (en este, 45
minutos gratis que hoy son 40, y Hangouts que hoy es Meet). Se pregunta al usuario
si se actualizan o se respeta el original; aquí se actualizaron.

**Elegir imágenes pensando en el texto.** Con el texto a la izquierda, se prefiere
la candidata con el objeto a la derecha. Si el objeto quedó a la izquierda y la
imagen no tiene letras, se refleja horizontalmente en vez de regenerarla.


## Dos motores de voz

`bin/narrate.py` genera con **Chatterbox** por defecto y con **Kokoro** si el guion lo
pide. Son distintos en algo que cambia el flujo de trabajo:

```json
"voice": {"engine": "kokoro", "id": "ef_dora", "lang": "es", "speed": 0.84}
```

| | Chatterbox | Kokoro |
|---|---|---|
| Cómo | `mlx_audio`, con o sin referencia clonada | `hyperframes tts`, voces del catálogo |
| Repetir toma | sirve: cada toma sale distinta | **no sirve**: es determinista |
| Ritmo | `"tempo"` con `atempo` al unir | `"speed"` al generar |
| Acierto en español | 10 de 11 frases pedían reescritura o repetición | 10 de 11 a la primera |

**Kokoro es determinista.** La misma frase devuelve siempre el mismo audio, así que una
toma que falla la verificación **se reescribe, no se repite** — `narrate.py` fuerza una
sola toma con ese motor. Dijo «Preserva tu turno» por «Reserva tu turno» las cuatro veces;
«Reserva tu cita» salió clavada. En español solo tiene una voz, `ef_dora`.

**Identificar una voz que llega en un wav** —«usa esta»— se hace midiendo, no oyendo: el
tono fundamental por percentiles y el centroide espectral del archivo, contra una sonda
generada con cada candidata. El ejemplo de HyperFrames dio 137/166/220 Hz y centroide
1389; `ef_dora` 136/174/224 y 1285; `am_michael` 93/113/157 y 1853. No hay empate posible.

## Las marcas por palabra de una pista montada

Una narración unida escena a escena **no se puede anclar con la transcripción tal cual**.
Whisper desvía los tiempos hasta **1.4 s** sobre la pista completa y además los estira: en
una escena repartió 3.09 s de habla sobre 3.85 s. Los límites de `timing.json` sí son
exactos, porque los construye la concatenación.

Así que cada escena se **rebasa y se reescala** contra su propio tramo:

```python
w0, w1 = chunk[0]["start"], chunk[-1]["end"]
scale = (scene["end"] - scene["start"]) / (w1 - w0)
cue = scene["start"] + (w["start"] - w0) * scale
```

Para repartir las palabras por escena se cuenta el guion, y ahí está la trampa: **Whisper
no devuelve una palabra por palabra escrita**. «Cuarenta» vuelve como `40`, «de cantazo»
vuelve pegado como `decantazo` y «Asicalao» vuelve partido en `así calao`. Cualquiera de
las tres corre el reparto una posición y **todos los rótulos desde ahí quedan desplazados**.
Se ve enseguida —una escena termina con la primera palabra de la siguiente— y se evita con
una línea: `assert sum(counts.values()) == len(words)`.

Si una escena tiene una lista corta de palabras que disparan gráficos, conviene medirla
**sobre su propio wav** y dividir por el `tempo`: en la pista montada, «tijera» caía un
segundo antes de donde se oye.

## El mismo video con varias voces

Una vez aprobado el montaje, cambiar la voz no es rehacer el video: es otra carpeta
de narración y otra renderización.

```bash
bin/build_motion.sh narracion-cof_03034 zoom-motion-cof_03034
```

El script une las escenas de la narración, la transcribe, resuelve el plan de
motion graphics contra esa transcripción (los límites de escena salen de su
`timing.json`), copia las composiciones preparadas del proyecto base, genera,
revisa y renderiza. Tarda unos cuatro minutos más lo que tarde la voz.

Lo que cambia de una voz a otra y hay que revisar cada vez:

1. **Comparar cada escena con el guion** con Whisper `medium`. Con `small` pasan
   errores que se oyen. Las palabras que fallan se regeneran con una comprobación
   concreta: la toma solo vale si Whisper oye esa palabra.
2. **El cierre con el dominio**, que cada voz dice distinto (ver
   `voz-clonada.md`). Se prueban variantes hasta que Whisper escriba el dominio
   junto.
3. **Frases que la voz corta siempre en el mismo sitio**: se acortan.
4. **Anclas que ya no existen en la nueva transcripción** («pizarra» → «pisaba»,
   «recibe» → «recibió»). `full_video.py` ya no se detiene: si la frase exacta no
   está, se ancla en su palabra más larga dentro de los 40 s siguientes y lo avisa
   con `note:`. Si eso cae mal, `build_motion.sh` acepta un JSON de reemplazos para
   el plan de esa voz.
5. **Revisar los cuadros en el centro de cada escena según el `timing.json` de esa
   voz**, no con los segundos de la versión anterior: con otra voz las escenas se
   corren y el cuadro cae a mitad de una transición.

Si un cambio de texto afecta solo a una voz (el cierre, una frase acortada), se
hace en su `narracion-<voz>.json`, nunca en el guion base.

## Cambiar la voz de una composición escrita a mano

`build_motion.sh` sirve cuando el video nace de un plan: se vuelve a resolver y ya. Pero un
corto con las escenas, los rótulos y los barridos escritos como números literales en el
`index.html` no se puede regenerar — hay que **mover cada número**.

**Un desfase fijo no vale.** Al pasar `ley-del-uso-rojo` de la voz de Chatterbox a
`hombre2`, la narración creció de 42.9 a 45.4 s, pero no de forma pareja: la primera frase
empieza igual y la última arranca **2.2 s más tarde**. Sumar una constante descoloca la
mitad del corto.

Lo que funciona es un **mapa por tramos** entre las dos narraciones. Cada frase vieja
apunta a la misma frase nueva, y lo que cae entre dos frases se interpola:

```python
knots = sorted(set([(0.0, 0.0)]
                   + [k for a, b in zip(old, new)
                      for k in ((a["start"], b["start"]), (a["end"], b["end"]))]
                   + [(OLD_END, NEW_END)]))

def warp(t):
    for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
        if t <= x1:
            return round(y0 + (t - x0) * (y1 - y0) / (x1 - x0), 2)
    return NEW_END
```

`old` y `new` son las listas de escenas de los dos `timing.json`. Como los silencios
también se estiran proporcionalmente, **un corte que caía en un silencio sigue cayendo en
un silencio**: eso es lo que hace que el resultado se sostenga sin revisar a ojo.

Se le pasa por encima a todo lo que sea un instante:

| Qué | Cómo |
|---|---|
| `data-start` / `data-duration` de cada escena | `warp(inicio)` y `warp(inicio+dur) − warp(inicio)` |
| el array `scenes` del script | igual |
| la posición de cada `tl.to` / `fromTo` / `set` | es el último número de la sentencia, `, N);` |
| la lista de barridos, cues y anclas | el segundo elemento de cada par |
| los eventos de `sfx.json` | el campo `t` |

**Las duraciones cortas se dejan.** Un `duration: 0.34` en una entrada de rótulo no gana
nada estirándose un 6 %. Solo se reescalan las que valen una escena entera —los empujes de
placa— buscándolas contra la lista de escenas.

Cuidado con el regex de la posición: `, ([\d.]+)\);` pasa por todo el archivo, hoja de
estilo incluida. En CSS no engancha porque los números van seguidos de `%` o `px` antes del
paréntesis, pero conviene mirar el `diff` y comprobar que solo cambiaron líneas de tiempo.

Después, dos comprobaciones: que **cada corte nuevo cae dentro de un silencio medido**, y
que el `lint` sigue en cero. En `ley-del-uso-rojo-hombre2` salieron once escenas, trece
barridos y cuarenta tweens movidos sin tocar un número a mano; el corto pasó de 45.5 a
47.6 s.

La variante va en carpeta propia con la convención **`<corto>-<voz>`**, que es la que ya
usan los videos completos (`zoom-en-tres-minutos-prf_03397`), y con su propio `assets/audio`
— si comparte la carpeta por enlace simbólico con el original, la voz nueva descuadra al
viejo. Las imágenes sí se comparten.

## De un documento a un video narrado

Mismo sistema, pero el guion sale de un documento (un informe HTML, un plan) en vez
de un video. Probado con el plan interno de crecimiento digital de un cliente, de
diez secciones, resumido a 3:29.

1. **Preguntar la audiencia antes de escribir.** Un documento marcado como interno
   se narra tal cual para el equipo; para el cliente se reescribe en positivo y sin
   hallazgos crudos. Cambia el guion entero.
2. **Una escena por sección con sustancia**, no por encabezado. De diez secciones
   salieron doce escenas; la de metodología («sobre los números») se redujo a las
   dos preguntas abiertas del final.
3. **Cada dato del documento pide su gráfico**:

   | En el documento | Gráfico |
   |---|---|
   | Un conteo («30 H1», «43 artículos») | `count-up` |
   | Una corrección («usted» → «tú», título en inglés → español) | `strikethrough-replace` pegado |
   | Pares o elementos que llegan uno a uno | `notification-stack` |
   | Listas de categorías o de páginas | `grid-card-assemble` (`grid` o `list`) |
   | Fases de una hoja de ruta | escena `steps` |
   | Ideas abstractas (decidir, revisar) | foto de Juggernaut |

4. **Siglas y nombres de marca en la voz.** «Wix» se escribe «Wics»; los números van
   en letra en el guion, pero Whisper los devuelve en cifras, así que **las anclas
   de números van en cifras** («30», «43»). Un nombre de marca que la voz no sabe
   decir («Sociants» → «los oceans») se quita de la narración y queda solo en
   pantalla.
5. **Diffusion y letreros.** Un poste con flechas trae letras inventadas aunque el
   negativo diga *text*. Se cambia el objeto (un camino que se divide), no se
   insiste con el negativo.
6. **Componentes de dos columnas pensados para palabras cortas.** `strikethrough-replace`
   pone lo viejo y lo nuevo lado a lado; para un título largo se apila en filas
   (`grid-auto-flow: row`), con el texto viejo más pequeño y en una línea para que
   la raya lo cruce entero.

## Short narrado vertical

`full_video.py` también hace shorts: `"orientation": "portrait"` en el plan y
`"style": "strategy-portrait.css"`. El lienzo pasa a 1080×1920 y la hoja coloca el
texto en la mitad de abajo (desde y≈1010, sin pasar de y≈1536, donde empieza la
interfaz de Shorts) y deja la mitad de arriba para gráficos y para el objeto de la
foto. Las fotos van a pantalla completa con un velo que sube desde abajo.

Para las fotos, `cover_image.py` tiene la disposición `portrait_top`: objeto arriba,
abajo vacío. Aun así una de cada dos candidatas pone el objeto abajo, donde irá el
texto; se elige la otra.

El velo de la hoja vertical tapaba bien el titular pero no el `eyebrow`, que está en
y=1010: con la rampa vieja (1120 px de alto, 0.88 al 30 %) ahí solo había un 55 % de
velo y el rosa sobre hierba al sol daba 2.75:1. En `strategy-portrait-fucsia.css` el
velo pasa a 1200 px con 0.90 al 25 %, y las diecinueve comprobaciones de texto pasan
AA. Si una hoja vertical estrena fondo claro, ese es el primer sitio donde mirar.

Los bloques del catálogo se dimensionan con `cqmin` de su caja, así que en vertical
una caja ancha y baja los deja diminutos. Una caja más cuadrada los agranda:
`state-chip-rail` en `[140, 300, 800, 440]` con `scale` 1.3 se lee; en
`[90, 260, 900, 320]` con 1.15 era una tira de hormigas. Con tres chips en lugar de
cuatro cabe holgado en 1080 px.

Una escena vertical sin foto ni video deja la mitad de arriba vacía. Se llena con
`"ghost"`: la palabra clave en League Gothic de 560 px al 7 % de opacidad, que además
deriva sola. `"ghost": "AMAR", "ghost_x": 40, "ghost_y": 120`.

Probado con un video en inglés de 1:21: sin `--language`, Whisper transcribe
traduciendo al inglés; con `--language es` traduce al español. Ninguna de las dos es
la voz original, así que el guion se escribe como resumen propio en español, no se
copia la traducción.

`check` marca `text_occluded` en `strikethrough-replace` porque la raya tapa la
palabra tachada. Es el efecto buscado; ni `data-layout-allow-overlap` ni
`data-layout-ignore` en la raya lo silencian. Se deja anotado como falso positivo.

## Shorts sacados de un video largo ya montado

Cuando el video completo ya está aprobado, los shorts salen del **mismo material**:
su audio, su video y su transcripción. Nada se vuelve a narrar.

1. **Elegir los tramos** con `guardian.py` (`minimo=0.18` si la charla es de corrido)
   pidiéndole el silencio más cercano a la frase de entrada y a la de salida. Si
   contesta `NO SILENCE`, la frase no sirve de borde: se busca otra a un par de
   segundos. De once minutos salieron cinco tramos limpios de 14 a 53 s.
2. **Cortar el audio** con `cortar.py` desde `cortos.json` (una pieza por corto).
3. **Cortar el video con los mismos tiempos**, sin audio, para que no haya dos
   pistas que sincronizar:

   ```
   ffmpeg -ss <inicio> -i video.mp4 -t <dur> -an -c:v libx264 -crf 20 -y clips/<slug>.mp4
   ```

   La diferencia entre audio y video queda en 30 ms o menos; no hace falta ajustar.
4. **Transcribir cada clip por separado.** `transcribe` escribe siempre
   `transcript.json` en la carpeta del proyecto, así que se renombra después de cada
   pasada. Esa transcripción es la que usan las frases `at` del short, con tiempos
   que empiezan en cero.
5. **Leer las cinco transcripciones seguidas** antes de escribir los planes: ahí se
   ve si el corte se llevó media palabra y cuál es la frase exacta para anclar.
6. Un plan por short en `fuentes/<video>/plan-corto-<slug>.json`, con
   `"orientation": "portrait"`, el audio del clip y el video del clip dentro del
   marco de teléfono. El `data-media-start` que escribe el generador es la hora de
   la composición, y como el clip está recortado al mismo tramo, coinciden sin
   tocar nada.

El marco de teléfono en vertical: `"box": [220, 150, 640, 700]`, que deja el texto
desde y=1010 sin que se toquen. Con fuente cuadrada (368×368) el `object-fit:
contain` deja una franja de 30 px arriba y abajo dentro de la pantalla; recortar
para llenar se come las palabras del documento que se está mostrando.

Comprobación de que el clip se mueve dentro del marco: dos cuadros del render
separados tres segundos, recortados a la zona de la pantalla; la diferencia media
pasa de 10. Si diera 0, el video estaría congelado en el primer cuadro.

## Cuando no hay ningún silencio donde cortar

En «Define la misión de tu negocio» el guardián no encontró **ni un** silencio
cerca de las seis frases elegidas: 117 pausas en nueve minutos, y la más próxima a
1,6 s del sitio. Habla de corrido, sin respirar entre ideas.

`guardian.py` tiene ahora un plan B, `borde(segundo, extremo)`: devuelve el
silencio real si lo hay y, si no, el **valle** de energía más cercano (RMS en
ventanas de 20 ms), junto con una etiqueta que dice cuál de los dos tocó. Con el
fundido de entrada de 0,12 s de `cortar.py` el corte no se nota.

La ventana del valle es **asimétrica**: al entrar se busca 1 s hacia atrás y solo
0,15 s hacia delante, y al salir al revés. Buscando igual hacia los dos lados el
mínimo cae dentro de la primera palabra y se la come: el primer intento perdió
«Esto te ayudará» y partió «creciendo» entre dos cortos.

Aun así, el valle no siempre existe: entre dos palabras pegadas no hay ninguno.
Ahí el corte se pone **a mano en el límite de palabra** que dan los tiempos de
Whisper, y después se comprueba. De seis cortos, tres hubo que ajustarlos así.

Dos cosas que hay que mirar en cada clip, siempre:

- **La cola.** El fundido de salida de `cortar.py` dura 0,3 s, así que hay que
  dejar ese margen *después* de la última palabra. Cortando justo en su final, el
  fundido se la traga: «podríamos estar» se quedó en «podríamos est…».
- **La cabeza.** Whisper se salta las primeras palabras de un archivo que empieza
  hablando de golpe. Para saber qué hay ahí de verdad se transcribe el clip con
  1,5 s de silencio delante (`-af "adelay=1500|1500"`) y se le restan 1,5 s a
  todos los tiempos. Así se descubrió que los tiempos de palabra del video largo
  iban 0,8 s por detrás en esa zona, y que el corte «limpio» empezaba a mitad de
  frase.

## Escenas `list` en vertical

El `eyebrow` está fijo en y=1010 y la columna se coloca con `y`. Si se baja la
columna a 1010 para que quepan los puntos, `check` da `content_overlap`: el
titular se traga el eyebrow. La columna no puede subir de 1090.

Con esa restricción, en 1080×1920 caben **tres puntos como mucho** y el titular
tiene que ser de una sola línea: 121 px de titular + 30 de hueco + tres puntos de
102 px son 427, y 1090+427 = 1517, justo por encima de y=1536 donde empieza la
interfaz de Shorts. Con cuatro puntos se sale. Si el orador enumera cuatro cosas,
se parte en dos escenas de dos.

Y una foto usada en dos escenas del mismo proyecto da `duplicate_media_discovery_risk`
en el lint. Se cambia una de las dos por otra imagen.
