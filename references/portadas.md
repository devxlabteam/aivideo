# Portadas

Cada corto lleva una portada vertical de 1080×1920 y cada video completo una
miniatura de 1920×1080. Las dos se hacen igual: una foto generada en local como
fondo y el título en la tipografía de la serie encima.

## Pedir la imagen a ComfyUI

La foto se pide directamente a ComfyUI por su API. Cada PNG que guarda ComfyUI
lleva **el grafo completo embebido** en sus metadatos
(`Image.open(png).info["prompt"]`): modelo, prompt, negativo, semilla, pasos y cfg.
De una portada ya aprobada se saca la receta exacta y se reutiliza.

```bash
cd ~/REPO/ComfyUI && venv/bin/python main.py --listen 127.0.0.1 --port 8188   # en segundo plano
python3 bin/cover_image.py fuentes/<fuente>/portada.json <proyecto>/assets/img  # dos candidatas
cp <proyecto>/assets/img/candidate-N.png <proyecto>/assets/img/cover.png       # la elegida, mirándolas
python3 bin/cover.py fuentes/<fuente>/portada.json <proyecto> ["Rótulo de serie"]
npx hyperframes render -c compositions/cover.html --format png-sequence --output renders/cover-frames
# la portada es el último cuadro: renders/cover-frames/<último>.png -> renders/cover.png
```

Al terminar se apaga ComfyUI: deja el modelo cargado en memoria (unos 5 GB).

`portada.json` guarda todo lo que hace falta para repetirla:

```json
{"slug": "tus-hijos-en-tu-negocio", "orientation": "portrait", "seed": 20260916, "batch": 2,
 "title": "TUS HIJOS,|*TU NEGOCIO*",
 "subject": "a single old brass key lying on a worn wooden shop counter next to a vintage brass cash register",
 "negative_extra": "", "photo_offset": 280}
```

## La receta

| | Vertical (corto) | Horizontal (video completo) |
|---|---|---|
| Modelo | Juggernaut-XL v9 | Juggernaut-XL v9 |
| Lienzo latente | 768×1344 | 1344×768 |
| Salida | 1080×1920, escala y recorte al centro | 1920×1080 |
| Espacio vacío | arriba; objeto en la mitad inferior | a la izquierda; objeto en el tercio derecho |
| Velo | desde arriba, 820 px | desde la izquierda, 1200 px |

Muestreo: dpmpp_2m karras, 30 pasos, cfg 4.5, semilla fija, dos candidatas. Unos
70 s por par en un Mac con 64 GB.

**Prompt:** un solo objeto con carga simbólica del tema, no una escena literal.
Micrófono para «tú hablas mucho», engranajes para sistemas, audífonos para «lo que
escuchas», brújula para la misión. Siempre con la misma luz y paleta de la serie:
lámpara cálida desde arriba a la izquierda, sombras profundas, casi negro, hueso y
latón, poca profundidad de campo, grano de película.

**Negativo:** texto, letras, tipografía, marcas de agua, personas, caras, manos,
cruces y figuras religiosas, colores saturados, ilustración, 3D. Los modelos
difusivos escriben letras deformes; el título lo pone la composición.

## Lo que se aprendió

- **Pedir espacio vacío no basta.** En dos de cinco portadas verticales el objeto
  subió hasta la zona del título. Arreglo sin regenerar: `photo_offset` baja la
  foto y la funde con el negro por arriba con una máscara.
- **Un detalle concreto del prompt puede no salir.** «Una llave junto a la caja
  registradora» dio la caja y la lámpara, sin llave. Si el detalle es el concepto,
  se regenera con otra semilla; si no, se acepta.
- **Tamaño del título por la línea más larga.** League Gothic en mayúsculas mide
  unos 0.33 em por carácter. Con 0.40 los títulos salían pequeños y dejaban medio
  ancho vacío. En horizontal además se limita por la altura: tres líneas tienen que
  caber en unos 820 px.
- **Mirar las candidatas antes de elegir**, en una sola tira. De cada par, una
  suele tener el objeto donde estorba al título.

## La lámpara que se cuela en la foto

El estilo fijo de `cover_image.py` describía la luz como *"warm single light from
upper left **like a brass desk lamp**"*. El símil se le toma al pie de la letra: de
seis imágenes de una tanda, tres salieron con una lámpara de escritorio de bronce
en medio del campo, del barro y de la tela. El campo `"light"` del spec sustituye
esa frase:

```json
{"light": "warm directional sunlight from the upper left, soft falloff"}
```

Y en el negativo, `lamp, desk lamp, lampshade, light fixture`. Con las dos cosas la
tanda entera salió limpia. Sin `"light"` se sigue usando el símil de siempre, que es
el que dio las portadas ya aprobadas.

## Portadas de una tanda de cortos

Cuando los cortos salen todos del mismo video largo, la portada lleva **el nombre
del video como rótulo de serie y el tema del corto como título**:

```bash
python3 bin/cover.py fuentes/<fuente>/portada-<tema>.json cortos/<proyecto> "Define la misión de tu negocio"
```

Así la tira de miniaturas se lee como una colección y cada una dice de qué va. El
mismo par de nombres va en `meta.json`: `"El secreto del matrimonio - La vara bien
alta"`.

Un spec por tema, `portada-<tema>.json`, con su propia semilla y su propio objeto.
De once portadas seguidas, cuatro necesitaron `photo_offset` (140 a 220 px) porque
el objeto subía hasta el título: la balanza, el telescopio, el despertador y la
brújula. Es más rápido bajar la foto que volver a generarla.

De cada par de candidatas, la buena casi siempre es la segunda: la primera suele
poner el objeto en el tercio de arriba, que es justo donde va el título.
