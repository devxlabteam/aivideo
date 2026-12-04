# Instalación y comprobación

## Lo que hace falta

| Pieza | Comprobación | Si falta |
|---|---|---|
| Node 20+ | `node -v` | `brew install node` |
| ffmpeg y ffprobe | `which ffmpeg ffprobe` | `brew install ffmpeg` |
| Chrome | lo detecta `doctor` | instalar Chrome |
| HyperFrames | `npx hyperframes doctor` | se baja solo con npx |
| Kokoro (solo para voz sintética) | `pip show kokoro-onnx` | `pip install kokoro-onnx soundfile` |
| espeak-ng (solo para TTS no inglés) | `which espeak-ng` | `brew install espeak-ng` |

Whisper no se instala: el modelo se descarga al primer `transcribe` y queda en `~/.cache/hyperframes/`.

```bash
npx hyperframes doctor
```

Debe dar todo en verde antes de empezar. Comprueba versión, CPU, memoria, disco, ffmpeg, ffprobe y Chrome.

## Crear el proyecto

```bash
npx hyperframes init <nombre> --non-interactive --example blank --resolution landscape
```

`--non-interactive` **exige** `--example`. Sin él falla con "Non-interactive init requires --example".

Resoluciones: `landscape` 1920×1080, `portrait` 1080×1920, `square` 1080×1080, más las variantes 4k.

## Fijar la versión

El `package.json` que genera `init` fija una versión en sus scripts. Un `npx hyperframes` suelto baja la última, que puede no ser la misma. Comprobar y alinear:

```bash
npx hyperframes@latest upgrade --project . --check
npx hyperframes@latest upgrade --project .
```

Después del cambio, correr `check` para confirmar que las composiciones siguen validando.

## Correr el TTS local (Kokoro) — el setup que cuesta

`bin/narrate.py` con `"engine": "kokoro"` llama a `npx hyperframes tts`, y ese `tts`
**no trae su propio Python**: usa el que le apunte `HYPERFRAMES_PYTHON`, y ese intérprete
tiene que tener `kokoro-onnx` y `soundfile`. Además, `narrate.py` importa `numpy` de arriba.
Si el entorno que hizo los cortos anteriores ya no está (venv borrado), hay que rehacerlo:

```bash
python3 -m venv /ruta/venv
/ruta/venv/bin/pip install numpy kokoro-onnx soundfile
export HYPERFRAMES_PYTHON=/ruta/venv/bin/python
/ruta/venv/bin/python bin/narrate.py fuentes/<slug>/narracion.json fuentes/<slug>/voz
```

**Y para TTS que no sea inglés (español incluido), falta la data de espeak-ng.** El
`espeakng_loader` que trae `kokoro-onnx` lleva bakeada en la librería una ruta de CI que no
existe (`/Users/runner/.../espeak-ng-data/phontab`), y la síntesis falla con «No such file or
directory». Se arregla con `brew install espeak-ng` y exportando la data:

```bash
export ESPEAK_DATA_PATH="$(brew --prefix espeak-ng)/share/espeak-ng-data"
```

Con `HYPERFRAMES_PYTHON` + `ESPEAK_DATA_PATH` puestos, `tts` genera. Síntoma inequívoco de que
falta uno: `narrate.py` muere en la primera escena porque `subprocess.run(..., capture_output=True)`
esconde el error; correr el `npx hyperframes tts` a mano enseña el verdadero.

## Voces de Kokoro

`npx hyperframes tts --list` muestra las que trae el CLI. Solo hay una en español, `ef_dora`, femenina. El prefijo codifica idioma y género: `a` inglés americano, `b` británico, `e` español, `f` francés, `i` italiano, `j` japonés, `p` portugués de Brasil, `z` mandarín; `f` femenina y `m` masculina en la segunda letra. Kokoro tiene 54 voces en total y se puede pasar cualquier id aunque no salga en la lista.
