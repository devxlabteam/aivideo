# Narrativa «storytelling» — contar un proceso como la historia de alguien

**No es una gramática visual, es una estructura narrativa.** Se monta **encima de cualquier
estilo** (consola-live, teal, navy, menta…): no cambia la paleta ni el generador, cambia
**cómo se ordena el contenido**. Convierte un explainer, un infográfico de pasos o un flujo
de producto en una **historia con protagonista**, en vez de una lista de features.

## Cuándo usarla

Cuando el material es un **recorrido, un caso de uso, un customer journey, un proceso con
actores** o un infográfico de pasos. Señales del usuario: «cuéntalo como una historia»,
«un caso de uso», «el recorrido de X», «indica cuándo una persona pide y la otra responde»,
o te pasa un infográfico tipo «la historia de Fulano» para recrearlo en video.

**Cuándo no:** cuando el contenido es una sola idea, una cita o un dato suelto — ahí la
historia sobra. Y no sustituye al estilo visual; se combina con uno.

## El arco

1. **Protagonista con nombre y rostro.** Una persona concreta (emoji 👵/👴/🧑, o foto en
   círculo) que aparece **igual en todas las escenas**. Cuidar género y edad del rostro: un
   emoji equivocado (hombre por mujer) se nota y obliga a recapturar.
2. **Una escena por beat de la historia** — cada paso del recorrido es su propia escena,
   anclada al segundo en que la voz lo narra (la regla madre del skill: el tiempo manda).
3. **Intro** que presenta al protagonista y la promesa, **cuerpo** paso a paso, **remate**
   que generaliza («esto le pasa a cualquiera» → el modelo/mensaje detrás), y **closing de
   créditos** a la fuente (regla del skill para todo video largo).

## El motor: «la persona pide → el otro brinda»

El latido de cada escena es un **intercambio**: una necesidad o pregunta del protagonista y
una respuesta de quien lo atiende (el equipo, el sistema, la trabajadora social…). Esto es lo
que hace que se sienta historia y no catálogo.

Kit mínimo (vale en cualquier estilo, aquí en clases consola-live):

- **Dos roles con color propio.** Protagonista = color de acento; quien responde = verde
  (nuevo/ok). Mantener la asignación en todo el video.
- **Avatar** (`.ava` con `.disc` redondo + `.nm` con nombre y subtítulo).
- **Burbuja de diálogo** (`.bubble` con `.who` en mono mayúscula: «Grace pregunta» /
  «El equipo brinda») y una **flecha de flujo** entre ambos.
- La narración se escribe **dentro del relato**, en tercera persona de cuento: «Grace
  pregunta…», «La trabajadora social le explica…», no en voz de manual.

## Anclaje a la voz

`narracion.json` lleva **una escena por paso** del recorrido; los `start` de `timing.json`
entran literalmente en el `S[]` del HTML. Primero se escribe y se narra la historia; los
tiempos que salen son los que mandan el montaje. Nunca al revés.

## Ejemplo aplicado

`completos/propulsa/sociants/caso-de-uso-grace/` — recrea el infográfico «Grace Lee's Story
— CDI Framework» como historia de diálogo sobre **consola-live tematizado teal**: intro +
10 pasos (cada uno un intercambio persona↔trabajadora social) + el modelo que lo sostiene +
4 principios + closing de créditos. Voz Dora español, ancla a `fuentes/grace-lee-cdi/`.

## Lo que rompe o cuesta (aprendido en producción)

- **`narrate.py` cachea los `scenes/<id>.wav`.** Si cambias el texto de una escena y vuelves
  a correrlo, reporta `kept` y **conserva el audio viejo**. Para re-narrar: borra ese
  `scenes/<id>.wav` (o todos, con `voice.wav` y `timing.json`) antes de volver a correr.
- **Escenas con números, siglas o marcas** (`142/86`, `A1c`, `ce de i`, `dos uno uno`) dan
  match bajo de whisper (0.69–0.89). **Es normalización, no error** — verifica transcribiendo
  el `.wav` de la escena. Escribe esos valores **fonéticos** en el `say` (ver el caso Sociants).
- **El titular inferior de una escena choca con la caja de caption** (~y 900 en 1080p).
  Mantén el contenido de la escena por encima de ~820 px, o sube el titular.
- **Cambiar texto o timing obliga a recapturar** (en consola-live, por CDP). Para corregir
  **una sola escena**, usa el modo rango de `assets/capture.mjs` (`… START_F END_F`) en vez
  de recapturar el video entero.
- **Loudness:** la voz concatenada con silencios entre escenas queda ~−18 LUFS; corrige al
  ensamblar con `volume=+4.2dB,alimiter=limit=0.97` para llegar a −14. Ver `audio.md`.

Para 3D suave sin salir de 2D/GSAP: `perspective` en el `#stage` + `rotationX` en la entrada
de los elementos da profundidad sin romper el render seekable.
