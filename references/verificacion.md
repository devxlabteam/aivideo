# Verificación

Tres comprobaciones, en este orden, y ninguna se salta.

## 1. Lint

```bash
npx hyperframes lint --verbose
```

Estructura y contrato. Rápido. Coge fuentes que no resuelven, `fromTo` sobre escenas ocultas sin destino explícito, atributos inventados.

## 2. Check

```bash
npx hyperframes check
```

Abre la composición en Chrome sin cabeza y recorre la línea de tiempo. Comprueba errores de consola, desbordamiento de texto, movimiento y **contraste WCAG AA**. El contraste **falla el build**.

Sustituye a `validate` e `inspect`, que quedaron obsoletos.

Los avisos de desbordamiento sobre elementos que salen del cuadro a propósito se silencian con `data-layout-allow-overflow`. Los de escenas que una transición empuja fuera del lienzo son informativos y no hace falta tocarlos.

## 3. Capturas

```bash
npx hyperframes snapshot --at 3.6,9.0,14.0,25.5,34.6,40.4 --no-end
```

**Aquí es donde aparecen los fallos reales.** Deja las imágenes y una hoja de contactos en `snapshots/`. Mirarla antes de renderizar, siempre.

Elegir los instantes a propósito: el centro de cada escena, y además el antes y el después de cualquier cambio que tenga que ocurrir en un momento exacto. Un contador que cambia en el 16.35 se comprueba capturando en 16.2 y en 16.9.

Dos ejemplos de fallos que el lint dio por buenos y la captura destapó:

- Un contador de cifras dentro de una máscara quedaba **vacío** tras el cambio, porque el segundo valor ya venía desplazado por el flujo y se le sumó el desplazamiento otra vez.
- Los numerales de una lista quedaban **desalineados** respecto a sus palabras, porque `align-items: baseline` sobre un contenedor sin texto toma como base su borde inferior.

## 4. Render

```bash
npx hyperframes render --quality high --output renders/nombre.mp4
```

### El bitrate por defecto es el doble de lo necesario

Medido el 16 sep 2026 sobre `mision-amazon-cine`, 31 s a 1080x1920 con grano, scanlines
y textura de película encima, que es el caso caro:

| | Vídeo | Archivo | Render |
|---|---|---|---|
| por defecto (`looks`, CRF 16) | 12.94 Mbps | 48.6 MB | 22.3 s |
| `--video-bitrate 6M` | 6.05 Mbps | 23.1 MB | 22.0 s |

PSNR-Y de 44.0 dB entre las dos y 41.3 dB en el peor fotograma, que cae en un corte de
escena. SSIM-Y 0.978. Mirando a 1:1 ese peor fotograma son indistinguibles: el grano y
las scanlines sobreviven enteros, y eso es justo lo primero que se pierde cuando falta
bitrate.

Las plataformas recodifican igual, así que subir 48 MB en vez de 23 no compra nada.
Para entrega social, `--video-bitrate 6M`.

El resto del perfil ya sale bien por defecto y no hay que tocarlo: h264 (**nunca h265**),
`yuv420p`, `bt709`, y el `moov` delante del `mdat`, o sea faststart puesto.

## 5. Comprobar el archivo

```bash
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,channels \
  -of default=nw=1 renders/nombre.mp4

ffmpeg -hide_banner -nostats -i renders/nombre.mp4 -map 0:a:0 -vn \
  -af ebur128=peak=true -f null - 2>&1 | grep -A3 "Integrated loudness"
```

Lo que tiene que salir: la duración exacta que declara `data-duration`, dos pistas, h264
y aac, la resolución pedida, y **-14 LUFS integrados**.

**Medir el MP4, no el WAV.** Una mezcla mono sale del render 3 LU más alta porque
HyperFrames la duplica a estéreo sin atenuar. `volumedetect` no lo ve, porque el RMS por
canal no cambia. Está explicado en `audio.md`, con la aritmética para compensarlo.

Si falta la pista de audio, el `<audio>` no estaba dentro del div raíz o le faltaba
`data-start`.

## Un render viejo en `renders/` se confunde con el bueno

Pasó el 16 sep 2026: se comparó contra `amazon-cine.mp4` sin ver que era de antes de la
sesión de Studio, y se reportó un bitrate que ya no era el de la composición. Salió
porque el PSNR contra los renders nuevos daba 19 dB — eso no es ruido de compresión, es
otro montaje.

**Antes de medir nada sobre un MP4, mirar su fecha contra la del `index.html`.** Y si hay
más de un archivo en `renders/`, saber cuál se está midiendo.

## Medir el audio, no preguntarle al transcriptor

Para juzgar si un clip termina bien, **medir la energía** de su cola. Transcribir
la cola con Whisper parece más cómodo pero engaña en las dos direcciones.

Caso real. Se transcribieron los últimos cinco segundos de cuatro clips. Whisper
dijo que uno terminaba en "porque", una conjunción colgando. Midiendo la energía,
la voz paraba 0.45 s antes del final y después solo había silencio: Whisper había
**inventado** la palabra, que es lo que hace con fragmentos cortos, completar la
frase. En cambio sí destapó un corte malo de verdad en otro clip, que cortaba
"pueden" a la mitad, y ahí la energía lo confirmó.

Conclusión: la transcripción sirve para sospechar, la energía para decidir.

```python
# ultimos 1.2 s en ventanas de 50 ms; si las ultimas caen por debajo de -35 dB
# y van bajando, la voz termino antes del fundido y el corte esta limpio
```

## El silencio no es el final de una idea

El guardián garantiza que no se corta a media palabra. **No** garantiza que la
frase esté completa: la gente respira a mitad de oración. Un corte puede caer en
un silencio perfectamente real y dejar colgando un "y", un "pueden" o un "porque".

Son dos comprobaciones distintas y hacen falta las dos. El guardián es acústico.
Que la frase cierre es semántico, y se mira leyendo el texto del tramo.

## Calibrar el umbral de silencio

Un umbral fijo no vale para dos grabaciones distintas. Anclarlo a la **media** del
audio tampoco: un tutorial con media -28 dB funciona a -40, y una prédica con
media -19 dB necesita -45. La media depende del rango dinámico, no del ruido.

Lo que generaliza es el **suelo de ruido más 17 dB**. El suelo se estima como el
percentil 10 de la energía por ventanas de 50 ms. Esa regla reproduce exactamente
los dos umbrales que funcionaron a mano.

Falla en un caso: voz sintética, que tiene el suelo digitalmente limpio y da cero
silencios. Por eso el guardián sube el umbral de tres en tres hasta ver al menos
tres pausas por minuto, que es lo mínimo creíble en habla real.


## Lo que `check` no ve

`check` compara texto contra texto. Un titular montado encima de un dibujo, una
imagen o un plato **no lo detecta**, porque un lado no es texto.

Pasó tal cual: el check dio verde y la escena tenía el titular gigante sobre la
placa. Lo vio la captura.

Las tres comprobaciones cubren cosas distintas y ninguna sustituye a la anterior. El
lint mira el contrato, el check mira contraste y desbordes de texto, y **la captura es
lo único que ve la página como la ve una persona**. Cualquier escena que mezcle texto
con imagen se mira en captura, sin excepción.
