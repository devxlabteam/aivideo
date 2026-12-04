# Documento de publicación, cover y Social Publisher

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

## 3 · Social Publisher de DevXLab (interno · opcional · solo cuando lo pidan)

> Esta sección describe una **herramienta interna de DevXLab**. Es **opcional**: si
> no la usas, quédate con el `publicacion.md` + cover (secciones 1 y 2) y publícalos
> con tu propio gestor. Las claves `SOCIAL_PUBLISHER_KEY_<COMPANIA>` son privadas y no
> vienen en este repo.

Se dispara cuando el usuario diga **«crea entrada en social publisher en \<compañía\>»**
(p. ej. emporiopr). Por **cada** video se crea **un** post, siempre como **borrador**
(`status: draft`) para que el usuario revise antes de publicar.

**API REST.** Base `https://cloud.devxlab.com/social-publisher/api/v1`. La clave es **por
compañía**: `SOCIAL_PUBLISHER_KEY_<COMPANIA>` (p. ej. `SOCIAL_PUBLISHER_KEY_EMPORIO`,
`..._TONYLOPEZ`, `..._BENDECIDOS`, `..._DEVXLAB`), ya en `tu .env` (sin `export` →
`set -a; source` antes). **No** hay un `SOCIAL_PUBLISHER_KEY` genérico (da 401 «llave no
válida»). Para no exponer la clave en argv/logs, pásala por archivo de config de curl (`-K`,
chmod 600) en vez de `-H`:

```bash
KEY="$SOCIAL_PUBLISHER_KEY_EMPORIO"              # la de la compañía que toque
printf 'header = "Authorization: Bearer %s"\n' "$KEY" > /tmp/sp.cfg && chmod 600 /tmp/sp.cfg
```

Crear post:

```bash
curl -X POST "$BASE/posts" -K /tmp/sp.cfg \
  -H "Idempotency-Key: emporiopr-<slug>-<fecha>" \
  -H "Content-Type: application/json" \
  -d '{"title":"...","body":"...","hashtags":"a, b, c","cta":"...","channel_ids":[...]}'
```

El `Idempotency-Key` evita duplicar si se reintenta: usar uno estable por video
(`<compania>-<slug>`). El POST devuelve el post creado con `status:"draft"`.

| Campo API | De dónde sale |
|---|---|
| `title` | `# Título` del `publicacion.md` |
| `body` | `# Detalles` (el caption) |
| `hashtags` | `# Etiquetas` (string separado por coma, sin `#`) |
| `cta` | opcional: `Visita emporiopr.com` o la que aplique |
| `asset_id` | media (el `mp4`/`cover`) — ver nota abajo |
| `channel_ids` | ids de `GET /channels` para esa compañía |

Endpoints vistos (GET, lectura): `/posts`, `/posts/:id`, `/channels`, `/assets`. **El API
no expone DELETE** (404) — los borradores se eliminan desde la UI.

**Media (confirmado).** Subir el `mp4` con multipart al endpoint de upload, y usar el `id`
que devuelve como `asset_id` del post:

```bash
curl -X POST "$BASE/assets/upload" -K /tmp/sp.cfg \
  -F "file=@renders/<video>.mp4;type=video/mp4"
# -> 201 {"id":42,"kind":"video","width":1080,"height":1920,"duration_ms":...}
```

(Un `POST /assets` sin archivo devuelve 202 con la pista del endpoint correcto,
`/assets/upload`, y el nombre del campo, `file`.)

**Flujo completo por video:** subir el mp4 → `asset_id`; leer título/detalles/etiquetas del
`publicacion.md`; `POST /posts` con `{title, body, hashtags, cta, asset_id, channel_ids}` e
`Idempotency-Key: <compania>-<slug>-v1`. Queda en `status:draft`.

**Falta para que salga publicado (no solo borrador):** `GET /channels` está **vacío** →
conectar las redes de la compañía (Facebook/IG/…) en la UI del Social Publisher. Una vez
conectadas, se leen los `channel_ids` de `GET /channels` y se pasan en el POST. Sin canales el
borrador no tiene destino; el usuario elige/conecta canales y publica desde la UI.

Hecho (11 oct 2026): los 3 cortos emporio subidos como borradores — ana post 16/asset 38,
felipe 17/40, sofia 18/42.

Hecho (20 oct 2026): tutorial EmporioPR «Crea tu negocio» — 8 cortos verticales subidos como
borradores (posts 37-44 / assets 87,89,91,93,95,97,99,101), con `SOCIAL_PUBLISHER_KEY_EMPORIO`.
Script reusable: `ai-videos/completos/emporiopr/covers/publish_social.py` (sube cada mp4, lee
título/caption/hashtags de la data del kit y crea cada post en `draft`; la clave va por `-K`).
Canales aún vacíos → se publican desde la UI.

**Ejemplo trabajado (tutorial de una webapp).** `ai-videos/completos/emporiopr/`: el video largo
en `tutorial-crear-negocio/` (screencast Playwright + voz + HyperFrames), **8 cortos 9:16**
derivados en `tutorial-cortos/` (`build_shorts.py` reusa `scenes/<id>.wav` y `assets/video/<id>.mp4`
del largo: panel de screencast + tarjeta de puntos escritos), **portadas** en `covers/`
(`build_covers.py` HTML + `shot.mjs` Playwright screenshot, inset de un frame real) y el **kit de
publicación** (doc) por `covers/build_doc.py`.

Relacionado: `guia-companion.md`, `portadas.md`, `estilo-emporio-vertical.md`.
