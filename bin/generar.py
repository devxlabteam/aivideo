#!/usr/bin/env python3
"""Escribe un proyecto HyperFrames completo a partir de un plan de escenas.

El plan es un JSON con los tiempos ya verificados contra el guardian. Aqui no se
decide ningun tiempo: solo se traduce el plan a HTML mas una linea de tiempo GSAP
que respeta el contrato de HyperFrames.

    python3 generar.py plan.json <carpeta-destino>

Tipos de escena disponibles: titular, lista, gigante, bloque, cierre.
Cualquier escena acepta "fondo": una foto a sangre bajo un velo negro
("velo": opacidad, 0.62 por defecto), que sustituye a la rejilla.
"""
import json
import shutil
import sys
from pathlib import Path

ANCHO, ALTO = 1080, 1920
TRANS = 0.42          # duracion de cada transicion
COLA = 1.8            # segundos de cierre despues de que acabe la voz

# Las transiciones rotan para que dos seguidas nunca se repitan.
TRANSICIONES = ["empuje", "enfoque", "desenfoque", "compresion", "fundido"]


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def resaltar(t):
    """Marcado minimo del plan: *texto* se pinta en azul, | es un salto de linea.

    Todo lo demas se escapa. En el plan nunca se escriben etiquetas: si se pasa
    HTML en crudo sale impreso tal cual, que es justo lo que hay que evitar.
    El salto explicito solo se usa en titulares cortos, donde cada linea es una
    decision; el texto corrido se deja envolver solo con el ancho de la caja.
    """
    partes = esc(t).split("*")
    html = "".join(p if i % 2 == 0 else f'<span class="azul">{p}</span>'
                   for i, p in enumerate(partes))
    return html.replace("|", "<br>")


# --- placas dibujadas -------------------------------------------------------
# Para dos tintas planas el codigo gana al modelo difusivo: color exacto de la
# paleta, nitidez vectorial a cualquier tamano y cero descargas. Un modelo se
# reserva para cuando haga falta fotorrealismo o textura.

def dibujo_pregunta():
    return """<svg viewBox="0 0 912 560" preserveAspectRatio="xMidYMid slice">
      <rect width="912" height="560" fill="var(--papel-2)"/>
      <g stroke="var(--tinta)" stroke-width="26" stroke-linecap="square" opacity="0.28">
        <line x1="96" y1="150" x2="520" y2="150"/>
        <line x1="96" y1="250" x2="400" y2="250"/>
        <line x1="96" y1="350" x2="480" y2="350"/>
        <line x1="96" y1="450" x2="380" y2="450"/>
      </g>
      <text x="700" y="420" font-family="Oswald, sans-serif" font-size="420"
            font-weight="700" fill="var(--tinta)" text-anchor="middle">?</text>
    </svg>"""


def dibujo_vaiven():
    return """<svg viewBox="0 0 912 560" preserveAspectRatio="xMidYMid slice">
      <rect width="912" height="560" fill="var(--papel-2)"/>
      <g stroke="var(--tinta)" stroke-width="18" fill="none">
        <path d="M120 170 H720" marker-end="url(#p)"/>
        <path d="M792 300 H192" marker-end="url(#p)"/>
        <path d="M120 430 H720" marker-end="url(#p)" opacity="0.45"/>
      </g>
      <defs><marker id="p" markerWidth="7" markerHeight="7" refX="5" refY="3.5"
        orient="auto"><path d="M0 0 L7 3.5 L0 7 z" fill="var(--tinta)"/></marker></defs>
    </svg>"""


def dibujo_lista():
    return """<svg viewBox="0 0 912 560" preserveAspectRatio="xMidYMid slice">
      <rect width="912" height="560" fill="var(--papel-2)"/>
      <g fill="var(--tinta)">
        <circle cx="120" cy="130" r="20"/><circle cx="120" cy="250" r="20"/>
        <circle cx="120" cy="370" r="20"/><circle cx="120" cy="490" r="20"/>
      </g>
      <g stroke="var(--tinta)" stroke-width="24" stroke-linecap="square" opacity="0.32">
        <line x1="190" y1="130" x2="760" y2="130"/>
        <line x1="190" y1="250" x2="640" y2="250"/>
        <line x1="190" y1="370" x2="800" y2="370"/>
        <line x1="190" y1="490" x2="560" y2="490"/>
      </g>
    </svg>"""


def dibujo_bloques():
    return """<svg viewBox="0 0 912 560" preserveAspectRatio="xMidYMid slice">
      <rect width="912" height="560" fill="var(--papel-2)"/>
      <g fill="none" stroke="var(--tinta)" stroke-width="14">
        <rect x="80" y="70" width="752" height="120"/>
        <rect x="80" y="220" width="360" height="270"/>
        <rect x="470" y="220" width="362" height="120"/>
        <rect x="470" y="370" width="362" height="120"/>
      </g>
      <rect x="80" y="70" width="752" height="120" fill="var(--tinta)" opacity="0.18"/>
    </svg>"""


DIBUJOS = {"pregunta": dibujo_pregunta, "vaiven": dibujo_vaiven,
           "lista": dibujo_lista, "bloques": dibujo_bloques}


def dibujo_terreno():
    """Curvas de nivel: el terreno como mapa, no como campo de batalla."""
    return """<svg viewBox="0 0 912 460" preserveAspectRatio="xMidYMid slice">
      <rect width="912" height="460" fill="var(--papel-2)"/>
      <g fill="none" stroke="var(--tinta)" stroke-width="3" opacity="0.55">
        <path d="M-20 380 Q 180 300 340 350 T 700 300 T 940 340"/>
        <path d="M-20 330 Q 180 240 350 300 T 700 245 T 940 290"/>
        <path d="M-20 280 Q 190 180 360 250 T 700 190 T 940 240"/>
        <path d="M-20 230 Q 200 130 370 200 T 700 140 T 940 195"/>
        <path d="M-20 180 Q 210 90 380 155 T 700 95 T 940 150"/>
      </g>
      <circle cx="456" cy="196" r="16" fill="var(--tinta)"/>
      <circle cx="456" cy="196" r="44" fill="none" stroke="var(--tinta)" stroke-width="3"/>
    </svg>"""


DIBUJOS["terreno"] = dibujo_terreno


class Escena:
    def __init__(self, i, datos, inicio, fin):
        self.i = i
        self.d = datos
        self.inicio = inicio
        self.fin = fin
        self.id = f"e{i}"

    def html(self):
        d = self.d
        z = self.i + 1
        oculta = "" if self.i == 0 else " opacity: 0;"
        clase = "escena con-foto" if d.get("fondo") else "escena"
        partes = [f'      <div id="{self.id}" class="{clase}" style="z-index: {z};{oculta}">']
        if d.get("fondo"):
            # Foto a sangre: sustituye a la rejilla, y el velo negro la baja hasta
            # que el texto vuelve a leerse. La opacidad se mide por imagen, no se
            # elige a ojo: ver medir_velo.py.
            partes.append(f'        <div class="foto" data-layout-allow-overflow>'
                          f'<img id="{self.id}-fo" src="assets/img/{d["fondo"]}" alt="" /></div>')
            partes.append(f'        <div class="velo" '
                          f'style="opacity: {d.get("velo", 0.62)}"></div>')
        else:
            partes.append(f'        <div class="rejilla"></div>')
        if d.get("fantasma"):
            partes.append(
                f'        <div id="{self.id}-f" class="fantasma" data-layout-allow-overflow '
                f'style="left: {d.get("fantasma_x", 420)}px; top: {d.get("fantasma_y", 1180)}px">'
                f'{esc(d["fantasma"])}</div>')
        if d.get("imagen"):
            im = d["imagen"]
            pie = (f'<div class="pie">{esc(im["pie"])}</div>' if im.get("pie") else "")
            if im.get("dibujo"):
                interior = (f'<div id="{self.id}-pi" class="lienzo">'
                            f'{DIBUJOS[im["dibujo"]]()}</div>')
            else:
                interior = f'<img id="{self.id}-pi" src="assets/img/{im["src"]}" alt="" />'
            partes.append(
                f'        <div id="{self.id}-p" class="plato" '
                f'style="top: {im.get("y", 900)}px; height: {im.get("alto", 620)}px">'
                f'{interior}{pie}</div>')
        if d.get("rotulo"):
            partes.append(f'        <div id="{self.id}-r" class="rotulo" style="top: 210px">'
                          f'{esc(d["rotulo"])}</div>')
            partes.append(f'        <div id="{self.id}-l" class="regla" '
                          f'style="top: 276px; width: 912px"></div>')

        tipo = d["tipo"]
        if tipo == "titular":
            partes.append(f'        <div id="{self.id}-h" class="h1x" style="position:absolute">'
                          f'</div>')
            partes[-1] = (f'        <h1 id="{self.id}-h" style="top: {d.get("y", 420)}px">'
                          f'{resaltar(d["h1"])}</h1>')
            if d.get("cuerpo"):
                partes.append(f'        <div id="{self.id}-c" class="cuerpo" '
                              f'style="top: {d.get("y_cuerpo", 980)}px">'
                              f'{resaltar(d["cuerpo"])}</div>')
        elif tipo == "gigante":
            partes.append(f'        <div id="{self.id}-g" class="gigante" '
                          f'style="top: {d.get("y", 700)}px">{resaltar(d["texto"])}</div>')
        elif tipo == "lista":
            partes.append(f'        <h1 id="{self.id}-h" style="top: {d.get("y", 380)}px; '
                          f'font-size: 96px">{resaltar(d["h1"])}</h1>')
            y = d.get("y_items", 760)
            paso = d.get("paso_items", 165)
            for n, item in enumerate(d["items"]):
                partes.append(
                    f'        <div id="{self.id}-i{n}" class="fila" style="top: {y + n * paso}px">'
                    f'<span class="num">{item["num"]}</span>'
                    f'<span class="txt">{resaltar(item["txt"])}</span></div>')
        elif tipo == "bloque":
            partes.append(f'        <h1 id="{self.id}-h" style="top: {d.get("y", 380)}px; '
                          f'font-size: 92px">{resaltar(d["h1"])}</h1>')
            partes.append(f'        <div id="{self.id}-b" class="bloque" '
                          f'style="top: {d.get("y_bloque", 800)}px">{resaltar(d["bloque"])}</div>')
        elif tipo == "cierre":
            partes.append(f'        <div id="{self.id}-g" class="gigante" '
                          f'style="top: {d.get("y", 760)}px">{resaltar(d["texto"])}</div>')
            if d.get("cuerpo"):
                partes.append(f'        <div id="{self.id}-c" class="cuerpo" '
                              f'style="top: {d.get("y_cuerpo", 1120)}px">'
                              f'{resaltar(d["cuerpo"])}</div>')
        partes.append("      </div>")
        return "\n".join(partes)

    def entradas(self):
        """Cada elemento entra. Ninguno sale: de eso se encarga la transicion."""
        d, t, s = self.d, [], self.inicio
        if d.get("fondo"):
            # acercamiento lento de la foto durante toda la escena; empieza con la
            # escena, no entra: de aparecer se encarga la transicion
            t.append(f'tl.fromTo("#{self.id}-fo", {{ scale: 1.0 }}, '
                     f'{{ scale: 1.08, duration: {max(self.fin - s - 0.05, 1.0):.2f}, '
                     f'ease: "none" }}, {s + 0.05:.2f});')
        if d.get("fantasma"):
            t.append(f'tl.from("#{self.id}-f", {{ opacity: 0, y: 50, duration: 1.3, ease: "power1.out" }}, {s + 0.10:.2f});')
        if d.get("rotulo"):
            t.append(f'tl.from("#{self.id}-r", {{ opacity: 0, y: 20, duration: 0.5, ease: "power2.out" }}, {s + 0.14:.2f});')
            t.append(f'tl.from("#{self.id}-l", {{ scaleX: 0, duration: 0.7, ease: "power3.out" }}, {s + 0.20:.2f});')

        if d.get("imagen"):
            im = d["imagen"]
            it = im.get("t")
            it = s + 0.9 if it is None else it
            t.append(f'tl.from("#{self.id}-p", {{ opacity: 0, y: 46, duration: 0.75, ease: "power3.out" }}, {it:.2f});')
            # acercamiento lento durante toda la escena: ninguna imagen se deja plana
            t.append(f'tl.fromTo("#{self.id}-pi", {{ scale: 1.0 }}, {{ scale: 1.07, duration: {max(self.fin - it, 1.0):.2f}, ease: "none" }}, {it:.2f});')

        tipo = d["tipo"]
        if tipo == "titular":
            t.append(f'tl.from("#{self.id}-h", {{ opacity: 0, y: 62, duration: 0.85, ease: "power3.out" }}, {s + 0.26:.2f});')
            if d.get("cuerpo"):
                ct = d.get("t_cuerpo")
                ct = s + 1.0 if ct is None else ct
                t.append(f'tl.from("#{self.id}-c", {{ opacity: 0, y: 28, duration: 0.6, ease: "expo.out" }}, {ct:.2f});')
        elif tipo in ("gigante", "cierre"):
            t.append(f'tl.from("#{self.id}-g", {{ opacity: 0, y: 70, scale: 0.96, duration: 0.8, ease: "expo.out" }}, {s + 0.22:.2f});')
            if d.get("cuerpo"):
                ct = d.get("t_cuerpo")
                ct = s + 1.2 if ct is None else ct
                t.append(f'tl.from("#{self.id}-c", {{ opacity: 0, y: 24, duration: 0.55, ease: "power2.out" }}, {ct:.2f});')
        elif tipo == "lista":
            t.append(f'tl.from("#{self.id}-h", {{ opacity: 0, y: 52, duration: 0.8, ease: "power3.out" }}, {s + 0.26:.2f});')
            for n, item in enumerate(d["items"]):
                it = item.get("t")
                it = s + 1.2 + n * 0.9 if it is None else it
                curva = ["expo.out", "power3.out", "back.out(1.3)", "power2.out"][n % 4]
                t.append(f'tl.from("#{self.id}-i{n}", {{ opacity: 0, x: -44, duration: 0.5, ease: "{curva}" }}, {it:.2f});')
        elif tipo == "bloque":
            t.append(f'tl.from("#{self.id}-h", {{ opacity: 0, y: 52, duration: 0.8, ease: "power3.out" }}, {s + 0.26:.2f});')
            bt = d.get("t_bloque")
            bt = s + 1.1 if bt is None else bt
            t.append(f'tl.from("#{self.id}-b", {{ opacity: 0, y: 40, duration: 0.7, ease: "power3.out" }}, {bt:.2f});')
        return t


def transicion(nombre, sale, entra, T):
    """Cada transicion termina justo cuando arranca la frase siguiente."""
    s, e = f"#{sale}", f"#{entra}"
    if nombre == "empuje":
        return [f'tl.to("{s}", {{ y: -{ALTO}, duration: {TRANS}, ease: "power3.inOut" }}, {T:.2f});',
                f'tl.fromTo("{e}", {{ y: {ALTO}, opacity: 1 }}, {{ y: 0, opacity: 1, duration: {TRANS}, ease: "power3.inOut" }}, {T:.2f});']
    if nombre == "enfoque":
        return [f'tl.to("{s}", {{ filter: "blur(15px)", duration: {TRANS}, ease: "power1.in" }}, {T:.2f});',
                f'tl.to("{s}", {{ opacity: 0, duration: {TRANS*0.6:.2f}, ease: "power2.in" }}, {T+TRANS*0.4:.2f});',
                f'tl.fromTo("{e}", {{ opacity: 0 }}, {{ opacity: 1, duration: {TRANS*0.6:.2f}, ease: "power2.out" }}, {T+TRANS*0.4:.2f});']
    if nombre == "desenfoque":
        return [f'tl.to("{s}", {{ filter: "blur(11px)", scale: 1.03, opacity: 0, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});',
                f'tl.fromTo("{e}", {{ filter: "blur(11px)", scale: 0.97, opacity: 0 }}, {{ filter: "blur(0px)", scale: 1, opacity: 1, duration: {TRANS}, ease: "power2.inOut" }}, {T+0.08:.2f});']
    if nombre == "compresion":
        return [f'tl.to("{s}", {{ scaleY: 0, transformOrigin: "center top", duration: {TRANS*0.85:.2f}, ease: "power3.inOut" }}, {T:.2f});',
                f'tl.fromTo("{e}", {{ scaleY: 0, transformOrigin: "center bottom", opacity: 1 }}, {{ scaleY: 1, opacity: 1, duration: {TRANS*0.85:.2f}, ease: "power3.inOut" }}, {T+0.06:.2f});',
                f'tl.set("{s}", {{ opacity: 0 }}, {T+TRANS:.2f});']
    return [f'tl.to("{s}", {{ opacity: 0, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});',
            f'tl.fromTo("{e}", {{ opacity: 0 }}, {{ opacity: 1, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});']


def generar(plan, destino, css, base=None):
    """base: carpeta contra la que se resuelven las rutas del plan.

    El plan vive junto a sus clips, asi que sus rutas son relativas a el y no al
    directorio desde el que se lance el script. Resolverlas contra el proceso hace
    que el generador solo funcione si uno esta parado en el sitio exacto.
    """
    base = Path(base) if base else Path.cwd()
    destino = Path(destino)
    (destino / "assets" / "audio").mkdir(parents=True, exist_ok=True)

    dur_voz = plan["duracion"]
    total = round(dur_voz + COLA, 2)

    cortes = [e["fin"] for e in plan["escenas"][:-1]]
    escenas, ini = [], 0.0
    for i, e in enumerate(plan["escenas"]):
        fin = cortes[i] if i < len(cortes) else total
        escenas.append(Escena(i, e, ini, fin))
        ini = fin

    cuerpo = "\n".join(s.html() for s in escenas)

    lineas = []
    for i, s in enumerate(escenas):
        lineas.append(f"      /* --- escena {i+1} · {s.inicio:.2f} -> {s.fin:.2f} --- */")
        lineas += [f"      {x}" for x in s.entradas()]
        if i < len(escenas) - 1:
            T = round(s.fin - TRANS, 2)
            nombre = TRANSICIONES[i % len(TRANSICIONES)]
            lineas.append(f"      /* transicion {nombre} */")
            lineas += [f"      {x}" for x in transicion(nombre, s.id, escenas[i+1].id, T)]
    lineas.append(f'      tl.to("#tapa", {{ opacity: 1, duration: 0.6, ease: "power2.in" }}, {total-0.7:.2f});')

    html = f'''<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={ANCHO}, height={ALTO}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{ANCHO}" data-height="{ALTO}">
{cuerpo}
      <div id="tapa"></div>
      <audio id="voz" src="assets/audio/voz.wav" data-start="0" data-duration="{dur_voz}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      var tl = gsap.timeline({{ paused: true }});

{chr(10).join(lineas)}

      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    (destino / "index.html").write_text(html, encoding="utf-8")
    (destino / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components",
                  "assets": "assets"}}, indent=2) + "\n", encoding="utf-8")
    (destino / "meta.json").write_text(json.dumps({
        "id": plan["slug"], "name": plan["titulo"]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    (destino / "package.json").write_text(json.dumps({
        "name": plan["slug"], "private": True, "type": "module",
        "scripts": {"dev": "npx --yes hyperframes@0.8.34 preview",
                    "check": "npx --yes hyperframes@0.8.34 check",
                    "render": "npx --yes hyperframes@0.8.34 render"}}, indent=2) + "\n",
        encoding="utf-8")
    shutil.copy(base / plan["audio"], destino / "assets" / "audio" / "voz.wav")
    origen_img = plan.get("imagenes")
    if origen_img and (base / origen_img).is_dir():
        destino_img = destino / "assets" / "img"
        destino_img.mkdir(parents=True, exist_ok=True)
        for f in (base / origen_img).glob("*.png"):
            shutil.copy(f, destino_img / f.name)
    return total, len(escenas)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    ruta_plan = Path(sys.argv[1])
    plan = json.loads(ruta_plan.read_text(encoding="utf-8"))
    hoja = plan.get("estilo", "estilo.css")
    css = (Path(__file__).parent.parent / "plantilla" / hoja).read_text(encoding="utf-8")
    css = "\n".join("      " + l if l.strip() else l for l in css.splitlines())
    total, n = generar(plan, sys.argv[2], css, base=ruta_plan.parent)
    print(f"{plan['slug']}: {n} escenas · {total}s → {sys.argv[2]}")
