# Tipografía, color y estructura visual

## Las fuentes que el compilador incrusta

Solo estas dieciocho resuelven. Cualquier otra cae a una genérica y el lint la marca con `font_family_without_font_face`.

```
Inter · Montserrat · Outfit · Nunito · Oswald · League Gothic · Archivo Black
Space Mono · IBM Plex Mono · JetBrains Mono · Source Code Pro
EB Garamond · Playfair Display · Noto Sans JP · Roboto · Open Sans · Lato · Poppins
```

Ojo: `Archivo Black` resuelve, `Archivo` a secas no. El nombre tiene que ser exacto.

De esas, las que no son el recurso automático de cualquier modelo de lenguaje:

**Montserrat · Oswald · League Gothic · Archivo Black · Space Mono · IBM Plex Mono · JetBrains Mono · Source Code Pro**

Inter, Roboto, Open Sans, Lato, Nunito, Poppins, Outfit, Playfair Display y EB Garamond son los defectos de siempre. Se usan cuando el contenido lo pide de verdad, no por inercia. Un texto bíblico o literario en EB Garamond es la decisión correcta; una landing genérica en Inter no es una decisión.

## Emparejar

**No juntar dos palo seco.** Cruzar la frontera: serif con palo seco, o palo seco con monoespaciada. Una fuente hace el trabajo expresivo y la otra se retira.

Dos combinaciones probadas:

| Tema | Titular | Cuerpo y rótulos |
|---|---|---|
| Técnico, código, producto | Archivo Black | JetBrains Mono |
| Editorial, texto citado, narrativo | EB Garamond | IBM Plex Mono |

## Color

Una sola familia de acento. El mismo fondo en todas las escenas. Los neutros se inclinan hacia el acento: un gris con temperatura siempre gana a un gris muerto.

Oscuro para tecnología, cine y finanzas. Claro para comida, bienestar e infancia.

**Lo que hay que cuestionar antes de usarlo.** Son los reflejos automáticos: texto con degradado recortado, franja de acento al borde izquierdo de las tarjetas, cian sobre oscuro, degradados de morado a azul, `#000` o `#fff` puros, rejillas de tarjetas idénticas, todo centrado con el mismo peso.

## Contraste

`check` lo verifica contra WCAG AA y **falla el build** si no pasa.

Lo que más se escapa son los rótulos que parecen decoración: numerales de una lista, etiquetas superiores, referencias al pie. Son texto y necesitan 3:1 contra su fondo. Un verde apagado sobre verde profundo se queda en 1.58:1 y tumba el check.

Cuando falla, el propio mensaje sugiere un color que sí pasa.

## Capa de fondo

Cada escena necesita profundidad: elementos decorativos que siguen ahí mientras el contenido entra. Sin eso la escena se siente vacía durante el escalonado de entradas.

De dos a cinco por escena:

- Resplandores radiales tintados con el acento, opacidad baja
- Texto fantasma: una palabra del tema, enorme, al 3-8% de opacidad
- Reglas de un pelo, 2 px, en un tono entre el fondo y el texto

El texto fantasma se recorta contra el borde a propósito, pero **no a mitad de palabra**. Si "OTRA VEZ" se corta en "OTRA V", parece un accidente. Moverlo o reducirlo.

## Vertical

En 1080×1920 el contenido vive entre la y 300 y la y 1500. Por arriba y por abajo pasan los controles de la aplicación. Los márgenes laterales, 84 px.

El vacío en vertical es una herramienta, no un defecto. Dejar la mitad inferior libre durante un par de segundos antes de que caiga la frase final funciona.

## Imágenes

Ninguna imagen se pone plana. Toda imagen lleva tratamiento de movimiento: inclinación en perspectiva con `transformPerspective`, deriva lenta, o un recorte que se abre.

Y antes de generar imágenes con un servicio de pago, preguntarse si el plano se resuelve con tipografía en movimiento, trazado SVG o Canvas procedural. Para conceptos, cifras y listas casi siempre queda mejor, pesa nada y respeta la paleta.
