# El corte surreal («surreal»)

Cuando el usuario pide **transiciones surreales**, que una foto **se transforme** en otra,
o algo **«como barberia»**, pide esta gramática. No hay cortes: hay **tres maneras de pasar
de una imagen a la siguiente**, y cada una es un efecto distinto que escala en violencia.

Nació el 20 sep 2026 en `cortos/barberia/` (40.2 s, 10 escenas) con cuatro selfies del
propio usuario: pelo crecido, pelo crecido de cerca, pelo ardiendo y pelo cortado.

## Qué lo define

**El material manda.** Esto funciona porque tres de las cuatro fotos están tomadas en el
mismo sitio, con el mismo encuadre y la misma lámpara al fondo: al fundirlas solo cambia
la cabeza. Sin ese registro, el fundido líquido parece un error de compresión. Antes de
prometer nada, comprobar que las fotos comparten encuadre.

### 1 · El derretido

Un `feDisplacementMap` alimentado por `feTurbulence`, aplicado a **`#stage` entero**, para
que las dos fotos se deformen como una sola imagen mientras se cruzan.

```html
<filter id="fx-melt" x="-12%" y="-12%" width="124%" height="124%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="0.008 0.014" numOctaves="2" seed="13" result="n"/>
  <feDisplacementMap id="melt-map" in="SourceGraphic" in2="n" scale="0"
                     xChannelSelector="R" yChannelSelector="G"/>
</filter>
```

```js
tl.set("#stage", { filter: "url(#fx-melt)" }, 3.50);
tl.to("#melt-map", { attr: { scale: 130 }, duration: 0.22, ease: "power2.in" }, 3.52);
tl.to("#melt-map", { attr: { scale: 0 }, duration: 0.30, ease: "power2.out" }, 3.74);
tl.set("#stage", { filter: "none" }, 4.06);
```

**El filtro se enciende solo durante la transición.** Dejado puesto, cada fotograma del
render paga un pase de filtro a pantalla completa aunque el desplazamiento valga cero.
`scale` se tweenea como atributo (`attr`), que GSAP interpola sin plugin; `baseFrequency`
no, porque es una cadena de dos números.

### 2 · La ignición

El mismo mecanismo con la turbulencia **sesgada en vertical**, para que el humo tire hacia
arriba: `baseFrequency="0.004 0.026"`, `numOctaves="3"`, pico de `scale` en 190. Encima, un
destello cálido (`#ffb070` al 0.42, 0.38 s) y dieciséis brasas —`div` de 8 px con
`box-shadow`— que suben de 420 a 980 px con duraciones escalonadas.

### 3 · El parpadeo

Dos sólidos negros de 980 px de alto, uno arriba y otro abajo, que se cierran sobre la
escena y se abren sobre la siguiente. **El corte ocurre escondido dentro del negro**, así
que no hay transición que resolver: hay una cara antes y otra después.

```css
.lid { position: absolute; left: 0; width: 1080px; height: 980px; background: #000; z-index: 420; }
#lid-top { top: -980px; }   /* abierto es y:0 */
#lid-bot { bottom: -980px; }
```

Dos trampas que costaron un render cada una:

- **Abrir es volver a `y: 0`, no a `y: -980`.** El CSS ya aparca el párpado fuera del
  cuadro; tweenear a −980 lo manda a −1960 y el ojo abre un tercio de segundo antes.
- **El rótulo que cae sobre el negro no puede vivir dentro de la escena.** Los párpados se
  pintan sobre `#stage`; un rótulo ahí dentro queda debajo. Va en su propio contenedor a la
  altura de los párpados, con `z-index` por encima.

En la costura va una hoja de luz: una franja de 5 px color hueso con resplandor, encendida
0.1 s antes de abrir y apagada 0.3 s después.

Si lo que se pide es que la imagen **se transforme de verdad** —el fuego creciendo, la mano
abriéndose— y no un fundido deformado, eso ya no es CSS: ver
[video-generativo.md](video-generativo.md), con lo que cuesta hacerlo en local y por qué
para una transición dentro de un corto casi nunca compensa.

## Tipografía y paleta

Oswald para lo expresivo, IBM Plex Mono para lo que anota; una condensada y una
monoespaciada, que cruza la frontera que pide `tipografia.md`. Paleta `--ink: #0b0a09`,
`--bone: #f4f0e8`, `--brass: #d99a3e`, `--ember: #ff6a2a`.

**Oswald tiene los glifos más altos que su caja de línea.** Por debajo de estos valores el
`check` canta `content_overlap`: 1.20 en el cuerpo, 1.22 en el grande, 1.18 en el gigante.
Y una palabra en League Gothic debajo de un rótulo pequeño necesita `margin-top`, o sube a
comérselo.

## Lo que rompe

- **`fromTo` con `immediateRender: false` no aplica su estado inicial al construir**, así
  que el elemento se ve desde el segundo cero hasta que el tween arranca. Todos los que lo
  lleven necesitan `opacity: 0` en el marcado.
- **La viñeta demasiado oscura tumba el `check`.** A `rgba(0,0,0,.86)` los rótulos
  pequeños daban `text_occluded` como error; a `.58` pasan. Marcar `.vig` con
  `data-layout-allow-occlusion` **no lo silencia** — lo que decide es la opacidad.
- El texto fantasma detrás del velo también da `text_occluded`: se sube por encima del
  velo, que a 6 % de opacidad se ve igual.

## Sonido y verificación

`bin/sfx_bed.py` con whoosh en cada transición, tick en cada elemento que entra y riser
antes de los dos golpes (el sólido y el parpadeo). En `barberia` son 27 eventos.

Las capturas son obligatorias **en mitad de cada transición**, no al final: un derretido
mal montado se ve perfecto en el fotograma de destino.
