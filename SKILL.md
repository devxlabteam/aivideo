---
name: aivideo
description: Use when making a video, animated clip, teaser, explainer, reel, short or captioned cutdown from a script, a recording, a sermon, an interview or any narration — and the work must stay on the local machine, without CapCut, Premiere, Higgsfield, TurboScribe, Kling or any paid service.
---

# AIVIDEO — video montado por código, todo local

## Principio

**La marca de tiempo es el montaje.** No se arrastra nada. La voz se transcribe con marcas por palabra, y esas marcas entran literalmente como atributos en un HTML que se renderiza a MP4. Cambiar cuándo aparece una toma es editar un número en un archivo versionado.

De ahí sale la segunda regla: **nunca se inventan los tiempos.** Si un elemento aparece en el segundo 24.05 es porque la transcripción dice que ahí se pronuncia esa palabra, no porque quedaba bien.

## Cuándo usarlo

- Convertir un guion o una grabación en video publicable
- Clip vertical para Reels, Shorts o TikTok a partir de material largo
- Teaser, explicativo, tarjeta de título, presentación animada
- Subtítulos o rótulos sincronizados a una voz
- Recortar una prédica, entrevista o podcast a su mejor tramo
- Montar un corto en un estilo con nombre —**cine**, **documental**, **rojo**— o decir qué estilos hay
- Contar un proceso, recorrido o caso de uso **como la historia de alguien** (storytelling) — ver `references/narrativa-storytelling.md`

**Cuándo no:** edición de material filmado donde la imagen es el contenido (entonces la herramienta es un editor de video de verdad), o cuando hace falta imagen fotorrealista que el código no puede fingir.

## La receta «anuncio»

**«Un anuncio»**, **«un spot»** o **«como el de la barbería»** no piden un estilo sino una
receta entera: corto vertical de 40 s para un negocio local, gramática de cine, metraje de
archivo, las fotos del cliente como antes y después y tarjeta con la llamada a la acción.
Leer `references/receta-anuncio.md`, que trae el esqueleto de guion de once escenas y las
cuatro cosas que hay que preguntar antes de escribir nada.

## Los estilos

Cada gramática visual tiene nombre. **Si el usuario pide la lista de estilos, se
contesta con esta tabla** —nombre y una línea— sin abrir nada más. Si pide uno por su
nombre, se lee su referencia **antes** de escribir una sola etiqueta.

| Nombre | Se le dice también | Qué se ve | Ejemplo | Referencia |
|---|---|---|---|---|
| **editorial** | «el normal», «el de siempre» | foto a sangre, velo oscuro y columna de texto anclada a la palabra | `mision-amazon`, `matrimonio-vara` | `composicion.md` + `tipografia.md` |
| **cine** | «corte cinematográfico», «como amazon-cine» | capas con paralaje, marcas dibujadas a mano y capa de película encima | `mision-apple-cine` | `estilo-cine.md` |
| **documental** | «anotado», «como ley-del-uso» | corchetes, reglas, medidores y diagramas SVG que anotan la propia imagen | `ley-del-uso` | `estilo-documental.md` |
| **rojo** | «netflix», «el borde que se dibuja» | titulares en ficha de borde rojo que se descubre de izquierda a derecha, foto limpia | `ley-del-uso-rojo` | `estilo-rojo.md` |
| **cara** | «con su cara», «que salga hablando» | se alterna a la persona a cámara con las escenas gráficas | variantes de los cortos del canal | `variantes-con-imagen.md` |
| **pantalla** | «con la pantalla», «que se vea lo que hace» | grabación de pantalla recortada a vertical bajo el titular | idem | `variantes-con-imagen.md` |
| **surreal** | «que se transforme», «como barberia» | una foto se derrite, se incendia y se abre en otra; sin cortes | `barberia` | `estilo-surreal.md` |
| **charla** | «video completo», «el de 16:9», «con el móvil al lado» | horizontal: los puntos en tipografía a un lado y el clip original en un marco de dispositivo al otro, con la voz real del clip y bloques del catálogo. **Se puede re-pielar** (la piel `strategy-wide.css` no es obligatoria): hay skins oscuros/marca | video completo de Zoom | `pipeline-cortos.md` + `composicion.md` |
| **emporio** | «estilo emporio», «negro y mostaza», «como el de Emporio» | re-skin del formato **charla** (`full_video.py`): **fondo negro + acento mostaza** de marca, titulares Poppins con la palabra clave en mostaza, rótulos mono. Sibling `consola-charla` = la misma piel en **verde terminal**. Bueno para demos de negocio/SEO con el clip dentro del móvil | `emporiopr/presencia-digital` (serie SEO básico) | `estilo-emporio.md` |
| **emporio vertical** | «estilo emporio en vertical», «los cortos de Emporio», «como el de Ana» | la misma marca en 9:16 con `bin/generar.py`: **placa generada por tema bajo un velo negro medido** y tipografía encima, Oswald en titulares y mono en rótulos, acercamiento lento en cada foto. Sin metraje y sin cara | `emporiopr/{ana,felipe,sofia}` (serie Presencia) | `estilo-emporio-vertical.md` |
| **tutorial** | «tutorial», «paso a paso», «screencast», «screencapture» | un **screencast** usado tal cual, horizontal 16:9 (letterbox teal-oscuro), con **slide de inicio** y una **tarjeta de título teal antes de cada parte**; si trae narración, las tarjetas se insertan en las pausas y los títulos siguen el flujo real de la voz | `anadir-qr-canva` (QR en Canva) | `estilo-tutorial.md` |
| **teal** | «el de la plantilla», «como fe con fundamentos», una imagen de plantilla de presentación | horizontal completo: paneles teal, la toma original en círculos, Pexels, versículos, cifras, líneas de tiempo y mapas, todo anclado a la voz | `fe-con-fundamentos` | `estilo-teal.md` |
| **mariana** (deck) | «menos circular», «como el deck de mariana», «con los colores de mi producto» | horizontal completo, **rectangular**: secciones numeradas con regla, tarjetas de módulos con borde y header, flujos de chips con flechas, y la grabación **a pantalla completa** con caption; los gráficos se funden con los slides del propio producto | `mariana-completo` | `estilo-mariana.md` |
| **menta** | «verde menta», «el de menta» | el teal en **verde menta**: misma gramática, otra paleta | `escalar-enterprise` | `estilo-menta.md` |
| **anaranjado** | «naranja», «anaranjado» | el teal en **naranja**: misma gramática, otra paleta | video de agentes de IA en ventas | `estilo-anaranjado.md` |
| **navy** | «navy», «azul navy», «azul marino» | el teal en **azul navy** corporativo: misma gramática, otra paleta. Bueno para salud, finanzas, seguros, B2B serio | explainer SDOH / referidos closed-loop (Managed Healthcare Executive) | `estilo-navy.md` |
| **navy documental** | «navy documental», «documental en azul marino», «como estrategia-patrimonio» | **otra cosa que `navy`:** la gramática **documental** de `ley-del-uso` (capa de película, tres registros tipográficos) en paleta navy y **16:9**, con **footage de Pexels** a pantalla completa o media. **Hand-authored** (HTML+GSAP, no generador). Historia por protagonista | serie **Estrategia Patrimonio** (`estrategia-patrimonio/{marcos,carmen,luis,rosa,angel}`) | `estilo-navy-documental.md` |
| **carmesí** | «carmesí», «#E6383B», «rojo» en formato wide | el teal en **rojo carmesí** (#E6383B): misma gramática, otra paleta. Ojo: distinto del corte vertical **rojo** (Netflix) de la lista de arriba | video de equipo de startup (Harvard i-Lab) | `estilo-carmesi.md` |
| **vino** | «vino», «burdeos», «rectangular», «cuadrado/diagonal» | wine/burdeos **rectangular** (cero círculos): **deriva de `mariana-deck`**, no del teal. Cuadrados y acento diagonal por `skew`. Ojo: `clip-path` masivo rompe el render (negro) y `box-shadow` en `.footage` deja una franja fija | `vino-agentic` (Why Software Factories Fail) | `estilo-vino.md` |
| **consola** | «consola», «terminal», «estilo tech», «como JavaScript Mastery», «dark/ingeniería» | reskin **dark terminal** del teal (mismo generador): lienzo casi negro, rótulos en **monoespaciada** mayúscula, titulares con la palabra clave en **verde terminal**, tarjetas oscuras con borde fino, sin círculos de foto, y `verse`/`hl` convertidos en **bloque-cita de terminal**. Va **más allá de una paleta** (tipografía + overrides en línea). 2D con GSAP, **sin 3D** | `engineering-ai-agents` (The Engineering System for AI Agents, JavaScript Mastery) | `estilo-consola.md` |
| **consola-live** | «consola-live», «consola animado», «diagramas en vivo», «que explique con diagramas» | consola llevado a **motion-graphics explicativo**: el contenido son **diagramas a medida que se animan y mutan** (flujos, tarjetas, charts, contadores, steppers) para representar lo que dice la voz, con **paleta semántica** (azul=actual, verde=nuevo, morado=BD, rojo=error, ámbar=atención). **No usa el generador ni hyperframes**: HTML seekable (`window.__seek/__dur`) + **captura CDP** (`assets/capture.mjs`) → ffmpeg. 2D con GSAP, **sin 3D** | `engineering-consola-live-full` (re-versión del de JavaScript Mastery), blue/green POCs | `estilo-consola-live.md` |
| **prédica** | «prédica», «bendecidos por un pacto», «sermón con cortes», «con la cara del que predica» | **carmesí con el expositor dentro y su voz real**: mismo generador (`teal_video.py`, `carmesi-wide.css`), pero sobre una prédica **condensada** (ej. 51 min → 11.5). Intercala **cortes del propio predicador** (media `bible`, que recorta la fuente a la hora de la escena) y **b-roll de Pexels**; la pista es el **audio real** del mensaje (ni TTS ni clon). Va en `completos/bendecidos-por-un-pacto/` | `el-diseno-de-dios` (Sammy Díaz) | `estilo-predica.md` |

Los cuatro primeros son verticales de 1080×1920 y se pueden pedir sobre el mismo guion;
`charla`, `teal` y `mariana` son formatos largos. `teal` y `mariana` comparten el mismo
generador `bin/teal_video.py` y se diferencian por la hoja de estilo (`plan["css"]`):
`teal` saca su **design system de una imagen** (paleta por histograma) — ver `estilo-teal.md`;
`mariana` lo saca del **design system del propio producto** (los `tokens.css` y los slides
que la app ya muestra) y es **menos circular** — ver `estilo-mariana.md`. Ambos se generan
con `bin/teal_video.py` desde un plan de escenas.

**Cada color es un estilo propio.** `teal`, `menta`, `anaranjado`, `navy` y `carmesí` son la misma gramática con
distinta paleta: se eligen con `plan["css"]` → `<color>-wide.css`, cada uno con su
`estilo-<color>.md` y su fila en esta tabla. `estilo-teal` se queda con el teal; el resto son
colores aparte. **Cuando el usuario pida un color que no existe, se crea todo eso**: la hoja
`<color>-wide.css` (tokens con los nombres legacy `--teal…`, y el acento de texto `.teal` en
el tono oscuro para pasar AA), la referencia `estilo-<color>.md` y la fila aquí.

`editorial` parte de `assets/plantilla-vertical.html`; los
demás **no se escriben desde cero**, se copia el `index.html` del ejemplo y se le quitan
los `data-hf-id`, que son del Studio de ese archivo.

## Herramientas

Todo local, sin cuenta ni coste. Ver `references/instalacion.md`.

| Pieza | Herramienta | Reemplaza a |
|---|---|---|
| Voz sintética | `hyperframes tts`, Kokoro-82M | ElevenLabs |
| Voz clonada | Chatterbox multilingüe sobre `mlx-audio`. Ver `references/voz-clonada.md` | ElevenLabs, Resemble |
| Transcripción con marcas | `hyperframes transcribe`, Whisper | TurboScribe, Otter |
| Imagen de portada | ComfyUI local con Juggernaut-XL v9, por API. Ver `references/portadas.md` | Midjourney, Higgsfield |
| Montaje y animación | HyperFrames + GSAP en HTML | CapCut, Premiere |
| Corte y sonido | ffmpeg | cualquier NLE |
| Render | `hyperframes render` | export de CapCut |

## Flujo

1. **Conseguir el audio.** Grabado por el usuario, extraído de un video con ffmpeg, o generado con `tts`. Si el material es largo, decidir el tramo antes de nada.
2. **Cortar y normalizar el tramo con ffmpeg**, con entrada y salida en fundido y `loudnorm`. El objetivo es -14 LUFS **en el MP4**, y una mezcla mono hay que dejarla en -17 porque el render la duplica a estéreo y sube 3 LU. Ver `references/audio.md`. No usar `data-media-start` para recortar: deja un corte seco.
3. **Transcribir el clip ya cortado**, para que las marcas nazcan en el mismo cero de la composición. `--model small --language es`, nunca un modelo `.en`.
4. **Sacar los tiempos de las frases** con `assets/beats.py`. De ahí salen las escenas.
5. **Decidir la estructura:** una escena por idea, con sus límites en los silencios entre frases. Ver `references/composicion.md`. Si el material es un **recorrido, caso de uso o proceso con actores**, montarlo como **historia con protagonista** (una escena por paso, con el latido «la persona pide → el otro brinda»). Ver `references/narrativa-storytelling.md`. En un video largo (completo/detallado), la **última escena es siempre un `closing` de créditos** con la fuente en el `eyebrow` («Basado en <autor> · <organización> · <programa>») — da crédito y credibilidad. Ver `references/estilo-teal.md`.
6. **Elegir paleta y tipografía** antes de escribir HTML. Ver `references/tipografia.md`. La lista de fuentes que el compilador incrusta es corta y el lint la comprueba.
7. **Escribir `index.html`**: sobre la plantilla de `assets/` si es `editorial`, o copiando el ejemplo del estilo pedido. Ver **Los estilos**.
8. **Verificar antes de renderizar.** `lint`, `check` y sobre todo `snapshot`. Ver `references/verificacion.md`. Los fallos reales aparecen en las capturas, no en el lint.
9. **Renderizar** con `--video-bitrate 6M` — el perfil por defecto gasta el doble sin diferencia visible — y comprobar duración, pistas y sonoridad con ffprobe y `ebur128`.

Para sacar **varios cortos en serie** de un video largo, el flujo cambia y hay
scripts que lo hacen. Ver `references/pipeline-cortos.md`.
Ahí también está el video completo en 16:9 con los puntos en tipografía (`bin/full_video.py`).

Cada corto termina con su **portada** (1080×1920) y cada video completo con su
**miniatura** (1920×1080): foto generada en ComfyUI y título encima. Ver
`references/portadas.md`.

Un **video completo** (largo) puede llevar además una **guía companion** en HTML + PDF con lo
que enseña, como referencia descargable. Si el usuario la pide, se hace; si es un video
completo y **no** la pidió, al terminar el video **se ofrece** (no se hace sin pedirla). En
cortos no aplica. Ver `references/guia-companion.md`.

**Entregable estándar de TODO video (corto o completo):** en su carpeta va un documento de
publicación `publicacion.md` con **título**, **detalles** (caption lista para redes) y
**etiquetas** (sin `#`, separadas por coma), más una **imagen de cover**. Se hace siempre, sin
que lo pidan. Cuando el usuario diga «crea entrada en social publisher en \<compañía\>» (p. ej.
emporiopr), se usa ese documento para crear la publicación en el **Social Publisher de DevXLab**
(`https://cloud.devxlab.com/social-publisher/posts/new`), una por video. Ver
`references/publicacion-social.md`.

> Nota: el Social Publisher es una **integración interna de DevXLab** y es
> **opcional**. Si usas otro gestor de publicaciones (o ninguno), ignora este paso
> o apunta el `publicacion.md` + cover a tu propia herramienta. El resto del
> pipeline no depende de él.

Un mismo material da tres cortes en carpetas separadas: **corto** (teaser ~3 min),
**completo** (condensado ~7 min) y **detallado / full detail** (todas las etapas paso por
paso, ~10-14 min, con divisores-capítulo numerados). El detallado se acompaña bien con la
guía/playbook en HTML (paso por paso + preguntas y respuestas). Ver `references/estilo-teal.md`.

Cuando falten planos que ni la cámara ni ComfyUI van a dar, se traen clips de **Pexels**
—gratis y sin atribución— y se meten en el corte. Ver `references/metraje-de-archivo.md`:
ahí está la búsqueda, el grado para que no canten y la regla que rompe el render, que el
tiempo va en el `<video>` **o** en su contenedor, nunca en los dos.

La regla que cruza todos los estilos: **una variante nunca sustituye a la anterior.**
Se escribe en un archivo nuevo, con su propio `data-composition-id`, y se renderiza con
su propio nombre para que el usuario compare. Si se pisa la versión que ya vio, se
pierde la comparación. Tampoco se regenera un `index.html` que el usuario ya tocó en el
Studio: sus cortes y ajustes viven ahí.

## Las reglas que rompen el render

Estas no son preferencias. Violar cualquiera produce un video roto o un lint en rojo.

- **Toda escena entra con animación.** Cada elemento aparece con `gsap.from()`. Ninguno se queda quieto esperando.
- **Ninguna escena tiene animación de salida**, salvo la última. La transición ES la salida. Un `gsap.to(..., {opacity: 0})` antes de una transición la deja disparando sobre un cuadro vacío.
- **Siempre hay transición entre escenas.** Nunca un corte seco.
- **La línea de tiempo se construye síncrona** y se registra en `window.__timelines["<id>"]`. Nada dentro de `async`, `setTimeout` ni promesas.
- **El audio va en su propio `<audio>`**, nunca dentro del `<video>`.
- **Sin `repeat: -1`.** Las repeticiones se calculan a partir de la duración.

## Mapa de tiempos

La transcripción da tiempos del audio original. La composición empieza en cero. Si el clip arranca en el segundo 6.85 del original:

```
tiempo_composicion = tiempo_audio - 6.85
```

Escribir esa tabla antes de tocar el HTML. Cada transición se coloca de modo que **termine** justo cuando empieza la frase siguiente, aprovechando el silencio entre frases.

## Errores frecuentes

| Error | Qué pasa | Arreglo |
|---|---|---|
| Fuente fuera de la lista incrustada | `font_family_without_font_face`, cae a una genérica | Usar una de las 18 que resuelve. Ver `references/tipografia.md` |
| Modelo `.en` con audio en español | Whisper **traduce** en vez de transcribir | `--model small --language es` |
| `fromTo` sobre escena oculta sin `opacity` en el destino | El render en frío la deja invisible | Poner `opacity: 1` también en las vars de destino |
| Desplazar un elemento que el flujo ya desplazó | Queda fuera de su caja, invisible | Comprobar la posición real antes de sumar el offset |
| Números o rótulos demasiado apagados | `check` falla por contraste bajo 3:1 | Aclarar el color. Son texto aunque parezcan decoración |
| Resplandores y máscaras que sobresalen | Avisos de desbordamiento | `data-layout-allow-overflow` cuando es intencional |
| Fiarse de la transcripción que trae el material | Va llena de errores de nombres y citas | Volver a transcribir con Whisper |
| Dejar que el CLI elija el motor con audio en español | Parakeet se inventa palabras inglesas | `--engine whisper --language es` |
| Juzgar el final de un clip transcribiendo la cola | Whisper inventa palabras en fragmentos cortos | Medir la energía. Ver `references/verificacion.md` |
| Encadenar trozos con silencio digital | Se oye el bajón del ambiente | Rellenar con ambiente del propio original |
| Poner en pantalla la versión "correcta" de una cita | El texto discute con la voz | Escribir lo que la persona realmente dice |
| Degradado bajo el titular que aún es transparente a su altura | Lo de debajo se cuela entre las letras | Opacidad por encima del 85 % donde empieza el texto |
| Elegir velo claro u oscuro a ojo | Titular sin contraste en parte de la escena | Medir el brillo de la mitad inferior en varios puntos |
| Acento de la paleta sobre fondo oscuro | El cobalto no llega al contraste | Usar una versión aclarada del mismo tono |
| `yt-dlp` con `height<=1080` en un video vertical | Baja 360p sin avisar | Filtrar por `width<=1080` |
| Render de un video de varios minutos | Falla pidiendo ~130 GB de cuadros temporales | `PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS=900` |
| Aceptar el silencio que propone el guardián | Puede estar antes del final de la palabra | Mirar el lado; en costuras dudosas, transcribir una ventana corta y cruzar con la energía |
| `../assets/` en una composición | El Studio da 404 | Rutas desde la raíz: `assets/...` |
| Transcribir un audio de 15-20 min de una sola pasada | Whisper se salta el arranque y se desfasa hasta un segundo | Tramos de ~60 s cortados en silencios, cada uno con su desplazamiento. Ver `estilo-teal.md` |
| Fiarse de la miniatura de Pexels | El clip trae logos, texto o personas que no se ven en la miniatura | Una captura por escena antes de renderizar |
| Un clip de Pexels en HDR (HLG o PQ) | Todo el render pasa a la ruta HDR por capas: colores lavados, capas que no se ocultan y 10× más lento, mientras `check` y `snapshot` salen bien | `ffprobe ... color_transfer` en cada fuente; cambiar el clip. Ver `estilo-teal.md` |
| Emoji en un rótulo | El renderizador no garantiza la fuente | Palabras |
| Fuente con **varias pistas de audio** (mic mono + sistema estéreo) | ffmpeg por defecto elige la de **más canales** — a veces la estéreo del sistema, que va casi en silencio, y la voz sale muda | `plan["audio_map"]="0:a:0"` para forzar la pista de voz. Ver `estilo-mariana.md` |
| `loudnorm` de una sola pasada sobre voz baja | Se queda 2-3 LU corto (el MP4 sale a −16 en vez de −14) | Dos pasadas: medir con `print_format=json` y reaplicar con los `measured_*` y `linear=true` a I=−17 mono. Ver `estilo-mariana.md` |
| Nombre propio que Whisper oye mal (**Deal Flow → «DIOFLOW»/«dioslogo»**, SELI, SUBE, social health) | El rótulo sale con un nombre inventado | Verificar los nombres propios con el usuario; no fiarse de la transcripción para eso |

## Banderas rojas

- Estás a punto de renderizar sin haber mirado una captura
- Elegiste un tiempo "a ojo" en vez de sacarlo de la transcripción
- Vas a dar por bueno un corte porque el transcriptor dice que la frase cierra
- Escribiste una etiqueta HTML dentro del plan de escenas
- Una escena dura más de diez segundos sin que aparezca nada nuevo
- El texto en pantalla repite palabra por palabra el subtítulo
- Vas a escribir encima de una composición o un render que el usuario ya vio o editó en el Studio

Cualquiera de las cuatro significa parar y volver al paso correspondiente.
