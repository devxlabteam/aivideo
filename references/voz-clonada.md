# Clonar una voz

Kokoro **no clona**: trae 54 voces fijas. Para clonar hace falta otro modelo.

## Configuración que funciona

```bash
pip install mlx-audio

python3 -m mlx_audio.tts.generate \
  --model theoracleguy/Chatterbox-Multilingual-MLX-v2-fp16 \
  --ref_audio referencia.wav \
  --ref_text "$(cat referencia.txt)" \
  --lang_code es \
  --exaggeration 0.7 \
  --text "Lo que se quiere decir." \
  --output_path . --file_prefix salida --audio_format wav
```

Chatterbox multilingüe, MIT, 23 idiomas. El modelo pesa 2.4 GB y se descarga una
vez. Después, **seis segundos para generar diez de audio** en un M5 Pro.

Cuidado con el modelo por defecto: `mlx-community/Chatterbox-TTS-fp16` es el
inglés. Carga el tokenizador inglés y marca el idioma como `en`. Hay que pedir
explícitamente una variante multilingüe. Las hay en 4 bits, Q8 y fp16; la de 4
bits es la más lossy.

El `--ref_audio` manda sobre los condicionales precalculados del modelo, así que
la referencia sí se aplica aunque el log diga que cargó `conds.safetensors`.

## Lo que de verdad decide: la referencia

Tres errores propios, en orden de impacto.

**1. Usar a la persona leyendo en vez de hablando.** Es el peor de los tres. Una
lectura, y más si es litúrgica, tiene cadencia plana a propósito. El clon copia
esa cadencia y sale monótono. Hay que buscar un tramo donde la persona **explique**,
no donde recite.

**2. Partir de un audio ya degradado.** Si el original trae AAC a 230 kbps y 44.1
kHz, la referencia se saca de ahí, no del WAV a 16 kHz que se genero para
transcribir.

**3. Coger un tramo cualquiera.** Conviene medir. Ventanas de 15 s, y quedarse con
aquella donde la diferencia entre pico y nivel medio sea menor: voz más pareja,
menos golpes y menos eco.

```bash
ffmpeg -hide_banner -ss <ini> -t 15 -i original.wav -af volumedetect -f null /dev/null
```

Los bordes de la referencia se colocan dentro de silencios reales, nunca a media
palabra. De 15 a 17 segundos va bien.

```bash
ffmpeg -v error -ss 129.15 -t 16.80 -i original.wav \
  -af "highpass=f=75,afftdn=nf=-25,loudnorm=I=-18:TP=-2:LRA=9" \
  -ar 44100 -ac 1 -c:a pcm_s16le -y referencia.wav
```

Y el `--ref_text` tiene que coincidir **exactamente** con lo que se oye. Si la
transcripción automática se equivoca en una palabra, se corrige a mano.

## Medir la entonación

El fallo típico no es el timbre, es el contorno final de frase. En español
caribeño la sílaba tónica final **sube** y luego cae; un modelo entrenado en
inglés la deja plana.

Se puede medir y comparar contra la voz objetivo: estimar F0 por autocorrelación
en ventanas de 40 ms, tomar el último cuarto de los fotogramas sonoros y sacar el
recorrido y la pendiente. Es un método casero, sirve para ordenar candidatos, no
para dar nada por bueno.

Caso real medido:

| Muestra | Movimiento final |
|---|---|
| Voz objetivo | +38 Hz |
| `--exaggeration 0.7` | +39 Hz |
| Sin tocar parámetros | −72 Hz |
| `--exaggeration 1.0` | −95 Hz |

La expresividad por defecto daba un contorno **descendente**, lo contrario de la
voz real. A 0.7 coincide. A 1.0 se desmadra. Tambien acorta la duracion: la misma
frase pasa de 6.16 s a 5.72 s a 5.20 s segun sube el parametro.

## Precaución

Un clon de voz se comporta como una credencial: con la muestra de referencia
cualquiera genera audio que suena a esa persona. La referencia y el modelo no van
al repositorio. Lo que sí se documenta es la receta: el archivo de origen, los
segundos exactos y el comando. Con eso se reproduce sin guardar el audio.

## Dónde sirve

En cortos hechos a partir de grabaciones ya existentes, la voz real ya está en el
material, así que clonar no aporta nada ahí. Aporta en lo que no se grabó:
entradas y cierres comunes, frases puente entre dos tramos que en el original
estaban separados, y corregir una palabra mal dicha sin regrabar el bloque.

## El techo: acento caribeño

Sesión del 11 sep 2026, clonando una voz puertorriqueña. Vale la pena leerlo antes
de prometerle a nadie un clon con acento regional.

**Lo que sí se arregló.**

- *Entonación final.* El modelo dejaba la frase plana, descendiendo 72 Hz donde la
  voz real sube 38. Con `--exaggeration 0.7` el contorno coincide.
- *Tono medio.* Cambiar la referencia de la persona **leyendo** a la persona
  **hablando** subió el tono medio de 150 a 165 Hz, que es su registro real.
- *Seseo.* Nunca fue problema: el modelo ya sesea. El truco de reescribir "gracias"
  como "grasias" resultó innecesario, aunque funciona y no rompe la inteligibilidad.
- *Alargamiento de la ele.* En "resultado" la ele se estira en el habla caribeña.
  Se controla con el mismo `--exaggeration`: a 0.60 la palabra dura 2.88 s, a 0.70
  solo 2.16. **No se puede forzar por ortografía**: escribir "resulltado" produce
  "resuytado", porque la doble ele es otro fonema.

**Lo que no se arregló nunca: la erre.**

Sale arrastrada, "como con frenillo", en todos los ajustes probados. Se intentó,
sin éxito: cambiar de modelo de 4 bits a fp16; referencias de 12, 17, 20 y 34
segundos; referencias de lectura, de conversación y elegidas por densidad de
erres; `--exaggeration` de 0.15 a 1.0 en siete escalones; `--cfg_scale` hasta 0.15;
`--speed` reducida; y doblar la erre en el texto, que **empeora** el problema
porque la empuja justo a arrastrarla.

**Por qué.** El vocabulario del tokenizador tiene un único token `[es]` y ninguna
variante regional. El modelo aprendió un solo español, mayormente peninsular. La
referencia presta el timbre y parte de la prosodia, no reescribe la fonética.

**Alternativas descartadas.** No hay modelo de español latino listo: los dos ajustes
de F5-TTS al español publicados son un `.pt` en pre-alfa sin configuración y un
repositorio sin pesos.

**Conclusión.** Para acento neutro o peninsular, esta receta sirve tal cual. Para un
acento regional marcado, el clonado sin reentrenar tiene techo y se alcanza rápido.
La salida es ajustar el modelo con 20-30 min de la voz, que es otra tarea con su
propio tiempo, o no clonar: si lo que hace falta son cuatro frases de entrada y
cierre, grabarlas es más rápido que afinar nada.

**Dato práctico.** El parámetro no es monótono: 0.60 y 0.90 alargan la sílaba, 0.70
y 0.80 la comprimen. Y dos generaciones del mismo texto con los mismos ajustes dan
audios distintos, así que se puede pedir varias tomas y quedarse con la mejor.

## Voces latinas sin clonar a nadie: corpus de OpenSLR

Para narrar con acento latino **no hace falta la voz de una persona conocida**.
Google publicó en OpenSLR corpus de español latinoamericano grabados por
voluntarios para síntesis de voz, con licencia CC BY-SA 4.0 (hay que dar crédito):

| Corpus | País | Voces |
|---|---|---|
| SLR61 | Argentina | mujer y hombre |
| SLR71 | Chile | mujer y hombre |
| SLR72 | Colombia | mujer y hombre |
| SLR73 | Perú | mujer y hombre |
| SLR74 | Puerto Rico | solo mujer |
| SLR75 | Venezuela | mujer y hombre |

Cada zip trae unas 150 frases por voluntaria, en estudio, con `line_index.tsv`
(archivo y texto). `bin/voice_reference.py` arma la referencia de una voluntaria:
frases afirmativas de 8 a 18 palabras, sin preguntas, unos 15 s, y el texto exacto.
El corpus marca las letras deletreadas como `a_letter`; el script lo limpia.

```bash
python3 bin/voice_reference.py voces/openslr/es_ve_female vef_09334 voces/ref/vef_09334
```

`voces/` no se versiona. En `narracion.json` la voz lleva
`"ref_audio": "voces/ref/<id>/reference.wav"` y el texto se lee del `.txt` vecino.

**No todas las voluntarias sirven.** Se prueba la misma frase con tres o cuatro y se
transcribe: de tres venezolanas, dos se desbarataron (frases inventadas, palabras
sueltas) y una salió perfecta; de cuatro chilenas, dos salieron limpias. La
diferencia está en la referencia, no en la toma.

**Cada voz pronuncia los nombres a su manera.** «López Pagán punto com» salió
«lupespalán» en seis tomas seguidas con la voz venezolana; «López Pagan punto com»,
sin tilde, salió bien. Hay que volver a probar los nombres propios con cada voz.

**Ritmo.** Cada referencia trae su velocidad: la venezolana habla a 2.9 palabras
por segundo y la voz por defecto de Chatterbox a 3.7. El mismo guion al 85 % dio
3:22 con una y 4:01 con la otra.

Voz aprobada por el usuario el 14 sep 2026: venezolana `vef_09334`, `tempo` 0.85.

**Límite de longitud por voz.** Con la referencia colombiana `cof_01523`, una frase
de 60 palabras se cortó siempre en el mismo punto, en cinco tomas seguidas. No es
azar: es el tope de la generación. Se acorta la frase o se parte en dos escenas.

**Nombres de dominio.** «emporiopr.com» con la voz venezolana solo salió bien como
«entra a Emporio, pe, erre, punto com»; con la colombiana, como «visita el sitio
Emporio, pe, erre, punto com». Escrito junto o con «PR» lo convierte en
«emporio.com» o «en polio.com».

## Voces clonadas disponibles (`voces/ref/`)

Todas son **voz de mujer**, clonadas con Chatterbox sobre referencias de OpenSLR. Se usan con
`"voice": {"engine": "chatterbox", "ref": "voces/ref/<id>/reference.wav"}` (o el `id` donde el
flujo lo acepte). El prefijo codifica país y género: `cl`=Chile, `co`=Colombia, `pr`=Puerto
Rico, `ve`=Venezuela, y la `f` final = femenina.

| Voz | País | Ids disponibles |
|---|---|---|
| **Mujer chilena** | Chile (OpenSLR 71) | `clf_01523`, `clf_04310`, `clf_07508`, `clf_08784` |
| **Mujer colombiana** | Colombia (OpenSLR 72) | `cof_01523`, `cof_02436`, `cof_03034`, `cof_03349` |
| **Mujer puertorriqueña** | Puerto Rico (OpenSLR 74) | `prf_02484`, `prf_03397`, `prf_04310`, `prf_06136` |
| **Mujer venezolana** | Venezuela (OpenSLR 75) | `vef_05223`, `vef_06136`, `vef_09334` |

No hay ninguna voz **masculina** clonada: la única masculina es `hombre` (Chatterbox sin
referencia, un hombre genérico). Para una masculina clonada hay que crear una ref nueva (de un
dataset de hombre de OpenSLR o de un clip del usuario) con `bin/voice_reference.py`.

## Qué voz para qué video

Guía del usuario (14 sep 2026). Todas con `tempo` 0.85.

| Nombre | Voz |
|---|---|
| hombre1 (= chatterbox) | Chatterbox sin referencia — masculino genérico. Es la voz del corto `cortos/ley-del-uso` |
| hombre2 (= dora, "por defecto") | Kokoro `ef_dora`, `speed` 0.84 — **la voz por defecto del usuario**. Es un codename: `ef_dora` es técnicamente femenina, pero el usuario la percibe/usa como masculina. Determinista |
| hombre3 (= alex, **"voz de consola"**) | Kokoro `em_alex`, español masculino neutro. **La voz por defecto del estilo consola** (narración de `engineering-ai-agents`). `{"engine": "kokoro", "id": "em_alex", "lang": "es"}`. Determinista |
| hombre4 (= santa, "maestro") | Kokoro `em_santa`, español masculino grave/pausado (bueno para prédica). `{"engine": "kokoro", "id": "em_santa", "lang": "es"}`. Determinista |
| venezolana | `vef_09334` (OpenSLR 75) |
| colombiana | `cof_01523` (OpenSLR 72) |
| puertorriqueña | `prf_03397` (OpenSLR 74) |
| colombiana calmada | `cof_03034` (OpenSLR 72) |

| Propósito | Voz |
|---|---|
| Presentaciones y ventas | colombiana, venezolana u hombre |
| Para personas mayores | puertorriqueña u hombre |
| Directivo | hombre o puertorriqueña |
| Temas con voz calmada | colombiana calmada (`cof_03034`) |

Si el propósito del video no está claro, se pregunta antes de narrar.

**Cuando falla siempre la misma frase, se cambia la frase.** Con la voz venezolana,
«revisamos el borrador contra el sitio» salió «con tres sitios» y «encargar
contenido» salió inentendible en diez tomas seguidas. Regenerar no lo arregla.
«Comparamos el borrador con el sitio» y «pedir contenido» salieron bien a la
primera. El cambio va solo en la narración de esa voz.
