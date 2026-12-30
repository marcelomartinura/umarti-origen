#!/usr/bin/env python3
"""Genera Recursos digitales: la portada recursos/ y una página por herramienta.

Uso:  python3 _fuente/construir_recursos.py

Las herramientas funcionan en el navegador (assets/js/recursos.js). Solo el conversor de monedas
consulta datos en vivo: dolarapi.com (dólar en Argentina) y open.er-api.com (resto de las monedas).
"""
import html, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comun  # noqa: E402
import avisos  # noqa: E402
from comun import escribir, SITIO  # noqa: E402

esc = html.escape

# ---------- catálogo de herramientas ----------
# (clave, nombre, bajada, grupo, ícono, lista)
# lista: True = herramienta publicada, False = próximamente, "https://..." = servicio externo
UMARTI_DIGITAL = "https://www.umartidigital.com"
HERRAMIENTAS = [
    ("conversor-de-monedas", "Conversor de monedas", "Pesos argentinos, mexicanos, dólares y más, con el dólar oficial, MEP y blue en vivo.", "Comercio exterior", "moneda", True),
    ("calculadora-de-exportacion", "Calculadora financiera de exportación", "Factoraje, precio de exportación EXW, FOB y CIF, y precio puesto en destino.", "Comercio exterior", "export", True),
    ("calculadora-de-carga", "Calculadora de carga", "Peso volumétrico y cuántas cajas entran en un pallet o en un contenedor.", "Comercio exterior", "caja", True),
    ("calculadora-de-precio-y-margen", "Calculadora de precio y margen", "Cuánto ganás de verdad con cada venta, o qué precio poner para ganar lo que querés.", "Vender en línea", "margen", True),
    ("tabla-de-talles", "Tabla de talles", "Equivalencias de ropa y calzado entre Argentina, México, Estados Unidos y Europa.", "Moda", "talle", True),
    ("buscador-de-posicion-arancelaria", "Buscador de posición arancelaria", "Encontrá el código de tu producto para exportar o importar.", "Comercio exterior", "lupa", False),
    ("incoterms-interactivo", "Incoterms interactivo", "Qué paga y qué riesgo asume cada parte, tramo por tramo.", "Comercio exterior", "ruta", False),
    ("documentos-para-exportar", "Documentos para exportar", "La lista de papeles según origen, destino y tipo de producto.", "Comercio exterior", "doc", False),
    ("cotizacion-proforma", "Cotización y factura proforma", "Completá los datos y descargá un PDF listo para enviar.", "Vender en línea", "doc", False),
    ("enlace-de-whatsapp", "Enlace de WhatsApp y QR", "Para que tus clientes te escriban con un toque.", "Vender en línea", "chat", False),
    ("conversor-de-nomenclatura-dental", "Conversor de nomenclatura dental", "Odontograma interactivo: FDI, Universal y Palmer, en dientes permanentes y temporales.", "Salud", "diente", True),
    ("conversor-de-unidades", "Conversor de unidades", "Kilómetros y millas, kilos y libras, litros y galones, grados Celsius y Fahrenheit.", "Viajes", "regla", True),
    ("enchufes-y-corriente", "Enchufes y corriente eléctrica", "Qué enchufe y qué voltaje hay en tu destino, y si necesitás adaptador o transformador.", "Viajes", "enchufe", True),
    ("diferencia-horaria", "Diferencia horaria", "Qué hora es en tu destino y cuántas horas de diferencia hay con donde estás.", "Viajes", "reloj", True),
    ("calculadora-de-impuestos-por-compras-en-el-exterior", "Calculadora de impuestos por compras en el exterior", "Cuánto pagás de verdad por una compra en Temu, Shein o Amazon desde Argentina: envío, franquicia, impuestos y dólar.", "Compras y finanzas", "recibo", True),
    ("calculadora-dolar-tarjeta", "Calculadora dólar tarjeta", "Cuántos pesos pagás por un consumo en dólares con tarjeta, con el tipo de cambio y las percepciones vigentes.", "Compras y finanzas", "tarjeta", True),
    ("calculadora-cuotas-o-contado", "Calculadora de cuotas o contado", "Compará pagar en cuotas, con o sin interés, contra el contado con descuento, teniendo en cuenta la inflación.", "Compras y finanzas", "cuotas", True),
    ("calculadora-de-interes-compuesto", "Calculadora de interés compuesto", "Cuánto rinde tu plata con aporte inicial, aportes mensuales y la tasa que elijas, año por año.", "Compras y finanzas", "crecer", True),
    ("calculadora-de-presupuesto-de-viaje", "Calculadora de presupuesto de viaje", "Armá el presupuesto de tu viaje por destino: alojamiento, comida, transporte y excursiones.", "Viajes", "valija", True),
    ("calculadora-de-nafta-para-viajes", "Calculadora de nafta para viajes", "Cuánta nafta o gasolina gastás en tu viaje en auto, cuánto cuesta y cuánto pone cada uno.", "Viajes", "surtidor", True),
    ("calculadora-de-propinas", "Calculadora de propinas", "Cuánto dejar de propina, cuánto paga cada uno y con qué redondeo, con las costumbres de cada país.", "Viajes", "propina", True),
    ("calculadora-de-asado-por-persona", "Calculadora de asado por persona", "Cuánta carne, achuras, chorizos, pan, bebidas y carbón comprar según los invitados.", "Hogar y cocina", "parrilla", True),
    ("calculadora-de-consumo-de-yerba", "Calculadora de consumo de yerba", "Cuántos kilos de yerba usás por mes y por año, y cuánto gastás, según cómo tomás mate.", "Hogar y cocina", "mate", True),
    ("calculadora-de-consumo-electrico", "Calculadora de consumo eléctrico", "Cuántos kWh consume cada electrodoméstico por mes y cuánto suma en tu factura de luz.", "Hogar y cocina", "rayo", True),
    ("calculadora-de-cetes", "Calculadora de Cetes", "Cuánto ganas invirtiendo en Cetes a 28, 91, 182 o 364 días: títulos, retención de ISR y reinversión.", "Compras y finanzas", "cetes", True),
    ("calculadora-de-prestamos", "Calculadora de préstamos con CAT y CFT", "La cuota de tu crédito o préstamo, cuánto pagás en total y su costo anual total (CAT en México, CFT en Argentina).", "Compras y finanzas", "prestamo", True),
    ("calculadora-de-meta-de-ahorro", "Calculadora de meta de ahorro", "Cuánto ahorrar por mes para llegar a tu meta, o en cuánto tiempo llegás con lo que podés ahorrar.", "Compras y finanzas", "meta", True),
    ("calculadora-de-plazo-fijo", "Calculadora de plazo fijo", "Cuánto rinde tu plazo fijo en Argentina: intereses, TEA, renovaciones y comparación con la inflación.", "Compras y finanzas", "plazo", True),
    ("calculadora-de-actualizacion-de-alquiler", "Calculadora de actualización de alquiler", "Cuánto pasa a valer tu alquiler en Argentina según el índice del contrato: ICL, IPC u otro.", "Compras y finanzas", "casa", True),
    ("calculadora-de-impuestos-por-paqueteria", "Calculadora de impuestos por paquetería en México", "Cuánto pagas de impuestos por una compra en Amazon, Shein, Temu o AliExpress que llega por paquetería a México.", "Compras y finanzas", "paquete", True),
    ("calculadora-de-aguinaldo", "Calculadora de aguinaldo", "Tu aguinaldo en Argentina (SAC) o en México, completo o proporcional, con descuentos y parte exenta.", "Trabajo y sueldo", "regalo", True),
    ("calculadora-de-vacaciones", "Calculadora de vacaciones", "Cuántos días de vacaciones te corresponden y cuánto cobrás, en Argentina o en México, según tu antigüedad.", "Trabajo y sueldo", "sol", True),
    ("calculadora-de-sueldo-neto", "Calculadora de sueldo neto", "Cuánto cobrás en mano a partir del sueldo bruto, en Argentina o en México, con los descuentos que cargás.", "Trabajo y sueldo", "billetera", True),
    ("calculadora-de-imc", "Calculadora de IMC", "Índice de masa corporal y rango de referencia.", "Salud", "pulso", False),
    ("presencia-en-internet", "Presencia en internet", "Tu sitio web, Google Maps y redes sociales listos para que te encuentren.", "Servicios para tu negocio", "web", "https://www.umartidigital.com/presencia-digital/"),
    ("marketing-digital", "Servicio de marketing digital", "Redes, anuncios y contenido para atraer clientes a tu negocio.", "Servicios para tu negocio", "mega", UMARTI_DIGITAL),
    ("agente-conversacional-ia", "Agente conversacional con IA", "Un asistente que responde a tus clientes por WhatsApp o en tu web, las 24 horas.", "Servicios para tu negocio", "bot", UMARTI_DIGITAL),
]
GRUPOS = [("Comercio exterior", "Para exportar, importar y negociar con otros países."),
          ("Vender en línea", "Para poner precios, cobrar y atender a tus clientes."),
          ("Compras y finanzas", "Para saber cuánto pagás de verdad y cuánto rinde tu plata."),
          ("Trabajo y sueldo", "Para saber cuánto cobrás de verdad: sueldo neto, aguinaldo y vacaciones."),
          ("Viajes", "Para planificar tu viaje sin sorpresas."),
          ("Hogar y cocina", "Para organizar el asado, el mate y los gastos de la casa."),
          ("Moda", "Para comprar y vender ropa y calzado sin errores de talle."),
          ("Salud", "Herramientas para profesionales de la salud y sus pacientes."),
          ("Servicios para tu negocio", "Servicios de Umarti Digital para vender más y atender mejor.")]

ICONOS = {
    "moneda": '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.6-1-1.7-1.5-3-1.5-1.7 0-3 .9-3 2.2 0 3 6 1.6 6 4.6 0 1.3-1.3 2.2-3 2.2-1.4 0-2.6-.6-3.2-1.6M12 6v2M12 16v2"/>',
    "export": '<path d="M3 17h18M5 17l1.5-5h11L19 17M8 12V7h8v5M12 3v4"/>',
    "caja": '<path d="M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8"/>',
    "margen": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "talle": '<path d="M8 3l4 2 4-2 5 3-2 4-2-1v12H7V9L5 10 3 6z"/>',
    "lupa": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "ruta": '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>',
    "doc": '<path d="M6 3h9l4 4v14H6zM14 3v5h5M9 13h6M9 17h6"/>',
    "regla": '<path d="M3 17 17 3l4 4L7 21zM7 13l2 2M10 10l2 2M13 7l2 2"/>',
    "chat": '<path d="M4 19l1.5-4A8 8 0 1 1 9 18.5z"/>',
    "enchufe": '<path d="M9 2v6M15 2v6M6 8h12v4a6 6 0 0 1-12 0zM12 18v4"/>',
    "reloj": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "diente": '<path d="M7 3c-2.5 0-4 2-4 4.5 0 2.5 1.5 4 2 6.5.5 3 1 7 2.8 7 1.6 0 1.7-5 3.2-5s1.6 5 3.2 5c1.8 0 2.3-4 2.8-7 .5-2.5 2-4 2-6.5C21 5 19.5 3 17 3c-2 0-3 1-5 1S9 3 7 3z"/>',
    "pulso": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "mega": '<path d="M3 11v2a1 1 0 0 0 1 1h3l6 4V6L7 10H4a1 1 0 0 0-1 1zM16 9a4 4 0 0 1 0 6M19 6a8 8 0 0 1 0 12"/>',
    "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "recibo": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6M9 16h3"/>',
    "tarjeta": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h4"/>',
    "cuotas": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M7 14h2M11 14h2M15 14h2M7 17h2"/>',
    "crecer": '<path d="M3 20h18M4 16l5-5 4 3 7-8M15 6h5v5"/>',
    "valija": '<rect x="4" y="7" width="16" height="13" rx="2"/><path d="M9 7V4h6v3M9 11v5M15 11v5"/>',
    "surtidor": '<path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h12M7 8h4M14 9h2a2 2 0 0 1 2 2v6a1.5 1.5 0 0 0 3 0V9l-3-3"/>',
    "propina": '<circle cx="9" cy="9" r="5"/><path d="M14.5 6.2A5 5 0 1 1 11 18M9 7v4M7.5 9h3"/>',
    "parrilla": '<path d="M4 10h16a8 6 0 0 1-16 0zM8 16l-2 5M16 16l2 5M12 16v5M9 3c1 1.5-1 2.5 0 4M13 3c1 1.5-1 2.5 0 4"/>',
    "mate": '<path d="M7 9h10l-1 8a4 4 0 0 1-4 3 4 4 0 0 1-4-3zM6 9h12M14 9l4-7"/>',
    "rayo": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "bot": '<rect x="4" y="8" width="16" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M9 16h6"/>',
    "cetes": '<path d="M3 21h18M5 21V10M10 21V10M14 21V10M19 21V10M2 10l10-6 10 6z"/>',
    "prestamo": '<path d="M3 12h4l3-3h4a2 2 0 0 1 0 4h-3M3 19h11l7-5a2 2 0 0 0-2.5-3L14 13"/><circle cx="16" cy="5" r="2.5"/>',
    "meta": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "plazo": '<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M4 10h16M9 3v4M15 3v4M12 13v4l2 1"/>',
    "casa": '<path d="M3 11l9-7 9 7M5 9.5V20h14V9.5M10 20v-6h4v6"/>',
    "paquete": '<path d="M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M7.5 5.5l9 5M12 13v8"/>',
    "regalo": '<rect x="3" y="8" width="18" height="5" rx="1"/><path d="M5 13v8h14v-8M12 8v13M12 8c-1.5-4-6-4-6-1.5S9 8 12 8zM12 8c1.5-4 6-4 6-1.5S15 8 12 8z"/>',
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "billetera": '<path d="M4 7h15a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h11v3"/><path d="M16 13.5h.01"/>',
}


def url_herramienta(h, depth):
    """Link de una herramienta: externa si es un servicio, local si es una herramienta del sitio."""
    return h[5] if isinstance(h[5], str) else rel(depth, f"recursos/{h[0]}/")


def icono(k, size=26):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONOS[k]}</svg>'


def rel(depth, path=""):
    return ("../" * depth) + path if depth or path else "./"


def crumbs(depth, items):
    lis = [f'<li><a href="{rel(depth)}">Inicio</a></li>']
    for nombre, path in items:
        lis.append(f'<li><a href="{rel(depth, path)}">{esc(nombre)}</a></li>' if path else f'<li aria-current="page">{esc(nombre)}</li>')
    return '      <nav class="crumbs" aria-label="Ubicación"><ol>' + "".join(lis) + "</ol></nav>"


def page(depth, title, desc, main, jsonld=None):
    pre = rel(depth)
    canon = f'\n  <link rel="canonical" href="{SITIO}/{"" if depth == 0 else ""}">' if False else ""
    lds = jsonld if isinstance(jsonld, list) else ([jsonld] if jsonld else [])
    ld = "".join(f'\n  <script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False, indent=2)}\n  </script>' for x in lds)
    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">{canon}
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
{comun.FUENTES}
  <link rel="stylesheet" href="{pre}assets/css/umarti.css">
  <link rel="stylesheet" href="{pre}assets/css/blog.css">
  <link rel="stylesheet" href="{pre}assets/css/recursos.css">{ld}
</head>
<body data-prefix="{pre}" data-en>

{comun.header(pre)}

  <main>
{main}
  </main>

{comun.footer(pre)}

  <script src="{pre}assets/js/header.js"></script>
  <script src="{pre}assets/js/recursos.js"></script>
  <script src="{pre}assets/js/idioma.js"></script>
</body>
</html>
'''


def faq_ld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def app_ld(nombre, desc):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": nombre, "description": desc,
            "applicationCategory": "BusinessApplication", "operatingSystem": "Cualquiera (navegador)", "inLanguage": "es",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}


AVISO_LEGAL = ("Las herramientas de Umarti Origen son informativas y sus resultados, orientativos: no constituyen asesoramiento contable, impositivo, aduanero, financiero ni legal. "
               "Verificá los valores vigentes en las fuentes oficiales o con un profesional antes de tomar decisiones.")


def pagina_herramienta(clave, cuerpo, faqs, relacionadas, aviso, como="", fuentes="", productos="", hermanas=()):
    """Página de una herramienta. Opcionales: `como` (explicación del cálculo), `fuentes` (fecha de revisión y
    fuentes oficiales), `productos` (bloque de productos relacionados, va debajo del resultado) y `hermanas`
    (claves de herramientas que se muestran primero en "Otras herramientas")."""
    h = next(x for x in HERRAMIENTAS if x[0] == clave)
    d = 2
    # las notas del blog se pueden borrar desde el Panel: solo se listan las que existen
    relacionadas = [(t, u) for t, u in relacionadas
                    if not re.fullmatch(r"blog/[a-z0-9-]+/", u) or os.path.exists(os.path.join(comun.RAIZ, "_fuente", "blog", "notas", u.split("/")[1] + ".md"))]
    rels = "".join(f'<li><a href="{rel(d, url)}">{esc(t)}</a></li>' for t, url in relacionadas)
    otras = [x for k in hermanas for x in HERRAMIENTAS if x[0] == k and x[5] is True]
    otras += [x for x in HERRAMIENTAS if x[5] is True and x[0] != clave and x[3] == h[3] and x not in otras]
    otras = (otras + [x for x in HERRAMIENTAS if x[5] is True and x[0] != clave and x not in otras])[:4]
    otras_html = "".join(f'<a class="rc-mini" href="{rel(d, "recursos/" + x[0] + "/")}"><span class="rc-ico">{icono(x[4], 20)}</span><span><b>{esc(x[1])}</b><small>{esc(x[2])}</small></span></a>' for x in otras)
    extra = productos + como + (f'      <p class="rc-fuentes">{fuentes}</p>\n' if fuentes else "")
    faq_html = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faqs)
    main = f'''    <div class="wrap">
{crumbs(d, [("Recursos digitales", "recursos/"), (h[1], None)])}
      <header class="rc-head">
        <span class="rc-ico big">{icono(h[4], 30)}</span>
        <div>
          <span class="eyebrow">{esc(h[3])}</span>
          <h1>{esc(h[1])}</h1>
          <p>{esc(h[2])}</p>
        </div>
      </header>
{cuerpo}
{extra}      <p class="rc-aviso">{aviso} {AVISO_LEGAL}</p>
      <div class="ad-fila">{avisos.espacio("herramienta-1", d, "herramientas para vender y exportar")}</div>
      <div class="rc-bottom">
{comun.banner_profesionales(rel(d), "recursos-herramienta", compacto=True)}
        <section class="rc-faq" aria-labelledby="faq-h">
          <h2 id="faq-h">Preguntas frecuentes</h2>
          {faq_html}
        </section>
        <aside class="rc-side">
          {f'<div class="box"><h2>Para leer</h2><ul class="mini-list">{rels}</ul></div>' if rels else ''}
          {avisos.espacio("herramienta-2", d, "herramientas para vender y exportar")}
          <div class="box"><h2>Otras herramientas</h2><div class="rc-minis">{otras_html}</div><a class="all" href="{rel(d, 'recursos/')}">Todos los recursos</a></div>
        </aside>
      </div>
    </div>'''
    return page(d, f"{h[1]} gratis | Recursos Umarti Origen", h[2], main, [app_ld(h[1], h[2]), faq_ld(faqs)])


# ---------- portada ----------
def portada():
    d = 1
    bloques, filtros = [], []
    for g, bajada in GRUPOS:
        cards = []
        for h in HERRAMIENTAS:
            k, n, b, gr, ic, lista = h
            if gr != g:
                continue
            inner = f'<span class="rc-ico">{icono(ic, 20)}</span><span class="rc-t"><b>{esc(n)}</b><small>{esc(b)}</small></span>'
            if isinstance(lista, str):
                cards.append(f'<a class="rc-card ext" href="{esc(lista)}" target="_blank" rel="noopener">{inner}<span class="rc-go">Ver servicio ↗</span></a>')
            elif lista:
                cards.append(f'<a class="rc-card" href="{k}/">{inner}<span class="rc-go">Abrir →</span></a>')
            else:
                cards.append(f'<div class="rc-card soon">{inner}<span class="rc-go">Próximamente</span></div>')
        sg = comun.slug(g)
        filtros.append(f'<button type="button" data-grupo="{sg}" aria-pressed="false">{esc(g)} <small>{len(cards)}</small></button>')
        bloques.append(f'''      <section class="rc-grupo" data-grupo="{sg}" aria-labelledby="g-{sg}">
        <div class="rc-ghead"><h2 id="g-{sg}">{esc(g)}</h2><p>{esc(bajada)}</p></div>
        <div class="rc-grid">{"".join(cards)}</div>
      </section>''')
    main = f'''    <div class="wrap">
{crumbs(d, [("Recursos digitales", None)])}
      <div class="pres-banner pb-sm" style="--pb-bg:#e7efe9">
        <img src="{rel(d, 'assets/img/banners/recursos.svg')}" alt="">
        <div class="pb-txt">
          <span class="eyebrow">Herramientas gratuitas</span>
          <h1>Recursos digitales</h1>
          <p>Calculadoras, tablas y servicios para vender, exportar y trabajar mejor. Las herramientas funcionan en tu navegador, sin registrarte.</p>
        </div>
      </div>
      <div class="rc-filtros" role="group" aria-label="Filtrar por categoría"><button type="button" data-grupo="" aria-pressed="true">Todas</button>{"".join(filtros)}</div>
{chr(10).join(bloques[:1])}
      <div class="ad-fila">{avisos.espacio("recursos-portada", d, "herramientas para vender y exportar")}</div>
{chr(10).join(bloques[1:])}
{comun.banner_profesionales(rel(d), "recursos")}
      <div class="viajes-note" style="margin-top:8px">
        <div><h2>¿Qué herramienta te falta?</h2><p>Si hay un cálculo que hacés todas las semanas para vender, exportar o trabajar, contanos. Lo sumamos a la lista.</p></div>
        <a href="{rel(d, 'oportunidades-globales/buscar/')}">Contanos</a>
      </div>
    </div>'''
    itemlist = {"@context": "https://schema.org", "@type": "ItemList", "name": "Recursos digitales de Umarti Origen",
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x[1]} for i, x in enumerate(h for h in HERRAMIENTAS if h[5] is True)]}
    return page(d, "Recursos digitales: calculadoras para vender y exportar | Umarti Origen",
                "Calculadoras gratis: impuestos por compras en el exterior, dólar tarjeta, cuotas o contado, presupuesto de viaje, nafta, asado, yerba, consumo eléctrico, conversor de monedas, exportación y más.",
                main, itemlist)


# ---------- 1. Conversor de monedas ----------
MONEDAS = [("ARS", "Peso argentino"), ("MXN", "Peso mexicano"), ("USD", "Dólar estadounidense"), ("EUR", "Euro"),
           ("BRL", "Real brasileño"), ("CLP", "Peso chileno"), ("UYU", "Peso uruguayo"), ("COP", "Peso colombiano"),
           ("PEN", "Sol peruano"), ("CAD", "Dólar canadiense"), ("GBP", "Libra esterlina"), ("CNY", "Yuan chino")]


def conversor():
    opts = "".join(f'<option value="{c}">{c} · {esc(n)}</option>' for c, n in MONEDAS)
    cuerpo = f'''      <section class="tool card-tool" data-tool="monedas">
        <div class="cv-row">
          <label class="fld grow">Monto<input id="cv-monto" type="number" min="0" step="any" value="1000" inputmode="decimal"></label>
          <label class="fld">De<select id="cv-de">{opts}</select></label>
          <button type="button" class="cv-swap" id="cv-swap" aria-label="Invertir monedas">⇄</button>
          <label class="fld">A<select id="cv-a">{opts}</select></label>
        </div>
        <div class="cv-ars" id="cv-ars" hidden>
          <span class="lbl">Dólar en Argentina</span>
          <div class="seg" role="radiogroup" aria-label="Tipo de dólar">
            <button type="button" data-casa="oficial" aria-pressed="true">Oficial</button>
            <button type="button" data-casa="bolsa" aria-pressed="false">MEP</button>
            <button type="button" data-casa="blue" aria-pressed="false">Blue</button>
            <button type="button" data-casa="tarjeta" aria-pressed="false">Tarjeta</button>
          </div>
        </div>
        <output class="cv-out" id="cv-out" aria-live="polite">Cargando cotizaciones…</output>
        <p class="cv-meta" id="cv-meta"></p>
      </section>

      <div class="rc-two">
        <section class="tool" aria-labelledby="h-ar">
          <h2 id="h-ar" class="tool-h">Dólar hoy en Argentina</h2>
          <div class="tbl-wrap"><table class="tbl" id="cv-tabla-ar"><thead><tr><th>Tipo</th><th>Compra</th><th>Venta</th></tr></thead><tbody><tr><td colspan="3">Cargando…</td></tr></tbody></table></div>
        </section>
        <section class="tool" aria-labelledby="h-mx">
          <h2 id="h-mx" class="tool-h">Monedas frente al dólar y al peso mexicano</h2>
          <div class="tbl-wrap"><table class="tbl" id="cv-tabla-mx"><thead><tr><th>Moneda</th><th>1 USD =</th><th>1 MXN =</th></tr></thead><tbody><tr><td colspan="3">Cargando…</td></tr></tbody></table></div>
        </section>
      </div>
      <p class="cv-fuentes">Fuentes: dólar en Argentina de <a href="https://dolarapi.com" rel="noopener" target="_blank">DolarApi</a>; resto de las monedas de <a href="https://www.exchangerate-api.com" rel="noopener" target="_blank">Rates by Exchange Rate API</a>.</p>'''
    faqs = [
        ("¿Qué diferencia hay entre el dólar oficial, el MEP y el blue?", "El oficial es el que fija el mercado regulado por el Banco Central. El MEP (o dólar bolsa) se obtiene comprando y vendiendo bonos, de forma legal. El blue es el del mercado informal. El dólar tarjeta es el oficial más los impuestos que se cobran a las compras en el exterior."),
        ("¿Con qué dólar se calcula un peso argentino a otra moneda?", "Elegís el tipo de dólar arriba y el conversor pasa primero de pesos argentinos a dólares con esa cotización, y después de dólares a la moneda de destino."),
        ("¿Cada cuánto se actualizan las cotizaciones?", "El dólar en Argentina se actualiza varias veces por día. El resto de las monedas, una vez por día. Abajo del resultado ves la hora de la última actualización."),
        ("¿Sirve para operaciones de comercio exterior?", "Sirve como referencia. Para una operación real, usá la cotización que te informe tu banco o tu despachante el día de la operación."),
    ]
    return pagina_herramienta("conversor-de-monedas", cuerpo, faqs,
                              [("Primeros pasos para exportar de Argentina a México", "blog/primeros-pasos-para-exportar-de-argentina-a-mexico/"),
                               ("Incoterms explicados: FOB, CIF, EXW", "blog/incoterms-explicados-fob-cif-exw/")],
                              "Las cotizaciones son de referencia y pueden diferir de las de tu banco o casa de cambio.")


# ---------- 2. Calculadora financiera de exportación ----------
def exportacion():
    cuerpo = '''      <div class="tabs-tool" role="tablist" aria-label="Cálculos">
        <button type="button" role="tab" aria-selected="true" data-tab="fact">Factoraje</button>
        <button type="button" role="tab" aria-selected="false" data-tab="precio">Precio de exportación</button>
        <button type="button" role="tab" aria-selected="false" data-tab="destino">Precio puesto en destino</button>
      </div>

      <section class="tool split" data-tool="factoraje" data-panel="fact">
        <div class="inputs">
          <p class="tool-intro">El factoraje te adelanta el cobro de una factura de exportación a cambio de una comisión. Compará dos ofertas.</p>
          <label class="fld">Monto de la factura (USD)<input id="fa-monto" type="number" min="0" step="any" value="100000" inputmode="decimal"></label>
          <label class="fld">Plazo hasta el cobro (días)<input id="fa-dias" type="range" min="15" max="180" step="15" value="30"><span class="range-val" id="fa-dias-v">30 días</span></label>
          <div class="ofertas">
            <fieldset><legend>Oferta A</legend>
              <label class="fld">Anticipo (%)<input id="fa-a-ant" type="number" min="1" max="100" step="1" value="80"></label>
              <label class="fld">Tasa mensual (%)<input id="fa-a-tasa" type="number" min="0" step="0.05" value="2"></label>
            </fieldset>
            <fieldset><legend>Oferta B</legend>
              <label class="fld">Anticipo (%)<input id="fa-b-ant" type="number" min="1" max="100" step="1" value="90"></label>
              <label class="fld">Tasa mensual (%)<input id="fa-b-tasa" type="number" min="0" step="0.05" value="1.5"></label>
            </fieldset>
          </div>
        </div>
        <div class="results" id="fa-out" aria-live="polite"></div>
      </section>

      <section class="tool split" data-tool="precio-export" data-panel="precio" hidden>
        <div class="inputs">
          <p class="tool-intro">Partí del costo de tu producto y sumá los gastos de cada tramo. Todo en la misma moneda (por ejemplo, USD).</p>
          <div class="grid2">
            <label class="fld">Costo por unidad<input id="pe-costo" type="number" min="0" step="any" value="10"></label>
            <label class="fld">Cantidad de unidades<input id="pe-cant" type="number" min="1" step="1" value="1000"></label>
            <label class="fld">Margen de ganancia (%)<input id="pe-margen" type="number" min="0" step="0.5" value="25"></label>
            <label class="fld">Embalaje y etiquetado (total)<input id="pe-emb" type="number" min="0" step="any" value="300"></label>
            <label class="fld">Flete hasta el puerto (total)<input id="pe-flete-int" type="number" min="0" step="any" value="400"></label>
            <label class="fld">Despacho y gastos en origen (total)<input id="pe-desp" type="number" min="0" step="any" value="500"></label>
            <label class="fld">Derechos de exportación (%)<input id="pe-dex" type="number" min="0" step="0.5" value="0"><small>Si tu producto los paga en Argentina, se calculan sobre el valor FOB.</small></label>
            <label class="fld">Flete internacional (total)<input id="pe-flete" type="number" min="0" step="any" value="1800"></label>
            <label class="fld">Seguro de carga (% del CIF)<input id="pe-seg" type="number" min="0" step="0.05" value="0.5"></label>
          </div>
        </div>
        <div class="results" id="pe-out" aria-live="polite"></div>
      </section>

      <section class="tool split" data-tool="destino" data-panel="destino" hidden>
        <div class="inputs">
          <p class="tool-intro">Lo que le cuesta de verdad al comprador cuando la mercadería llega a su país. Usalo para negociar.</p>
          <div class="grid2">
            <label class="fld">Valor CIF de la mercadería<input id="pd-cif" type="number" min="0" step="any" value="15000"></label>
            <label class="fld">Cantidad de unidades<input id="pd-cant" type="number" min="1" step="1" value="1000"></label>
            <label class="fld">País de destino<select id="pd-pais"><option value="16">México (IVA 16%)</option><option value="21">Argentina (IVA 21%)</option><option value="19">Chile (IVA 19%)</option><option value="0">Estados Unidos (sin IVA federal)</option><option value="21">España (IVA 21%)</option><option value="">Otro</option></select></label>
            <label class="fld">Arancel de importación (%)<input id="pd-arancel" type="number" min="0" step="0.5" value="10"><small>Depende de la posición arancelaria y de los acuerdos entre países.</small></label>
            <label class="fld">IVA o impuesto de importación (%)<input id="pd-iva" type="number" min="0" step="0.5" value="16"></label>
            <label class="fld">Otros cargos aduaneros (%)<input id="pd-otros" type="number" min="0" step="0.05" value="0.8"><small>En México, por ejemplo, el DTA.</small></label>
            <label class="fld">Despachante, almacenaje y flete local (total)<input id="pd-gastos" type="number" min="0" step="any" value="900"></label>
          </div>
        </div>
        <div class="results" id="pd-out" aria-live="polite"></div>
      </section>'''
    faqs = [
        ("¿Qué es el factoraje de exportación?", "Es una forma de cobrar antes una factura que tu comprador del exterior te pagará más adelante. Una empresa te adelanta un porcentaje del monto y te cobra una comisión mensual por ese anticipo."),
        ("¿Qué diferencia hay entre el precio EXW, FOB y CIF?", "EXW es el precio en tu depósito. FOB incluye llevar la mercadería hasta el puerto y despacharla. CIF suma el flete internacional y el seguro hasta el puerto de destino. Cada uno corresponde a un Incoterm distinto."),
        ("¿Sobre qué valor se calcula el arancel de importación?", "En la mayoría de los países, incluido México, sobre el valor en aduana, que suele ser el CIF. El IVA de importación se calcula sobre el CIF más el arancel y los otros cargos."),
        ("¿Los resultados reemplazan a un despachante?", "No. Son una estimación para planificar y negociar. Los aranceles, impuestos y beneficios por acuerdos dependen de la posición arancelaria exacta de tu producto."),
    ]
    return pagina_herramienta("calculadora-de-exportacion", cuerpo, faqs,
                              [("Incoterms explicados: FOB, CIF, EXW", "blog/incoterms-explicados-fob-cif-exw/"),
                               ("Qué es la posición arancelaria", "blog/que-es-la-posicion-arancelaria/"),
                               ("Primeros pasos para exportar de Argentina a México", "blog/primeros-pasos-para-exportar-de-argentina-a-mexico/")],
                              "Cálculos de referencia. Confirmá aranceles, impuestos y costos con tu despachante antes de cotizar.")


# ---------- 3. Calculadora de carga ----------
def carga():
    cuerpo = '''      <section class="tool split" data-tool="carga">
        <div class="inputs">
          <p class="tool-intro">Cargá las medidas de una caja y cuántas vas a mandar.</p>
          <div class="grid3">
            <label class="fld">Largo (cm)<input id="cg-l" type="number" min="1" step="any" value="40"></label>
            <label class="fld">Ancho (cm)<input id="cg-a" type="number" min="1" step="any" value="30"></label>
            <label class="fld">Alto (cm)<input id="cg-h" type="number" min="1" step="any" value="25"></label>
          </div>
          <div class="grid2">
            <label class="fld">Peso por caja (kg)<input id="cg-p" type="number" min="0" step="any" value="8"></label>
            <label class="fld">Cantidad de cajas<input id="cg-n" type="number" min="1" step="1" value="50"></label>
          </div>
          <label class="chk-line"><input type="checkbox" id="cg-rot" checked> Las cajas se pueden girar y apoyar de costado</label>
        </div>
        <div class="results" id="cg-out" aria-live="polite"></div>
      </section>
      <section class="tool" aria-labelledby="h-cont">
        <h2 id="h-cont" class="tool-h">¿Cuántas cajas entran?</h2>
        <div class="tbl-wrap"><table class="tbl" id="cg-tabla"><thead><tr><th>Unidad de carga</th><th>Medidas internas</th><th>Cajas por volumen</th><th>Cajas por peso</th><th>Entran</th><th>Para tus cajas</th></tr></thead><tbody></tbody></table></div>
        <p class="tool-nota">Cálculo por acomodo en filas parejas, sin mezclar orientaciones. En la práctica, un buen estibado puede sumar algunas cajas más.</p>
      </section>'''
    faqs = [
        ("¿Qué es el peso volumétrico?", "Es el peso que las transportistas le asignan a un envío según el espacio que ocupa. Se calcula multiplicando largo por ancho por alto en centímetros y dividiendo por un factor: 6000 en carga aérea y 5000 en la mayoría de las paqueterías."),
        ("¿Me cobran el peso real o el volumétrico?", "El mayor de los dos. Por eso conviene usar cajas del tamaño justo: una caja grande y liviana paga como si fuera pesada."),
        ("¿Cómo se cobra el flete marítimo?", "En carga suelta (LCL) se cobra por metro cúbico o por tonelada, lo que sea mayor: una tonelada equivale a un metro cúbico. Si llenás un contenedor (FCL), pagás el contenedor completo."),
        ("¿Qué medidas tiene un contenedor de 20 y de 40 pies?", "Por dentro, un contenedor de 20 pies mide unos 5,9 × 2,35 × 2,39 m (33 m³) y uno de 40 pies, unos 12 × 2,35 × 2,39 m (67 m³). El de 40 High Cube tiene 30 cm más de alto."),
    ]
    return pagina_herramienta("calculadora-de-carga", cuerpo, faqs,
                              [("Primeros pasos para exportar de Argentina a México", "blog/primeros-pasos-para-exportar-de-argentina-a-mexico/"),
                               ("Incoterms explicados: FOB, CIF, EXW", "blog/incoterms-explicados-fob-cif-exw/")],
                              "Medidas y límites de referencia. Cada transportista y naviera tiene sus propios máximos.")


# ---------- 4. Calculadora de precio y margen ----------
def margen():
    cuerpo = '''      <div class="tabs-tool" role="tablist" aria-label="Modo">
        <button type="button" role="tab" aria-selected="true" data-tab="gano">Tengo el precio: ¿cuánto gano?</button>
        <button type="button" role="tab" aria-selected="false" data-tab="pongo">Quiero ganar: ¿qué precio pongo?</button>
      </div>
      <section class="tool split" data-tool="margen">
        <div class="inputs">
          <label class="fld">Dónde vendés<select id="mg-pais">
            <option value="21">Argentina, discriminando IVA (21%)</option>
            <option value="16">México, con IVA (16%)</option>
            <option value="0">Sin IVA (monotributo, RESICO u otro régimen)</option>
          </select></label>
          <div class="grid2">
            <label class="fld">Costo del producto<input id="mg-costo" type="number" min="0" step="any" value="5000"><small>Sin IVA.</small></label>
            <label class="fld" data-modo="gano">Precio de venta al público<input id="mg-precio" type="number" min="0" step="any" value="12000"><small>Lo que paga el cliente, con IVA.</small></label>
            <label class="fld" data-modo="pongo" hidden>Ganancia que querés (%)<input id="mg-objetivo" type="number" min="0" max="90" step="1" value="30"><small>Sobre el precio sin IVA.</small></label>
            <label class="fld">Comisión del marketplace o de la pasarela (%)<input id="mg-com" type="number" min="0" step="0.1" value="13"><small>Sobre el precio final.</small></label>
            <label class="fld">Cargo fijo por venta<input id="mg-fijo" type="number" min="0" step="any" value="0"></label>
            <label class="fld">Envío a tu cargo<input id="mg-envio" type="number" min="0" step="any" value="0"></label>
            <label class="fld">Empaque y otros gastos<input id="mg-otros" type="number" min="0" step="any" value="200"></label>
          </div>
        </div>
        <div class="results" id="mg-out" aria-live="polite"></div>
      </section>'''
    faqs = [
        ("¿Qué diferencia hay entre margen y markup?", "El margen es la ganancia como porcentaje del precio de venta. El markup es la ganancia como porcentaje del costo. Un producto que cuesta 100 y se vende a 150 tiene un markup del 50% y un margen del 33%."),
        ("¿Por qué la comisión se calcula sobre el precio con IVA?", "Porque la mayoría de los marketplaces y pasarelas de pago cobran su comisión sobre el total que paga el cliente."),
        ("¿Cómo se trata el IVA en el cálculo?", "Si discriminás IVA, la parte de IVA del precio no es tuya: se la pagás al Estado. La calculadora la descuenta. Es un cálculo simplificado que no considera el IVA que recuperás de tus compras; para eso, consultá a tu contador."),
        ("¿Qué comisión cobra cada marketplace?", "Cambia según la plataforma, la categoría y el plan. Revisá la tabla vigente de la tuya y cargala en el campo de comisión."),
    ]
    return pagina_herramienta("calculadora-de-precio-y-margen", cuerpo, faqs,
                              [("Cómo usar Oportunidades Globales", "blog/como-usar-la-mesa-de-negociacion/")],
                              "Cálculo simplificado de referencia. Para tu situación impositiva, consultá a tu contador.")


# ---------- 5. Tabla de talles ----------
CALZADO_M = [  # cm, MX, US, EU, AR
    (22, "22", "5", "35", "34"), (22.5, "22.5", "5.5", "35.5", "34.5"), (23, "23", "6", "36", "35"),
    (23.5, "23.5", "6.5", "37", "36"), (24, "24", "7", "37.5", "36.5"), (24.5, "24.5", "7.5", "38", "37"),
    (25, "25", "8", "38.5", "37.5"), (25.5, "25.5", "8.5", "39", "38"), (26, "26", "9", "40", "39"),
    (26.5, "26.5", "9.5", "40.5", "39.5"), (27, "27", "10", "41", "40")]
CALZADO_H = [
    (24, "24", "6", "39", "38"), (24.5, "24.5", "6.5", "39.5", "38.5"), (25, "25", "7", "40", "39"),
    (25.5, "25.5", "7.5", "40.5", "39.5"), (26, "26", "8", "41", "40"), (26.5, "26.5", "8.5", "42", "41"),
    (27, "27", "9", "42.5", "41.5"), (27.5, "27.5", "9.5", "43", "42"), (28, "28", "10", "44", "43"),
    (28.5, "28.5", "10.5", "44.5", "43.5"), (29, "29", "11", "45", "44"), (30, "30", "12", "46.5", "45.5")]
ROPA_M = [  # letra, AR, MX, US, EU, busto, cintura, cadera
    ("XS", "1 · 36", "ECH · 3", "0–2", "34", "80–84", "62–66", "86–90"),
    ("S", "2 · 38–40", "CH · 5", "4–6", "36–38", "85–89", "67–71", "91–95"),
    ("M", "3 · 42", "M · 7–9", "8–10", "40", "90–94", "72–76", "96–100"),
    ("L", "4 · 44–46", "G · 11–13", "12–14", "42–44", "95–101", "77–83", "101–107"),
    ("XL", "5 · 48", "EG · 15", "16", "46", "102–108", "84–90", "108–114"),
    ("XXL", "6 · 50", "EEG · 17", "18–20", "48–50", "109–115", "91–97", "115–121")]
ROPA_H = [  # letra, AR, MX, US, EU, pecho, cintura, cintura pulgadas
    ("XS", "1 · 44", "ECH · 32", "34", "44", "84–88", "70–74", "28"),
    ("S", "2 · 46", "CH · 34", "36", "46", "89–94", "75–80", "30"),
    ("M", "3 · 48", "M · 36", "38–40", "48–50", "95–102", "81–88", "32"),
    ("L", "4 · 50", "G · 38", "42–44", "52–54", "103–110", "89–96", "34–36"),
    ("XL", "5 · 52", "EG · 40", "46", "56", "111–118", "97–104", "38"),
    ("XXL", "6 · 54", "EEG · 42", "48–50", "58–60", "119–126", "105–112", "40–42")]


def tabla(cab, filas, cls=""):
    th = "".join(f"<th>{esc(c)}</th>" for c in cab)
    trs = "".join("<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in f) + "</tr>" for f in filas)
    return f'<div class="tbl-wrap"><table class="tbl {cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def talles():
    datos = {"m": [list(map(str, r)) for r in CALZADO_M], "h": [list(map(str, r)) for r in CALZADO_H]}
    cab_c = ["Largo del pie (cm)", "México", "Estados Unidos", "Europa", "Argentina"]
    cuerpo = f'''      <section class="tool split" data-tool="pie">
        <div class="inputs">
          <h2 class="tool-h">¿Qué número calzás?</h2>
          <p class="tool-intro">Pará sobre una hoja, marcá el talón y la punta del dedo más largo y medí la distancia en centímetros.</p>
          <div class="seg" role="radiogroup" aria-label="Calzado de">
            <button type="button" data-pie="m" aria-pressed="true">Mujer</button>
            <button type="button" data-pie="h" aria-pressed="false">Hombre</button>
          </div>
          <label class="fld">Largo de tu pie (cm)<input id="tl-cm" type="number" min="18" max="33" step="0.1" value="24"></label>
        </div>
        <div class="results" id="tl-out" aria-live="polite"></div>
      </section>
      <script>window.TALLES_PIE = {json.dumps(datos)};</script>

      <div class="tabs-tool" role="tablist" aria-label="Tablas">
        <button type="button" role="tab" aria-selected="true" data-tab="cm">Calzado mujer</button>
        <button type="button" role="tab" aria-selected="false" data-tab="ch">Calzado hombre</button>
        <button type="button" role="tab" aria-selected="false" data-tab="rm">Ropa mujer</button>
        <button type="button" role="tab" aria-selected="false" data-tab="rh">Ropa hombre</button>
      </div>
      <section class="tool" data-panel="cm">{tabla(cab_c, CALZADO_M, "hl")}</section>
      <section class="tool" data-panel="ch" hidden>{tabla(cab_c, CALZADO_H, "hl")}</section>
      <section class="tool" data-panel="rm" hidden>{tabla(["Talle", "Argentina", "México", "Estados Unidos", "Europa", "Busto (cm)", "Cintura (cm)", "Cadera (cm)"], ROPA_M, "hl")}</section>
      <section class="tool" data-panel="rh" hidden>{tabla(["Talle", "Argentina", "México", "Estados Unidos", "Europa", "Pecho (cm)", "Cintura (cm)", "Pantalón (pulgadas)"], ROPA_H, "hl")}</section>'''
    faqs = [
        ("¿Cómo convierto un número de calzado de Argentina a México?", "México numera el calzado por el largo del pie en centímetros. Medí tu pie y buscá la fila con ese largo: ahí ves el número de Argentina, México, Estados Unidos y Europa."),
        ("¿El talle argentino es igual al europeo?", "Se parecen, pero el argentino suele ser un número menos que el europeo. Un 37 de Argentina equivale aproximadamente a un 38 europeo."),
        ("¿Qué significan CH, G y EG en México?", "Son los talles de ropa con letras en México: CH es chico (S), M es mediano, G es grande (L), EG es extra grande (XL) y EEG es doble extra grande (XXL)."),
        ("¿Las tablas sirven para todas las marcas?", "Son una guía. Cada marca tiene su propia horma: si está entre dos talles, revisá la tabla del vendedor o elegí el más grande."),
    ]
    return pagina_herramienta("tabla-de-talles", cuerpo, faqs,
                              [("Guía de talles: cómo medirte para acertar en tu compra", "blog/guia-de-talles-como-medirte/")],
                              "Equivalencias orientativas. Las medidas pueden variar según la marca y el modelo.")


# ---------- 6. Conversor de nomenclatura dental ----------
def dental():
    cuerpo = '''      <section class="tool" data-tool="dental">
        <div class="dn-top">
          <div class="seg" role="radiogroup" aria-label="Dentición">
            <button type="button" data-dent="p" aria-pressed="true">Permanente (adultos)</button>
            <button type="button" data-dent="t" aria-pressed="false">Temporal (de leche)</button>
          </div>
          <form class="dn-buscar" id="dn-form">
            <label class="fld">Sistema<select id="dn-sis"><option value="fdi">FDI (ISO 3950)</option><option value="uni">Universal (ADA)</option></select></label>
            <label class="fld">Número o letra<input id="dn-in" maxlength="3" placeholder="Ej.: 36, 19 o K" autocomplete="off"></label>
            <button class="dn-go" type="submit">Convertir</button>
          </form>
        </div>
        <p class="tool-intro" style="margin:14px 0 6px">Tocá un diente del odontograma o escribí su número. Vista de frente al paciente: su derecha queda a tu izquierda.</p>
        <div class="dn-wrap">
          <div class="odonto" id="dn-odonto" aria-label="Odontograma"></div>
          <div class="results" id="dn-out" aria-live="polite"></div>
        </div>
      </section>
      <div class="tabs-tool" role="tablist" aria-label="Tablas">
        <button type="button" role="tab" aria-selected="true" data-tab="tp">Tabla permanente</button>
        <button type="button" role="tab" aria-selected="false" data-tab="tt">Tabla temporal</button>
      </div>
      <section class="tool" data-panel="tp"><div class="tbl-wrap" id="dn-tp"></div></section>
      <section class="tool" data-panel="tt" hidden><div class="tbl-wrap" id="dn-tt"></div></section>'''
    faqs = [
        ("¿Qué es el sistema FDI?", "Es el sistema de dos dígitos de la Federación Dental Internacional (norma ISO 3950), el más usado en Argentina, México y casi todo el mundo. El primer dígito indica el cuadrante (1 a 4 en dientes permanentes, 5 a 8 en temporales) y el segundo, el diente contando desde la línea media."),
        ("¿Qué es el sistema Universal?", "Es el sistema de la Asociación Dental Americana, usado sobre todo en Estados Unidos. Numera los dientes permanentes del 1 al 32, empezando por el tercer molar superior derecho, y los temporales con letras de la A a la T."),
        ("¿Cómo se escribe la notación de Palmer?", "Palmer usa un número del 1 al 8 (o una letra de la A a la E en dientes temporales) dentro de una escuadra que marca el cuadrante. Acá la mostramos con los símbolos ┘ └ ┐ ┌, que representan esa escuadra."),
        ("¿El 36 FDI qué diente es?", "Es el primer molar inferior izquierdo. En el sistema Universal es el 19 y en Palmer, ┌6."),
    ]
    return pagina_herramienta("conversor-de-nomenclatura-dental", cuerpo, faqs, [],
                              "Herramienta de referencia. Verificá siempre la notación que usa cada historia clínica o laboratorio.")


# ---------- 7. Diferencia horaria ----------
ZONAS = [
    ("América", [("Buenos Aires, Argentina", "America/Argentina/Buenos_Aires"), ("Ciudad de México, México", "America/Mexico_City"),
                 ("Cancún, México", "America/Cancun"), ("Tijuana, México", "America/Tijuana"), ("Santiago, Chile", "America/Santiago"),
                 ("Montevideo, Uruguay", "America/Montevideo"), ("Asunción, Paraguay", "America/Asuncion"), ("São Paulo, Brasil", "America/Sao_Paulo"),
                 ("Lima, Perú", "America/Lima"), ("Bogotá, Colombia", "America/Bogota"), ("Caracas, Venezuela", "America/Caracas"),
                 ("La Paz, Bolivia", "America/La_Paz"), ("Quito, Ecuador", "America/Guayaquil"), ("Panamá", "America/Panama"),
                 ("San José, Costa Rica", "America/Costa_Rica"), ("Santo Domingo, Rep. Dominicana", "America/Santo_Domingo"),
                 ("La Habana, Cuba", "America/Havana"), ("Miami / Nueva York, EE. UU.", "America/New_York"), ("Chicago, EE. UU.", "America/Chicago"),
                 ("Denver, EE. UU.", "America/Denver"), ("Los Ángeles, EE. UU.", "America/Los_Angeles"), ("Toronto, Canadá", "America/Toronto"),
                 ("Vancouver, Canadá", "America/Vancouver")]),
    ("Europa", [("Madrid, España", "Europe/Madrid"), ("Canarias, España", "Atlantic/Canary"), ("Lisboa, Portugal", "Europe/Lisbon"),
                ("Londres, Reino Unido", "Europe/London"), ("París, Francia", "Europe/Paris"), ("Roma, Italia", "Europe/Rome"),
                ("Berlín, Alemania", "Europe/Berlin"), ("Ámsterdam, Países Bajos", "Europe/Amsterdam"), ("Zúrich, Suiza", "Europe/Zurich"),
                ("Atenas, Grecia", "Europe/Athens"), ("Estambul, Turquía", "Europe/Istanbul"), ("Moscú, Rusia", "Europe/Moscow")]),
    ("Asia y Oceanía", [("Dubái, Emiratos Árabes", "Asia/Dubai"), ("Tel Aviv, Israel", "Asia/Jerusalem"), ("Nueva Delhi, India", "Asia/Kolkata"),
                        ("Bangkok, Tailandia", "Asia/Bangkok"), ("Singapur", "Asia/Singapore"), ("Shanghái / Pekín, China", "Asia/Shanghai"),
                        ("Hong Kong", "Asia/Hong_Kong"), ("Tokio, Japón", "Asia/Tokyo"), ("Seúl, Corea del Sur", "Asia/Seoul"),
                        ("Sídney, Australia", "Australia/Sydney"), ("Auckland, Nueva Zelanda", "Pacific/Auckland")]),
    ("África", [("El Cairo, Egipto", "Africa/Cairo"), ("Marrakech, Marruecos", "Africa/Casablanca"), ("Ciudad del Cabo, Sudáfrica", "Africa/Johannesburg"),
                ("Nairobi, Kenia", "Africa/Nairobi")]),
]


def horario():
    opts = "".join(f'<optgroup label="{esc(g)}">' + "".join(f'<option value="{z}">{esc(n)}</option>' for n, z in xs) + "</optgroup>" for g, xs in ZONAS)
    cuerpo = f'''      <section class="tool" data-tool="horario">
        <div class="hz-row">
          <div class="hz-col">
            <label class="fld">Dónde estás<select id="hz-de"><option value="">Mi ubicación (automático)</option>{opts}</select></label>
            <div class="hz-reloj" id="hz-r1"></div>
          </div>
          <button type="button" class="cv-swap" id="hz-swap" aria-label="Invertir">⇄</button>
          <div class="hz-col">
            <label class="fld">Adónde vas<select id="hz-a">{opts}</select></label>
            <div class="hz-reloj" id="hz-r2"></div>
          </div>
        </div>
        <div class="hz-dif" id="hz-dif" aria-live="polite"></div>
      </section>
      <section class="tool">
        <h2 class="tool-h">Planificá tus llamadas</h2>
        <p class="tool-intro">Si allá son estas horas, acá son:</p>
        <div class="tbl-wrap"><table class="tbl" id="hz-tabla"></table></div>
      </section>'''
    faqs = [
        ("¿La diferencia horaria cambia durante el año?", "Puede cambiar. Muchos países de Europa y América del Norte adelantan una hora en verano. Argentina y México (salvo algunas zonas de frontera) no cambian la hora. La herramienta tiene en cuenta estos cambios automáticamente."),
        ("¿Cómo sabe la herramienta dónde estoy?", "Usa la zona horaria configurada en tu teléfono o computadora. No pide tu ubicación ni la guarda."),
        ("¿Cuántas horas de diferencia hay entre Argentina y México?", "Depende de la época: la Ciudad de México está entre 2 y 3 horas detrás de Buenos Aires. Elegí las dos ciudades y la herramienta te muestra la diferencia de hoy."),
    ]
    return pagina_herramienta("diferencia-horaria", cuerpo, faqs, [],
                              "Calculado en tu navegador con la base de zonas horarias oficial (IANA).")


# ---------- 8. Conversor de unidades ----------
def unidades():
    cuerpo = '''      <section class="tool" data-tool="unidades">
        <div class="seg un-tipos" role="radiogroup" aria-label="Magnitud">
          <button type="button" data-u="longitud" aria-pressed="true">Distancia</button>
          <button type="button" data-u="peso" aria-pressed="false">Peso</button>
          <button type="button" data-u="volumen" aria-pressed="false">Volumen</button>
          <button type="button" data-u="temperatura" aria-pressed="false">Temperatura</button>
          <button type="button" data-u="velocidad" aria-pressed="false">Velocidad</button>
          <button type="button" data-u="superficie" aria-pressed="false">Superficie</button>
        </div>
        <div class="cv-row" style="margin-top:16px">
          <label class="fld grow">Valor<input id="un-v" type="number" step="any" value="1" inputmode="decimal"></label>
          <label class="fld">De<select id="un-de"></select></label>
          <button type="button" class="cv-swap" id="un-swap" aria-label="Invertir unidades">⇄</button>
          <label class="fld">A<select id="un-a"></select></label>
        </div>
        <div class="cv-out" id="un-out" aria-live="polite"></div>
      </section>
      <section class="tool">
        <h2 class="tool-h">Equivalencias rápidas para viajar</h2>
        <div class="tbl-wrap"><table class="tbl" id="un-tabla"></table></div>
      </section>'''
    faqs = [
        ("¿Qué países usan millas y libras?", "Estados Unidos usa millas, libras, galones y grados Fahrenheit. El Reino Unido usa millas en las rutas y pintas para la cerveza, pero el resto en sistema métrico. Casi todo el resto del mundo, incluidos Argentina y México, usa el sistema métrico."),
        ("¿Cuántos kilómetros es una milla?", "Una milla son 1,609 kilómetros. Un truco rápido: multiplicá las millas por 1,6."),
        ("¿Cómo paso de Fahrenheit a Celsius?", "Restá 32 y multiplicá por 5/9. Por ejemplo, 77 °F son 25 °C."),
    ]
    return pagina_herramienta("conversor-de-unidades", cuerpo, faqs, [], "Conversiones exactas con los factores oficiales del Sistema Internacional.")


# ---------- 9. Enchufes y corriente eléctrica ----------
CORRIENTE = [
    ("Argentina", 220, "50", "C, I"), ("México", 127, "60", "A, B"), ("Estados Unidos", 120, "60", "A, B"), ("Canadá", 120, "60", "A, B"),
    ("Chile", 220, "50", "C, L"), ("Uruguay", 220, "50", "C, F, I, L"), ("Paraguay", 220, "50", "C"), ("Brasil", 127, "60", "C, N"),
    ("Perú", 220, "60", "A, B, C"), ("Colombia", 110, "60", "A, B"), ("Bolivia", 230, "50", "A, C"), ("Ecuador", 120, "60", "A, B"),
    ("Venezuela", 120, "60", "A, B"), ("Costa Rica", 120, "60", "A, B"), ("Panamá", 120, "60", "A, B"), ("República Dominicana", 120, "60", "A, B"),
    ("Cuba", 110, "60", "A, B, C, L"), ("España", 230, "50", "C, F"), ("Portugal", 230, "50", "C, F"), ("Francia", 230, "50", "C, E"),
    ("Italia", 230, "50", "C, F, L"), ("Alemania", 230, "50", "C, F"), ("Países Bajos", 230, "50", "C, F"), ("Suiza", 230, "50", "C, J"),
    ("Reino Unido", 230, "50", "G"), ("Grecia", 230, "50", "C, F"), ("Turquía", 230, "50", "C, F"), ("Emiratos Árabes Unidos", 230, "50", "G"),
    ("Israel", 230, "50", "C, H"), ("India", 230, "50", "C, D, M"), ("Tailandia", 230, "50", "A, B, C, O"), ("China", 220, "50", "A, C, I"),
    ("Japón", 100, "50/60", "A, B"), ("Corea del Sur", 220, "60", "C, F"), ("Singapur", 230, "50", "G"), ("Australia", 230, "50", "I"),
    ("Nueva Zelanda", 230, "50", "I"), ("Egipto", 220, "50", "C, F"), ("Marruecos", 220, "50", "C, E"), ("Sudáfrica", 230, "50", "C, D, M, N"),
]
TIPOS_ENCHUFE = {
    "A": "dos patas planas paralelas", "B": "dos patas planas y una redonda (tierra)", "C": "dos patas redondas finas (europeo)",
    "D": "tres patas redondas en triángulo", "E": "dos patas redondas y orificio de tierra", "F": "dos patas redondas con tierra lateral (Schuko)",
    "G": "tres patas rectangulares (británico)", "H": "tres patas en V (Israel)", "I": "dos o tres patas planas en V (Argentina, Australia, China)",
    "J": "tres patas redondas (Suiza)", "L": "tres patas redondas en línea (Italia, Chile)", "M": "tres patas redondas grandes",
    "N": "tres patas redondas (Brasil)", "O": "tres patas redondas (Tailandia)",
}


def enchufes():
    opts = "".join(f'<option>{esc(p)}</option>' for p, *_ in CORRIENTE)
    datos = {p: {"v": v, "hz": hz, "t": [t.strip() for t in ts.split(",")]} for p, v, hz, ts in CORRIENTE}
    filas = [(p, f"{v} V", f"{hz} Hz", ts) for p, v, hz, ts in CORRIENTE]
    cuerpo = f'''      <section class="tool" data-tool="enchufes">
        <div class="hz-row">
          <label class="fld">Tu país<select id="en-de">{opts}</select></label>
          <button type="button" class="cv-swap" id="en-swap" aria-label="Invertir">⇄</button>
          <label class="fld">Tu destino<select id="en-a">{opts}</select></label>
        </div>
        <div class="en-out" id="en-out" aria-live="polite"></div>
      </section>
      <script>window.CORRIENTE = {json.dumps(datos, ensure_ascii=False)}; window.TIPOS_ENCHUFE = {json.dumps(TIPOS_ENCHUFE, ensure_ascii=False)};</script>
      <section class="tool">
        <h2 class="tool-h">Corriente y enchufes por país</h2>
        {tabla(["País", "Voltaje", "Frecuencia", "Tipos de enchufe"], filas)}
      </section>'''
    faqs = [
        ("¿Qué diferencia hay entre adaptador y transformador?", "El adaptador solo cambia la forma del enchufe para que entre en el tomacorriente. El transformador (o conversor) cambia el voltaje: hace falta si tu aparato funciona solo con 110-127 V y viajás a un país de 220-240 V, o al revés."),
        ("¿Mi cargador necesita transformador?", "Casi nunca. Los cargadores de celulares, notebooks y cámaras suelen decir 'INPUT 100-240V': funcionan en todo el mundo y solo necesitan adaptador. Revisá la etiqueta del cargador antes de viajar."),
        ("¿Qué aparatos suelen necesitar transformador?", "Los de mucho consumo que no son de doble voltaje: secadores y planchitas de pelo, afeitadoras viejas o pavas eléctricas. Muchos tienen una perilla para elegir el voltaje."),
    ]
    return pagina_herramienta("enchufes-y-corriente", cuerpo, faqs, [], "Datos orientativos. En algunos hoteles hay tomacorrientes universales; ante la duda, llevá un adaptador universal.")


# =====================================================================
# Calculadoras, tanda 1 (diciembre de 2026)
# =====================================================================
REVISION = "17/12/2026"   # fecha de la última revisión de textos, fuentes y valores de referencia
LINK_ARCA = '<a href="https://www.arca.gob.ar/" target="_blank" rel="noopener">ARCA (arca.gob.ar)</a>'
LINK_BCRA = '<a href="https://www.bcra.gob.ar/" target="_blank" rel="noopener">BCRA (bcra.gob.ar)</a>'
LINK_DOLARAPI = '<a href="https://dolarapi.com" target="_blank" rel="noopener">DolarApi</a>'


def como_html(parrafos, formula=""):
    """Sección "Cómo se calcula": la fórmula en palabras."""
    ps = "".join(f"<p>{x}</p>" for x in parrafos)
    f = f'<p class="rc-formula">{formula}</p>' if formula else ""
    return f'''      <section class="tool rc-como" aria-labelledby="como-h">
        <h2 id="como-h" class="tool-h">Cómo se calcula</h2>
        {f}{ps}
      </section>
'''


def productos_relacionados(d, titulo, filtros, ver_url, ver_txt, maximo=4):
    """Productos de la Tienda (propios publicados y de afiliados de Mercado Libre) para mostrar debajo del resultado.
    `filtros`: lista de (categoría, subcategoría o None), en orden de prioridad. Reusa las tarjetas de Viajes.
    Si todavía no hay productos cargados, queda un enlace a la categoría de la Tienda."""
    try:
        cat = json.load(open(os.path.join(AQUI, "tienda", "catalogo.json"), encoding="utf-8"))
    except Exception:
        cat = {}
    todos = ([dict(x, _af=False) for x in cat.get("productos", []) if x.get("estado") == "Publicado" and x.get("tienda_ar")]
             + [dict(x, _af=True) for x in cat.get("afiliados", []) if x.get("tienda_ar") and x.get("url_afiliado")])
    elegidos = []
    for c, sub in filtros:
        for x in todos:
            if x.get("categoria") == c and (sub is None or x.get("subcategoria") == sub) and x not in elegidos:
                elegidos.append(x)
    elegidos = elegidos[:maximo]
    ver = f'<a class="rc-prods-ver" href="{rel(d, ver_url)}">{esc(ver_txt)} →</a>'
    if not elegidos:
        return f'''      <section class="rc-prods vacio" aria-label="Productos relacionados"><p><b>{esc(titulo)}</b></p>{ver}</section>
'''
    import construir_viajes as cv
    tarjetas = "".join(cv.mini_prod(x, d) for x in elegidos)
    nota = '<p class="rc-prods-nota">Algunos enlaces son de afiliados: si comprás, Umarti Origen puede recibir una comisión, sin costo extra para vos.</p>' if any(x["_af"] for x in elegidos) else ""
    return f'''      <section class="rc-prods" aria-labelledby="prods-h">
        <div class="rc-prods-head"><h2 id="prods-h">{esc(titulo)}</h2>{ver}</div>
        <div class="rc-prods-grid">{tarjetas}</div>
        {nota}
      </section>
'''


# ---------- 10. Impuestos por compras en el exterior ----------
def impuestos_exterior():
    cuerpo = f'''      <section class="tool split" data-tool="imp-exterior">
        <div class="inputs">
          <p class="tool-intro">Cargá lo que figura en el carrito de Temu, Shein, Amazon u otra tienda del exterior, en dólares. Los impuestos y la franquicia cambian seguido: completalos con los valores vigentes de ARCA.</p>
          <div class="grid2">
            <label class="fld">Precio de los productos (USD)<input id="ie-precio" type="number" min="0" step="any" value="120" inputmode="decimal"></label>
            <label class="fld">Envío internacional (USD)<input id="ie-envio" type="number" min="0" step="any" value="15" inputmode="decimal"></label>
          </div>
          <fieldset class="rc-fs"><legend>Valores vigentes (completalos)</legend>
            <div class="grid2">
              <label class="fld">Franquicia por envío (USD)<input id="ie-franq" type="number" min="0" step="any" placeholder="Valor vigente en ARCA" inputmode="decimal"><small>Monto que no paga tributos de importación. Si no aplica, dejalo vacío.</small></label>
              <label class="fld">Tributos sobre lo que supera la franquicia (%)<input id="ie-trib" type="number" min="0" step="any" placeholder="Valor vigente en ARCA" inputmode="decimal"><small>Derechos o tributo del régimen por el que entra el envío.</small></label>
              <label class="fld">IVA (%)<input id="ie-iva" type="number" min="0" step="any" placeholder="Valor vigente en ARCA" inputmode="decimal"></label>
              <label class="fld">El IVA se calcula sobre<select id="ie-iva-base"><option value="exc">Lo que supera la franquicia</option><option value="tot">El valor total del envío</option></select></label>
              <label class="fld">Gastos del courier o del correo (USD)<input id="ie-gastos" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Gestión aduanera, entrega u otros cargos.</small></label>
              <label class="fld">Tipo de cambio (pesos por dólar)<input id="ie-tc" type="number" min="0" step="any" placeholder="Cargando…" inputmode="decimal"><small id="ie-tc-nota">Se completa con el dólar oficial de referencia; podés cambiarlo.</small></label>
            </div>
            <label class="chk-line"><input type="checkbox" id="ie-tarjeta"> Pago con tarjeta en pesos y hay percepción sobre consumos en dólares</label>
            <label class="fld" id="ie-perc-fld" hidden>Percepción sobre el consumo con tarjeta (%)<input id="ie-perc" type="number" min="0" step="any" placeholder="Valor vigente en ARCA o en tu banco" inputmode="decimal"><small>Suele ser un pago a cuenta de otros impuestos: revisá si podés recuperarlo.</small></label>
          </fieldset>
        </div>
        <div class="results" id="ie-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Primero se suma el precio de los productos y el envío: ese es el valor del envío en dólares. Si hay franquicia, a ese valor se le resta la franquicia y lo que queda es el <b>excedente</b>. Los tributos de importación se calculan sobre el excedente.",
        "El IVA se calcula sobre el excedente más los tributos, o sobre el valor total, según cómo lo indique la norma vigente. Después se suman los gastos del courier y todo se pasa a pesos con el tipo de cambio. Si pagás con tarjeta en pesos y corresponde una percepción, se calcula sobre el consumo en pesos.",
    ], "Total = productos + envío + tributos sobre el excedente + IVA + gastos del courier (+ percepción, si corresponde)")
    fuentes = (f"Última revisión: {REVISION}. Los valores de franquicia, tributos, IVA y percepciones no vienen cargados a propósito: "
               f"las reglas de los envíos courier y postales cambiaron varias veces. Consultalos en el sitio oficial de {LINK_ARCA}. "
               f"Tipo de cambio de referencia: dólar oficial informado por {LINK_DOLARAPI} (fuente no oficial); el oficial lo publica el {LINK_BCRA}.")
    faqs = [
        ("¿Cómo sé cuánto voy a pagar de impuestos por una compra en Temu o Shein?", "Sumá el precio y el envío en dólares, restá la franquicia si corresponde y aplicá los tributos e IVA vigentes. La calculadora hace esa cuenta con los valores que cargás. Antes de pagar, fijate también en el carrito si la tienda ya incluye los impuestos."),
        ("¿Por qué la calculadora no trae los porcentajes cargados?", "Porque la franquicia, los tributos y el cupo de envíos del régimen courier cambiaron varias veces y un número viejo te puede dar un resultado equivocado. Consultá los valores vigentes en arca.gob.ar y cargalos en los campos."),
        ("¿La franquicia se calcula sobre el precio con o sin envío?", "Depende de la norma vigente y del régimen por el que entra el paquete. Si la franquicia se aplica solo al valor del producto, cargá el envío en cero y sumalo como gasto del courier."),
        ("¿Conviene comprar el mismo producto en Argentina?", "Muchas veces sí, sobre todo en productos voluminosos, con garantía o que necesitás rápido. Compará el total de la calculadora con el precio local con envío incluido."),
    ]
    return pagina_herramienta("calculadora-de-impuestos-por-compras-en-el-exterior", cuerpo, faqs,
                              [("Cómo comprar en Temu, Shein o Amazon desde Argentina sin sorpresas", "blog/como-comprar-en-temu-shein-o-amazon-desde-argentina/"),
                               ("Qué es la posición arancelaria", "blog/que-es-la-posicion-arancelaria/")],
                              "Resultado orientativo, calculado con los valores que cargás. No reemplaza la liquidación del courier, del correo ni de la aduana.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-dolar-tarjeta", "conversor-de-monedas"))


# ---------- 11. Dólar tarjeta ----------
def dolar_tarjeta():
    cuerpo = f'''      <section class="tool split" data-tool="dolar-tarjeta">
        <div class="inputs">
          <p class="tool-intro">Para suscripciones (streaming, apps, juegos), compras en tiendas del exterior o gastos de viaje pagados con tarjeta en pesos.</p>
          <div class="grid2">
            <label class="fld">Consumo en dólares (USD)<input id="dt-monto" type="number" min="0" step="any" value="20" inputmode="decimal"></label>
            <label class="fld">Dólar oficial (pesos por dólar)<input id="dt-tc" type="number" min="0" step="any" placeholder="Cargando…" inputmode="decimal"><small id="dt-tc-nota">Se completa con el dólar oficial de referencia; usá el de tu banco si lo tenés.</small></label>
          </div>
          <fieldset class="rc-fs"><legend>Percepciones e impuestos (completalos)</legend>
            <div class="grid2">
              <label class="fld">Percepciones sobre consumos en dólares (%)<input id="dt-perc" type="number" min="0" step="any" placeholder="Valor vigente en ARCA o en tu banco" inputmode="decimal"><small>Si hay más de una, sumalas.</small></label>
              <label class="fld">IVA por servicios digitales del exterior (%)<input id="dt-iva" type="number" min="0" step="any" placeholder="Valor vigente en ARCA" inputmode="decimal"><small>Solo si es un servicio digital (streaming, apps). Si la empresa ya lo cobra en el precio, dejalo vacío.</small></label>
              <label class="fld">Impuesto provincial (%)<input id="dt-iibb" type="number" min="0" step="any" placeholder="Si tu provincia lo cobra" inputmode="decimal"><small>Algunas provincias cobran Ingresos Brutos sobre servicios digitales.</small></label>
            </div>
          </fieldset>
        </div>
        <div class="results" id="dt-out" aria-live="polite"></div>
      </section>
      <p class="cv-fuentes" id="dt-ref"></p>
'''
    como = como_html([
        "El consumo en dólares se pasa a pesos con el dólar oficial. Sobre ese monto en pesos se aplican las percepciones y, si es un servicio digital del exterior, el IVA y el impuesto provincial que correspondan.",
        "El resultado es lo que vas a ver en el resumen de la tarjeta si pagás en pesos. Si pagás el resumen con dólares propios, en general no se aplican las percepciones: consultá a tu banco.",
    ], "Total en pesos = dólares × dólar oficial × (1 + percepciones % + IVA % + impuesto provincial %)")
    fuentes = (f"Última revisión: {REVISION}. Las percepciones e impuestos no vienen cargados porque cambian con frecuencia: consultá los vigentes en {LINK_ARCA} o con tu banco. "
               f"Dólar oficial de referencia informado por {LINK_DOLARAPI} (fuente no oficial); la cotización oficial la publica el {LINK_BCRA}.")
    faqs = [
        ("¿Qué es el dólar tarjeta?", "Es el valor en pesos que termina costando un dólar cuando pagás un consumo en moneda extranjera con tarjeta y lo cancelás en pesos: el dólar oficial más las percepciones e impuestos que se apliquen en ese momento."),
        ("¿Las percepciones se pueden recuperar?", "Algunas percepciones son pagos a cuenta de otros impuestos y se pueden computar o pedir su devolución, según tu situación. Consultá en ARCA o con tu contador."),
        ("¿Cuánto pago en pesos por una suscripción en dólares?", "Cargá el precio de la suscripción en dólares, el dólar oficial del día y las percepciones e impuestos vigentes. Si la plataforma ya cobra en pesos, no hace falta esta cuenta."),
        ("¿Qué pasa si pago el resumen con dólares?", "Si cancelás el consumo con dólares propios, en general no se aplican las percepciones sobre la compra de moneda. Confirmalo con tu banco antes de pagar."),
    ]
    return pagina_herramienta("calculadora-dolar-tarjeta", cuerpo, faqs,
                              [("Cómo comprar en Temu, Shein o Amazon desde Argentina sin sorpresas", "blog/como-comprar-en-temu-shein-o-amazon-desde-argentina/")],
                              "Resultado orientativo, calculado con los valores que cargás. El monto final lo define tu banco el día del cierre de la tarjeta.",
                              como=como, fuentes=fuentes, hermanas=("conversor-de-monedas", "calculadora-de-impuestos-por-compras-en-el-exterior"))


# ---------- 12. Cuotas o contado ----------
def cuotas_contado():
    cuerpo = '''      <section class="tool split" data-tool="cuotas">
        <div class="inputs">
          <p class="tool-intro">Con inflación, una cuota de dentro de seis meses vale menos que la misma plata hoy. La calculadora pasa cada cuota a pesos de hoy y la compara con el precio de contado.</p>
          <div class="grid2">
            <label class="fld">Precio de lista<input id="cc-precio" type="number" min="0" step="any" value="120000" inputmode="decimal"></label>
            <label class="fld">Descuento por pagar de contado (%)<input id="cc-desc" type="number" min="0" max="100" step="any" value="10" inputmode="decimal"></label>
            <label class="fld">Cantidad de cuotas<input id="cc-n" type="number" min="1" max="60" step="1" value="6"></label>
            <label class="fld">Recargo por financiar (%)<input id="cc-rec" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Sobre el precio de lista. 0 = cuotas sin interés.</small></label>
            <label class="fld">Inflación mensual estimada (%)<input id="cc-inf" type="number" min="0" step="any" value="3" inputmode="decimal"><small class="ej">Ejemplo: cargá tu propia estimación.</small></label>
          </div>
          <label class="chk-line"><input type="checkbox" id="cc-dif" checked> La primera cuota se paga el mes que viene</label>
        </div>
        <div class="results" id="cc-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Primero se calcula el valor de cada cuota: precio de lista más el recargo, dividido por la cantidad de cuotas. Después cada cuota se <b>descuenta</b> por la inflación de los meses que faltan para pagarla: una cuota del mes 3 se divide por (1 + inflación mensual) elevado a 3. La suma de las cuotas descontadas es el <b>valor actual</b> de pagar en cuotas.",
        "Si el valor actual de las cuotas es menor que el precio de contado con descuento, conviene financiar; si es mayor, conviene pagar de contado. La calculadora también busca la inflación mensual a la que las dos opciones dan lo mismo.",
    ], "Valor actual = cuota ÷ (1 + i)¹ + cuota ÷ (1 + i)² + … + cuota ÷ (1 + i)ⁿ, con i = inflación mensual estimada")
    fuentes = (f"Última revisión: {REVISION}. La inflación es una estimación tuya: como referencia, podés mirar las expectativas del Relevamiento de Expectativas de Mercado (REM) que publica el {LINK_BCRA} "
               'y los datos de inflación del <a href="https://www.indec.gob.ar/" target="_blank" rel="noopener">INDEC</a>.')
    faqs = [
        ("¿Siempre conviene pagar en cuotas sin interés?", "No siempre. Si el contado tiene un descuento grande y la inflación esperada es baja, puede convenir pagar de contado. La calculadora compara las dos opciones con la inflación que cargás."),
        ("¿Qué inflación tengo que poner?", "La que esperás para los próximos meses, en porcentaje mensual. Si no sabés, probá con dos o tres valores distintos y mirá si cambia la conclusión."),
        ("¿Qué es el valor actual de las cuotas?", "Es cuánto valen hoy, en pesos de hoy, todas las cuotas que vas a pagar en el futuro. Se calcula descontando cada cuota por la inflación de los meses que faltan."),
        ("¿Sirve para compras con tarjeta con interés?", "Sí: cargá el recargo total que te informa el comercio o la tarjeta (la diferencia entre el total financiado y el precio de lista). Para comparar créditos, mirá también el costo financiero total (CFT) que debe informar la entidad."),
    ]
    return pagina_herramienta("calculadora-cuotas-o-contado", cuerpo, faqs,
                              [("Cómo comprar en Temu, Shein o Amazon desde Argentina sin sorpresas", "blog/como-comprar-en-temu-shein-o-amazon-desde-argentina/")],
                              "Resultado orientativo. No es una recomendación financiera: depende de la inflación que estimes y de tu situación.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-interes-compuesto", "calculadora-dolar-tarjeta"))


# ---------- 13. Interés compuesto ----------
def interes_compuesto():
    cuerpo = '''      <section class="tool split" data-tool="interes">
        <div class="inputs">
          <p class="tool-intro">Sirve para pesos argentinos, pesos mexicanos, dólares o cualquier moneda: cargá la tasa anual de tu inversión y mirá cómo crece año por año.</p>
          <div class="grid2">
            <label class="fld">Aporte inicial<input id="ic-ini" type="number" min="0" step="any" value="100000" inputmode="decimal"></label>
            <label class="fld">Aporte mensual<input id="ic-mes" type="number" min="0" step="any" value="10000" inputmode="decimal"><small>Se suma al final de cada mes.</small></label>
            <label class="fld">Tasa de interés anual (%)<input id="ic-tasa" type="number" min="0" step="any" value="10" inputmode="decimal"><small>Tasa nominal anual de tu inversión.</small></label>
            <label class="fld">Plazo (años)<input id="ic-anios" type="number" min="1" max="50" step="1" value="10"></label>
            <label class="fld">Capitalización<select id="ic-cap"><option value="12">Mensual</option><option value="4">Trimestral</option><option value="2">Semestral</option><option value="1">Anual</option></select></label>
          </div>
        </div>
        <div class="results" id="ic-out" aria-live="polite"></div>
      </section>
      <section class="tool" aria-labelledby="h-ic">
        <h2 id="h-ic" class="tool-h">Año por año</h2>
        <div class="tbl-wrap"><table class="tbl res" id="ic-tabla"><thead><tr><th>Año</th><th>Aportado</th><th>Intereses ganados</th><th>Saldo</th></tr></thead><tbody></tbody></table></div>
      </section>
'''
    como = como_html([
        "La tasa anual se divide por la cantidad de capitalizaciones del año (12 si es mensual, 4 si es trimestral) y se pasa a una tasa equivalente por mes. Cada mes, el saldo gana intereses a esa tasa y al final del mes se suma el aporte mensual. Los intereses que se ganan pasan a formar parte del saldo y al mes siguiente también generan intereses: eso es el interés compuesto.",
        "Los resultados están en moneda nominal: no descuentan la inflación ni los impuestos sobre las ganancias.",
    ], "Saldo final = aporte inicial × (1 + r)ᵐ + aporte mensual × [(1 + r)ᵐ − 1] ÷ r, con r = tasa mensual equivalente y m = cantidad de meses")
    faqs = [
        ("¿Qué es el interés compuesto?", "Es cuando los intereses que ganás se suman al capital y, a partir de ahí, también generan intereses. Con el tiempo, el crecimiento se acelera."),
        ("¿Qué diferencia hay entre capitalización mensual y anual?", "Con capitalización mensual los intereses se suman al capital todos los meses, así que empiezan a rendir antes. A igual tasa nominal anual, la capitalización mensual da un resultado un poco mayor."),
        ("¿Sirve para Argentina y para México?", "Sí. La fórmula es la misma en cualquier moneda: cargá la tasa anual de tu plazo fijo, fondo, Cetes u otra inversión. Tené en cuenta que el resultado no descuenta la inflación ni los impuestos."),
        ("¿La tasa que pongo es la TNA o la TEA?", "La calculadora usa una tasa nominal anual (TNA) y la capitaliza según la frecuencia que elijas. Si tu inversión informa una tasa efectiva anual (TEA), elegí capitalización anual y cargala tal cual."),
    ]
    return pagina_herramienta("calculadora-de-interes-compuesto", cuerpo, faqs,
                              [("Conversor de monedas", "recursos/conversor-de-monedas/")],
                              "Resultado orientativo, en moneda nominal. No es una recomendación de inversión.",
                              como=como, hermanas=("calculadora-cuotas-o-contado",))


# ---------- 14. Presupuesto de viaje ----------
def presupuesto_viaje():
    sys.path.insert(0, os.path.join(AQUI, "viajes"))
    import destinos as dv
    d = 2
    lista = []
    for x in dv.DESTINOS:
        pais = dv.PAISES.get(x["pais"], {})
        m = re.search(r"\d+", x.get("dias") or "")
        lista.append({"s": x["slug"], "n": x["nombre"], "p": pais.get("nombre", ""), "k": x["pais"],
                      "u": rel(d, f"viajes/{x['pais']}/{x['slug']}/"), "dias": x.get("dias") or "", "d": int(m.group()) if m else 3})
    grupos = {}
    for x in lista:
        grupos.setdefault(x["p"], []).append(x)
    opts = "".join(f'<optgroup label="{esc(p)}">' + "".join(f'<option value="{esc(x["s"])}">{esc(x["n"])}</option>' for x in xs) + "</optgroup>" for p, xs in grupos.items())
    cuerpo = f'''      <section class="tool split" data-tool="presupuesto">
        <div class="inputs">
          <p class="tool-intro">Elegí el destino y cargá tus montos por rubro. Los valores que aparecen son solo un ejemplo para empezar: reemplazalos por los precios que encuentres para tus fechas.</p>
          <div class="grid2">
            <label class="fld">Destino<select id="pv-dest">{opts}<option value="">Otro destino</option></select></label>
            <label class="fld">Moneda<select id="pv-mon"><option value="ARS">Pesos argentinos ($)</option><option value="MXN">Pesos mexicanos (MX$)</option><option value="USD">Dólares (US$)</option></select></label>
            <label class="fld">Días<input id="pv-dias" type="number" min="1" max="90" step="1" value="3"></label>
            <label class="fld">Noches de alojamiento<input id="pv-noches" type="number" min="0" max="90" step="1" value="2"></label>
            <label class="fld">Personas<input id="pv-pers" type="number" min="1" max="30" step="1" value="2"></label>
            <label class="fld">Imprevistos (%)<input id="pv-imp" type="number" min="0" max="100" step="1" value="10"><small>Un colchón para gastos que no planeaste.</small></label>
          </div>
          <p class="pv-guia" id="pv-guia"></p>
          <fieldset class="rc-fs"><legend>Tus montos <small class="ej" id="pv-ej">valores de ejemplo, cambialos</small></legend>
            <div class="grid2">
              <label class="fld">Alojamiento por noche (total)<input id="pv-aloj" type="number" min="0" step="any" inputmode="decimal"><small>Lo que cuesta la habitación o el departamento por noche.</small></label>
              <label class="fld">Comidas por persona por día<input id="pv-com" type="number" min="0" step="any" inputmode="decimal"></label>
              <label class="fld">Transporte en el destino por día (total)<input id="pv-trans" type="number" min="0" step="any" inputmode="decimal"><small>Taxis, colectivos, auto de alquiler, combustible.</small></label>
              <label class="fld">Excursiones y entradas por persona (todo el viaje)<input id="pv-exc" type="number" min="0" step="any" inputmode="decimal"></label>
              <label class="fld">Pasajes o traslado ida y vuelta por persona<input id="pv-pas" type="number" min="0" step="any" inputmode="decimal" value="0"></label>
              <label class="fld">Otros gastos (total)<input id="pv-otros" type="number" min="0" step="any" inputmode="decimal" value="0"><small>Seguro de viaje, compras, propinas.</small></label>
            </div>
          </fieldset>
        </div>
        <div class="results" id="pv-out" aria-live="polite"></div>
      </section>
      <script>window.PV_DESTINOS = {json.dumps(lista, ensure_ascii=False)};</script>
'''
    como = como_html([
        "Se multiplica el alojamiento por la cantidad de noches; las comidas, por personas y días; el transporte, por días; y las excursiones y los pasajes, por la cantidad de personas. A esa suma se le agregan los otros gastos y el porcentaje de imprevistos.",
        "El resultado se muestra en total, por persona y por día. Los valores de ejemplo no son precios reales del destino: cada viaje cambia según la temporada, el tipo de alojamiento y cómo te movés.",
    ], "Total = (alojamiento × noches + comidas × personas × días + transporte × días + (excursiones + pasajes) × personas + otros) × (1 + imprevistos %)")
    productos = productos_relacionados(d, "Para tu viaje", [("Productos para viajes", None)], "argentina/tienda/productos-para-viajes/", "Ver productos para viajes")
    faqs = [
        ("¿Cuánto dinero llevar para un viaje?", "Sumá alojamiento, comidas, transporte y excursiones para la cantidad de días y personas, y agregá entre un 10% y un 20% para imprevistos. La calculadora hace esa cuenta con los montos que cargás."),
        ("¿Los precios de ejemplo son los del destino?", "No. Son valores de ejemplo para que veas cómo funciona la calculadora. Buscá los precios reales de alojamiento y excursiones para tus fechas y reemplazalos."),
        ("¿Cuántas noches de alojamiento pongo?", "Normalmente, una menos que los días del viaje. Si viajás de noche o llegás muy temprano, ajustalo a mano."),
        ("¿Dónde veo qué hacer en cada destino?", "Cada destino de la lista tiene su guía en Umarti Viajes, con qué visitar, cuántos días conviene quedarse y la mejor época. El enlace aparece debajo del selector."),
    ]
    return pagina_herramienta("calculadora-de-presupuesto-de-viaje", cuerpo, faqs,
                              [("Todos los destinos de Umarti Viajes", "viajes/destinos/"),
                               ("Cómo planificábamos un viaje antes de internet", "blog/como-planificabamos-un-viaje-antes-de-internet/")],
                              "Presupuesto orientativo, armado con los montos que cargás. Los precios reales dependen de la temporada y de cada prestador.",
                              como=como, productos=productos, hermanas=("calculadora-de-nafta-para-viajes", "conversor-de-monedas"))


# ---------- 15. Nafta para viajes ----------
def nafta_viaje():
    d = 2
    cuerpo = '''      <section class="tool split" data-tool="nafta">
        <div class="inputs">
          <p class="tool-intro">Para viajes en auto en Argentina, México o cualquier país: cargá la distancia, cuánto consume tu auto y el precio del litro.</p>
          <div class="grid2">
            <label class="fld">Distancia de ida (km)<input id="nf-km" type="number" min="0" step="any" value="400" inputmode="decimal"></label>
            <label class="fld">Consumo del auto (litros cada 100 km)<input id="nf-cons" type="number" min="0" step="any" value="8" inputmode="decimal"><small>Figura en el manual. En ruta suele ser menor que en ciudad.</small></label>
            <label class="fld">Precio del litro<input id="nf-precio" type="number" min="0" step="any" value="1500" inputmode="decimal"><small class="ej">Ejemplo: cargá el precio de hoy en tu estación.</small></label>
            <label class="fld">Peajes de ida (total)<input id="nf-peajes" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Opcional.</small></label>
            <label class="fld">Personas que comparten el gasto<input id="nf-pers" type="number" min="1" max="9" step="1" value="1"></label>
          </div>
          <label class="chk-line"><input type="checkbox" id="nf-iv" checked> Ida y vuelta (duplica la distancia y los peajes)</label>
        </div>
        <div class="results" id="nf-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Los litros se calculan multiplicando los kilómetros por el consumo cada 100 km y dividiendo por 100. El costo del combustible es esa cantidad de litros por el precio del litro. Si el viaje es de ida y vuelta, se duplican la distancia y los peajes.",
        "Al final se suman los peajes y el total se divide por la cantidad de personas que comparten el gasto.",
    ], "Litros = km × consumo ÷ 100 · Total = litros × precio del litro + peajes · Por persona = total ÷ personas")
    productos = productos_relacionados(d, "Para el viaje en auto", [("Productos para viajes", None), ("Tecnología", "Accesorios")], "argentina/tienda/productos-para-viajes/", "Ver productos para viajes")
    faqs = [
        ("¿Cuánta nafta gasto en un viaje de 400 km?", "Depende del consumo del auto. Con un consumo de 8 litros cada 100 km, 400 km son 32 litros. Multiplicá por el precio del litro y tenés el costo."),
        ("¿Cómo sé cuánto consume mi auto?", "Llená el tanque, poné el cuentakilómetros parcial en cero y, en la próxima carga, dividí los litros que cargaste por los kilómetros recorridos y multiplicá por 100. El manual del auto también trae el consumo de referencia."),
        ("¿Sirve para gasolina en México?", "Sí. La cuenta es la misma: cargá la distancia en kilómetros, el consumo en litros cada 100 km y el precio del litro de gasolina en pesos mexicanos."),
        ("¿Qué más conviene sumar al presupuesto del viaje en auto?", "Peajes, estacionamiento y algún imprevisto. Para el resto del viaje, usá la calculadora de presupuesto de viaje."),
    ]
    return pagina_herramienta("calculadora-de-nafta-para-viajes", cuerpo, faqs,
                              [("Destinos en Argentina", "viajes/argentina/"), ("Destinos en México", "viajes/mexico/")],
                              "Cálculo orientativo. El consumo real cambia con la velocidad, la carga, el aire acondicionado y el estado de la ruta.",
                              como=como, productos=productos, hermanas=("calculadora-de-presupuesto-de-viaje", "conversor-de-unidades"))


# ---------- 16. Propinas ----------
PROPINAS_PAISES = [  # (país, costumbre de referencia) — costumbres habituales, no reglas
    ("Argentina", "En bares y restaurantes es habitual dejar alrededor del 10% si el servicio fue bueno. No se suele sumar a la cuenta."),
    ("México", "En restaurantes es costumbre dejar entre el 10% y el 15%. La propina es voluntaria: si viene incluida en la cuenta, podés pedir que la quiten."),
    ("Estados Unidos", "En restaurantes con servicio de mesa lo habitual es bastante más alto que en América Latina, entre el 15% y el 20% o más. Revisá si la cuenta ya trae un cargo por servicio."),
    ("España y buena parte de Europa", "La propina suele ser un redondeo o un pequeño porcentaje, y en muchos lugares el servicio ya está incluido en el precio."),
]


def propinas():
    filas = "".join(f"<li><b>{esc(p)}</b><span>{esc(t)}</span></li>" for p, t in PROPINAS_PAISES)
    cuerpo = f'''      <section class="tool split" data-tool="propinas">
        <div class="inputs">
          <label class="fld">Total de la cuenta<input id="pp-monto" type="number" min="0" step="any" value="25000" inputmode="decimal"></label>
          <div><span class="lbl">Propina</span>
            <div class="seg" role="radiogroup" aria-label="Porcentaje de propina" id="pp-seg">
              <button type="button" data-pp="0" aria-pressed="false">Sin propina</button>
              <button type="button" data-pp="10" aria-pressed="true">10%</button>
              <button type="button" data-pp="15" aria-pressed="false">15%</button>
              <button type="button" data-pp="20" aria-pressed="false">20%</button>
            </div>
          </div>
          <div class="grid2">
            <label class="fld">Porcentaje (%)<input id="pp-pct" type="number" min="0" max="100" step="any" value="10" inputmode="decimal"></label>
            <label class="fld">Personas<input id="pp-pers" type="number" min="1" max="50" step="1" value="4"></label>
            <label class="fld">Redondeo por persona<select id="pp-red"><option value="0">Sin redondear</option><option value="1">Al entero</option><option value="10">De a 10</option><option value="100" selected>De a 100</option><option value="1000">De a 1.000</option></select><small>Hacia arriba, para que nadie quede corto.</small></label>
          </div>
        </div>
        <div class="results" id="pp-out" aria-live="polite"></div>
      </section>
      <section class="tool" aria-labelledby="h-pp">
        <h2 id="h-pp" class="tool-h">Costumbres de propina por país</h2>
        <p class="tool-intro">Son costumbres habituales, no obligaciones: cambian según el lugar, el tipo de servicio y la ciudad. Ante la duda, preguntá o revisá si la cuenta ya incluye un cargo por servicio.</p>
        <ul class="pp-paises">{filas}</ul>
      </section>
'''
    como = como_html([
        "La propina es el total de la cuenta por el porcentaje elegido. Se suma a la cuenta y el total se divide por la cantidad de personas.",
        "Si elegís un redondeo, lo que paga cada persona se redondea hacia arriba (por ejemplo, de a 100) y la propina final queda un poco por encima del porcentaje elegido. La calculadora muestra cuánto termina siendo.",
    ], "Propina = cuenta × porcentaje · Por persona = (cuenta + propina) ÷ personas, redondeado hacia arriba")
    faqs = [
        ("¿Cuánto se deja de propina?", "Depende del país y del servicio. En Argentina es habitual alrededor del 10%, en México entre el 10% y el 15%, y en Estados Unidos bastante más. Son costumbres, no obligaciones."),
        ("¿La propina es obligatoria?", "En la mayoría de los países es voluntaria. Si la cuenta trae un cargo por servicio o una propina sugerida, podés preguntar qué incluye antes de pagar."),
        ("¿La propina se calcula sobre el total con impuestos?", "En la práctica, casi todos la calculan sobre el total de la cuenta. Si preferís calcularla sin impuestos, cargá ese monto en el total."),
        ("¿Cómo dividimos la cuenta entre varios?", "Cargá la cantidad de personas y un redondeo: la calculadora muestra cuánto pone cada uno y cuánto queda de propina."),
    ]
    return pagina_herramienta("calculadora-de-propinas", cuerpo, faqs,
                              [("Buenos Aires: costumbres, qué comer y errores del turista", "blog/buenos-aires-costumbres-que-comer-y-errores-del-turista/"),
                               ("Oaxaca: costumbres, qué comer y errores del turista", "blog/oaxaca-costumbres-que-comer-y-errores-del-turista/")],
                              "Cálculo orientativo. Las costumbres de propina son referencias generales, no reglas: cada lugar tiene las suyas.",
                              como=como, hermanas=("conversor-de-monedas", "calculadora-de-presupuesto-de-viaje"))


# ---------- 17. Asado por persona ----------
def asado():
    d = 2
    cuerpo = '''      <section class="tool split" data-tool="asado">
        <div class="inputs">
          <p class="tool-intro">Cargá cuántos son y qué van a tomar. Las cantidades son una referencia para que no falte ni sobre demasiado.</p>
          <div class="grid2">
            <label class="fld">Adultos<input id="as-ad" type="number" min="0" max="200" step="1" value="10"></label>
            <label class="fld">Niños<input id="as-ni" type="number" min="0" max="200" step="1" value="0"><small>Calculamos la mitad de un adulto.</small></label>
          </div>
          <div><span class="lbl">Apetito</span>
            <div class="seg" role="radiogroup" aria-label="Apetito" id="as-ap">
              <button type="button" data-ap="0.75" aria-pressed="false">Poco</button>
              <button type="button" data-ap="1" aria-pressed="true">Normal</button>
              <button type="button" data-ap="1.3" aria-pressed="false">Mucho</button>
            </div>
          </div>
          <div><span class="lbl">Qué incluye</span>
            <div class="as-chks">
              <label class="chk-line"><input type="checkbox" id="as-ach" checked> Achuras</label>
              <label class="chk-line"><input type="checkbox" id="as-cho" checked> Chorizos y morcillas</label>
              <label class="chk-line"><input type="checkbox" id="as-ens" checked> Pan y ensaladas</label>
              <label class="chk-line"><input type="checkbox" id="as-vino" checked> Vino</label>
              <label class="chk-line"><input type="checkbox" id="as-cer" checked> Cerveza</label>
              <label class="chk-line"><input type="checkbox" id="as-gas" checked> Gaseosa o agua</label>
            </div>
          </div>
        </div>
        <div class="results" id="as-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Para un adulto con apetito normal tomamos como referencia 300 g de carne (cortes), 1 chorizo y media morcilla (unos 100 g y 50 g), 60 g de achuras, 100 g de pan y 200 g de verdura para ensaladas. Los niños cuentan como medio adulto. El apetito multiplica la comida por 0,75 (poco) o por 1,3 (mucho).",
        "En bebidas: 350 ml de vino o 600 ml de cerveza por adulto (si eligen las dos, 60% de cada una), y medio litro de gaseosa o agua por adulto y 750 ml por niño. El carbón se calcula a razón de 1 kg por cada kilo de carne, chorizos y achuras, con un mínimo de 3 kg.",
    ], "Carne = (adultos + niños ÷ 2) × 300 g × apetito · Carbón = kilos de carne, chorizos y achuras × 1 (mínimo 3 kg)")
    productos = productos_relacionados(d, "Para el asado", [("Artículos Regionales", "Juegos de asado"), ("Bebidas", "Vinos"), ("Bebidas", "Cervezas y destilados")],
                                       "argentina/tienda/articulos-regionales/", "Ver artículos regionales")
    faqs = [
        ("¿Cuánta carne por persona para un asado?", "Una referencia habitual es entre 300 y 500 g por adulto contando todo: cortes, chorizos y achuras. La calculadora usa 300 g de cortes más chorizo, morcilla y achuras para un apetito normal."),
        ("¿Cuánto vino por persona?", "Como referencia, media botella cada dos adultos que toman vino. Si también hay cerveza, la calculadora reparte entre las dos."),
        ("¿Cuánto carbón necesito?", "Una regla práctica es un kilo de carbón por cada kilo de carne, con un mínimo de 3 kg para armar un buen fuego. Con leña, calculá más cantidad y más tiempo."),
        ("¿Cómo cuento a los chicos?", "La calculadora cuenta a cada niño como medio adulto en comida, y les asigna gaseosa o agua en lugar de alcohol."),
    ]
    return pagina_herramienta("calculadora-de-asado-por-persona", cuerpo, faqs,
                              [("Buenos Aires: costumbres, qué comer y errores del turista", "blog/buenos-aires-costumbres-que-comer-y-errores-del-turista/"),
                               ("Artículos regionales en la Tienda", "argentina/tienda/articulos-regionales/")],
                              "Cantidades orientativas. Ajustalas según tus invitados, el menú y si hay entrada o postre.",
                              como=como, productos=productos, hermanas=("calculadora-de-consumo-de-yerba", "calculadora-de-propinas"))


# ---------- 18. Consumo de yerba ----------
def yerba():
    d = 2
    cuerpo = '''      <section class="tool split" data-tool="yerba">
        <div class="inputs">
          <p class="tool-intro">Contá cuántas veces por día armás el mate con yerba nueva y cuánta yerba le ponés.</p>
          <div class="grid2">
            <label class="fld">Mateadas por día<input id="ym-veces" type="number" min="0" max="20" step="1" value="2"><small>Veces que cargás el mate con yerba nueva.</small></label>
            <label class="fld">Yerba por mateada (gramos)<input id="ym-g" type="number" min="5" max="150" step="1" value="50"><small>Un mate de calabaza mediano lleva entre 40 y 60 g.</small></label>
            <label class="fld">Cebadores en la casa<input id="ym-ceb" type="number" min="1" max="20" step="1" value="1"><small>Personas que arman su propio mate con esa rutina.</small></label>
            <label class="fld">Personas que comparten la yerba<input id="ym-pers" type="number" min="1" max="20" step="1" value="1"><small>Para repartir el gasto.</small></label>
            <label class="fld">Precio del kilo de yerba<input id="ym-precio" type="number" min="0" step="any" value="6000" inputmode="decimal"><small class="ej">Ejemplo: cargá el precio de tu yerba.</small></label>
          </div>
        </div>
        <div class="results" id="ym-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Se multiplican las mateadas por día, los gramos de yerba de cada una y la cantidad de cebadores. Así se obtienen los gramos por día. El consumo mensual se calcula con 30 días y el anual con 365.",
        "El gasto es el consumo en kilos por el precio del kilo, y se divide por las personas que comparten la yerba.",
    ], "Kilos por mes = mateadas por día × gramos por mateada × cebadores × 30 ÷ 1.000")
    productos = productos_relacionados(d, "Para tu mate", [("Café, Té y Mate", "Yerba"), ("Café, Té y Mate", "Mates y bombillas"), ("Café, Té y Mate", "Termos y pavas eléctricas")],
                                       "argentina/tienda/cafe-te-y-mate/", "Ver café, té y mate")
    faqs = [
        ("¿Cuánta yerba se usa por mate?", "Depende del tamaño del mate y de cómo te guste. Como referencia, un mate de calabaza mediano lleva entre 40 y 60 g; uno chico, menos. Pesá una vez tu medida habitual y cargala en la calculadora."),
        ("¿Cuánto dura un kilo de yerba?", "Con dos mateadas por día de 50 g, un kilo dura 10 días. La calculadora te muestra cuántos días te dura según tu rutina."),
        ("¿Cuánto gasto en yerba por mes?", "Multiplicá los kilos que consumís por mes por el precio del kilo. Cargá el precio de la yerba que comprás para ver el gasto mensual y anual."),
        ("¿Conviene comprar yerba en paquetes grandes?", "Si tomás mate todos los días, los paquetes de 1 kg o los packs suelen tener mejor precio por kilo. Guardala en un lugar seco y cerrado para que no pierda sabor."),
    ]
    return pagina_herramienta("calculadora-de-consumo-de-yerba", cuerpo, faqs,
                              [("Qué es el mate", "blog/que-es-el-mate/"), ("Cómo preparar un buen mate", "blog/como-preparar-un-buen-mate/"),
                               ("Tipos de mate", "blog/tipos-de-mate/")],
                              "Cálculo orientativo. El consumo real depende del tamaño del mate, la yerba y tu costumbre.",
                              como=como, productos=productos, hermanas=("calculadora-de-asado-por-persona",))


# ---------- 19. Consumo eléctrico ----------
ARTEFACTOS = [  # (nombre, potencia de referencia en W, horas de uso por día, incluido al empezar)
    ("Heladera con freezer", 150, 8, True), ("Aire acondicionado (unos 3.000 frigorías)", 1200, 6, True),
    ("Ventilador de pie", 60, 8, False), ("Lavarropas automático", 500, 1, True), ("Pava eléctrica", 2000, 0.25, True),
    ("Microondas", 1000, 0.25, False), ("Televisor LED", 100, 4, True), ("Notebook", 60, 6, False),
    ("Lámparas LED (cada una)", 9, 5, True), ("Termotanque eléctrico", 1500, 3, False), ("Plancha", 1000, 0.3, False),
    ("Secador de pelo", 1500, 0.2, False),
]


def consumo_electrico():
    filas = "".join(
        f'<tr><td><label class="chk-line"><input type="checkbox" class="ce-on"{" checked" if on else ""}> {esc(n)}</label></td>'
        f'<td data-l="Cantidad"><input class="ce-in ce-cant" type="number" min="0" step="1" value="{5 if "Lámparas" in n else 1}" aria-label="Cantidad de {esc(n)}"></td>'
        f'<td data-l="Watts"><input class="ce-in ce-w" type="number" min="0" step="any" value="{w}" aria-label="Potencia de {esc(n)} en W"></td>'
        f'<td data-l="Horas/día"><input class="ce-in ce-h" type="number" min="0" max="24" step="any" value="{h}" aria-label="Horas por día de {esc(n)}"></td>'
        f'<td class="ce-kwh" data-l="kWh/mes">—</td><td class="ce-costo" data-l="Costo/mes">—</td></tr>'
        for n, w, h, on in ARTEFACTOS)
    cuerpo = f'''      <section class="tool" data-tool="electrico">
        <p class="tool-intro">Marcá los artefactos que usás y ajustá la potencia y las horas. La potencia figura en la etiqueta o en el manual de cada aparato; los valores que aparecen son solo de referencia.</p>
        <div class="grid3 ce-top">
          <label class="fld">Precio del kWh<input id="ce-precio" type="number" min="0" step="any" placeholder="Mirá tu factura" inputmode="decimal"><small>Figura en tu factura de luz. Si lo dejás vacío, ves solo los kWh.</small></label>
          <label class="fld">Días de uso por mes<input id="ce-dias" type="number" min="1" max="31" step="1" value="30"></label>
          <div class="ce-add"><button type="button" class="rc-btn" id="ce-add">+ Agregar artefacto</button></div>
        </div>
        <div class="tbl-wrap"><table class="tbl ce-tabla" id="ce-tabla"><thead><tr><th>Artefacto</th><th>Cantidad</th><th>Potencia (W)</th><th>Horas por día</th><th>kWh por mes</th><th>Costo por mes</th></tr></thead><tbody>{filas}</tbody></table></div>
        <div class="results ce-res" id="ce-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "La energía que consume un artefacto se mide en kilovatios hora (kWh). Se calcula multiplicando su potencia en vatios (W) por las horas de uso por día y por los días del mes, y dividiendo por 1.000. Si hay más de uno igual, se multiplica por la cantidad.",
        "El costo es el consumo en kWh por el precio del kWh de tu factura. La heladera no funciona todo el tiempo: el motor prende y apaga, por eso usamos unas horas equivalentes de uso. Los aires acondicionados inverter también consumen menos que su potencia máxima.",
    ], "kWh por mes = potencia (W) × horas por día × días × cantidad ÷ 1.000 · Costo = kWh × precio del kWh")
    productos = productos_relacionados(2, "Tecnología para tu casa", [("Tecnología", "Hogar inteligente")],
                                       "argentina/tienda/tecnologia/", "Ver tecnología")
    fuentes = (f"Última revisión: {REVISION}. El precio del kWh no viene cargado: depende de la distribuidora, la categoría y los cargos de cada factura. "
               "Las potencias son valores típicos de referencia; la de tu aparato figura en su etiqueta o en su manual.")
    faqs = [
        ("¿Cuánto consume un aire acondicionado por mes?", "Un equipo de unas 3.000 frigorías con una potencia de 1.200 W, usado 6 horas por día durante 30 días, consume unos 216 kWh por mes. Los equipos inverter suelen consumir menos."),
        ("¿Cómo sé la potencia de un electrodoméstico?", "Figura en la etiqueta del aparato (en W o kW) o en el manual. En las heladeras y lavarropas, la etiqueta de eficiencia energética suele indicar el consumo anual en kWh."),
        ("¿Dónde encuentro el precio del kWh?", "En tu factura de luz. Tené en cuenta que la factura también suma cargos fijos e impuestos, así que el total puede ser mayor que el que calcula la herramienta."),
        ("¿Sirve para México?", "Sí. La cuenta de kWh es la misma: cargá el precio del kWh que figura en tu recibo de luz."),
    ]
    return pagina_herramienta("calculadora-de-consumo-electrico", cuerpo, faqs,
                              [("Enchufes y corriente eléctrica por país", "recursos/enchufes-y-corriente/")],
                              "Cálculo orientativo. El consumo real depende del modelo, el estado del aparato y cómo lo usás; la factura suma cargos fijos e impuestos.",
                              como=como, fuentes=fuentes, productos=productos, hermanas=("enchufes-y-corriente", "calculadora-de-consumo-de-yerba"))


# =====================================================================
# Calculadoras, tanda 2 (diciembre de 2026)
# =====================================================================
REVISION2 = "21/12/2026"
LINK_BANXICO = '<a href="https://www.banxico.org.mx/" target="_blank" rel="noopener">Banxico (banxico.org.mx)</a>'
LINK_CETES = '<a href="https://www.cetesdirecto.com/" target="_blank" rel="noopener">Cetesdirecto (cetesdirecto.com)</a>'
LINK_SAT = '<a href="https://www.sat.gob.mx/" target="_blank" rel="noopener">SAT (sat.gob.mx)</a>'
LINK_ANAM = '<a href="https://www.anam.gob.mx/" target="_blank" rel="noopener">ANAM (anam.gob.mx)</a>'
LINK_INEGI_UMA = '<a href="https://www.inegi.org.mx/temas/uma/" target="_blank" rel="noopener">INEGI (UMA)</a>'
LINK_IMSS = '<a href="https://www.imss.gob.mx/" target="_blank" rel="noopener">IMSS (imss.gob.mx)</a>'
LINK_CONDUSEF = '<a href="https://www.condusef.gob.mx/" target="_blank" rel="noopener">Condusef (condusef.gob.mx)</a>'
LINK_INDEC = '<a href="https://www.indec.gob.ar/" target="_blank" rel="noopener">INDEC (indec.gob.ar)</a>'
LINK_ANSES = '<a href="https://www.anses.gob.ar/" target="_blank" rel="noopener">ANSES (anses.gob.ar)</a>'
LINK_ERAPI = '<a href="https://www.exchangerate-api.com/" target="_blank" rel="noopener">ExchangeRate-API</a>'


def ej(fuente, mx=False):
    """Nota de un valor oficial cargado como ejemplo: el usuario lo reemplaza por el vigente."""
    return f'<small class="ej">Ejemplo: {"verifica" if mx else "verificá"} el valor vigente en {fuente}.</small>'


def seg_pais(attr="pais", defecto="ar"):
    """Selector Argentina / México de las herramientas que sirven para los dos países."""
    b = lambda v, t: f'<button type="button" data-{attr}="{v}" aria-pressed="{str(v == defecto).lower()}">{t}</button>'
    return (f'<div><span class="lbl">País</span><div class="seg" role="radiogroup" aria-label="País" id="{attr}-seg">'
            f'{b("ar", "Argentina")}{b("mx", "México")}</div></div>')


# ---------- 20. Cetes (México) ----------
def cetes():
    cuerpo = f'''      <section class="tool split" data-tool="cetes">
        <div class="inputs">
          <p class="tool-intro">Los Cetes son títulos de deuda del Gobierno de México con valor nominal de $10. Se compran con descuento y al vencimiento te pagan los $10 por título. Ingresa cuánto quieres invertir y la tasa de la última subasta.</p>
          <div class="grid2">
            <label class="fld">Monto a invertir (MXN)<input id="ct-monto" type="number" min="0" step="any" value="10000" inputmode="decimal"></label>
            <label class="fld">Plazo<select id="ct-plazo"><option value="28">28 días</option><option value="91">91 días</option><option value="182">182 días</option><option value="364">364 días</option></select></label>
            <label class="fld">Reinversiones<input id="ct-per" type="number" min="1" max="100" step="1" value="1"><small>Cuántos plazos seguidos inviertes, reinvirtiendo todo. 1 = un solo plazo.</small></label>
          </div>
          <fieldset class="rc-fs"><legend>Valores vigentes <small class="ej">valores de ejemplo, cámbialos</small></legend>
            <div class="grid2">
              <label class="fld">Tasa de rendimiento anual (%)<input id="ct-tasa" type="number" min="0" step="any" value="7" inputmode="decimal">{ej("Cetesdirecto o Banxico (resultados de la subasta para tu plazo)", True)}</label>
              <label class="fld">Retención anual de ISR (%)<input id="ct-isr" type="number" min="0" step="any" value="0.5" inputmode="decimal">{ej("la Ley de Ingresos de la Federación o en el SAT", True)}</label>
            </div>
          </fieldset>
        </div>
        <div class="results" id="ct-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Con la tasa de rendimiento se calcula el <b>precio</b> de cada título: $10 divididos por (1 + tasa × días ÷ 360). Con tu monto se compran títulos enteros y lo que sobra queda sin invertir. Al vencimiento recibes $10 por cada título: la diferencia con lo que pagaste es la ganancia bruta.",
        "La retención de ISR se calcula sobre el capital invertido: capital × tasa de retención anual × días ÷ 365. Si eliges más de un plazo, todo lo que recibes al vencimiento (menos la retención) se reinvierte con la misma tasa.",
    ], "Precio del título = 10 ÷ (1 + tasa × días ÷ 360) · Ganancia bruta = títulos × 10 − monto invertido · ISR = monto invertido × retención anual × días ÷ 365")
    fuentes = (f"Última revisión: {REVISION2}. La tasa de rendimiento cambia en cada subasta semanal y la tasa de retención de ISR la fija cada año la Ley de Ingresos de la Federación: "
               f"los valores que aparecen son solo un ejemplo. Consulta los vigentes en {LINK_CETES}, {LINK_BANXICO} y el {LINK_SAT}.")
    faqs = [
        ("¿Cuánto ganas con $10,000 en Cetes?", "Depende de la tasa de la subasta y del plazo. Ingresa el monto, el plazo y la tasa vigente: la calculadora te muestra cuántos títulos compras, la ganancia bruta, la retención de ISR y lo que recibes al vencimiento."),
        ("¿Por qué no se invierte todo mi monto?", "Porque los Cetes se compran en títulos enteros de valor nominal $10 y con un precio menor a $10. Lo que no alcanza para un título más queda sin invertir; en Cetesdirecto suele quedar en tu cuenta o en un instrumento de liquidez."),
        ("¿Qué diferencia hay entre la tasa de rendimiento y la tasa de descuento?", "La tasa de rendimiento mide lo que ganas sobre lo que pagaste; la tasa de descuento mide el descuento sobre el valor nominal. La calculadora usa la tasa de rendimiento, que es la que se publica como referencia para comparar."),
        ("¿Los Cetes pagan impuestos?", "Sí. Se hace una retención provisional de ISR sobre el capital invertido, con una tasa anual que fija la Ley de Ingresos de cada año. En tu declaración anual se calcula el interés real y esa retención se acredita."),
    ]
    return pagina_herramienta("calculadora-de-cetes", cuerpo, faqs,
                              [("Calculadora de interés compuesto", "recursos/calculadora-de-interes-compuesto/")],
                              "Resultado orientativo, calculado con la tasa que ingresas. El precio real de cada subasta y la retención los define el emisor y tu intermediario; no es una recomendación de inversión.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-interes-compuesto", "calculadora-de-meta-de-ahorro"))


# ---------- 21. Préstamos con CAT y CFT ----------
def prestamos():
    cuerpo = f'''      <section class="tool split" data-tool="prestamo">
        <div class="inputs">
          <p class="tool-intro">Para préstamos personales y créditos con cuota fija (sistema francés). Cargá los datos que te informa el banco, la financiera o la tienda.</p>
          {seg_pais("prp", "mx")}
          <div class="grid2">
            <label class="fld">Monto del préstamo<input id="pr-monto" type="number" min="0" step="any" value="100000" inputmode="decimal"></label>
            <label class="fld">Plazo (meses)<input id="pr-n" type="number" min="1" max="360" step="1" value="12"></label>
            <label class="fld">Tasa de interés nominal anual, sin IVA (%)<input id="pr-tasa" type="number" min="0" step="any" value="40" inputmode="decimal"><small class="ej">Ejemplo: cargá la tasa que figura en tu contrato o simulación.</small></label>
            <label class="fld">Comisión por apertura u otorgamiento (%)<input id="pr-com" type="number" min="0" step="any" value="2" inputmode="decimal"><small>Sobre el monto, cobrada al inicio. 0 si no hay.</small></label>
            <label class="fld">Seguro u otros cargos por mes<input id="pr-seg" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Monto fijo mensual, si te lo cobran.</small></label>
            <label class="fld">IVA sobre intereses y comisiones (%)<input id="pr-iva" type="number" min="0" step="any" value="16" inputmode="decimal"><small class="ej" id="pr-iva-ej">Ejemplo: verificá el valor vigente en el SAT.</small></label>
          </div>
        </div>
        <div class="results" id="pr-out" aria-live="polite"></div>
      </section>
      <section class="tool" aria-labelledby="h-pr">
        <h2 id="h-pr" class="tool-h">Mes por mes</h2>
        <div class="tbl-wrap"><table class="tbl res" id="pr-tabla"><thead><tr><th>Mes</th><th>Pago total</th><th>Interés</th><th>IVA</th><th>Capital</th><th>Saldo</th></tr></thead><tbody></tbody></table></div>
      </section>
'''
    como = como_html([
        "La cuota se calcula con el <b>sistema francés</b>: una cuota fija de capital más interés, con la tasa mensual igual a la tasa nominal anual dividida por 12. Cada mes, el interés es el saldo adeudado por la tasa mensual; el resto de la cuota baja el capital. Sobre el interés se suma el IVA y, si hay, el seguro mensual.",
        "El <b>costo anual total</b> es la tasa que iguala lo que recibís en mano (el monto menos la comisión de apertura) con todos los pagos que hacés. Se busca la tasa mensual que cumple esa igualdad y se pasa a tasa efectiva anual. En México el CAT se informa <b>sin IVA</b>; en Argentina el CFT se informa como tasa efectiva anual, con y sin impuestos. La calculadora muestra las dos versiones.",
    ], "Cuota = monto × i ÷ [1 − (1 + i)⁻ⁿ], con i = tasa anual ÷ 12 · Costo anual = (1 + r)¹² − 1, con r la tasa mensual que iguala lo recibido con los pagos")
    fuentes = (f"Última revisión: {REVISION2}. La tasa, la comisión y el IVA de ejemplo no son de ningún producto real: cargá los de tu contrato. "
               f"En México, el CAT lo regula el {LINK_BANXICO} y podés comparar créditos en {LINK_CONDUSEF}; en Argentina, el CFT lo exige el {LINK_BCRA}. El IVA vigente lo informan el {LINK_SAT} y {LINK_ARCA}.")
    faqs = [
        ("¿Qué es el CAT?", "El Costo Anual Total es el indicador que usan los créditos en México para mostrar todo lo que cuesta un préstamo en un año: intereses, comisiones y seguros obligatorios. Se expresa como tasa anual y, por norma de Banxico, sin IVA. Sirve para comparar créditos entre sí."),
        ("¿Qué es el CFT?", "El Costo Financiero Total es el equivalente argentino: suma intereses, comisiones, seguros y cargos del préstamo y lo expresa como tasa efectiva anual. Las entidades deben informarlo con y sin IVA, y el CFT con impuestos es el que conviene comparar."),
        ("¿Por qué el CAT es mucho más alto que la tasa?", "Porque la tasa nominal no incluye la comisión de apertura, los seguros ni el efecto de capitalizar mes a mes. Además, si la comisión se cobra al inicio, recibís menos plata pero pagás intereses sobre el monto completo."),
        ("¿La cuota que calcula es la que voy a pagar?", "Es una referencia con cuota fija. Algunas entidades redondean, cobran cargos extra o usan otro sistema de amortización. Compará siempre con la simulación oficial de la entidad."),
    ]
    return pagina_herramienta("calculadora-de-prestamos", cuerpo, faqs,
                              [("Calculadora de cuotas o contado", "recursos/calculadora-cuotas-o-contado/")],
                              "Resultado orientativo, calculado con los valores que cargás. La cuota, el CAT y el CFT oficiales los informa la entidad que otorga el crédito.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-cuotas-o-contado", "calculadora-de-interes-compuesto"))


# ---------- 22. Meta de ahorro ----------
def meta_ahorro():
    cuerpo = '''      <section class="tool split" data-tool="meta">
        <div class="inputs">
          <p class="tool-intro">Para un viaje, un auto, el enganche de una casa o un fondo de emergencia, en cualquier moneda.</p>
          <div><span class="lbl">Quiero saber</span>
            <div class="seg" role="radiogroup" aria-label="Qué calcular" id="ma-seg">
              <button type="button" data-mm="aporte" aria-pressed="true">Cuánto ahorrar por mes</button>
              <button type="button" data-mm="tiempo" aria-pressed="false">En cuánto tiempo llego</button>
            </div>
          </div>
          <div class="grid2">
            <label class="fld">Meta de ahorro<input id="ma-meta" type="number" min="0" step="any" value="500000" inputmode="decimal"></label>
            <label class="fld">Ahorro que ya tenés<input id="ma-ini" type="number" min="0" step="any" value="50000" inputmode="decimal"></label>
            <label class="fld" data-mm-campo="aporte">Plazo (meses)<input id="ma-n" type="number" min="1" max="600" step="1" value="24"></label>
            <label class="fld" data-mm-campo="tiempo" hidden>Ahorro por mes<input id="ma-ap" type="number" min="0" step="any" value="15000" inputmode="decimal"></label>
            <label class="fld">Rendimiento anual de tus ahorros (%)<input id="ma-tasa" type="number" min="0" step="any" value="0" inputmode="decimal"><small class="ej">Ejemplo: 0 si guardás la plata sin invertir; cargá la tasa de tu inversión.</small></label>
          </div>
        </div>
        <div class="results" id="ma-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "La tasa anual se divide por 12 para tener la tasa mensual. Lo que ya tenés ahorrado crece con esa tasa durante todo el plazo, y el resto de la meta se cubre con un ahorro fijo que se deposita al final de cada mes y también gana intereses.",
        "Para saber en cuánto tiempo llegás, la calculadora suma mes a mes tu ahorro y los intereses hasta alcanzar la meta. Con rendimiento 0, la cuenta es simple: lo que falta dividido por los meses.",
    ], "Ahorro por mes = [meta − ahorro inicial × (1 + i)ⁿ] × i ÷ [(1 + i)ⁿ − 1], con i = tasa anual ÷ 12 y n = meses")
    faqs = [
        ("¿Cuánto tengo que ahorrar por mes para llegar a mi meta?", "Restá lo que ya tenés a la meta y dividí por los meses del plazo. Si tus ahorros rinden intereses, necesitás un poco menos: la calculadora lo descuenta con la tasa que cargás."),
        ("¿Qué rendimiento pongo?", "El de donde vas a guardar la plata: un plazo fijo, Cetes, una cuenta remunerada o un fondo. Si la guardás sin invertir, dejá 0. Si hay inflación alta, tené en cuenta que la meta también puede subir."),
        ("¿Sirve para ahorrar en dólares?", "Sí. Cargá la meta, el ahorro y el aporte en la misma moneda, y la tasa de lo que te rinden esos dólares."),
        ("¿Qué pasa si me atraso un mes?", "Volvé a calcular con lo que tenés ahorrado hoy y los meses que faltan: vas a ver el nuevo aporte mensual para llegar a tiempo."),
    ]
    return pagina_herramienta("calculadora-de-meta-de-ahorro", cuerpo, faqs,
                              [("Calculadora de presupuesto de viaje", "recursos/calculadora-de-presupuesto-de-viaje/")],
                              "Resultado orientativo. El rendimiento real puede cambiar y no descuenta la inflación ni los impuestos; no es una recomendación de inversión.",
                              como=como, hermanas=("calculadora-de-interes-compuesto", "calculadora-de-plazo-fijo"))


# ---------- 23. Plazo fijo (Argentina) ----------
def plazo_fijo():
    cuerpo = f'''      <section class="tool split" data-tool="plazo-fijo">
        <div class="inputs">
          <p class="tool-intro">Para plazos fijos tradicionales en pesos. Cargá la TNA que te ofrece tu banco o billetera para el plazo que elegís.</p>
          <div class="grid2">
            <label class="fld">Monto a invertir ($)<input id="pf-monto" type="number" min="0" step="any" value="1000000" inputmode="decimal"></label>
            <label class="fld">Plazo (días)<input id="pf-dias" type="number" min="30" max="365" step="1" value="30"><small>El mínimo habitual es de 30 días.</small></label>
            <label class="fld">Tasa nominal anual, TNA (%)<input id="pf-tna" type="number" min="0" step="any" value="30" inputmode="decimal">{ej("tu banco o en el BCRA")}</label>
            <label class="fld">Veces que lo renovás<input id="pf-ren" type="number" min="1" max="36" step="1" value="1"><small>Reinvirtiendo capital e intereses. 1 = un solo plazo.</small></label>
            <label class="fld">Inflación mensual estimada (%)<input id="pf-inf" type="number" min="0" step="any" placeholder="Opcional" inputmode="decimal"><small class="ej">Tu estimación, para ver si le ganás a la inflación.</small></label>
          </div>
        </div>
        <div class="results" id="pf-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Los intereses de un plazo fijo tradicional se calculan con la TNA, proporcional a los días: monto × TNA × días ÷ 365. Al vencimiento recibís el monto más los intereses.",
        "Si lo renovás, el total se vuelve a invertir y los intereses también generan intereses. La <b>TEA</b> (tasa efectiva anual) muestra cuánto rendiría en un año renovando siempre al mismo plazo y tasa. Si cargás la inflación mensual estimada, la calculadora compara el rendimiento con la inflación del mismo período.",
    ], "Intereses = monto × TNA × días ÷ 365 · TEA = (1 + TNA × días ÷ 365)^(365 ÷ días) − 1")
    fuentes = (f"Última revisión: {REVISION2}. La TNA de ejemplo no es la de ningún banco: las tasas cambian seguido y cada entidad ofrece la suya. "
               f"Consultá la de tu banco y las tasas de referencia en el {LINK_BCRA}; la inflación la publica el {LINK_INDEC}.")
    faqs = [
        ("¿Cuánto rinde un plazo fijo a 30 días?", "Multiplicá el monto por la TNA y por 30, y dividí por 365. Con la calculadora cargás la TNA que te ofrece tu banco y ves los intereses, el total y la TEA."),
        ("¿Qué diferencia hay entre TNA y TEA?", "La TNA es la tasa nominal anual con la que se calculan los intereses del plazo. La TEA es la tasa efectiva anual: lo que rendiría en un año si renovás siempre capital e intereses. La TEA siempre es mayor que la TNA."),
        ("¿El plazo fijo le gana a la inflación?", "Depende de la tasa y de la inflación de esos meses. Cargá tu estimación de inflación mensual y la calculadora te muestra el rendimiento real, es decir, descontada la inflación."),
        ("¿Sirve para plazos fijos UVA?", "No. Los plazos fijos UVA ajustan el capital por la inflación y suman una tasa fija aparte; esta calculadora es para plazos fijos tradicionales a tasa fija."),
    ]
    return pagina_herramienta("calculadora-de-plazo-fijo", cuerpo, faqs,
                              [("Calculadora de interés compuesto", "recursos/calculadora-de-interes-compuesto/")],
                              "Resultado orientativo, calculado con la TNA que cargás. Los intereses exactos los liquida tu banco; no es una recomendación de inversión.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-interes-compuesto", "calculadora-cuotas-o-contado"))


# ---------- 24. Actualización de alquiler (Argentina) ----------
def alquiler():
    meses = "".join(f'<label class="fld al-mes-fld">Mes {k}<input class="al-mes" type="number" step="any" value="2.5" inputmode="decimal" aria-label="Variación del mes {k} en %"></label>' for k in range(1, 13))
    cuerpo = f'''      <section class="tool split" data-tool="alquiler">
        <div class="inputs">
          <p class="tool-intro">Usá el índice y la frecuencia de actualización que dice tu contrato. Podés cargar el valor del índice al inicio y al final del período, o las variaciones de cada mes.</p>
          <div class="grid2">
            <label class="fld">Alquiler actual ($)<input id="al-monto" type="number" min="0" step="any" value="500000" inputmode="decimal"></label>
            <label class="fld">Se actualiza cada<select id="al-per"><option value="3">3 meses</option><option value="4">4 meses</option><option value="6">6 meses</option><option value="12">12 meses</option></select></label>
            <label class="fld">Índice del contrato<select id="al-indice"><option value="ICL">ICL (Índice de Contratos de Locación, BCRA)</option><option value="IPC" selected>IPC (inflación, INDEC)</option><option value="CVS">CVS (Coeficiente de Variación Salarial, INDEC)</option><option value="Casa Propia">Casa Propia</option><option value="otro">Otro índice</option></select></label>
          </div>
          <div><span class="lbl">Cómo cargás el índice</span>
            <div class="seg" role="radiogroup" aria-label="Cómo cargás el índice" id="al-seg">
              <button type="button" data-am="mensual" aria-pressed="true">Variación de cada mes (%)</button>
              <button type="button" data-am="indice" aria-pressed="false">Valor del índice</button>
            </div>
          </div>
          <fieldset class="rc-fs" data-am-campo="mensual"><legend>Variaciones mensuales <small class="ej">valores de ejemplo, cambialos</small></legend>
            <div class="grid3 al-meses">{meses}</div>
            <small class="ej">Ejemplo: verificá las variaciones publicadas en el INDEC (IPC) o en la fuente del índice de tu contrato.</small>
          </fieldset>
          <fieldset class="rc-fs" data-am-campo="indice" hidden><legend>Valor del índice <small class="ej">valores de ejemplo, cambialos</small></legend>
            <div class="grid2">
              <label class="fld">Al inicio del período<input id="al-ini" type="number" min="0" step="any" value="100" inputmode="decimal"></label>
              <label class="fld">Al final del período<input id="al-fin" type="number" min="0" step="any" value="108" inputmode="decimal"></label>
            </div>
            <small class="ej">Ejemplo: verificá los valores publicados en el BCRA (ICL) o en el INDEC (IPC y CVS), en las fechas que fija tu contrato.</small>
          </fieldset>
        </div>
        <div class="results" id="al-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Con el <b>valor del índice</b>, el alquiler nuevo es el alquiler actual multiplicado por el cociente entre el índice al final y al inicio del período. Con las <b>variaciones mensuales</b>, cada mes se multiplica por (1 + variación ÷ 100): los aumentos se acumulan, no se suman.",
        "Por ejemplo, tres meses de 2,5% no dan 7,5% sino 7,69%. Las fechas exactas del índice (qué mes se toma como inicio y cuál como final) las define tu contrato.",
    ], "Alquiler nuevo = alquiler actual × índice final ÷ índice inicial = alquiler actual × (1 + v₁) × (1 + v₂) × … × (1 + vₙ)")
    fuentes = (f"Última revisión: {REVISION2}. Los valores del índice y las variaciones que aparecen son solo un ejemplo. "
               f"El ICL lo publica el {LINK_BCRA}; el IPC y el CVS, el {LINK_INDEC}. El índice, la frecuencia y las fechas de cálculo son las que pactaron las partes en el contrato.")
    faqs = [
        ("¿Cómo se calcula el aumento del alquiler por IPC?", "Se toman las variaciones mensuales del IPC del período que dice el contrato y se acumulan: cada mes se multiplica por (1 + variación). El alquiler nuevo es el actual por ese factor acumulado."),
        ("¿Qué es el ICL?", "El Índice para Contratos de Locación lo publica el BCRA a diario. Para actualizar con ICL se divide el valor del índice en la fecha de actualización por el valor en la fecha de inicio del período, y se multiplica por el alquiler."),
        ("¿Cada cuánto se actualiza el alquiler?", "Lo que diga el contrato. Los períodos más comunes son 3, 4, 6 o 12 meses. Revisá también qué índice se usa y qué meses se toman."),
        ("¿Por qué no se suman los porcentajes de cada mes?", "Porque cada aumento se aplica sobre el valor ya aumentado. Sumarlos da un resultado un poco menor que el real; la calculadora los acumula como corresponde."),
    ]
    return pagina_herramienta("calculadora-de-actualizacion-de-alquiler", cuerpo, faqs,
                              [("Calculadora de cuotas o contado", "recursos/calculadora-cuotas-o-contado/")],
                              "Resultado orientativo, calculado con los valores que cargás. El monto que corresponde lo define tu contrato; ante una diferencia, consultá con un profesional o con tu inmobiliaria.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-plazo-fijo", "calculadora-de-sueldo-neto"))


# ---------- 25. Impuestos por paquetería (México) ----------
def paqueteria():
    cuerpo = f'''      <section class="tool split" data-tool="paqueteria">
        <div class="inputs">
          <p class="tool-intro">Para compras en Amazon (Estados Unidos), Shein, Temu, AliExpress u otras tiendas del extranjero que llegan a México por paquetería o mensajería. Las reglas cambian según el país de origen y el valor del envío: ingresa los valores vigentes para tu caso.</p>
          <div class="grid2">
            <label class="fld">Valor de la mercancía (USD)<input id="pq-valor" type="number" min="0" step="any" value="80" inputmode="decimal"></label>
            <label class="fld">Envío (USD)<input id="pq-envio" type="number" min="0" step="any" value="15" inputmode="decimal"></label>
            <label class="fld">Tipo de cambio (pesos por dólar)<input id="pq-tc" type="number" min="0" step="any" placeholder="Cargando…" inputmode="decimal"><small id="pq-tc-nota">Se completa con un tipo de cambio de referencia; puedes cambiarlo.</small></label>
            <label class="fld">Cargos de la paquetería (MXN)<input id="pq-cargos" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Gestión aduanal, manejo u otros cargos que te cobren aparte.</small></label>
          </div>
          <fieldset class="rc-fs"><legend>Valores vigentes <small class="ej">valores de ejemplo, cámbialos</small></legend>
            <div class="grid2">
              <label class="fld">Franquicia (USD)<input id="pq-franq" type="number" min="0" step="any" value="50" inputmode="decimal">{ej("el SAT o la ANAM, según el país de origen", True)}</label>
              <label class="fld">Tasa o impuesto sobre el envío (%)<input id="pq-tasa" type="number" min="0" step="any" value="19" inputmode="decimal">{ej("el SAT o la ANAM (tasa global o aranceles que apliquen)", True)}</label>
              <label class="fld">Si supera la franquicia, se cobra sobre<select id="pq-base"><option value="tot">Todo el valor del envío</option><option value="exc">Solo lo que supera la franquicia</option></select></label>
              <label class="fld">IVA aparte (%)<input id="pq-iva" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Déjalo en 0 si la tasa ya incluye el IVA.</small></label>
            </div>
          </fieldset>
        </div>
        <div class="results" id="pq-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "Se suma el valor de la mercancía y el envío: ese es el valor del paquete en dólares. Si no supera la franquicia, no se calcula impuesto. Si la supera, la tasa se aplica sobre todo el valor o solo sobre lo que excede la franquicia, según lo que elijas.",
        "Si además corresponde IVA aparte, se calcula sobre la base gravada más la tasa. Todo se pasa a pesos mexicanos con el tipo de cambio y al final se suman los cargos de la paquetería.",
    ], "Total = (mercancía + envío + tasa + IVA) × tipo de cambio + cargos de la paquetería")
    fuentes = (f"Última revisión: {REVISION2}. La franquicia y la tasa de ejemplo no son necesariamente las vigentes: cambian por decreto y según el país de origen (no es lo mismo un envío desde Estados Unidos o Canadá que desde China). "
               f"Consulta los valores vigentes en el {LINK_SAT} y en la {LINK_ANAM}. Tipo de cambio de referencia: {LINK_ERAPI} (fuente no oficial); el tipo de cambio FIX lo publica {LINK_BANXICO}.")
    faqs = [
        ("¿Cuánto pago de impuestos por una compra en Shein o Temu en México?", "Depende del valor del paquete, del país de origen y de la tasa vigente. Ingresa el valor y el envío en dólares, la franquicia y la tasa que aplican hoy: la calculadora te muestra el impuesto y el total en pesos. Revisa también si la tienda ya cobra los impuestos en el carrito."),
        ("¿Por qué la calculadora trae valores de ejemplo?", "Para que veas cómo funciona. La franquicia y las tasas para envíos por paquetería cambiaron varias veces y dependen del país de origen; reemplázalos por los vigentes del SAT o la ANAM antes de usar el resultado."),
        ("¿La franquicia incluye el envío?", "Normalmente se considera el valor total del paquete. Si en tu caso la franquicia se aplica solo a la mercancía, ingresa el envío en cero y súmalo en los cargos."),
        ("¿Conviene comprar el mismo producto en México?", "Muchas veces sí, sobre todo si el producto ya está en Amazon México o Mercado Libre con envío local y garantía. Compara el total de la calculadora con el precio local."),
    ]
    return pagina_herramienta("calculadora-de-impuestos-por-paqueteria", cuerpo, faqs,
                              [("Conversor de monedas", "recursos/conversor-de-monedas/")],
                              "Resultado orientativo, calculado con los valores que ingresas. No reemplaza el cálculo de la paquetería ni de la aduana.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-impuestos-por-compras-en-el-exterior", "conversor-de-monedas"))


# ---------- 26. Aguinaldo (Argentina y México) ----------
def aguinaldo():
    cuerpo = f'''      <section class="tool split" data-tool="aguinaldo">
        <div class="inputs">
          {seg_pais("agp", "ar")}
          <div data-solo="ar">
            <p class="tool-intro">El aguinaldo o Sueldo Anual Complementario (SAC) se cobra en dos cuotas: una por el primer semestre y otra por el segundo.</p>
            <div class="grid2">
              <label class="fld">Mejor sueldo bruto del semestre ($)<input id="ag-sueldo" type="number" min="0" step="any" value="900000" inputmode="decimal"><small>La remuneración mensual más alta del semestre.</small></label>
              <label class="fld">Semestre<select id="ag-sem"><option value="1">Primero (enero a junio)</option><option value="2" selected>Segundo (julio a diciembre)</option></select></label>
              <label class="fld">Año<input id="ag-anio" type="number" min="2000" max="2100" step="1" value="2026"></label>
              <label class="fld">Días trabajados en el semestre<input id="ag-dias" type="number" min="0" max="184" step="1" value="184"><small id="ag-dias-nota">Si trabajaste el semestre completo, dejalo como está.</small></label>
              <label class="fld">Aportes del trabajador (%)<input id="ag-ap" type="number" min="0" max="100" step="any" value="17" inputmode="decimal">{ej("ANSES o en tu recibo de sueldo (jubilación, obra social y PAMI)")}</label>
            </div>
          </div>
          <div data-solo="mx" hidden>
            <p class="tool-intro">En México, el aguinaldo se paga antes del 20 de diciembre. Si no trabajaste el año completo, te corresponde la parte proporcional.</p>
            <div class="grid2">
              <label class="fld">Salario mensual (MXN)<input id="ag-mx-sueldo" type="number" min="0" step="any" value="15000" inputmode="decimal"><small>Se toma el salario diario como el mensual ÷ 30.</small></label>
              <label class="fld">Días de aguinaldo por año<input id="ag-mx-dias" type="number" min="0" max="365" step="1" value="15"><small class="ej">Ejemplo: la Ley Federal del Trabajo fija un mínimo; revisa tu contrato, muchas empresas dan más.</small></label>
              <label class="fld">Días trabajados en el año<input id="ag-mx-trab" type="number" min="0" max="365" step="1" value="365"></label>
              <label class="fld">Valor diario de la UMA (MXN)<input id="ag-mx-uma" type="number" min="0" step="any" value="113.14" inputmode="decimal">{ej("el INEGI", True)}</label>
            </div>
          </div>
        </div>
        <div class="results" id="ag-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "<b>Argentina:</b> el aguinaldo de cada semestre es la mitad de la mejor remuneración mensual del semestre. Si no trabajaste el semestre completo, se paga proporcional a los días trabajados sobre los días del semestre (181 o 182 en el primero, según el año, y 184 en el segundo). Del aguinaldo bruto se descuentan los aportes del trabajador.",
        "<b>México:</b> el aguinaldo es el salario diario por los días de aguinaldo (la ley fija un mínimo de 15), proporcional a los días trabajados en el año. Una parte está exenta de ISR: hasta 30 veces el valor diario de la UMA. Lo que supera ese monto es la parte gravada; el ISR exacto depende de tu nómina y no se calcula acá.",
    ], "Argentina: aguinaldo = mejor sueldo ÷ 2 × días trabajados ÷ días del semestre · México: aguinaldo = salario diario × días de aguinaldo × días trabajados ÷ 365; exento = 30 × UMA")
    fuentes = (f"Última revisión: {REVISION2}. Los porcentajes de aportes y el valor de la UMA que aparecen son solo un ejemplo: consultá los vigentes en {LINK_ANSES} y {LINK_ARCA} (Argentina), "
               f"y en el {LINK_INEGI_UMA} y el {LINK_SAT} (México).")
    faqs = [
        ("¿Cómo se calcula el aguinaldo en Argentina?", "Es el 50% de la mejor remuneración mensual del semestre. Si trabajaste menos tiempo, se calcula en proporción a los días trabajados. Al bruto se le descuentan los aportes (jubilación, obra social y PAMI)."),
        ("¿Cómo se calcula el aguinaldo en México?", "Se multiplica el salario diario por los días de aguinaldo que te corresponden (mínimo 15 por ley) y, si no trabajaste todo el año, se toma la parte proporcional a los días trabajados."),
        ("¿El aguinaldo paga impuestos?", "En Argentina, el aguinaldo tiene los mismos aportes que el sueldo y puede tener retención de Ganancias. En México, está exento de ISR hasta 30 veces la UMA diaria; lo que excede paga ISR según la tabla vigente."),
        ("¿Cuándo se paga?", "En Argentina, la primera cuota vence el 30 de junio y la segunda el 18 de diciembre, con días hábiles de gracia. En México, se paga antes del 20 de diciembre. Verificá las fechas vigentes con tu empleador."),
    ]
    return pagina_herramienta("calculadora-de-aguinaldo", cuerpo, faqs,
                              [("Calculadora de sueldo neto", "recursos/calculadora-de-sueldo-neto/")],
                              "Resultado orientativo, calculado con los valores que cargás. No reemplaza la liquidación de tu empleador ni el asesoramiento de un contador.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-sueldo-neto", "calculadora-de-meta-de-ahorro"))


# ---------- 27. Sueldo neto (Argentina y México) ----------
def sueldo_neto():
    cuerpo = f'''      <section class="tool split" data-tool="sueldo">
        <div class="inputs">
          {seg_pais("snp", "ar")}
          <div data-solo="ar">
            <p class="tool-intro">Para empleados en relación de dependencia. Cargá el sueldo bruto mensual y los porcentajes que figuran en tu recibo.</p>
            <div class="grid2">
              <label class="fld">Sueldo bruto mensual ($)<input id="sn-bruto" type="number" min="0" step="any" value="1200000" inputmode="decimal"></label>
              <label class="fld">Jubilación (%)<input id="sn-jub" type="number" min="0" step="any" value="11" inputmode="decimal">{ej("ANSES o en tu recibo")}</label>
              <label class="fld">Obra social (%)<input id="sn-os" type="number" min="0" step="any" value="3" inputmode="decimal">{ej("tu recibo")}</label>
              <label class="fld">PAMI, Ley 19.032 (%)<input id="sn-pami" type="number" min="0" step="any" value="3" inputmode="decimal">{ej("ANSES o en tu recibo")}</label>
              <label class="fld">Tope de la base de aportes ($)<input id="sn-tope" type="number" min="0" step="any" placeholder="Opcional" inputmode="decimal"><small>Solo si tu sueldo supera la base imponible máxima: cargá el valor vigente de ANSES o ARCA.</small></label>
              <label class="fld">Cuota sindical (%)<input id="sn-sind" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Si estás afiliado a un sindicato.</small></label>
              <label class="fld">Ganancias u otras retenciones ($)<input id="sn-gan" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Monto mensual, si te retienen.</small></label>
            </div>
          </div>
          <div data-solo="mx" hidden>
            <p class="tool-intro">Para trabajadores asalariados. El ISR se calcula con la fila de la tabla mensual del SAT que corresponde a tu sueldo.</p>
            <div class="grid2">
              <label class="fld">Sueldo bruto mensual (MXN)<input id="sn-mx-bruto" type="number" min="0" step="any" value="15000" inputmode="decimal"></label>
              <label class="fld">Cuotas IMSS del trabajador (%)<input id="sn-mx-imss" type="number" min="0" step="any" value="2.4" inputmode="decimal"><small class="ej">Ejemplo aproximado: verifica tu recibo de nómina o el IMSS.</small></label>
            </div>
            <fieldset class="rc-fs"><legend>Tu fila de la tabla de ISR mensual <small class="ej">valores de ejemplo, cámbialos</small></legend>
              <div class="grid3">
                <label class="fld">Límite inferior (MXN)<input id="sn-mx-li" type="number" min="0" step="any" value="12935.83" inputmode="decimal"></label>
                <label class="fld">Cuota fija (MXN)<input id="sn-mx-cf" type="number" min="0" step="any" value="1182.88" inputmode="decimal"></label>
                <label class="fld">% sobre el excedente<input id="sn-mx-pc" type="number" min="0" step="any" value="17.92" inputmode="decimal"></label>
              </div>
              {ej("la tabla del artículo 96 de la Ley del ISR que publica el SAT (busca la fila donde cae tu sueldo)", True)}
              <label class="fld">Subsidio para el empleo (MXN)<input id="sn-mx-sub" type="number" min="0" step="any" value="0" inputmode="decimal"><small>Si te corresponde según tu sueldo; figura en tu recibo de nómina.</small></label>
            </fieldset>
          </div>
        </div>
        <div class="results" id="sn-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "<b>Argentina:</b> al sueldo bruto se le restan los aportes del trabajador (jubilación, obra social y PAMI), que se calculan sobre el bruto o, si lo supera, sobre el tope de la base de aportes. Después se restan la cuota sindical y las retenciones que cargues, como Ganancias.",
        "<b>México:</b> el ISR mensual es la cuota fija de tu fila de la tabla más el porcentaje sobre lo que tu sueldo supera el límite inferior. Al bruto se le restan el ISR y las cuotas del IMSS, y se suma el subsidio para el empleo si te corresponde.",
    ], "Argentina: neto = bruto − aportes − cuota sindical − retenciones · México: ISR = cuota fija + (bruto − límite inferior) × %; neto = bruto − ISR − IMSS + subsidio")
    fuentes = (f"Última revisión: {REVISION2}. Los porcentajes y la fila de la tabla de ISR son solo ejemplos: consultá los vigentes en {LINK_ANSES} y {LINK_ARCA} (Argentina), "
               f"y en el {LINK_SAT} y el {LINK_IMSS} (México). Tu recibo de sueldo o de nómina es la mejor referencia.")
    faqs = [
        ("¿Cuánto me descuentan del sueldo bruto en Argentina?", "Los aportes habituales del trabajador son jubilación, obra social y PAMI, que suelen sumar alrededor del 17% del bruto. A eso se pueden sumar la cuota sindical y la retención de Ganancias, según tu caso."),
        ("¿Cómo se calcula el ISR de mi sueldo en México?", "Busca en la tabla mensual del artículo 96 de la Ley del ISR la fila donde cae tu sueldo. El ISR es la cuota fija de esa fila más el porcentaje indicado sobre lo que tu sueldo supera el límite inferior."),
        ("¿Por qué mi recibo no coincide exactamente?", "Porque el recibo puede incluir horas extra, bonos, ausencias, vales, otros descuentos o ajustes del mes. La calculadora es una referencia con los valores básicos que cargás."),
        ("¿Sirve para monotributistas o trabajadores independientes?", "No. Está pensada para empleados en relación de dependencia (Argentina) o asalariados (México). Los independientes tienen otros regímenes de impuestos y aportes."),
    ]
    return pagina_herramienta("calculadora-de-sueldo-neto", cuerpo, faqs,
                              [("Calculadora de aguinaldo", "recursos/calculadora-de-aguinaldo/")],
                              "Resultado orientativo, calculado con los valores que cargás. No reemplaza tu recibo de sueldo ni el asesoramiento de un contador.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-aguinaldo", "calculadora-de-meta-de-ahorro"))


# ---------- 28. Vacaciones (Argentina y México) ----------
def vacaciones():
    cuerpo = f'''      <section class="tool split" data-tool="vacaciones">
        <div class="inputs">
          {seg_pais("vcp", "ar")}
          <div data-solo="ar">
            <p class="tool-intro">Para empleados en relación de dependencia con la Ley de Contrato de Trabajo. La antigüedad se cuenta al 31 de diciembre del año de las vacaciones.</p>
            <div class="grid2">
              <label class="fld">Antigüedad al 31/12 (años)<input id="vc-anios" type="number" min="0" max="60" step="1" value="3"><small>Años completos en la empresa.</small></label>
              <label class="fld">Sueldo bruto mensual ($)<input id="vc-sueldo" type="number" min="0" step="any" value="1200000" inputmode="decimal"></label>
              <label class="fld">¿Trabajaste al menos la mitad de los días hábiles del año?<select id="vc-mitad"><option value="si" selected>Sí</option><option value="no">No (por ejemplo, entraste en el segundo semestre)</option></select></label>
              <label class="fld" id="vc-trab-fld" hidden>Días trabajados en el año<input id="vc-trab" type="number" min="0" max="366" step="1" value="90"><small>Te corresponde 1 día de vacaciones cada 20 días trabajados.</small></label>
              <label class="fld">Aportes del trabajador (%)<input id="vc-ap" type="number" min="0" max="100" step="any" value="17" inputmode="decimal">{ej("ANSES o en tu recibo de sueldo (jubilación, obra social y PAMI)")}</label>
            </div>
          </div>
          <div data-solo="mx" hidden>
            <p class="tool-intro">Con la reforma de 2023 a la Ley Federal del Trabajo, desde el primer año te corresponden 12 días, y se suma la prima vacacional.</p>
            <div class="grid2">
              <label class="fld">Años cumplidos de servicio<input id="vc-mx-anios" type="number" min="0" max="60" step="1" value="1"><small>Si todavía no cumpliste un año, pon 0 y carga los meses.</small></label>
              <label class="fld" id="vc-mx-meses-fld" hidden>Meses trabajados<input id="vc-mx-meses" type="number" min="0" max="11" step="1" value="6"><small>Se paga la parte proporcional (por ejemplo, si terminas la relación laboral).</small></label>
              <label class="fld">Salario mensual (MXN)<input id="vc-mx-sueldo" type="number" min="0" step="any" value="15000" inputmode="decimal"><small>Se toma el salario diario como el mensual ÷ 30.</small></label>
              <label class="fld">Prima vacacional (%)<input id="vc-mx-prima" type="number" min="25" max="100" step="any" value="25" inputmode="decimal"><small>La ley fija un mínimo de 25%; tu contrato puede dar más.</small></label>
              <label class="fld">Valor diario de la UMA (MXN)<input id="vc-mx-uma" type="number" min="0" step="any" value="113.14" inputmode="decimal">{ej("el INEGI", True)}</label>
            </div>
          </div>
        </div>
        <div class="results" id="vc-out" aria-live="polite"></div>
      </section>
'''
    como = como_html([
        "<b>Argentina:</b> según el artículo 150 de la Ley de Contrato de Trabajo, te corresponden 14 días corridos si tenés menos de 5 años de antigüedad, 21 días de 5 a 10 años, 28 días de 10 a 20 años y 35 días con más de 20 años. Si no trabajaste al menos la mitad de los días hábiles del año, te corresponde 1 día cada 20 días trabajados. Cada día de vacaciones se paga como el sueldo mensual dividido 25 (no 30): por eso cobrás un plus.",
        "<b>México:</b> según el artículo 76 de la Ley Federal del Trabajo, te corresponden 12 días el primer año, 2 días más por cada año hasta los 20 días del quinto año y, desde el sexto, 2 días más por cada 5 años de servicio. Sobre lo que cobras por esos días se suma la prima vacacional, de al menos 25%. La prima está exenta de ISR hasta 15 veces la UMA diaria.",
    ], "Argentina: pago = sueldo ÷ 25 × días; plus = (sueldo ÷ 25 − sueldo ÷ 30) × días · México: pago = salario diario × días; prima = pago × 25%; exento = 15 × UMA")
    fuentes = (f"Última revisión: 29/12/2026. Días según la Ley de Contrato de Trabajo (Argentina, art. 150, 151 y 155) y la Ley Federal del Trabajo (México, art. 76, 79 y 80). "
               f"Los aportes y la UMA son ejemplos: consultá los vigentes en {LINK_ANSES} (Argentina) y en el {LINK_INEGI_UMA} y el {LINK_SAT} (México). Tu convenio colectivo o contrato puede dar más días.")
    faqs = [
        ("¿Cuántos días de vacaciones me corresponden en Argentina?", "Depende de tu antigüedad al 31 de diciembre: 14 días corridos con menos de 5 años, 21 días de 5 a 10 años, 28 días de 10 a 20 años y 35 días con más de 20 años. Tu convenio puede dar más."),
        ("¿Cómo se pagan las vacaciones en Argentina?", "Cada día de vacaciones se calcula como el sueldo mensual dividido 25, y se cobra antes de salir. Como el mes tiene 30 días, ese cálculo deja un plus vacacional a tu favor."),
        ("¿Cuántos días de vacaciones me tocan en México en 2027?", "Desde la reforma de 2023: 12 días el primer año, 14 el segundo, 16 el tercero, 18 el cuarto y 20 el quinto. Del sexto al décimo año, 22 días, y a partir de ahí 2 días más por cada 5 años de servicio."),
        ("¿Qué es la prima vacacional?", "Es un pago extra en México de al menos el 25% de lo que cobras por tus días de vacaciones. Está exenta de ISR hasta 15 veces la UMA diaria; lo que excede paga ISR en la nómina."),
    ]
    return pagina_herramienta("calculadora-de-vacaciones", cuerpo, faqs,
                              [("Calculadora de aguinaldo", "recursos/calculadora-de-aguinaldo/"), ("Calculadora de sueldo neto", "recursos/calculadora-de-sueldo-neto/")],
                              "Resultado orientativo, calculado con los valores que cargás. No reemplaza la liquidación de tu empleador, tu convenio colectivo ni el asesoramiento de un contador o abogado laboral.",
                              como=como, fuentes=fuentes, hermanas=("calculadora-de-aguinaldo", "calculadora-de-sueldo-neto"))


TANDA2 = [("calculadora-de-cetes", cetes), ("calculadora-de-prestamos", prestamos), ("calculadora-de-meta-de-ahorro", meta_ahorro),
          ("calculadora-de-plazo-fijo", plazo_fijo), ("calculadora-de-actualizacion-de-alquiler", alquiler),
          ("calculadora-de-impuestos-por-paqueteria", paqueteria), ("calculadora-de-aguinaldo", aguinaldo), ("calculadora-de-sueldo-neto", sueldo_neto), ("calculadora-de-vacaciones", vacaciones)]


def main():
    escribir("recursos/index.html", portada())
    escribir("recursos/conversor-de-monedas/index.html", conversor())
    escribir("recursos/calculadora-de-exportacion/index.html", exportacion())
    escribir("recursos/calculadora-de-carga/index.html", carga())
    escribir("recursos/calculadora-de-precio-y-margen/index.html", margen())
    escribir("recursos/tabla-de-talles/index.html", talles())
    escribir("recursos/conversor-de-nomenclatura-dental/index.html", dental())
    escribir("recursos/diferencia-horaria/index.html", horario())
    escribir("recursos/conversor-de-unidades/index.html", unidades())
    escribir("recursos/enchufes-y-corriente/index.html", enchufes())
    for clave, fn in [("calculadora-de-impuestos-por-compras-en-el-exterior", impuestos_exterior), ("calculadora-dolar-tarjeta", dolar_tarjeta),
                      ("calculadora-cuotas-o-contado", cuotas_contado), ("calculadora-de-interes-compuesto", interes_compuesto),
                      ("calculadora-de-presupuesto-de-viaje", presupuesto_viaje), ("calculadora-de-nafta-para-viajes", nafta_viaje),
                      ("calculadora-de-propinas", propinas), ("calculadora-de-asado-por-persona", asado),
                      ("calculadora-de-consumo-de-yerba", yerba), ("calculadora-de-consumo-electrico", consumo_electrico)]:
        escribir(f"recursos/{clave}/index.html", fn())
    for clave, fn in TANDA2:
        escribir(f"recursos/{clave}/index.html", fn())


if __name__ == "__main__":
    main()
