#!/usr/bin/env python3
"""Genera la Tienda, International Shop, las páginas de tema, envíos y favoritos a partir de _fuente/tienda/catalogo.json

Uso:  python3 _fuente/construir_tienda.py
El catálogo sale de las pestañas Catálogo, Temas y Envíos de la hoja 'Plan Ecommerce' (ver tienda/importar_hoja.py).
Genera, por país de origen (hoy solo Argentina):
  argentina/                     portada del país
  argentina/tienda/              tienda local, y argentina/tienda/<producto>/
  argentina/envios/              envíos dentro del país
y además, para todos los países: <tema>/ (por ejemplo mate/), international-shop/, international-shop/envios/, envios/ (índice) y favoritos/.
Los productos con "Hub de Oportunidades: Sí" también aparecen en Productos de exportación (lo hace construir.py).
"""
from urllib.parse import quote
import glob, html, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comun  # noqa: E402
from comun import escribir, slug, SITIO  # noqa: E402

# Venta propia (carrito y pago). El interruptor es comun.VENTA_PROPIA_ACTIVA, porque también oculta el
# carrito del encabezado en todo el sitio. Con False, los productos propios muestran solo su enlace de
# afiliado (si tienen url_afiliado) o "Próximamente", sin carrito, sin "Comprar ahora" y sin precio de venta.
VENTA_PROPIA_ACTIVA = comun.VENTA_PROPIA_ACTIVA

esc = html.escape
CATALOGO = os.path.join(AQUI, "tienda", "catalogo.json")

SECTOR_HUB = {"Café, Té y Mate": "Alimentos y bebidas", "Bebidas": "Alimentos y bebidas", "Alimentos": "Alimentos y bebidas"}  # el resto: Manufacturas
MONEDA_PAIS = {"Argentina": "ars", "México": "mxn"}
# Mercados locales abiertos: país -> (campo que lo activa, campo de precio, moneda).
# México todavía no tiene tienda local: sus compradores usan International Shop.
# Cuando abra, se agrega ("México": ("tienda_mx", "precio_mxn", "mxn")) y listo.
TIENDAS_LOCALES = {"Argentina": ("tienda_ar", "precio_ars", "ars")}


def en_tienda_local(p):
    return any(p.get(flag) for flag, _, _ in TIENDAS_LOCALES.values())


def cargar():
    d = json.load(open(CATALOGO, encoding="utf-8"))
    AFILIADOS[:] = d.get("afiliados", [])
    return d["productos"], d["temas"]


# Productos de tiendas externas (Amazon, Mercado Libre, AliExpress) cargados en el módulo Afiliados del Panel.
# Se muestran mezclados con los productos de la Tienda, con una tarjeta más chica y discreta.
AFILIADOS = []
TIENDA_EXT = {"amazon-mx": ("Amazon", "amz"), "ml-ar": ("Mercado Libre", "ml"), "ml-mx": ("Mercado Libre", "ml"), "aliexpress": ("AliExpress", "ali")}


def card_af(a, d, modo="local"):
    tienda, cls = TIENDA_EXT.get(a.get("plataforma_afiliado"), ("la tienda", "x"))
    orden = ("usd", "mxn", "ars") if modo == "intl" else ("ars", "usd", "mxn")
    pr = mon = ""
    pn = None
    if a.get("plataforma_afiliado") != "amazon-mx":
        for m in orden:
            if a.get(f"precio_{m}") is not None:
                pr, mon = precio(a[f"precio_{m}"], m), m.upper()
                if m == ("usd" if modo == "intl" else "ars"):
                    pn = a[f"precio_{m}"]
                break
    foto = a["fotos"][0] if a.get("fotos") else ""
    img = (f'<img src="{esc(foto)}" alt="" loading="lazy" referrerpolicy="no-referrer">' if foto
           else f'<span class="af-ph">{esc(a["nombre"][:1])}</span>')
    precio_html = f'<span class="af-price">{pr}<small>{mon}</small></span>' if pr else '<span class="af-price ver">Ver precio</span>'
    return f'''        <article class="prod-card af-card af-{cls}" data-cat="{esc(a.get('categoria') or '')}" data-sub="{esc(a.get('subcategoria') or '')}" data-origen="" data-precio="{'' if pn is None else pn}" data-nombre="{esc(a['nombre'])}" data-n="0">
          <a class="af-link" href="{esc(a['url_afiliado'])}" target="_blank" rel="sponsored nofollow noopener">
            <span class="af-media">{img}</span>
            <span class="af-info"><span class="kick">{esc(a.get('subcategoria') or a.get('categoria') or '')}</span><h3>{esc(a['nombre'])}</h3>{precio_html}
            <span class="af-btn">Ver en {tienda} <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg></span></span>
          </a>
        </article>'''


def mezclar(propias, externas, cada=None):
    """Primero todos los productos publicados de la Tienda; después, separados, los de tiendas externas."""
    if not externas:
        return propias
    sep = '        <div class="af-sep" role="presentation"><span>También te puede interesar</span></div>' if propias else ""
    return propias + ([sep] if sep else []) + externas


def cargar_envios():
    return json.load(open(CATALOGO, encoding="utf-8")).get("envios", [])


PAIS_SLUG = {"Argentina": "argentina", "México": "mexico"}


def p_pais(pais="Argentina"): return PAIS_SLUG.get(pais, "argentina") + "/"
def p_tienda(pais="Argentina"): return p_pais(pais) + "tienda/"     # portada de la tienda del país (la "puerta")
def p_portada(pais="Argentina"): return p_tienda(pais)
def p_catalogo(pais="Argentina"): return p_tienda(pais) + "productos/"   # listado con todos los productos
def p_prod(p): return f"{p_tienda(p['pais'])}{p['slug']}/"
def p_cat(cat, pais="Argentina", sub=None):
    """Página propia de cada categoría; con sub, abre filtrada en esa subcategoría."""
    return f"{p_tienda(pais)}{slug(cat)}/" + (f"?sub={quote(sub)}" if sub else "")
def p_tema(t): return f"{t['clave']}/"   # los temas son contenido global
def p_envio(slug_zona):
    """Envíos internacionales viven en International Shop; los locales, en la carpeta del país."""
    return "international-shop/envios/" if slug_zona == "internacional" else f"{slug_zona}/envios/"


def productos_para_hub():
    """Productos del Catálogo marcados para el Hub, con el formato de Productos de exportación."""
    productos, _ = cargar()
    out = []
    for p in productos:
        if not p["hub"]:
            continue
        out.append(dict(cod=p["codigo"], nombre=p["nombre"], hs=p["hs"], sector=SECTOR_HUB.get(p["categoria"], "Manufacturas"), categoria=p["categoria"],
                        pais=p["pais"], region=p["region"] or p["pais"], destinos=", ".join(p["paises_envio"]) or "A convenir",
                        vol=p["volumen"] or "A convenir", vence=p["vigencia_hub"] or "2027-12-31",
                        claves=" ".join(p["temas"] + [p["subcategoria"], p["descripcion"]]), tienda_url=p_prod(p)))
    return out


def rel(depth, path=""):
    return ("../" * depth) + path if depth or path else "./"


# ---------- precios y envíos ----------
def precio(v, moneda):
    if v is None:
        return ""
    if float(v).is_integer():
        n = f"{v:,.0f}".replace(",", ".")
    else:
        n = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return {"ars": f"$ {n}", "mxn": f"$ {n}", "usd": f"US$ {n}"}[moneda]


def moneda_campo(p, campo, m):
    """El precio del Mercado local de Argentina (precio_ars) puede estar cargado en dólares."""
    return "usd" if campo == "precio_ars" and p.get("moneda_local") == "USD" else m


def precio_principal(p):
    """Precio en la moneda del país de origen; si no hay, el de International Shop."""
    m = MONEDA_PAIS.get(p["pais"])
    if m and p.get(f"precio_{m}") is not None and p.get(f"tienda_{m[:2]}"):
        mm = moneda_campo(p, f"precio_{m}", m)
        return precio(p[f"precio_{m}"], mm), mm.upper()
    for flag, campo, m in TIENDAS_LOCALES.values():
        if p.get(flag) and p.get(campo) is not None:
            mm = moneda_campo(p, campo, m)
            return precio(p[campo], mm), mm.upper()
    return precio(p["precio_usd"], "usd"), "USD"


def zonas(p):
    """Zonas con envío disponible, empezando por el país de origen."""
    z = []
    nacionales = [(pais, flag, campo, mon) for pais, (flag, campo, mon) in TIENDAS_LOCALES.items()]
    nacionales.sort(key=lambda x: x[0] != p["pais"])
    for nombre, flag, campo, mon in nacionales:
        if p.get(flag):
            mm = moneda_campo(p, campo, mon)
            z.append(dict(nombre=nombre, slug=slug(nombre), precio=precio(p.get(campo), mm), moneda=mm.upper(), detalle=""))
    if p.get("international"):
        z.append(dict(nombre="Internacional", slug="internacional", precio=precio(p.get("precio_usd"), "usd"), moneda="USD",
                      detalle=("A todo el mundo" if "Todos los países" in p["paises_envio"] else "A " + ", ".join(p["paises_envio"])) if p["paises_envio"] else ""))
    return z


# ---------- fotos y carrusel ----------
ICON_CART = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2l2.4 11.2a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.5L21 8H6.2"/><circle cx="10" cy="20.5" r="1.2"/><circle cx="17" cy="20.5" r="1.2"/></svg>'
ICON_TRUCK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h11v10H3zM14 9h4l3 3v4h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/></svg>'
ICON_HEART = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>'
ICON_CAM = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>'


def slides(p, cb, cv):
    if p.get("fotos"):
        return [f'<img src="{esc(u)}" alt="{esc(p["nombre"])}, foto {i + 1}" loading="lazy">' for i, u in enumerate(p["fotos"])]
    c1, c2 = cb.COLORES.get(p["categoria"], cb.COLORES["Alimentos"])
    out = [f'<div class="cover" data-glyph="{esc(p["nombre"][0])}" style="--c1:{c1};--c2:{c2}"><span>{esc(p["subcategoria"])}</span></div>']
    dest = next((x for x in cv.DESTINOS if x["slug"] == p.get("destino")), None)
    if dest:
        out.append(cv.vcover(dest["colores"], dest["paisaje"], f"Origen: {p['region']}", p["pais"]))
    out.append(f'<div class="slide-soon">{ICON_CAM}<span>Pronto, las fotos reales de este producto</span></div>')
    return out


def carousel(p, cb, cv, href=None, grande=False):
    s = slides(p, cb, cv)
    def envolver(x):
        return f'<a href="{href}" tabindex="-1">{x}</a>' if href else x
    items = "".join(f'<div class="car-slide">{envolver(x)}</div>' for x in s)
    dots = "".join(f'<span class="car-dot{" on" if i == 0 else ""}"></span>' for i in range(len(s))) if len(s) > 1 else ""
    flechas = ('<button class="car-btn prev" type="button" aria-label="Foto anterior">‹</button>'
               '<button class="car-btn next" type="button" aria-label="Foto siguiente">›</button>') if len(s) > 1 else ""
    contador = f'<span class="car-count">1/{len(s)}</span>' if grande and len(s) > 1 else ""
    thumbs = ""
    if grande and len(s) > 1:
        thumbs = '<div class="car-thumbs">' + "".join(
            f'<button type="button" class="car-thumb{" on" if i == 0 else ""}" aria-label="Ver foto {i + 1}">{x}</button>' for i, x in enumerate(s)) + "</div>"
    main = (f'<div class="carousel{" big" if grande else ""}" data-carousel tabindex="0" aria-label="Fotos de {esc(p["nombre"])}">'
            f'<div class="car-track">{items}</div>{flechas}<div class="car-dots">{dots}</div>{contador}</div>')
    return (main, thumbs) if grande else main


def fav(p):
    return f'<button class="fav" type="button" data-fav="{esc(p["codigo"])}" aria-pressed="false" aria-label="Guardar en favoritos">{ICON_HEART}</button>'


def precio_num(p, modo="local"):
    """Valor numérico del precio que muestra la tarjeta (para filtrar y ordenar)."""
    if modo == "intl":
        return p.get("precio_usd")
    m = MONEDA_PAIS.get(p["pais"])
    if m and p.get(f"precio_{m}") is not None and p.get(f"tienda_{m[:2]}"):
        return p[f"precio_{m}"]
    for flag, campo, m in TIENDAS_LOCALES.values():
        if p.get(flag) and p.get(campo) is not None:
            return p[campo]
    return p.get("precio_usd")


def herramientas_listado(moneda="$"):
    """Filtro por precio y ordenamiento del listado (los maneja tienda.js)."""
    return f'''      <div class="shop-tools2">
        <form class="pf" id="pf" aria-label="Filtrar por precio">
          <span class="pf-lbl">Precio</span>
          <label><span class="sr">Desde</span><input type="number" inputmode="numeric" min="0" id="pf-min" placeholder="Desde"></label>
          <span class="pf-sep">–</span>
          <label><span class="sr">Hasta</span><input type="number" inputmode="numeric" min="0" id="pf-max" placeholder="Hasta"></label>
          <button type="submit" class="pf-go" aria-label="Aplicar filtro de precio"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg></button>
          <button type="button" class="pf-clear" id="pf-clear" hidden>Limpiar</button>
        </form>
        <label class="ord"><span>Ordenar por</span>
          <select id="shop-orden">
            <option value="destacado">Destacados</option>
            <option value="precio-asc">Precio: menor a mayor</option>
            <option value="precio-desc">Precio: mayor a menor</option>
            <option value="az">A - Z</option>
            <option value="za">Z - A</option>
            <option value="nuevo">Más nuevos</option>
            <option value="viejo">Más antiguos</option>
          </select>
        </label>
      </div>'''


def card(p, depth, cb, cv, modo="local"):
    href = rel(depth, p_prod(p))
    ej = '<span class="badge-ej">Ejemplo</span>' if p["estado"] == "Ejemplo" else ""
    if modo == "intl":
        pr, mon = precio(p["precio_usd"], "usd"), "USD"
    else:
        pr, mon = precio_principal(p)
    zs = " · ".join(z["nombre"] for z in zonas(p))
    if not VENTA_PROPIA_ACTIVA:
        precio_html = (f'<span class="price">Ver en {TIENDA_EXT.get(p.get("plataforma_afiliado"), ("la tienda", ""))[0]}</span>'
                       if p.get("url_afiliado") else '<span class="price">Próximamente</span>')
    else:
        precio_html = f'<span class="price">{pr}<small>{mon}</small></span>'
    linea = "" if not VENTA_PROPIA_ACTIVA else (f'<span class="envio origen">{ICON["pin"]}<span>Origen: <b>{esc(p["pais"])}</b> · Envío internacional</span></span>' if modo == "intl"
             else f'<span class="envio">{ICON_TRUCK}<span>Envío disponible <b>{esc(zs)}</b></span></span>')
    pn = precio_num(p, modo)
    num = "".join(ch for ch in p["codigo"] if ch.isdigit()) or "0"
    return f'''        <article class="prod-card" data-cat="{esc(p['categoria'])}" data-sub="{esc(p['subcategoria'])}" data-origen="{esc(p['pais'])}" data-precio="{'' if pn is None else pn}" data-nombre="{esc(p['nombre'])}" data-n="{int(num)}">
          <div class="prod-media">{ej}{fav(p)}{carousel(p, cb, cv, href)}</div>
          <a class="info" href="{href}">
            <span class="kick">{esc(p['subcategoria'])}</span>
            <h3>{esc(p['nombre'])}</h3>
            {precio_html}
            {linea}
          </a>
        </article>'''


def page(depth, title, desc, main, css, jsonld=None, noindex=False, extra="", en=False):
    pre = rel(depth)
    links = "".join(f'\n  <link rel="stylesheet" href="{pre}assets/css/{c}.css">' for c in ["umarti"] + css)
    ld = f'\n  <script type="application/ld+json">\n{json.dumps(jsonld, ensure_ascii=False, indent=2)}\n  </script>' if jsonld else ""
    robots = '\n  <!-- Contenido de ejemplo o en preparación: se indexa cuando pase a Publicado -->\n  <meta name="robots" content="noindex">' if noindex else ""
    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">{robots}
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
{comun.FUENTES}{links}{ld}
</head>
<body{' data-en' if en else ''}>

{comun.header(pre)}

  <main>
{main}
  </main>

{comun.footer(pre, tienda=True)}
{extra}
  <div class="toast" id="toast" role="status"></div>
  <script src="{pre}assets/js/header.js"></script>
  <script src="{pre}assets/data/tienda-indice.js"></script>
  <script src="{pre}assets/js/tienda.js"></script>
  <script src="{pre}assets/js/idioma.js"></script>
</body>
</html>
'''


def crumbs(depth, items):
    import construir_blog
    return construir_blog.crumbs(depth, items)


ICON = {
    "pin": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/></svg>',
    "hub": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h14l-4-4M20 16H6l4 4"/></svg>',
    "tema": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2zM8 7h6"/></svg>',
    "box": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/></svg>',
    "msg": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16v11H8l-4 4z"/></svg>',
}

DIALOGOS = '''  <dialog id="dlg-cant" aria-labelledby="cant-title">
    <div class="dlg-head"><div><h2 id="cant-title">Consultar precio mayorista</h2><p id="cant-sub"></p></div><button class="dlg-close" type="button" data-close aria-label="Cerrar">×</button></div>
    <div class="dlg-body">
      <form id="cant-form" data-ok="cant-ok">
        <div class="form-grid">
          <div class="field"><label for="c-cant">Cantidad <span class="req">*</span></label><input id="c-cant" type="number" min="2" required placeholder="Ej.: 50"></div>
          <div class="field"><label for="c-dest">País de entrega <span class="req">*</span></label><input id="c-dest" required placeholder="Ej.: México"></div>
          <div class="field"><label for="c-nom">Nombre <span class="req">*</span></label><input id="c-nom" required autocomplete="name"></div>
          <div class="field"><label for="c-emp">Empresa</label><input id="c-emp" autocomplete="organization"></div>
          <div class="field full"><label for="c-mail">Correo <span class="req">*</span></label><input id="c-mail" type="email" required autocomplete="email"></div>
          <div class="field full"><label for="c-msg">Comentarios</label><textarea id="c-msg" placeholder="Fechas, personalización o lo que necesites."></textarea></div>
        </div>
        <div class="form-foot"><small>Te respondemos por correo con el precio mayorista para esa cantidad.</small><button class="btn-buy small" type="submit">Enviar consulta</button></div>
      </form>
      <div class="dlg-ok" id="cant-ok" hidden><h3>¡Consulta enviada!</h3><p>En la versión final te llega la cotización por correo. En este prototipo no se envía nada.</p><button class="btn-line-dark" type="button" data-close>Volver al producto</button></div>
    </div>
  </dialog>
  <dialog id="dlg-conv" aria-labelledby="conv-title">
    <div class="dlg-head"><div><h2 id="conv-title">Consultar al vendedor</h2><p id="conv-sub"></p></div><button class="dlg-close" type="button" data-close aria-label="Cerrar">×</button></div>
    <div class="dlg-body">
      <form id="conv-form" data-ok="conv-ok">
        <div class="form-grid">
          <div class="field"><label for="v-nom">Nombre <span class="req">*</span></label><input id="v-nom" required autocomplete="name"></div>
          <div class="field"><label for="v-mail">Correo <span class="req">*</span></label><input id="v-mail" type="email" required autocomplete="email"></div>
          <div class="field full"><label for="v-msg">Tu mensaje <span class="req">*</span></label><textarea id="v-msg" required placeholder="Preguntá lo que quieras sobre el producto."></textarea></div>
        </div>
        <div class="form-foot"><small>No hace falta estar conectado: el vendedor te responde por correo.</small><button class="btn-buy small" type="submit">Enviar mensaje</button></div>
      </form>
      <div class="dlg-ok" id="conv-ok" hidden><h3>¡Mensaje enviado!</h3><p>En la versión final, el vendedor recibe tu mensaje y te responde por correo. En este prototipo no se envía nada.</p><button class="btn-line-dark" type="button" data-close>Volver al producto</button></div>
    </div>
  </dialog>'''


# ---------- páginas ----------
def listado(productos, cb, cv):
    d = 3
    locales = [p for p in productos if en_tienda_local(p)]
    cats = []
    for p in locales:
        for v in (p["categoria"], p["subcategoria"]):
            if v not in cats:
                cats.append(v)
    chips = '<div class="chip-row" role="group" aria-label="Filtrar"><button type="button" data-filtro="" aria-pressed="true">Todo</button>' + "".join(
        f'<button type="button" data-filtro="{esc(c)}" aria-pressed="false">{esc(c)}</button>' for c in cats) + "</div>"
    main = f'''    <div class="wrap">
{crumbs(d, [("Tienda Argentina", p_portada()), ("Todos los productos", None)])}
      <div class="pres-banner tienda-banner" style="--pb-bg:#efe2cf">
        <img src="{rel(d, 'assets/img/banners/tienda-puerta.svg')}" alt="">
        <div class="pb-txt">
          <span class="eyebrow" style="color:var(--terra)">Tienda Argentina · Pasá, está abierto</span>
          <h1>Productos con origen</h1>
          <p>Productos seleccionados de Argentina, con envío a todo el país. Si comprás desde el exterior, los encontrás en <a href="{rel(d, 'international-shop/')}">International Shop</a>.</p>
        </div>
      </div>
      <div class="shop-tools">{chips}<span class="v-count" id="shop-count"></span></div>
{herramientas_listado()}
      <div class="prod-grid" id="shop-grid">
{chr(10).join(mezclar([card(p, d, cb, cv) for p in locales], [card_af(a, d) for a in AFILIADOS if a["tienda_ar"]]))}
        <p class="shop-empty" id="shop-empty">Todavía no hay productos en esta categoría.</p>
      </div>
      <p class="shop-note">¿Comprás desde otro país? Mirá <a href="{rel(d, 'international-shop/')}">International Shop</a>. · <a href="{rel(d, p_envio('argentina'))}">Condiciones de envío</a></p>
      <div style="height:88px"></div>
    </div>'''
    main = barra_tienda(d, "tienda") + main
    return page(d, "Tienda Argentina | Umarti Origen: mates, yerba y productos con origen",
                "Mates, bombillas, yerba y productos seleccionados de Argentina, con envío en Argentina y al exterior, incluido México.", main, ["blog", "viajes", "tienda"])


ILUSTRACION_INTL = '''<svg viewBox="0 0 440 330" role="img" aria-label="Paquetes que viajan entre países, sobre el globo">
  <defs>
    <radialGradient id="is-mar" cx="40%" cy="35%" r="75%"><stop offset="0" stop-color="#eef6fc"/><stop offset="1" stop-color="#c9e0f2"/></radialGradient>
    <clipPath id="is-globo"><circle cx="205" cy="185" r="118"/></clipPath>
  </defs>
  <circle cx="205" cy="180" r="140" fill="#74acdf" opacity=".10"/>
  <circle cx="205" cy="185" r="118" fill="url(#is-mar)" stroke="#2f6f8f" stroke-width="2.5"/>
  <g clip-path="url(#is-globo)" fill="#e7dcc6" stroke="#b9a98d" stroke-width="1.2">
    <path d="M150 150c14-8 34-6 42 6 8 12 4 26 10 38 6 14 2 30-6 44-6 10-8 24-14 34-4 8-12 6-12-2 0-14-6-26-12-38-8-16-20-26-20-44 0-16 2-30 12-38z"/>
    <path d="M118 78c18-10 46-14 66-6 14 6 10 20-2 24-14 4-22 14-36 14-14 0-26-8-34-16-6-6-4-12 6-16z"/>
    <path d="M250 96c16-10 40-8 58 4 16 10 26 28 18 40-8 12-26 8-38 16-12 8-10 26-24 30-14 4-24-10-26-24-2-12 4-22 0-34-4-14 0-24 12-32z"/>
  </g>
  <g clip-path="url(#is-globo)" fill="none" stroke="#2f6f8f" stroke-width="1.2" opacity=".35">
    <ellipse cx="205" cy="185" rx="48" ry="118"/><ellipse cx="205" cy="185" rx="92" ry="118"/>
    <path d="M87 145h236M87 185h236M87 225h236"/>
  </g>
  <path d="M182 262c-96-40-74-196 70-214 54-7 98 10 126 30" fill="none" stroke="#b4532a" stroke-width="2.5" stroke-dasharray="7 8" stroke-linecap="round"/>
  <g transform="translate(250 48) rotate(8)">
    <path d="M-14 0h22l10-9h6l-5 9h9l4-4h4l-3 6 3 6h-4l-4-4h-9l5 9h-6L8 4h-22z" fill="#1f1a14"/>
  </g>
  <g transform="translate(182 262)">
    <path d="M0 0c-9-11-15-19-15-27a15 15 0 0 1 30 0c0 8-6 16-15 27z" fill="#b4532a"/><circle cx="0" cy="-27" r="5.5" fill="#fff"/>
  </g>
  <g transform="translate(286 128)">
    <path d="M0 0c-7-9-12-15-12-21a12 12 0 0 1 24 0c0 6-5 12-12 21z" fill="#2f6f8f"/><circle cx="0" cy="-21" r="4.5" fill="#fff"/>
  </g>
  <path d="M286 128c30 18 44 40 40 70" fill="none" stroke="#2f6f8f" stroke-width="2.2" stroke-dasharray="6 7" stroke-linecap="round" opacity=".8"/>
  <g transform="translate(366 58)">
    <path d="M0 14 26 0l26 14v30L26 58 0 44z" fill="#c9965d"/>
    <path d="M0 14l26 14 26-14M26 28v30" fill="none" stroke="#8c6236" stroke-width="1.5"/>
    <path d="M13 7l26 14v10" fill="none" stroke="#f3e2c3" stroke-width="5"/>
  </g>
</svg>'''


def international(productos, cb, cv):
    d = 1
    intl = [p for p in productos if p["international"]]
    paises = sorted({c for p in intl for c in p["paises_envio"]}, key=slug)
    if "Todos los países" in paises: paises = ["todo el mundo"]
    origenes = "".join(f'<button type="button" data-filtro="{esc(o)}" aria-pressed="false">{BANDERA_MINI.get(o, "")}{esc(o)}</button>'
                       for o in sorted({p["pais"] for p in intl}, key=slug))
    main = f'''    <div class="wrap">
{crumbs(d, [("International Shop", None)])}
      <section class="is-hero">
        <div class="is-txt">
          <span class="eyebrow" style="color:var(--intl)">International Shop</span>
          <h1>International Shop</h1>
          <p>Productos con origen de distintos países, con envío internacional. Precios en dólares; el costo del envío y los impuestos de importación dependen del país de destino.</p>
          <a class="text-link" href="{rel(d, p_envio('internacional'))}">Ver las condiciones de envío internacional</a>
        </div>
        <div class="is-art">{ILUSTRACION_INTL}</div>
      </section>
      <ol class="is-pasos" aria-label="Cómo funciona">
        <li><span>1</span><div><b>Elegís desde tu país</b><small>Productos con origen, elegidos uno por uno en cada país.</small></div></li>
        <li><span>2</span><div><b>Pagás en dólares</b><small>Con medios de pago internacionales.</small></div></li>
        <li><span>3</span><div><b>Te llega a tu casa</b><small>Envío internacional con seguimiento.</small></div></li>
      </ol>
      <div class="shop-tools"><div class="chip-row" role="group" aria-label="Filtrar por origen"><span class="chips-lbl">Origen</span><button type="button" data-filtro="" aria-pressed="true">Todos</button>{origenes}</div><span class="v-count" id="shop-count"></span></div>
{herramientas_listado("US$")}
      <div class="prod-grid" id="shop-grid">
{chr(10).join(mezclar([card(p, d, cb, cv, "intl") for p in intl], [card_af(a, d, "intl") for a in AFILIADOS if a["international"]]))}
        <p class="shop-empty" id="shop-empty">No hay productos en ese rango de precio.</p>
      </div>
      <p class="shop-note">¿Comprás por volumen para revender o distribuir? Mirá los <a href="{rel(d, 'productos-de-exportacion/')}">Productos de exportación</a> del Hub de Oportunidades.</p>
{comun.banner_profesionales(rel(d), "international-shop")}
      <div style="height:48px"></div>
    </div>'''
    main = barra_intl(d) + main
    return page(d, "International Shop: productos con origen y envío internacional | Umarti Origen",
                f"Productos con origen de distintos países, con envío a {', '.join(paises)}.", main, ["blog", "viajes", "tienda"], noindex=True, en=True)  # sin catálogo propio todavía: no se indexa (AdSense, 17/12/2026)


def notas_relacionadas(p_or_tema, notas, etiquetas=None):
    tags = set(etiquetas or p_or_tema.get("temas", []))
    out = []
    for n in notas:
        s = 0
        if n.get("subcategoria") and n.get("subcategoria") == p_or_tema.get("subcategoria"): s += 3
        if n.get("categoria") and n.get("categoria") == p_or_tema.get("categoria"): s += 1
        s += 2 * len(tags & set(slug(t) for t in n["tags"])) + len(tags & set(n["tags"]))
        if s:
            out.append((s, n))
    return [n for s, n in sorted(out, key=lambda x: -x[0])]


def pagina_producto(p, productos, temas, notas, cb, cv):
    d = 3
    dest = next((x for x in cv.DESTINOS if x["slug"] == p.get("destino")), None)
    pr, mon = precio_principal(p)
    galeria = carousel(p, cb, cv, grande=True)
    pn = precio_num(p)
    envio = [f'<span>{ICON_TRUCK}Envío a todo el país</span>'] if en_tienda_local(p) else []
    if p.get("international"):
        envio.append(f'<a href="{rel(d, p_envio("internacional"))}">{ICON["pin"]}También enviamos al exterior</a>')
    foto0 = p["fotos"][0] if p.get("fotos") else ""
    if pn is not None:
        carrito = (f'<div class="buy-row"><div class="qty" role="group" aria-label="Cantidad"><button type="button" data-qty="-1" aria-label="Uno menos">−</button>'
                   f'<input type="number" id="buy-cant" value="1" min="1" max="99" inputmode="numeric" aria-label="Cantidad"><button type="button" data-qty="1" aria-label="Uno más">+</button></div>'
                   f'<button class="btn-buy" type="button" id="cart-add" data-codigo="{esc(p["codigo"])}" data-nombre="{esc(p["nombre"])}" data-precio="{pn}" data-moneda="{mon}" data-foto="{esc(foto0)}">{ICON_CART}<span>Agregar al carrito</span></button></div>')
    else:
        carrito = '<div class="buy-row"><a class="btn-buy" href="#" aria-disabled="true">Precio a consultar</a></div>'
    if p.get("link_pago"):
        carrito += f'<a class="btn-buy alt" href="{esc(p["link_pago"])}" rel="noopener">Comprar ahora</a>'
    if not VENTA_PROPIA_ACTIVA:
        if p.get("url_afiliado"):
            tienda_ext = TIENDA_EXT.get(p.get("plataforma_afiliado"), ("la tienda", ""))[0]
            carrito = (f'<div class="buy-row"><a class="btn-buy" href="{esc(p["url_afiliado"])}" target="_blank" '
                       f'rel="sponsored nofollow noopener">Ver en {esc(tienda_ext)}</a></div>')
        else:
            carrito = '<div class="buy-row"><span class="btn-buy" aria-disabled="true">Próximamente</span></div>'
        envio = []
    consultas = (f'<div class="buy-2"><button class="btn-outline" type="button" data-dialog="dlg-conv">{ICON["msg"]}<span>Consultar</span></button>'
                 f'<button class="btn-outline" type="button" data-dialog="dlg-cant">{ICON["box"]}<span>Consultar precio mayorista</span></button></div>')
    seguro = f'<a class="buy-seguro" href="{rel(d, "legal/arrepentimiento/")}">{ICON_LOCK}<span><b>Comprá seguro:</b> pago protegido y 10 días para arrepentirte.</span></a>'
    if not VENTA_PROPIA_ACTIVA:
        seguro = ""
    links = []
    if dest:
        links.append(f'<a class="link-card origen" href="{rel(d, f"viajes/{dest["pais"]}/{dest["slug"]}/")}"><span class="ic">{ICON["pin"]}</span><span><strong>Origen: {esc(p["region"])}, {esc(p["pais"])}</strong><small>Conocé el lugar en la guía de viaje de {esc(dest["nombre"])}</small></span></a>')
    elif p.get("region"):
        links.append(f'<div class="link-card origen"><span class="ic">{ICON["pin"]}</span><span><strong>Origen: {esc(p["region"])}, {esc(p["pais"])}</strong><small>Producto elaborado en {esc(p["pais"])}</small></span></div>')
    for t in temas:
        if t["clave"] in p["temas"]:
            links.append(f'<a class="link-card tema" href="{rel(d, p_tema(t))}"><span class="ic">{ICON["tema"]}</span><span><strong>Todo sobre el {esc(t["nombre"].lower())}</strong><small>Guías, productos, destinos y más en un solo lugar</small></span></a>')
    if p["hub"]:
        links.append(f'<a class="link-card hub" href="{rel(d, "productos-de-exportacion/")}#{p["codigo"].lower()}"><span class="ic">{ICON["hub"]}</span><span><strong>¿Comprás para revender o exportar?</strong><small>Este producto está en Productos de exportación del Hub de Oportunidades</small></span></a>')
    rel_notas = notas_relacionadas(p, notas)[:3]
    otros = [o for o in productos if o is not p and set(o["temas"]) & set(p["temas"])][:4]
    ej = '<span class="badge-ej" style="position:static;display:inline-block;margin-bottom:6px">Producto de ejemplo</span>' if p["estado"] == "Ejemplo" else ""
    main = f'''    <div class="wrap">
{crumbs(d, [(f"Tienda {p['pais']}", p_portada(p["pais"])), (p["categoria"], p_cat(p["categoria"], p["pais"])), (p["subcategoria"], None), (p["nombre"], None)])}
      <section class="pdp">
        <div class="pdp-photo">
          <div class="prod-media">{fav(p)}{galeria[0]}</div>
          {galeria[1]}
        </div>
        <div>
          {ej}
          <p class="kick post-kicker"><b>{esc(p['categoria'])}</b> · {esc(p['subcategoria'])}</p>
          <h1>{esc(p['nombre'])}</h1>
          <p class="lead">{esc(p['descripcion'])}</p>
          <div class="buy-box" data-producto="{esc(p['nombre'])}">
            {f'<div class="buy-price">{pr or "Precio a consultar"}<small>{mon if pr else ""}</small></div>' if VENTA_PROPIA_ACTIVA else ""}
            <p class="envio-line">{"".join(envio)}</p>
            {carrito}
            {consultas}
            {seguro}
          </div>
          <div class="seller">
            <div class="seller-av">{esc(p['vendedor'][0])}</div>
            <div><small>{"Vendido por" if VENTA_PROPIA_ACTIVA else "Elaborado por"}</small><strong>{esc(p['vendedor'])}</strong></div>
          </div>
          <div class="link-cards">{"".join(links)}</div>
        </div>
      </section>
    </div>
    {"" if not rel_notas else f'''<section class="related">
      <div class="wrap">
        <h2>Aprendé a usarlo y cuidarlo</h2>
{cb.grid(rel_notas, d)}
      </div>
    </section>'''}
    {"" if not otros else f'''<section class="related">
      <div class="wrap">
        <h2>Completá tu ronda</h2>
        <div class="prod-grid">
{chr(10).join(card(o, d, cb, cv) for o in otros)}
        </div>
      </div>
    </section>'''}'''
    ld = None
    if p["estado"] == "Publicado" and VENTA_PROPIA_ACTIVA:  # sin venta propia no se declaran ofertas (Product sin offers no es válido para Google)
        offers = []
        if p["tienda_ar"] and p["precio_ars"]: offers.append({"@type": "Offer", "price": p["precio_ars"], "priceCurrency": "USD" if p.get("moneda_local") == "USD" else "ARS", "availability": "https://schema.org/InStock"})
        if p["international"] and p["precio_usd"]: offers.append({"@type": "Offer", "price": p["precio_usd"], "priceCurrency": "USD", "availability": "https://schema.org/InStock"})
        ld = {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "description": p["descripcion"], "sku": p["codigo"],
              "category": f'{p["categoria"]} > {p["subcategoria"]}', "countryOfOrigin": p["pais"], "offers": offers,
              "brand": {"@type": "Brand", "name": p["vendedor"]}}
        if p.get("fotos"): ld["image"] = p["fotos"]
        if SITIO: ld["url"] = f"{SITIO}/{p_prod(p)}"
    if en_tienda_local(p):
        main = barra_tienda(d, "tienda", p["pais"]) + main
    return page(d, f"{p['nombre']} | Tienda Umarti Origen", p["descripcion"], main, ["blog", "viajes", "tienda"], ld,
                noindex=p["estado"] != "Publicado", extra=DIALOGOS, en=bool(p.get("international")))


def pagina_tema(t, productos, notas, cb, cv):
    """Página de tema: solo contenido (notas del blog y viajes al origen), sin venta."""
    d = 1
    rel_notas = notas_relacionadas({"temas": [slug(e) for e in t["etiquetas"]]}, notas, etiquetas=set(t["etiquetas"]) | {slug(e) for e in t["etiquetas"]})
    c1, c2 = cb.COLORES.get("Café, Té y Mate")
    foto = ""
    if t.get("imagen"):
        pos = f' style="object-position:{esc(t["imagen_pos"])}"' if t.get("imagen_pos") else ""
        foto = f'<img class="th-foto" src="{rel(d, t["imagen"])}" alt=""{pos}>'
    viajes = ""  # "Viajá al origen" quitado a pedido; acá pueden ir los tutoriales
    main = f'''    <div class="wrap">
{crumbs(d, [(t["nombre"], None)])}
      <section class="tema-hero{' has-photo' if foto else ''}" data-glyph="{esc(t['nombre'][0])}" style="--c1:{c1};--c2:{c2}">
        {foto}
        <div class="th-txt">
          <span class="eyebrow">Todo sobre el {esc(t['nombre'].lower())}</span>
          <h1>{esc(t['nombre'])}</h1>
          <p>{esc(t['bajada'])}</p>
        </div>
      </section>

      <section class="tema-sec" id="notas" aria-labelledby="h-a">
        <div class="v-head"><div><span class="tag-n">Notas</span><h2 id="h-a">Guías y notas</h2><p>Para preparar, cuidar y disfrutar cada mate.</p></div><a class="text-link" href="{rel(d, 'blog/etiqueta/' + slug(t['etiquetas'][0]) + '/')}">Ver todas en el blog</a></div>
{cb.grid(rel_notas, d)}
      </section>
{viajes}
      <div style="height:40px"></div>
    </div>'''
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Todo sobre el {t['nombre'].lower()}", "description": t["bajada"]}
    return page(d, f"Todo sobre el {t['nombre'].lower()}: guías, notas y viajes | Umarti Origen",
                t["bajada"], main, ["blog", "viajes", "tienda"], ld)


CAMPOS_ENVIO = [("plazo", "Plazo de entrega"), ("costo", "Costo de envío"), ("transportista", "Transportista"),
                ("seguimiento", "Seguimiento del pedido"), ("devoluciones", "Cambios y devoluciones"), ("impuestos", "Impuestos y aduana")]


def botones_envio(d, actual):
    """Botones para pasar entre envíos nacionales e internacionales."""
    bs = [("argentina", "Envíos nacionales"), ("internacional", "Envíos internacionales")]
    return '          <div class="env-btns">' + "".join(
        f'<a href="{rel(d, p_envio(k))}"{" aria-current=\"page\"" if k == actual else ""}>{t}</a>' for k, t in bs) + "</div>"


def pagina_envio(e, envios, productos):
    d = 2
    titulo = "Envíos internacionales" if e["slug"] == "internacional" else "Envíos nacionales"
    borrador = e.get("estado") != "Publicado"
    aviso = '<div class="draft-note">Estamos terminando de definir estas condiciones. Lo que figura como <b>A confirmar</b> se actualiza pronto.</div>' if borrador else ""
    items = "".join(
        f'<div class="cond{" pend" if e.get(k, "") in ("", "A confirmar") else ""}"><small>{n}</small><b>{esc(e.get(k) or "A confirmar")}</b></div>'
        for k, n in CAMPOS_ENVIO if not (k == "impuestos" and e.get(k) == "No aplica"))
    extra = ""
    if e["slug"] == "internacional":
        paises = sorted({c for p in productos if p["international"] for c in p["paises_envio"]}, key=slug)
        if "Todos los países" in paises: paises = ["Todo el mundo"]
        extra = f'<h2>Países a los que enviamos</h2><div class="countries">{"".join(f"<span>{esc(c)}</span>" for c in paises)}</div><p class="muted">Cada producto indica a qué países se envía. Los impuestos de importación los define el país de destino.</p>'
    otras = "".join(f'<a class="zona" href="{rel(d, p_envio(o["slug"]))}">{esc(o["zona"])}</a>' for o in envios if o is not e)
    main = f'''    <div class="wrap envio-page">
{crumbs(d, [("International Shop", "international-shop/"), ("Envíos", None)] if e["slug"] == "internacional" else [(f"Tienda {e['zona']}", p_portada(e["zona"])), ("Envíos", None)])}
      <div class="pres-banner envio-banner" style="--pb-bg:#efe3d6">
        <img src="{rel(d, 'assets/img/envios-avion-atardecer.jpg')}" alt="">
        <div class="pb-txt">
          <span class="eyebrow" style="color:var(--terra)">Condiciones de envío</span>
          <h1>{esc(titulo)}</h1>
          <p>Cómo llegan tus compras{"" if e["slug"] == "internacional" else " dentro de " + esc(e["zona"])}: plazos, costos, seguimiento y cambios.</p>
{botones_envio(d, e["slug"])}
        </div>
      </div>
      {aviso}
      <div class="conds">{items}</div>
      {extra}
      <p class="muted" style="margin-top:28px">Otras zonas: <span class="zonas-inline">{otras}</span></p>
      <div style="height:88px"></div>
    </div>'''
    main = (barra_intl(d) if e["slug"] == "internacional" else barra_tienda(d, "envios", e["zona"])) + main
    return page(d, f"{titulo}: condiciones | Umarti Origen", f"Plazos, costos, seguimiento y cambios de los {titulo.lower()} de Umarti Origen.",
                main, ["blog", "viajes", "tienda"], noindex=borrador, en=e["slug"] == "internacional")  # con "A confirmar" no se indexa


BANDERA = {
    "Argentina": '<svg class="bandera" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#74acdf"/><rect y="6.67" width="30" height="6.66" fill="#fff"/><circle cx="15" cy="10" r="2.3" fill="#f6b40e" stroke="#85340a" stroke-width=".4"/></svg>',
}
ICON_LOCK = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>'


def barra_tienda(d, actual, pais="Argentina"):
    """Barra propia de la tienda del país: Tienda, International Shop, Envíos y Guía de viajes."""
    items = [("tienda", "Tienda", p_catalogo(pais)), ("intl", "International Shop", "international-shop/"), ("envios", "Envíos", p_envio(slug(pais))),
             ("viajes", "Guía de viajes", "viajes/")]
    links = "".join(f'<a href="{rel(d, u)}"{" aria-current=\"page\"" if k == actual else ""}>{t}</a>' for k, t, u in items)
    return f'''    <div class="ts-bar">
      <div class="wrap-wide">
        <a class="ts-marca" href="{rel(d, p_portada(pais))}">{BANDERA.get(pais, "")}<span><b>Tienda {esc(pais)}</b><small>Umarti Origen</small></span></a>
        <nav class="ts-nav" aria-label="Tienda {esc(pais)}">{links}</nav>
        <a class="ts-seguro" href="{rel(d, 'legal/arrepentimiento/')}">{ICON_LOCK}{"Comprá seguro" if VENTA_PROPIA_ACTIVA else "Cómo comprar"}</a>
      </div>
    </div>
'''


BANDERA_MINI = {"Argentina": '<svg class="bm" width="18" height="12" viewBox="0 0 18 12" aria-hidden="true"><rect width="18" height="12" rx="2" fill="#74acdf"/><rect y="4" width="18" height="4" fill="#fff"/><circle cx="9" cy="6" r="1.4" fill="#f6b40e"/></svg>',
                "México": '<svg class="bm" width="18" height="12" viewBox="0 0 18 12" aria-hidden="true"><rect width="6" height="12" fill="#006847"/><rect x="6" width="6" height="12" fill="#fff"/><rect x="12" width="6" height="12" fill="#ce1126"/><circle cx="9" cy="6" r="1.4" fill="#8c6a2d"/></svg>'}
ICON_GLOBO = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>'


def barra_intl(d):
    """Barra de International Shop: es una tienda de todos los países, no de uno solo."""
    items = [("International Shop", "international-shop/", True), ("Tienda Argentina", p_portada("Argentina"), False),
             ("Envíos internacionales", p_envio("internacional"), False), ("Guía de viajes", "viajes/", False)]
    links = "".join(f'<a href="{rel(d, u)}"{" aria-current=\"page\"" if a else ""}>{t}</a>' for t, u, a in items)
    return f'''    <div class="ts-bar is-bar">
      <div class="wrap-wide">
        <a class="ts-marca" href="{rel(d, "international-shop/")}"><span class="is-globo">{ICON_GLOBO}</span><span><b>International Shop</b><small>Umarti Origen</small></span></a>
        <nav class="ts-nav" aria-label="International Shop">{links}</nav>
        <a class="ts-seguro" href="{rel(d, 'legal/arrepentimiento/')}">{ICON_LOCK}{"Comprá seguro" if VENTA_PROPIA_ACTIVA else "Cómo comprar"}</a>
      </div>
    </div>
'''


def redireccion(destino):
    """La portada de la tienda se mudó: la dirección vieja (/argentina/) lleva a la nueva."""
    return f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Tienda Argentina | Umarti Origen</title>
<meta name="robots" content="noindex"><link rel="canonical" href="../{destino}">
<meta http-equiv="refresh" content="0; url=../{destino}">
<script>location.replace('../{destino}' + location.search + location.hash);</script></head>
<body><p><a href="../{destino}">Ir a la Tienda Argentina</a></p></body></html>
'''


def portada_pais(productos, temas, cb, cv, pais="Argentina"):
    d = 2
    locales = [p for p in productos if p["pais"] == pais and en_tienda_local(p)]
    def tile(p):
        c1, c2 = cb.COLORES.get(p["categoria"], cb.COLORES["Alimentos"])
        media = (f'<img src="{esc(p["fotos"][0])}" alt="" loading="lazy">' if p.get("fotos")
                 else f'<span class="cover" data-glyph="{esc(p["nombre"][0])}" style="--c1:{c1};--c2:{c2}"></span>')
        pr, mon = precio_principal(p)
        return f'<a class="vt-item" href="{rel(d, p_prod(p))}"><span class="vt-media">{media}</span><span class="vt-tag"><b>{esc(p["nombre"])}</b><small>{pr} {mon}</small></span></a>'
    vidriera = "".join(tile(p) for p in locales[:3])
    pasillos = []
    for p in locales:
        if p["subcategoria"] not in [x[0] for x in pasillos]:
            pasillos.append((p["subcategoria"], p["categoria"]))
    cat_de_sub = {p["subcategoria"]: p["categoria"] for p in locales}
    pas_html = "".join(f'<a class="pasillo" href="{rel(d, p_cat(cat_de_sub[sub], pais, sub))}"><small>Pasillo</small><b>{esc(sub)}</b><span>{(lambda n: f"{n} producto" + ("" if n == 1 else "s"))(sum(1 for p in locales if p["subcategoria"] == sub))}</span></a>' for sub, _ in pasillos)
    def cat_tile(c):
        c1, c2 = cb.COLORES.get(c, cb.COLORES["Alimentos"])
        n = sum(1 for p in locales if p["categoria"] == c)
        foto = os.path.join(os.path.dirname(AQUI), "assets", "img", "categorias", slug(c) + ".jpg")
        img = f'<img src="{rel(d, "assets/img/categorias/" + slug(c) + ".jpg")}" alt="" loading="lazy">' if os.path.exists(foto) else ""
        cuenta = "Muy pronto" if n == 0 else f"{n} producto" + ("" if n == 1 else "s")
        return f'<a class="tc-tile" href="{rel(d, p_cat(c, pais))}" style="--c1:{c1};--c2:{c2}">{img}<b>{esc(c)}</b><small>{cuenta}</small></a>'
    cats_html = "".join(cat_tile(c) for c in cb.CATEGORIAS)
    main = barra_tienda(d, "", pais) + f'''    <section class="ts-hero">
      <div class="ts-toldo" aria-hidden="true"></div>
      <div class="wrap ts-fachada">
        <div class="ts-txt">
          <span class="ts-cartel" aria-hidden="true">Abierto</span>
          <span class="eyebrow">{BANDERA.get(pais, "")} Umarti Origen</span>
          <h1>Tienda {esc(pais)}</h1>
          <p>Mates, yerba y kits de regalo con historia, elegidos uno por uno y enviados a todo el país.</p>
          <div class="ts-ctas">
            <a class="btn btn-primary" href="{rel(d, p_catalogo(pais))}">Entrá a la tienda</a>
            <a class="text-link" href="{rel(d, p_envio(slug(pais)))}">Cómo llegan los envíos</a>
          </div>
        </div>
        <div class="ts-vidriera" aria-label="En la vidriera">
          <span class="vt-label">En la vidriera</span>
          <div class="vt-items">{vidriera}</div>
        </div>
      </div>
    </section>
    <div class="wrap">
{f'''      <ul class="ts-confianza" aria-label="Comprá seguro">
        <li>{ICON_LOCK}<span><b>Pago protegido</b> con plataformas seguras</span></li>
        <li>{ICON_TRUCK}<span><b>Envío a todo el país</b> con seguimiento</span></li>
        <li>{ICON["box"]}<span><b>10 días para arrepentirte</b>, sin costo</span></li>
      </ul>''' if VENTA_PROPIA_ACTIVA else ""}
      <section class="ts-exterior" aria-labelledby="h-ext">
        <div class="tx-txt"><span class="tx-globo" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg></span><div><h2 id="h-ext">¿Estás fuera de {esc(pais)}?</h2><p lang="en">Visiting from abroad? We ship Argentine products worldwide.</p></div></div>
        <div class="tx-btns">
          <a class="tx-btn" href="{rel(d, 'international-shop/')}">Quiero comprar desde el exterior</a>
          <a class="tx-btn en" href="{rel(d, 'international-shop/')}?lang=en" lang="en">I want to buy from abroad</a>
        </div>
      </section>
      <section class="ts-cats" aria-labelledby="h-cats">
        <div class="blk-head"><div><h2 id="h-cats">Categorías</h2><p>Todo lo que encontrás en la Tienda {esc(pais)}.</p></div><a class="text-link" href="{rel(d, p_pais(pais) + "categorias/")}">Ver todas las categorías →</a></div>
        <div class="tc-grid">{cats_html}</div>
      </section>
      <section class="ts-pasillos" aria-labelledby="h-pas">
        <div class="blk-head"><div><h2 id="h-pas">Recorré la tienda</h2><p>Elegí un pasillo o mirá todo el catálogo.</p></div><a class="text-link" href="{rel(d, p_catalogo(pais))}">Ver todos los productos →</a></div>
        <div class="pasillos">{pas_html}</div>
      </section>
      <section class="pais-dest" aria-labelledby="h-dest">
        <div class="blk-head"><div><h2 id="h-dest">Destacados</h2></div></div>
        <div class="prod-grid">
{chr(10).join(card(p, d, cb, cv) for p in locales[:4])}
        </div>
      </section>
      <div style="height:72px"></div>
    </div>'''
    return page(d, f"Tienda {pais} | Umarti Origen: mates, yerba y kits de regalo", f"Comprá mates, yerba y kits de regalo de {pais}, con envío a todo el país y compra segura.", main, ["blog", "viajes", "tienda"])


# Detalle de cada subcategoría para la página "Todas las categorías"
DETALLE = {
    "Mates y bombillas": ["Mates de madera", "Mates de vidrio", "Mates de calabaza", "Acero y otros", "Bombillas"],
    "Yerba": ["Con palo", "Sin palo", "Compuesta y saborizada"],
    "Café": ["En grano", "Molido", "Cápsulas"],
    "Té": ["Tés en hebras", "En saquitos", "Infusiones"],
    "Chocolate": ["Tabletas", "Bombones", "Chocolate en rama"],
    "Kits de mate y café": ["Sets materos", "Kits de regalo"],
    "Regalos corporativos": ["Fin de año", "Eventos y clientes"],
    "Personalizados": ["Grabados", "Con logo"],
    "Bolsos materos": ["Bolsos", "Canastas materas"],
    "Marroquinería y riñoneras": ["Billeteras", "Carteras y morrales", "Cinturones", "Riñoneras"],
    "Juegos de asado": ["Cuchillos", "Tablas", "Sets parrilleros"],
    "Portatermos y llaveros": ["Portatermos", "Llaveros", "Souvenirs"],
    "Vinos": ["Malbec", "Torrontés", "Espumantes"],
    "Cervezas y destilados": ["Cervezas artesanales", "Licores", "Destilados"],
    "Sin alcohol": ["Jugos", "Gaseosas", "Aguas saborizadas"],
    "Alimentos congelados": ["Empanadas", "Pastas", "Listos para calentar"],
    "Alimentos diet": ["Sin azúcar", "Sin TACC", "Light"],
    "Golosinas": ["Alfajores", "Dulce de leche", "Caramelos"],
    "Snacks": ["Frutos secos", "Galletitas", "Salados"],
}


def pagina_categorias(productos, cb, pais="Argentina"):
    d = 2
    locales = [p for p in productos if p["pais"] == pais and en_tienda_local(p)]
    def n_prod(**k):
        n = sum(1 for p in locales if all(p[a] == b for a, b in k.items()))
        return "Pronto" if n == 0 else (f"{n} producto" + ("" if n == 1 else "s"))
    bloques = []
    for cat, subs in cb.CATEGORIAS.items():
        c1, c2 = cb.COLORES.get(cat, cb.COLORES["Alimentos"])
        items = "".join(
            f'''<a class="cg-sub" href="{rel(d, p_cat(cat, pais, sub))}"><b>{esc(sub)}</b><small>{esc(" · ".join(DETALLE.get(sub, [])))}</small><span>{n_prod(subcategoria=sub)}</span></a>'''
            for sub in subs)
        bloques.append(f'''      <section class="cg-cat" style="--c1:{c1};--c2:{c2}">
        <a class="cg-head" href="{rel(d, p_cat(cat, pais))}"><h2>{esc(cat)}</h2><span>{n_prod(categoria=cat)} · Ver todo →</span></a>
        <p class="cg-txt">{esc(cb.TIENDA_TEXTO.get(cat, ""))}</p>
        <div class="cg-subs">{items}</div>
      </section>''')
    main = barra_tienda(d, "tienda", pais) + f'''    <div class="wrap">
{crumbs(d, [(f"Tienda {pais}", p_portada(pais)), ("Todas las categorías", None)])}
      <div class="blog-head">
        <span class="eyebrow" style="color:var(--terra)">Tienda {esc(pais)}</span>
        <h1>Todas las categorías</h1>
        <p>Recorré la tienda completa, categoría por categoría. Si preferís ver todo junto, entrá al <a href="{rel(d, p_catalogo(pais))}">catálogo completo</a>.</p>
      </div>
      <div class="cg-grid">
{chr(10).join(bloques)}
      </div>
      <div style="height:72px"></div>
    </div>'''
    return page(d, f"Todas las categorías | Tienda {pais} Umarti Origen", f"Mates, yerba, regalos, artículos regionales, alimentos, bebidas y más: todas las categorías de la Tienda {pais}.", main, ["blog", "viajes", "tienda"])


def pagina_categoria(cat, productos, notas, cb, cv, pais="Argentina"):
    """Página de una categoría: productos arriba, notas debajo y, más chico, International Shop, cupones y recursos."""
    import construir_recursos as cr
    d = 3
    conf = json.load(open(os.path.join(AQUI, "tienda", "categorias.json"), encoding="utf-8")).get(cat, {})
    subs = cb.CATEGORIAS[cat]
    prods = [p for p in productos if p["pais"] == pais and en_tienda_local(p) and p["categoria"] == cat]
    afis_cat = [a for a in AFILIADOS if a["categoria"] == cat and (a["tienda_ar"] if pais == "Argentina" else a.get("tienda_mx"))]
    intl = [p for p in productos if p["international"] and p["categoria"] == cat]
    chips = '<div class="chip-row" role="group" aria-label="Filtrar"><button type="button" data-filtro="" aria-pressed="true">Todo</button>' + "".join(
        f'<button type="button" data-filtro="{esc(s)}" aria-pressed="false">{esc(s)}</button>' for s in subs) + "</div>"
    vacio = "Todavía no hay productos en esta categoría. Muy pronto vas a encontrarlos acá." if not prods and not afis_cat else "Todavía no hay productos en esta subcategoría."
    notas_cat = [n for n in notas if n.get("categoria") == cat]
    bloque_notas = ""
    if notas_cat:
        bloque_notas = f'''
      <section class="tema-sec" aria-labelledby="h-n">
        <div class="v-head"><div><span class="tag-n">Notas</span><h2 id="h-n">Guías y notas</h2><p>Para elegir, usar y cuidar lo que comprás.</p></div><a class="text-link" href="{rel(d, 'blog/productos/' + slug(cat) + '/')}">Ver todas en el blog</a></div>
{cb.grid(notas_cat[:6], d)}
      </section>'''
    # más para esta categoría: International Shop, cupones y recursos marcados
    extras = []
    if intl:
        extras.append((rel(d, "international-shop/"), ICON["pin"], "International Shop", f"{len(intl)} producto{'' if len(intl) == 1 else 's'} con envío al exterior"))
    cupones = json.load(open(os.path.join(AQUI, "cupones", "cupones.json"), encoding="utf-8"))
    temas_cat = set(conf.get("temas", []))
    cup = [c for c in cupones if c.get("tema") in temas_cat or any(c.get("link", "").endswith(p_prod(p)) for p in prods)]
    if cup:
        extras.append((rel(d, "cupones/#" + cup[0]["codigo"].lower()) if len(cup) == 1 else rel(d, "cupones/productos/"), ICON["msg"], "Cupones", f"{len(cup)} descuento{'' if len(cup) == 1 else 's'} para esta categoría"))
    herramientas = {h[0]: h for h in cr.HERRAMIENTAS if h[5]}
    for k in conf.get("recursos", []):
        if k in herramientas:
            h = herramientas[k]
            extras.append((cr.url_herramienta(h, d), cr.icono(h[4], 20), h[1], h[2]))
    bloque_extras = ""
    if extras:
        bloque_extras = '''
      <section class="cat-extras" aria-labelledby="h-x">
        <h2 id="h-x">Más para esta categoría</h2>
        <div class="cx-grid">''' + "".join(f'<a class="cx" href="{u}"><span class="ic">{ic}</span><span><b>{esc(t)}</b><small>{esc(b)}</small></span></a>' for u, ic, t, b in extras) + '''</div>
      </section>'''
    titulo = conf.get("titulo", cat)
    texto_cab = f'''<span class="eyebrow" style="color:var(--terra)">Tienda {esc(pais)}</span>
        <h1>{esc(titulo[0].upper() + titulo[1:])}</h1>
        <p>{esc(conf.get("bajada", cb.TIENDA_TEXTO.get(cat, "")))}</p>'''
    if conf.get("imagen"):
        pos = f' style="object-position:{esc(conf["imagen_pos"])}"' if conf.get("imagen_pos") else ""
        cabecera = f'''      <section class="cat-banner">
        <img src="{rel(d, conf["imagen"])}" alt=""{pos}>
        <div class="cb-txt">
        {texto_cab}
        </div>
      </section>'''
    else:
        cabecera = f'''      <div class="blog-head">
        {texto_cab}
      </div>'''
    main = barra_tienda(d, "tienda", pais) + f'''    <div class="wrap">
{crumbs(d, [(f"Tienda {pais}", p_portada(pais)), (cat, None)])}
{cabecera}
      <div class="shop-tools">{chips}<span class="v-count" id="shop-count"></span></div>
{herramientas_listado()}
      <div class="prod-grid" id="shop-grid">
{chr(10).join(mezclar([card(p, d, cb, cv) for p in prods], [card_af(a, d) for a in afis_cat]))}
        <p class="shop-empty{' show' if not prods and not afis_cat else ''}" id="shop-empty">{vacio}</p>
      </div>
{bloque_notas}
{bloque_extras}
      <div style="height:72px"></div>
    </div>'''
    return page(d, f"{cat} | Tienda {pais} Umarti Origen", conf.get("bajada", cb.TIENDA_TEXTO.get(cat, "")), main, ["blog", "viajes", "tienda"])


def indice_envios(envios):
    d = 1
    cards = "".join(f'<a class="link-card tema" href="{rel(d, p_envio(e["slug"]))}"><span class="ic">{ICON_TRUCK}</span><span><strong>{esc("Envíos internacionales" if e["slug"] == "internacional" else "Envíos nacionales")}</strong><small>Plazos, costos, seguimiento y cambios</small></span></a>' for e in envios)
    main = f'''    <div class="wrap envio-page">
{crumbs(d, [("Envíos", None)])}
      <div class="pres-banner envio-banner" style="--pb-bg:#efe3d6">
        <img src="{rel(d, 'assets/img/envios-avion-atardecer.jpg')}" alt="">
        <div class="pb-txt"><span class="eyebrow" style="color:var(--terra)">Condiciones de envío</span><h1>Envíos</h1><p>Elegí la zona para ver cómo llegan tus compras.</p>
{botones_envio(d, "")}</div>
      </div>
      <div class="link-cards" style="max-width:560px">{cards}</div>
      <div style="height:88px"></div>
    </div>'''
    main = barra_tienda(d, "envios") + main
    return page(d, "Envíos | Umarti Origen", "Condiciones de envío de Umarti Origen para Argentina e internacional.", main, ["blog", "viajes", "tienda"], noindex=True)  # página índice sin contenido propio: no se indexa (AdSense, 17/12/2026)


def pagina_favoritos():
    d = 1
    main = f'''    <div class="wrap">
{crumbs(d, [("Favoritos", None)])}
      <div class="blog-head"><span class="eyebrow" style="color:var(--terra)">Tu lista</span><h1>Favoritos</h1><p>Los productos que guardaste con el corazón. Se guardan en este navegador.</p></div>
      <div class="prod-grid" id="fav-grid" data-prefix="{rel(d)}"></div>
      <p class="shop-empty" id="fav-empty">Todavía no guardaste productos. Tocá el corazón de cualquier producto para sumarlo acá. <a href="{rel(d, p_tienda())}">Ir a la Tienda</a></p>
      <div style="height:88px"></div>
    </div>'''
    return page(d, "Mis favoritos | Umarti Origen", "Productos guardados en favoritos.", main, ["blog", "viajes", "tienda"], noindex=True)


def pagina_carrito():
    d = 1
    main = f'''    <div class="wrap">
{crumbs(d, [("Carrito", None)])}
      <div class="blog-head"><span class="eyebrow" style="color:var(--terra)">Tu compra</span><h1>Carrito</h1><p>Los productos que agregaste. Se guardan en este navegador.</p></div>
      <div class="cart" id="cart" hidden>
        <ul class="cart-items" id="cart-items"></ul>
        <aside class="cart-sum">
          <h2>Resumen</h2>
          <div id="cart-totales"></div>
          <p class="cart-envio">{ICON_TRUCK}<span>El envío se calcula al finalizar la compra.</span></p>
          <a class="btn-buy" href="#" aria-disabled="true">Finalizar compra</a>
          <p class="buy-hint">Muy pronto vas a poder pagar en línea. Mientras tanto, escribinos para coordinar tu pedido.</p>
          <a class="buy-seguro" href="{rel(d, "legal/arrepentimiento/")}">{ICON_LOCK}<span><b>Comprá seguro:</b> pago protegido y 10 días para arrepentirte.</span></a>
        </aside>
      </div>
      <p class="shop-empty" id="cart-empty">Tu carrito está vacío. <a href="{rel(d, p_tienda())}">Ir a la Tienda</a></p>
      <div style="height:88px"></div>
    </div>'''
    return page(d, "Carrito | Umarti Origen", "Los productos de tu compra.", main, ["blog", "viajes", "tienda"], noindex=True)


def indice_js(productos, cb):
    data = []
    for p in productos:
        pr, mon = precio_principal(p)
        c1, c2 = cb.COLORES.get(p["categoria"], cb.COLORES["Alimentos"])
        data.append(dict(codigo=p["codigo"], nombre=p["nombre"], url=p_prod(p), precio=pr, moneda=mon, subcategoria=p["subcategoria"],
                         foto=(p["fotos"][0] if p.get("fotos") else ""), c1=c1, c2=c2, glifo=p["nombre"][0],
                         envio=" · ".join(z["nombre"] for z in zonas(p)), ejemplo=p["estado"] == "Ejemplo"))
    return ("/* Generado por _fuente/construir_tienda.py. Lo usa la página de Favoritos. */\n"
            "window.TIENDA_INDICE = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")


def menu_productos(cb, pais="Argentina"):
    """Reescribe el menú Productos del encabezado (index.html) a partir de las categorías del blog/tienda:
    las principales con sus subcategorías y, debajo, el resto de las categorías."""
    import re as _re
    from urllib.parse import quote as _q
    cats = list(cb.CATEGORIAS.items())
    princ, resto = cats[:cb.PRINCIPALES], cats[cb.PRINCIPALES:]
    cols = "\n".join(
        f'                <div><a class="cat" href="{p_cat(c, pais)}">{esc(c)}</a>\n                  <ul>'
        + "".join(f'<li><a href="{p_cat(c, pais)}?sub={_q(sub)}">{esc(sub)}</a></li>' for sub in subs) + "</ul></div>"
        for c, subs in princ)
    mas = "".join(f'<a href="{p_cat(c, pais)}">{esc(c)}</a>' for c, _ in resto)
    bloque = ('<div class="mega-grid">\n' + cols + '\n              </div>\n'
              f'              <div class="mega-more"><span>Más categorías</span>{mas}</div>\n'
              '              <div class="mega-foot">')
    ruta = os.path.join(comun.RAIZ, "index.html")
    html_ = open(ruta, encoding="utf-8").read()
    nuevo = _re.sub(r'<div class="mega-grid">.*?<div class="mega-foot">', lambda m: bloque, html_, count=1, flags=_re.S)
    if nuevo != html_:
        open(ruta, "w", encoding="utf-8").write(nuevo)


def main():
    import construir_blog as cb
    import construir_viajes as cv
    menu_productos(cb)
    productos, temas = cargar()
    envios = cargar_envios()
    notas = sorted([cb.leer_nota(r) for r in glob.glob(os.path.join(AQUI, "blog", "notas", "*.md"))], key=lambda n: n["fecha"], reverse=True)
    for p in productos:
        if p.get("destino") and not any(x["slug"] == p["destino"] for x in cv.DESTINOS):
            p["destino"] = ""   # la guía todavía no está publicada en el Panel
    escribir("assets/data/tienda-indice.js", indice_js(productos, cb))
    escribir(p_catalogo() + "index.html", listado(productos, cb, cv))
    escribir(p_portada() + "index.html", portada_pais(productos, temas, cb, cv))
    escribir(p_pais() + "index.html", redireccion(p_portada()))
    escribir(p_pais() + "categorias/index.html", pagina_categorias(productos, cb))
    slugs_prod = {p["slug"] for p in productos}
    for cat in cb.CATEGORIAS:
        if slug(cat) in slugs_prod:
            raise SystemExit(f"Hay un producto con la misma dirección que la categoría {cat}: cambiale la dirección en el panel")
        escribir(p_cat(cat) + "index.html", pagina_categoria(cat, productos, notas, cb, cv))
    escribir("international-shop/index.html", international(productos, cb, cv))
    for p in productos:
        escribir(p_prod(p) + "index.html", pagina_producto(p, productos, temas, notas, cb, cv))
    for t in temas:
        escribir(p_tema(t) + "index.html", pagina_tema(t, productos, notas, cb, cv))
    escribir("envios/index.html", indice_envios(envios))
    for e in envios:
        escribir(p_envio(e["slug"]) + "index.html", pagina_envio(e, envios, productos))
    escribir("favoritos/index.html", pagina_favoritos())
    escribir("carrito/index.html", pagina_carrito())
    # Borra las páginas de productos que ya no están publicados (pausados, borradores o eliminados en el panel)
    vigentes = {p_prod(p) for p in productos} | {p_cat(c) for c in cb.CATEGORIAS} | {p_catalogo()}
    raiz = os.path.dirname(AQUI)
    for idx in glob.glob(os.path.join(raiz, "*", "tienda", "*", "index.html")):
        rel_dir = os.path.relpath(os.path.dirname(idx), raiz).replace(os.sep, "/") + "/"
        if rel_dir not in vigentes and len(os.listdir(os.path.dirname(idx))) == 1:
            os.remove(idx); os.rmdir(os.path.dirname(idx))
            print("Quitada:", rel_dir)


if __name__ == "__main__":
    main()
