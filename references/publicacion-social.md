# Documento de publicación y cover

Entregable estándar de **todo** video (corto o completo). Dos piezas que se hacen siempre, y
un tercer paso (publicar) que se hace solo cuando el usuario lo pide.

## 1 · `publicacion.md` (siempre)

Un archivo en la carpeta del video (`cortos/<serie>/<slug>/publicacion.md` o
`completos/<...>/publicacion.md`) con tres bloques. Las etiquetas van **sin `#`, separadas por
coma** (así se pegan directo en cualquier red).

```markdown
---
proyecto: corto-<slug>
serie: "..."              # si aplica
compania: emporiopr       # la compañía dueña del video
video: renders/<archivo>.mp4
cover: renders/cover.png
formato: vertical 1080x1920 (9:16)
duracion: "1:19"
---

# Título
<título listo para publicar, una línea>

# Detalles
<caption/descripción lista para redes: 2–4 frases, cierra con la marca>

# Etiquetas
etiqueta uno, etiqueta dos, etiqueta tres
```

El título, los detalles y las etiquetas salen del contenido del video (su `historia.md` /
narración), en el idioma y tono de la pieza. No se inventan datos.

## 2 · Imagen de cover (siempre)

- **Cortos verticales:** `renders/cover.png` 1080×1920.
- **Completos 16:9:** `renders/cover.png` 1920×1080.

En el estilo emporio el cover va en su misma piel (negro/mostaza, Oswald, badge de serie,
una placa bajo un velo, título con `*acento*` y un hook). Se escribe un `cover.html`
autocontenido en la carpeta del video y se captura a PNG con un screenshot CDP de una sola
toma (mismo Chrome que `assets/capture.mjs`; esperar `document.fonts.status==="loaded"` y que
las imágenes carguen antes de capturar). Para otras series ver `portadas.md` (`bin/cover.py`,
ComfyUI).

