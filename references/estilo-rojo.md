# El corte rojo («rojo»)

Cuando el usuario dice **«rojo»**, **«netflix»**, pide **«el borde que se dibuja»** o
algo **«como ley-del-uso-rojo»**, pide esta gramática. Es el
[corte documental](estilo-documental.md) con tres cambios: **el rótulo vive dentro de
una caja con borde rojo que se descubre de izquierda a derecha**, la foto se deja
limpia, y desaparece la capa de película.

Nació el 20 sep 2026 en `cortos/ley-del-uso-rojo/` a partir de un fotograma de
referencia de Netflix que trajo el usuario. **Es una variante, no un reemplazo**: mismo
audio, mismos tiempos, mismas imágenes y proyecto aparte, con
`assets -> ../ley-del-uso/assets` como enlace simbólico y `data-composition-id="rojo"`
para no chocar con el original.

## Qué lo define

1. **Cada rótulo es una ficha.** Borde rojo de 5 px, esquinas de 16 px, fondo casi
   negro al 88 %, y ancho por contenido — no de margen a margen.
2. **Se descubre con un barrido, no con un fundido.** `clip-path: inset()` tweeneado de
   `100%` a `0` por la derecha, para que el borde **se destape en su sitio** en vez de
   estirarse desde un lado.
3. **La fotografía va normal.** Viñeta y nada más: sin sándwich de texturas, sin grano,
   sin líneas de barrido y sin trepidación de puerta. El velo baja del 72/86 % del
   original al 42/52 %, porque la ficha ya da el contraste que antes daba el velo.
4. **Un solo marco rojo por toma.** Si la escena ya tiene su ficha, no lleva además una
   caja dibujada sobre la foto ni reglas sueltas: compiten y la imagen se llena de rojo.

Paleta: `--ink: #0b0b0b`, `--ember: #e50914`, `--ember-hot: #ff3d45`, hueso igual.

## La ficha

```css
.cap.boxed { right: auto; max-width: 912px; display: inline-block;
             border: 5px solid var(--ember); border-radius: 16px;
             background: rgba(6,6,6,.88); padding: 30px 42px 34px;
             clip-path: inset(0 100% 0 0); }
```

`right: auto` y `display: inline-block` son lo que hace que la caja mida el texto; con
el `.cap` original (de `left: 88px` a `right: 88px`) la ficha ocupa todo el ancho y deja
de leerse como recuadro de título.

Y el barrido, que es **una lista y tiene que estar completa**:

```js
// La ficha nace cerrada en el CSS, así que una que no esté en esta lista
// simplemente no aparece nunca en el render.
[["#s1-cap", 0.34], ["#s2-cap", 4.24], ["#s3-box", 9.84], ["#s4-cap", 13.02],
 ["#s5-box", 15.80], ["#s6-cap", 19.36], ["#s7-cap", 22.34], ["#s8-cap", 24.98],
 ["#s8-cap2", 27.16], ["#s9-box", 30.94], ["#s10-cap", 32.70], ["#s10-cap2", 35.62],
 ["#s11-cap", 41.58]].forEach(function (card) {
  tl.set(card[0], { clipPath: "inset(0px 100% 0px 0px)" }, 0);
  tl.to(card[0], { clipPath: "inset(0px 0% 0px 0px)", duration: 0.54, ease: "power3.inOut" }, card[1]);
});
```

0.54 s con `power3.inOut` es lo que se acordó: más rápido no se ve el trazo del borde,
más lento parece una animación de presentación. El barrido entra en el mismo instante en
que el rótulo entraba en el original, así que los tiempos no se recalculan.

Las fichas que en el documental eran rótulos sin caja (`#s3-box`, `#s5-box`, `#s9-box`)
son `div` nuevos que envuelven lo que había; en la escena 3 hay que meter el `flex`
dentro de la ficha, no al revés, o la columna de conceptos se sale del borde.

## Lo que se quita del documental

| Se va | Por qué |
|---|---|
| `.tex-a`, `.tex-b`, `.grain`, `.scan` | la textura de película pelea con la limpieza de la ficha |
| el tejido de puerta (`weave`) | mismo motivo; la imagen queda quieta |
| `.rule` de las escenas 1, 4, 6 y 11 | la ficha ya tiene su línea; dos líneas rojas es una de más |
| la caja dibujada de la escena 2 | era un segundo marco rojo sobre la página, encima de la ficha |

La viñeta se cierra un poco para compensar la pérdida del velo:
`radial-gradient(118% 80% at 50% 46%, transparent 30%, rgba(0,0,0,.92) 100%)`.

## El contraste del rojo, que es la trampa de este estilo

`#e50914` sobre casi negro **mide bien a tamaño de titular y mal a tamaño de etiqueta**.
A 30 px las comprobaciones dieron **2.3:1**, por debajo del 3:1 de texto grande, porque
en un trazo fino el antialias domina el píxel. Medido sobre la imagen entregada, no
sobre la teoría del par de colores.

Por eso:

- **Las etiquetas (`.label`) son blancas**, no rojas. Es además lo que hacía el
  fotograma de referencia.
- **El rojo se reserva** para bordes, barras y el acento de una palabra dentro de un
  titular grande.
- La etiqueta de estado de la escena 6 iba directamente sobre el banco de taller y midió
  **2.5:1**. Se le dio su propia ficha (`.statecard`, borde de 4 px, fondo al 90 %) en
  vez de aclarar el color.

Con eso, el render pasó las 4 comprobaciones de contraste que le tocan a **7.86:1** y
**10.47:1**.

## Verificación

Lo mismo que el documental, más una captura **en mitad de cada barrido**: una ficha con
el `clip-path` mal escrito se ve perfecta al final del tween y vacía en el fotograma
donde importa. Y la de siempre: la ficha que falte en la lista no da error de lint,
simplemente no existe en el video.
