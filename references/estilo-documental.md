# El corte documental («documental»)

Cuando el usuario dice **«documental»**, **«anotado»** o pide algo **«como
ley-del-uso»**, pide esta gramática. Es el corte que **anota su propio material**: la
foto no se deja quieta debajo del texto, se marca, se mide y se etiqueta como si
alguien estuviera estudiándola.

Nació el 19 sep 2026 con `cortos/ley-del-uso/` (45.5 s, 11 escenas, voz sintética
masculina), a partir de un guion de 60 s que pedía «paleta ámbar sobre negro» y
«motion graphics que le den vida». Comparte la capa de película con
[el corte de cine](estilo-cine.md) y se diferencia en que la animación no es
trazo a mano sino **instrumental**: corchetes, reglas, medidores, diagramas.

## Qué lo define

Cinco cosas:

1. **Anotación sobre la imagen.** Etiqueta en monoespaciada con mucho tracking,
   corchetes de encuadre en las cuatro esquinas del sujeto recortado, y una regla fina
   que se extiende bajo el rótulo antes de que el texto entre.
2. **Diagramas dibujados donde la idea es abstracta.** Las escenas que no tienen objeto
   fotografiable se resuelven en SVG sobre negro, no con una foto aproximada.
3. **Números y figuras animados con el mismo tween.** Un medidor que baja y su lectura
   en porcentaje salen del mismo objeto interpolado, así que en cualquier fotograma el
   número y la barra dicen lo mismo.
4. **Tres registros tipográficos y ninguno más.** Serif en cursiva para la frase que se
   oye, condensada gigante para la palabra que golpea, monoespaciada para todo lo que
   anota. Mezclar un cuarto rompe la lectura de aparato de medición.
5. **Capa de película encima**: sándwich de texturas, grano, líneas de barrido, viñeta
   y trepidación de puerta a 15 pasos por segundo.

## Cómo se construye

Igual que el de cine: **no se escribe desde cero.** Se copia
`cortos/ley-del-uso/index.html` y se conservan tal cual el bloque `:root` de la paleta,
el CSS de anotación, los tres filtros SVG de la capa de película y el tejido de puerta
del final del script. Encima se escriben las escenas nuevas.

Paleta y tipografía del original:

```css
--ink: #101010;  --ember: #c8772e;  --ember-hot: #e8a04a;
--bone: #f2efe8; --bone-dim: #9a958c;
```

Playfair Display en cursiva 900 a 68 px para la frase, League Gothic a 236 px (o 168 px
en `.mid`) para la palabra, IBM Plex Mono a 30 px con `letter-spacing: 6px` para la
etiqueta. Las tres están en la lista que el compilador incrusta.

## El sistema de anotación

| Clase | Qué es | Cómo entra |
|---|---|---|
| `.label` | etiqueta mono con tracking, encima del rótulo | `opacity` + `x: -20` |
| `.brk.tl/.tr/.bl/.br` | corchetes de encuadre, en las esquinas del recorte | `scale: 1.5 → 1` con `stagger: 0.07` |
| `.rule` | regla de 2 px que mide el ancho del rótulo | `scaleX: 0 → 1`, antes del texto |
| `.figure` | cifra suelta sobre la placa, con sombra de texto | entra y **se va** hacia arriba |
| `.readout` | lectura numérica junto a un diagrama | `onUpdate` de un objeto interpolado |
| `.strike` | tachado horizontal sobre una palabra | `scaleX: 0 → 1`, `transform-origin: 0 50%` |
| `.row` + `.dot` + `.word` | lista de conceptos, punto y palabra condensada | `x: -34 → 0`, una tras otra |
| `svg.diagram` + `.stroke` / `.hot` / `.dim` | el diagrama y sus tres pesos de trazo | ver abajo |

La regla de color: **la etiqueta y el diagrama son texto**, aunque parezcan
decoración, y `check` les mide el contraste. El ámbar claro (`--ember-hot`) pasa a
30 px sobre negro; el ámbar medio no.

## Cuándo dibujar en vez de fotografiar

Lo aprendido a golpes: **el brazo no se genera.** Dos tandas en ComfyUI dieron manos
deformes y posturas levantadas que no servían para «mantener el brazo inmóvil». Las
escenas 9 y 10 se hicieron en SVG y quedaron mejor que cualquier foto, porque el guion
en realidad pedía un diagrama.

- Objeto o lugar (una mesa, un banco de taller, una llama) → placa generada.
- Anatomía, magnitud, relación o proceso → diagrama SVG sobre negro.

Cómo se animan:

- **Líneas y cajas se dibujan** con `stroke-dasharray` igual al largo del trazo y
  `strokeDashoffset` de ese valor a cero.
- **Un volumen que se deshincha no se escala.** El bíceps se hizo con `scaleY` y una
  `transform-origin` en CSS: GSAP la resuelve distinto dentro de un SVG y la curva
  apareció por debajo del hueso. Se cambió por un `<ellipse>` y un tween de atributo
  sobre `ry` (84 → 22), que aplana la curva contra la línea del hueso.
- **Un diagrama dentro de la placa escala con ella**; fuera, se queda fijo mientras la
  foto se mueve. La caja de la escena 2 va dentro del `<div class="layer">` por eso: si
  se pone hermana, la página se desliza y el marco se queda colgado.

## Las escenas de ley-del-uso

Clip de 45.5 s, 11 escenas, cortes en los silencios de `assets/audio/timing.json`.

| # | Entra | Dura | Imagen | Lo que se oye / se lee |
|---|---|---|---|---|
| 1 | 0 | 3.05 | `mesa` + recorte `biblia` + sombra | «La Biblia también es **práctica**.» · etiqueta *Libro · uso práctico*, corchetes al libro |
| 2 | 2.95 | 3.82 | `pagina` + caja dibujada dentro de la placa | *Ideas para vivir mejor* · etiqueta *Lectura · aplicación* |
| 3 | 6.70 | 6.28 | `cuentas` | seis cifras que se drenan hacia arriba y en su lugar la espina con Talento · Habilidad · Energía · Oportunidad |
| 4 | 12.90 | 2.83 | negro | **LEY / DEL USO** con destello blanco de 0.55 al entrar |
| 5 | 15.65 | 3.48 | negro | «Lo que / no usas, / lo pierdes.» — *no usas* se tacha y se apaga al 22 % |
| 6 | 19.05 | 3.28 | `taller` + recorte `llave` + sombra | «Un talento sin uso **se deteriora**» · el óxido se funde encima y la etiqueta pasa de *Acero* a *Óxido* |
| 7 | 22.25 | 2.68 | `polvo` (guitarra) | «Una habilidad sin práctica **disminuye**» · el polvo sube al 55 % |
| 8 | 24.85 | 6.08 | `vela` + medidor | «La energía que no empleas disminuye.» → «Y hasta la fe…» · el medidor baja del 100 % al 18 % en 2.6 s |
| 9 | 30.85 | 1.78 | negro, diagrama de brazo | «Es como un músculo.» · el bíceps se aplana |
| 10 | 32.55 | 6.68 | negro, diagrama de codo | «Si mantienes tu brazo inmóvil…» → «**perderás su capacidad**…» · el arco de recorrido se apaga y una X cierra la articulación |
| 11 | 39.15 | 6.35 | montaje `mesa-2` / `taller-2` / `polvo-2` → negro | **Lo que tienes, tienes que usarlo.** |

Las placas que se repiten en la escena 11 son **otra copia con otro candidato**
(`mesa-2.png`, `taller-2.png`, `polvo-2.png`), o el lint canta
`duplicate_media_discovery_risk`.

## El medidor, que es el patrón a copiar

```js
var meter = { level: 100 };
tl.fromTo("#s8-fill", { scaleY: 1 }, { scaleY: 0.18, duration: 2.60, ease: "power1.inOut" }, 25.10);
tl.fromTo(meter, { level: 100 }, {
  level: 18, duration: 2.60, ease: "power1.inOut", immediateRender: false,
  onUpdate: function () {
    document.getElementById("s8-pct").textContent = Math.round(meter.level) + "%";
  }
}, 25.10);
```

Misma duración, mismo `ease`, mismo instante. Escribir el número a mano en tres
momentos distintos es lo que produce un fotograma donde la barra dice 40 % y el texto
dice 70 %.

## La narración

Voz masculina de Chatterbox: **la propia del modelo**, sin `ref_audio` — el guion trae
solo `model`, `lang_code: "es"` y `exaggeration: 0.5`, más `tempo: 0.85` al unir las
escenas. 99 palabras en 10 escenas de `narracion.json` para 45.5 s de composición.

El ritmo no se consigue con un respiro igual para todas: **cada escena declara el
silencio que la sigue**. En este corto, `gap: 0.6` general con
`{"idea": 1.0, "ley": 1.2, "frase": 1.1, "musculo": 0.35, "energia": 0.5}` — se sostiene
después de la frase que tiene que aterrizar y se corre donde no debe respirar. Lo
soporta `bin/narrate.py`; ver [pipeline-cortos.md](pipeline-cortos.md).

Una frase se reescribió por la voz, no por el texto: en «utiliza» y «practica» al final
de la cláusula la voz se comía la -s y la segunda persona se volvía tercera. Se movió el
verbo del final. Y una escena dio **falso fallo de verificación** cuatro veces seguidas
porque Whisper `small` cometía el mismo error en las cuatro tomas; con `medium`
transcribía perfecto. Cuatro tomas con el mismo resultado no son cuatro tomas malas.

## Sonido

`bin/sfx_bed.py` con los tiempos leídos del propio `index.html`, y `bin/music_bed.py`
12 LU bajo la voz. La mezcla mono se normaliza a **−17 LUFS** para que el MP4 salga a
−14; ver [audio.md](audio.md). En este corto la cama musical quedó como marcador
silencioso a falta de música.

## Verificación

- **El velo y la viñeta llevan `data-layout-allow-occlusion`, nunca los rótulos.**
  Marcarlos en los rótulos silencia las comprobaciones de contraste: se pasó de 9/9 a
  4/4 sin que nada mejorara.
- El ámbar sobre la ventana luminosa de la escena 1 midió **1.76:1**. No se aclaró el
  color: se movió el rótulo al tercio inferior, que está en sombra.
- League Gothic tiene la caja de línea más corta que sus glifos. `line-height: 1.02` en
  `.giant`, `1.08` en `.mid` y `1.6` con `margin-bottom: 16px` en `.kicker` son el suelo;
  por debajo, `content_overlap`.
- Rutas desde la raíz (`assets/...`). Con `../assets/` el Studio da 404.
