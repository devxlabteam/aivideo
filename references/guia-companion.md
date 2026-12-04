# Guía companion (HTML + PDF)

Un **video completo** (largo, tipo playbook o explainer de varios minutos) puede llevar una
**guía companion**: un documento de lectura con lo mismo que enseña el video, para que quede
como referencia descargable. Se entrega en **HTML autocontenido + PDF**.

## La regla

- **Si el usuario pide la guía, se hace.**
- **Si es un video completo y el usuario NO la pidió, al terminar el video se ofrece** —una
  línea: «¿Quieres que arme la guía companion en HTML + PDF?». No se hace sin pedirla; se
  ofrece.
- En cortos (reels, anuncios de 40 s) no aplica: no se ofrece guía.

## El HTML

Autocontenido (`<!DOCTYPE html>`, `lang="es"`, todo el CSS inline en un `<style>`, sin CDN),
**en la paleta del propio video** para que se lean como una familia. La estructura, calcada
del patrón de documentos de `projects-docs` pero con el acento del video:

- `:root` con los tokens del video (p. ej. teal `#36849C`, `--teal-ink` para texto pequeño,
  papel, tinta, panel, regla). `-webkit-print-color-adjust: exact` en `html`.
- `.wrap` centrado, `max-width: ~74ch`, sobre papel blanco con fondo de panel alrededor.
- `header.masthead`: `.eyebrow` en mayúsculas espaciadas + `h1` (con un `.accent` en color) +
  `.sub` + una línea de **fuente/crédito** (de dónde sale el contenido).
- **Cuerpo en serif, títulos y rótulos en palo seco.** Un párrafo `.lede` de entrada.
- Secciones numeradas: `h2` con un `.num` grande al lado (como las etapas del video).
- Tácticas en `ul.tac` (viñeta cuadrada en color, `<b>` en `--teal-ink`).
- Reglas clave en `.note` (callout con borde izquierdo en color) y `.note.warn` (ámbar) para
  los «no hagas esto».
- Los one-liners del video como `<blockquote>` con `<cite>`.
- Cerrar con una tabla **«Cifras clave»** y una lista **«Frases que se quedan»**.

**CSS de impresión** (para que el PDF salga limpio): `@media print { @page { margin: 18mm 20mm } }`,
tamaño en `pt`, y `break-inside: avoid` en `.note`, `blockquote`, `table` y las secciones para
que no se partan entre páginas.

## El PDF

Chrome headless, que ya está en la máquina (lo usa el render):

```bash
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="guia-<slug>.pdf" "file://$PWD/guia-<slug>.html"
```

`--no-pdf-header-footer` quita la fecha y la URL que Chrome mete por defecto. Los errores
`task_policy_set ... invalid argument` en macOS son ruido, no fallan el PDF. Verificar el
resultado con una captura del HTML (`--screenshot`) antes de darlo por bueno.

## Dónde va

Junto al video, en `completos/<slug>/guia-<slug>.html` y `.pdf`. No se versiona el MP4, pero
la guía sí es texto y puede ir al repositorio.

Ejemplo: `completos/ventas-enterprise-full/guia-ventas-enterprise.{html,pdf}` (10 páginas),
companion del video del playbook de ventas.
