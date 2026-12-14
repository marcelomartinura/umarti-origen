#!/usr/bin/env python3
"""SEO del sitio: Google Tag Manager, canonical, sitemap.xml y robots.txt.

Se corre al final de la construcción (lo llama versionar_assets.py, que ya está en el workflow
"Actualizar sitio desde el Panel"), así que el sitemap y la etiqueta se mantienen solos.

Uso:
  python3 _fuente/seo_sitio.py            # inserta/actualiza GTM y canonical, y regenera sitemap.xml y robots.txt
  python3 _fuente/seo_sitio.py --revisar  # además lista páginas sin <title>, meta description o canonical

Medición: Google Tag Manager. El ID del contenedor está en un único lugar, GTM_ID (más abajo). El
fragmento oficial va en dos partes: el <script> lo más arriba posible del <head> (entre
<!-- GTM inicio --> y <!-- GTM fin -->) y el <noscript><iframe> justo después de <body> (entre
<!-- GTM noscript inicio --> y <!-- GTM noscript fin -->). Correr el script varias veces no lo duplica.
Google Analytics 4 se configura DENTRO del contenedor de GTM (etiqueta "Google tag" con el ID G-...),
no en el sitio. GA4_ID queda vacío para no medir doble; solo si se completa, se agrega además la
etiqueta gtag.js directa (entre <!-- GA4 inicio --> y <!-- GA4 fin -->). Si queda vacío, el script
borra la etiqueta gtag.js que hubiera en las páginas.

Canonical: cada página lleva <link rel="canonical" href="https://umartiorigen.com/<ruta>/">, salvo las
que ya traen uno propio (las redirecciones). Idempotente.

Sitemap: incluye las páginas públicas (sin noindex y fuera de las rutas privadas). La fecha
<lastmod> de cada URL cambia solo cuando cambia el contenido de la página; el registro de huellas
está en _fuente/sitemap_estado.json (no editar a mano).
"""
import datetime, glob, hashlib, json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from comun import RAIZ, SITIO  # noqa: E402

# ---------- Medición ----------
GTM_ID = "GTM-KZPJ7H9N"   # contenedor de Google Tag Manager
GA4_ID = ""               # vacío: GA4 se configura dentro de GTM (no poner aquí, para no medir doble)

# Rutas privadas o de usuario: fuera del sitemap y bloqueadas en robots.txt.
PRIVADAS = ["carrito/", "mi-cuenta/", "mi-tienda/", "mi-empresa/", "favoritos/", "panel/"]
# Páginas sin etiquetas de medición (el Panel de administración, para no medir visitas internas).
SIN_GA4 = ["panel/"]

ESTADO = os.path.join(AQUI, "sitemap_estado.json")
INI, FIN = "<!-- GA4 inicio -->", "<!-- GA4 fin -->"
GTM_INI, GTM_FIN = "<!-- GTM inicio -->", "<!-- GTM fin -->"
NS_INI, NS_FIN = "<!-- GTM noscript inicio -->", "<!-- GTM noscript fin -->"


def _bloque_re(a, b):
    return re.compile(r"\n?[ \t]*" + re.escape(a) + r".*?" + re.escape(b), re.S)


BLOQUE_RE = _bloque_re(INI, FIN)
GTM_RE = _bloque_re(GTM_INI, GTM_FIN)
NS_RE = _bloque_re(NS_INI, NS_FIN)


def sin_medicion(txt):
    return NS_RE.sub("", GTM_RE.sub("", BLOQUE_RE.sub("", txt)))


def paginas():
    """Rutas relativas (con / final) de todas las páginas index.html del sitio."""
    out = []
    for f in glob.glob(os.path.join(RAIZ, "**", "index.html"), recursive=True):
        rel = os.path.relpath(f, RAIZ).replace(os.sep, "/")
        if rel.startswith(("_fuente/", ".git/", ".github/")):
            continue
        out.append((rel[: -len("index.html")], f))
    return sorted(out)


def es_privada(ruta):
    return any(ruta.startswith(p) for p in PRIVADAS)


def bloque_ga4():
    return (f'\n  {INI}\n'
            f'  <script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>\n'
            f'  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}'
            f"gtag('js',new Date());gtag('config','{GA4_ID}');</script>\n"
            f'  {FIN}')


def bloque_gtm():
    return (f"\n  {GTM_INI}\n"
            "  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':\n"
            "  new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],\n"
            "  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
            "  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
            f"  }})(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
            f"  {GTM_FIN}")


def bloque_noscript():
    return (f"\n  {NS_INI}\n"
            f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}"\n'
            '  height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n'
            f"  {NS_FIN}")


def poner_medicion(ruta, txt):
    """Quita las etiquetas anteriores y vuelve a poner GTM (y GA4 directo solo si GA4_ID tiene valor). Idempotente."""
    sin = sin_medicion(txt)
    if any(ruta.startswith(p) for p in SIN_GA4) or "location.replace(" in sin:  # panel y redirecciones: sin medición
        return sin
    cabeza = (bloque_gtm() if GTM_ID else "") + (bloque_ga4() if GA4_ID else "")
    if cabeza:
        # Lo más arriba posible del <head>, como recomienda Google (después de charset y viewport).
        m = (re.search(r'<meta name="viewport"[^>]*>', sin) or re.search(r"<meta charset[^>]*>", sin)
             or re.search(r"<head[^>]*>", sin))
        if m:
            sin = sin[: m.end()] + cabeza + sin[m.end():]
    if GTM_ID:
        m = re.search(r"<body[^>]*>", sin)
        if m:
            sin = sin[: m.end()] + bloque_noscript() + sin[m.end():]
    return sin


CANON_RE = re.compile(r'\n?[ \t]*<link rel="canonical" href="' + re.escape(SITIO) + r'/[^"]*">')


def poner_canonical(ruta, txt):
    """Agrega (o actualiza) <link rel="canonical"> con la URL absoluta de la página.
    No toca las páginas que ya traen su propio canonical (por ejemplo, las redirecciones)."""
    sin = CANON_RE.sub("", txt)
    if 'rel="canonical"' in sin:
        return sin
    linea = f'\n  <link rel="canonical" href="{SITIO}/{ruta}">'
    m = re.search(r'<meta name="description"[^>]*>', sin) or re.search(r"</title>", sin)
    return sin[: m.end()] + linea + sin[m.end():] if m else sin


def huella(txt):
    """Huella del contenido, sin lo que cambia sin que cambie la página (versiones de assets y GA4)."""
    t = sin_medicion(txt)
    t = re.sub(r"\?v=[0-9a-f]+", "", t)
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def fecha_git(f):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=RAIZ,
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return out or None
    except Exception:
        return None


def indexable(txt):
    m = re.search(r'<meta name="robots" content="([^"]*)"', txt)
    if m and "noindex" in m.group(1):
        return False
    return "location.replace(" not in txt  # páginas que solo redirigen


def main():
    hoy = datetime.date.today().isoformat()
    try:
        estado = json.load(open(ESTADO, encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        estado = {}
    nuevo_estado, urls, faltan = {}, [], {"title": [], "description": [], "canonical": []}

    for ruta, f in paginas():
        txt = open(f, encoding="utf-8").read()
        nuevo = poner_canonical(ruta, poner_medicion(ruta, txt))
        if nuevo != txt:
            open(f, "w", encoding="utf-8").write(nuevo)
        if not re.search(r"<title>[^<]+</title>", nuevo):
            faltan["title"].append(ruta)
        if not re.search(r'<meta name="description" content="[^"]+"', nuevo):
            faltan["description"].append(ruta)
        if not re.search(r'<link rel="canonical" href="[^"]+"', nuevo):
            faltan["canonical"].append(ruta)
        if es_privada(ruta) or not indexable(nuevo):
            continue
        h = huella(nuevo)
        previo = estado.get(ruta)
        if previo and previo["huella"] == h:
            fecha = previo["fecha"]
        elif previo:
            fecha = hoy
        else:
            fecha = fecha_git(f) or hoy
        nuevo_estado[ruta] = {"huella": h, "fecha": fecha}
        urls.append((f"{SITIO}/{ruta}", fecha))

    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, fecha in urls:
        xml.append(f"  <url><loc>{loc}</loc><lastmod>{fecha}</lastmod></url>")
    xml.append("</urlset>\n")
    open(os.path.join(RAIZ, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(xml))

    robots = ["User-agent: *", "Allow: /"] + [f"Disallow: /{p}" for p in PRIVADAS] + ["", f"Sitemap: {SITIO}/sitemap.xml", ""]
    open(os.path.join(RAIZ, "robots.txt"), "w", encoding="utf-8").write("\n".join(robots))

    if nuevo_estado != estado:
        with open(ESTADO, "w", encoding="utf-8") as fh:
            json.dump(nuevo_estado, fh, ensure_ascii=False, indent=1, sort_keys=True)
            fh.write("\n")

    print(f"ok: GTM ({GTM_ID}){f', GA4 ({GA4_ID})' if GA4_ID else ''}, canonical, sitemap.xml ({len(urls)} URLs) y robots.txt")
    if "--revisar" in sys.argv:
        for k, lista in faltan.items():
            print(f"\nSin {k}: {len(lista)}")
            for r in lista:
                print("  /" + r)


if __name__ == "__main__":
    main()
