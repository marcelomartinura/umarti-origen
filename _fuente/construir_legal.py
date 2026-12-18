#!/usr/bin/env python3
"""Genera las páginas legales (términos, privacidad, cookies, arrepentimiento) y las páginas
institucionales Quiénes somos (/quienes-somos/) y Contacto (/contacto/).

Uso:  python3 _fuente/construir_legal.py

Modo "portal" (decisión del 14/12/2026): Umarti Origen es un portal de contenidos con enlaces de
afiliados y publicidad, sin venta propia por ahora. El titular figura como "Umarti Origen" y el
contacto es el correo de comun.CONTACTO_EMAIL (un único lugar para cambiarlo). No se publican
datos personales del responsable. Si se habilita la venta directa, hay que volver a agregar los
datos del titular y las condiciones de venta, y hacer revisar los textos por un abogado.
"""
import html, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import comun  # noqa: E402
from comun import escribir, DEFENSA_CONSUMIDOR, CONTACTO_EMAIL  # noqa: E402

esc = html.escape

DATOS = {
    "marca": "Umarti Origen",
    "jurisdiccion": "los tribunales ordinarios de la Ciudad Autónoma de Buenos Aires, República Argentina",
    "actualizado": "2026-12-14",
}


def correo():
    return f'<a href="mailto:{esc(CONTACTO_EMAIL)}">{esc(CONTACTO_EMAIL)}</a>'


LEGALES = [("terminos", "Términos y condiciones"), ("privacidad", "Política de privacidad"), ("cookies", "Política de cookies"), ("arrepentimiento", "Compras y arrepentimiento")]
INSTITUCIONAL = [("quienes-somos", "Quiénes somos"), ("contacto", "Contacto")]


def page(slug, titulo, desc, cuerpo, toc, seccion="legal"):
    """seccion="legal" -> /legal/<slug>/ ; seccion="inst" -> /<slug>/"""
    pre = "../../" if seccion == "legal" else "../"
    indice = "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t in toc)
    leg = "".join(f'<li><a href="{pre}legal/{s}/"{" aria-current=\"page\"" if s == slug else ""}>{t}</a></li>' for s, t in LEGALES)
    ins = "".join(f'<li><a href="{pre}{s}/"{" aria-current=\"page\"" if s == slug else ""}>{t}</a></li>' for s, t in INSTITUCIONAL)
    miga = '<li>Legal</li>' if seccion == "legal" else ""
    eyebrow = "Información legal" if seccion == "legal" else "Umarti Origen"
    fecha = f'\n        <p class="muted">Última actualización: {comun.fecha_larga(DATOS["actualizado"])}</p>' if seccion == "legal" else ""
    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(titulo)} | Umarti Origen</title>
  <meta name="description" content="{esc(desc)}">
{comun.FUENTES}
  <link rel="stylesheet" href="{pre}assets/css/umarti.css">
  <link rel="stylesheet" href="{pre}assets/css/blog.css">
  <link rel="stylesheet" href="{pre}assets/css/legal.css">
</head>
<body>

{comun.header(pre)}

  <main>
    <div class="wrap">
      <nav class="crumbs" aria-label="Ubicación"><ol><li><a href="{pre}">Inicio</a></li>{miga}<li aria-current="page">{esc(titulo)}</li></ol></nav>
      <header class="lg-head">
        <span class="eyebrow">{eyebrow}</span>
        <h1>{esc(titulo)}</h1>{fecha}
      </header>
      <div class="lg-layout">
        <article class="prose lg-prose">
{cuerpo}
        </article>
        <aside class="lg-side">
          {f'<div class="box toc"><h2>En esta página</h2><ol>{indice}</ol></div>' if toc else ''}
          <div class="box"><h2>Umarti Origen</h2><ul class="mini-list">{ins}</ul></div>
          <div class="box"><h2>Legal</h2><ul class="mini-list">{leg}</ul></div>
        </aside>
      </div>
    </div>
  </main>

{comun.footer(pre)}

  <script src="{pre}assets/js/header.js"></script>
</body>
</html>
'''


def secciones(items):
    """items: [(ancla, título, html)] -> (html, toc)"""
    out = "\n".join(f'          <h2 id="{a}">{esc(t)}</h2>\n{h}' for a, t, h in items)
    return out, [(a, t) for a, t, _ in items]


# ---------- Términos y condiciones ----------
def terminos():
    s, toc = secciones([
        ("titular", "Quiénes somos", f'''          <p><b>{esc(DATOS["marca"])}</b> es un portal informativo sobre productos, servicios y destinos con origen, con foco en Argentina y la región. Publicamos notas, guías, herramientas y recomendaciones de productos y viajes. Para cualquier consulta podés escribirnos a {correo()}.</p>
          <p>Al usar el sitio aceptás estos términos. Si no estás de acuerdo con ellos, te pedimos que no lo uses.</p>'''),
        ("servicios", "Qué ofrece el sitio", '''          <ul>
            <li><b>Contenido informativo:</b> notas del blog, guías de viaje, recursos y calculadoras de uso libre y gratuito.</li>
            <li><b>Recomendaciones de productos:</b> selecciones de productos que se compran en tiendas de terceros, a través de enlaces.</li>
            <li><b>Hub de Oportunidades:</b> un espacio para publicar y buscar productos y servicios de comercio exterior.</li>
            <li><b>Cuponera:</b> descuentos de comercios aliados.</li>
          </ul>'''),
        ("compras", "Compras en sitios de terceros", '''          <p>Por ahora Umarti Origen <b>no vende productos de forma directa</b>. Cuando un producto o servicio te interesa, el botón te lleva al sitio de la tienda o plataforma que lo vende (por ejemplo Mercado Libre, Amazon o plataformas de viaje). La compra, el precio, el pago, el envío, las devoluciones, el derecho de arrepentimiento y la garantía quedan a cargo de ese vendedor, con sus propias condiciones. Te recomendamos leerlas antes de comprar.</p>
          <p>Los precios, la disponibilidad y las características que mostramos son orientativos y pueden cambiar sin aviso en el sitio del vendedor, que es el que vale.</p>'''),
        ("afiliados", "Enlaces de afiliados y publicidad", '''          <p>Algunos enlaces del sitio son <b>enlaces de afiliados</b>: si comprás a través de ellos, podemos recibir una comisión, sin costo adicional para vos. Esto no cambia el precio que pagás. Como Afiliado de Amazon, obtenemos ingresos por las compras adscritas que cumplen los requisitos aplicables.</p>
          <p>El sitio también puede mostrar <b>avisos publicitarios</b>, propios o de redes como Google AdSense. Los avisos se identifican como tales y no son recomendaciones de Umarti Origen.</p>'''),
        ("terceros", "Enlaces a sitios de terceros", '''          <p>El sitio incluye enlaces a sitios que no controlamos. No somos responsables de su contenido, de sus políticas de privacidad ni de los productos o servicios que ofrecen. Al entrar a esos sitios se aplican sus propios términos.</p>'''),
        ("hub", "Hub de Oportunidades", '''          <p>En el Hub, Umarti Origen facilita el contacto entre compradores y vendedores. No somos parte de las operaciones que surjan de ese contacto, no garantizamos su resultado y no intervenimos en los pagos. Cada parte es responsable de verificar a su contraparte, la mercadería, los permisos y las condiciones de la operación. Quien publica una oferta o una búsqueda declara que la información es verdadera y que tiene derecho a ofrecerla.</p>'''),
        ("cupones", "Cupones", '''          <p>Cada cupón tiene sus condiciones y su fecha de vencimiento, que figuran en el propio cupón. El comercio que lo ofrece es el responsable de respetarlo.</p>'''),
        ("herramientas", "Carácter informativo del contenido", '''          <p>Las notas, guías y calculadoras son informativas y de referencia. No reemplazan el asesoramiento de un profesional (contador, despachante de aduana, abogado, médico). Las cotizaciones de monedas y otros datos provienen de fuentes externas y pueden diferir de los oficiales o de los de tu banco.</p>'''),
        ("propiedad", "Propiedad intelectual", '''          <p>Los textos, fotos, logos, diseños y herramientas del sitio pertenecen a Umarti Origen o a sus autores, y están protegidos por las leyes de propiedad intelectual. Podés compartir enlaces a nuestras páginas, pero no copiar el contenido sin autorización. Las marcas de terceros mencionadas pertenecen a sus titulares.</p>'''),
        ("responsabilidad", "Uso del sitio", '''          <p>Te comprometés a usar el sitio de buena fe: no publicar información falsa, no intentar acceder a áreas restringidas y no usarlo para actividades ilegales. Podemos dar de baja publicaciones que no cumplan estos términos.</p>
          <p>Hacemos lo posible para que el sitio funcione sin interrupciones y con información correcta, pero puede haber errores o demoras. Los corregimos apenas los detectamos.</p>'''),
        ("cambios", "Cambios en estos términos", '''          <p>Podemos actualizar estos términos. La fecha de la última actualización figura arriba.</p>'''),
        ("ley", "Ley aplicable y consultas", f'''          <p>Estos términos se rigen por las leyes de la República Argentina. Para cualquier controversia son competentes {esc(DATOS["jurisdiccion"])}, sin perjuicio de los derechos que la ley de defensa del consumidor te reconozca.</p>
          <p>Si tenés una consulta o un reclamo sobre el sitio, escribinos a {correo()}.</p>'''),
    ])
    return page("terminos", "Términos y condiciones", "Condiciones de uso de Umarti Origen: portal informativo, enlaces de afiliados, publicidad, enlaces a terceros, Hub de Oportunidades y cupones.", s, toc)


# ---------- Privacidad ----------
def privacidad():
    s, toc = secciones([
        ("responsable", "Responsable", f'''          <p>Esta política explica cómo <b>{esc(DATOS["marca"])}</b>, portal informativo, trata la información de quienes visitan el sitio. Para cualquier consulta sobre tus datos escribinos a {correo()}.</p>'''),
        ("datos", "Qué datos recolectamos", '''          <ul>
            <li><b>Datos que nos das:</b> nombre, correo, teléfono, empresa, país y mensajes, cuando nos escribís o completás un formulario (consultas, Hub de Oportunidades, cupones o publicidad).</li>
            <li><b>Datos de navegación:</b> páginas visitadas, tipo de dispositivo, navegador y país o ciudad aproximados, a través de cookies y herramientas de medición y publicidad (ver más abajo y la <a href="../cookies/">Política de cookies</a>).</li>
            <li><b>Datos guardados en tu navegador:</b> tus favoritos se guardan solo en tu dispositivo y no nos llegan.</li>
          </ul>
          <p>No vendemos productos de forma directa, así que no recolectamos datos de pago ni de entrega: cuando comprás en una tienda de terceros, esos datos los trata esa tienda según su propia política.</p>'''),
        ("finalidad", "Para qué los usamos", '''          <ul>
            <li>Responder tus consultas y, en el Hub, poner en contacto a compradores y vendedores cuando vos lo pedís.</li>
            <li>Medir el uso del sitio de forma agregada para mejorarlo.</li>
            <li>Mostrar publicidad y medir su rendimiento.</li>
            <li>Registrar las visitas que llegan a tiendas de terceros desde nuestros enlaces de afiliados.</li>
            <li>Enviarte novedades, solo si nos diste tu consentimiento. Podés darte de baja en cualquier momento.</li>
          </ul>
          <p>Los datos que completás en los formularios (por ejemplo, el de publicidad o el de novedades) se usan solo para responderte o para enviarte las novedades que pediste. No vendemos tus datos.</p>'''),
        ("analytics", "Google Analytics", '''          <p>Usamos <b>Google Analytics</b>, un servicio de medición de Google, que usa cookies para saber, de forma agregada, cuántas personas visitan el sitio, qué páginas ven y desde dónde llegan. Google trata esa información según su <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Política de privacidad</a>. Podés evitar que Google Analytics registre tus visitas con el <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">complemento de inhabilitación de Google Analytics</a> para tu navegador.</p>'''),
        ("publicidad", "Publicidad de Google AdSense", '''          <p>El sitio puede mostrar anuncios de <b>Google AdSense</b> y de otros proveedores de publicidad. Estos proveedores, incluido Google, usan <b>cookies de terceros</b> para mostrar anuncios según tus visitas anteriores a este y a otros sitios web.</p>
          <ul>
            <li>Las cookies publicitarias permiten a Google y a sus socios mostrarte <b>anuncios personalizados</b> en función de tus visitas a este y a otros sitios de internet.</li>
            <li>Podés desactivar los anuncios personalizados en la <a href="https://adssettings.google.com" target="_blank" rel="noopener">Configuración de anuncios de Google</a>. También podés desactivar las cookies de otros proveedores de publicidad en <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">www.aboutads.info</a>.</li>
            <li>Si desactivás la personalización, vas a seguir viendo anuncios, pero no basados en tus intereses.</li>
            <li>Para saber cómo usa Google la información de los sitios que usan sus servicios, consultá <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">Cómo utiliza Google la información de sitios web o aplicaciones que usan sus servicios</a>.</li>
          </ul>'''),
        ("afiliados", "Enlaces de afiliados", '''          <p>Cuando hacés clic en un enlace de afiliado (por ejemplo, a Mercado Libre, Amazon o plataformas de viaje), la tienda de destino puede guardar una cookie en tu navegador para saber que llegaste desde Umarti Origen y asignarnos una comisión si comprás. Esa cookie la coloca y la gestiona la tienda de destino, según su propia política de privacidad y de cookies.</p>'''),
        ("terceros", "Con quién compartimos datos", '''          <p>Solo con quienes nos ayudan a prestar el servicio y en la medida necesaria: proveedores de alojamiento y base de datos, herramientas de medición y publicidad (como Google), y, en el Hub, la contraparte con la que pediste contactarte. Algunos de estos proveedores pueden almacenar datos fuera de tu país. También podemos compartirlos si una autoridad competente lo exige por ley.</p>'''),
        ("conservacion", "Cuánto tiempo los guardamos", '''          <p>Mientras sean necesarios para la finalidad para la que los diste, o hasta que nos pidas borrarlos.</p>'''),
        ("derechos", "Tus derechos", f'''          <p>Podés pedir en cualquier momento <b>acceder</b> a tus datos, <b>rectificarlos</b>, <b>actualizarlos</b>, <b>suprimirlos</b> y <b>oponerte</b> a que los usemos con fines de publicidad. Escribinos a {correo()} con lo que necesitás. Te respondemos dentro de los plazos legales.</p>
          <p><b>Si estás en Argentina:</b> el titular de los datos personales tiene la facultad de ejercer el derecho de acceso a ellos en forma gratuita a intervalos no inferiores a seis meses, salvo que se acredite un interés legítimo al efecto, conforme lo establecido en el artículo 14, inciso 3 de la Ley N° 25.326. La Agencia de Acceso a la Información Pública, en su carácter de Órgano de Control de la Ley N° 25.326, tiene la atribución de atender las denuncias y reclamos que interpongan quienes resulten afectados en sus derechos por incumplimiento de las normas vigentes en materia de protección de datos personales.</p>
          <p><b>Si estás en México:</b> podés ejercer tus derechos de acceso, rectificación, cancelación y oposición (derechos ARCO) escribiendo al correo indicado.</p>
          <p><b>Si estás en la Unión Europea o en España:</b> además podés pedir la portabilidad o la limitación del tratamiento, y presentar un reclamo ante la autoridad de protección de datos de tu país.</p>'''),
        ("seguridad", "Seguridad", '''          <p>Usamos conexiones cifradas y proveedores con medidas de seguridad reconocidas. El acceso a la información está limitado a las personas que la necesitan.</p>'''),
        ("menores", "Menores de edad", '''          <p>El sitio no está dirigido a menores de 13 años y no recolectamos a sabiendas datos de menores.</p>'''),
        ("cambios", "Cambios en esta política", '''          <p>Si cambiamos esta política, lo publicamos en esta página con la nueva fecha de actualización.</p>'''),
    ])
    return page("privacidad", "Política de privacidad", "Qué datos trata Umarti Origen, cómo usa Google Analytics, Google AdSense y enlaces de afiliados, y cómo desactivar los anuncios personalizados.", s, toc)


# ---------- Cookies ----------
def cookies():
    s, toc = secciones([
        ("que-son", "Qué son las cookies", '''          <p>Son pequeños archivos que un sitio guarda en tu navegador para recordar información, como tus preferencias. También usamos el almacenamiento local del navegador, que funciona de forma parecida.</p>'''),
        ("cuales", "Cuáles usamos", '''          <div class="table-wrap"><table>
            <thead><tr><th>Tipo</th><th>Para qué</th><th>Quién la coloca</th></tr></thead>
            <tbody>
              <tr><td><b>Necesarias</b></td><td>Que el sitio funcione: recordar tus favoritos.</td><td>Umarti Origen</td></tr>
              <tr><td><b>De medición</b></td><td>Saber cuántas personas visitan cada página, de forma agregada, para mejorar el sitio.</td><td>Google Analytics</td></tr>
              <tr><td><b>De publicidad</b></td><td>Mostrar anuncios, también personalizados según tus visitas a este y a otros sitios, y medir su rendimiento.</td><td>Google AdSense y otros proveedores de publicidad</td></tr>
              <tr><td><b>De afiliados</b></td><td>Que la tienda de destino sepa que llegaste desde nuestro enlace.</td><td>Tiendas y plataformas de viaje de destino</td></tr>
            </tbody>
          </table></div>
          <p>Las de medición, publicidad y afiliados las colocan terceros, con sus propias políticas de privacidad. Más detalle en la <a href="../privacidad/">Política de privacidad</a>.</p>'''),
        ("control", "Cómo controlarlas", '''          <ul>
            <li>Podés borrar o bloquear las cookies desde la configuración de tu navegador. Si bloqueás las necesarias, algunas funciones, como los favoritos, pueden dejar de funcionar.</li>
            <li>Anuncios personalizados de Google: desactivalos en la <a href="https://adssettings.google.com" target="_blank" rel="noopener">Configuración de anuncios de Google</a>. Otros proveedores: <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">www.aboutads.info</a>.</li>
            <li>Google Analytics: <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">complemento de inhabilitación</a>.</li>
          </ul>'''),
    ])
    return page("cookies", "Política de cookies", "Qué cookies usa Umarti Origen (medición, publicidad de Google AdSense y afiliados) y cómo podés controlarlas.", s, toc)


# ---------- Compras y arrepentimiento ----------
def arrepentimiento():
    cuerpo = f'''          <p class="lead-lg">Por ahora <b>Umarti Origen no vende productos de forma directa</b>. Las compras se hacen en los sitios de las tiendas y plataformas a las que te llevan nuestros enlaces.</p>
          <h2 id="como-arrepentirte">Si querés arrepentirte de una compra</h2>
          <ol>
            <li><b>Identificá dónde compraste.</b> Es el sitio al que te llevó el botón "Ver en..." (por ejemplo Mercado Libre o Amazon) y figura en el correo de confirmación de tu compra.</li>
            <li><b>Usá el botón de arrepentimiento o la política de devoluciones de ese vendedor.</b> La venta, el pago, el envío, las devoluciones y la garantía están a cargo de ese vendedor, según sus propias condiciones.</li>
            <li><b>Si estás en Argentina:</b> en las compras a distancia tenés derecho a arrepentirte dentro de los 10 días corridos, según el artículo 34 de la Ley 24.240 de Defensa del Consumidor y el artículo 1110 del Código Civil y Comercial de la Nación. Ese derecho lo ejercés ante el vendedor.</li>
          </ol>
          <p>Si el vendedor no te responde, podés iniciar un reclamo en la <a href="{DEFENSA_CONSUMIDOR}" target="_blank" rel="noopener">Ventanilla Única Federal de Defensa de las y los Consumidores</a>. Y si necesitás ayuda para saber a quién dirigirte, escribinos a {correo()}.</p>'''
    return page("arrepentimiento", "Compras y arrepentimiento", "Cómo arrepentirte de una compra hecha desde un enlace de Umarti Origen: las compras se hacen en sitios de terceros y aplica la política de cada vendedor.", cuerpo, [])


# ---------- Quiénes somos ----------
def quienes_somos():
    cuerpo = f'''          <p class="lead-lg"><b>Umarti Origen</b> es un portal sobre productos, servicios y destinos que se eligen por su origen, empezando por Argentina y la región.</p>
          <h2 id="que-hacemos">Qué vas a encontrar</h2>
          <ul>
            <li><b>Productos con origen:</b> notas y selecciones de productos regionales (mate, café, alimentos, artículos regionales y más), con enlaces a las tiendas donde se compran.</li>
            <li><b>Viajes:</b> guías de destinos de Argentina y México, con ideas para organizar el viaje.</li>
            <li><b>Comercio exterior:</b> notas, recursos y calculadoras para quienes quieren exportar o importar, y el Hub de Oportunidades para conectar compradores y vendedores.</li>
            <li><b>Cupones y recursos:</b> descuentos de comercios aliados y herramientas gratuitas de uso diario.</li>
          </ul>
          <h2 id="como-trabajamos">Cómo elaboramos el contenido</h2>
          <ul>
            <li><b>Fuentes verificables:</b> las notas y guías se arman a partir de fuentes oficiales y públicas (organismos de turismo, aduanas, normativa vigente, datos de los propios productores y comercios) y las citamos cuando un dato es importante.</li>
            <li><b>Fecha y actualización:</b> cada nota indica su fecha de publicación. Cuando cambia un dato relevante (precios de referencia, requisitos de viaje o de exportación, normativa), la revisamos y actualizamos.</li>
            <li><b>Recomendaciones independientes:</b> elegimos los productos, destinos y recursos por su origen y su utilidad para el lector. Que un enlace sea de afiliado no cambia lo que recomendamos ni cómo lo presentamos.</li>
            <li><b>Herramientas con fórmulas explicadas:</b> las calculadoras muestran en qué se basan sus resultados, que son orientativos y no reemplazan el asesoramiento de un profesional (despachante, contador o agente de viajes).</li>
            <li><b>Correcciones:</b> si encontrás un error o un dato desactualizado, escribinos y lo corregimos.</li>
          </ul>
          <h2 id="publicidad">Publicidad y contenido patrocinado</h2>
          <p>La publicidad se muestra separada del contenido y está identificada como tal. Si alguna vez publicamos una nota patrocinada o en alianza con una marca, lo vamos a indicar claramente al comienzo de la nota.</p>
          <h2 id="como-se-financia">Cómo se financia el sitio</h2>
          <p>El contenido es gratuito. El sitio se sostiene con publicidad y con enlaces de afiliados: si comprás a través de algunos de nuestros enlaces, la tienda nos paga una comisión, sin costo adicional para vos. Por ahora no vendemos productos de forma directa. Más detalle en los <a href="../legal/terminos/">Términos y condiciones</a>.</p>
          <h2 id="ecosistema">Parte del Ecosistema Umarti</h2>
          <p>Umarti Origen forma parte del Ecosistema Umarti, junto con <a href="https://www.umartidigital.com" target="_blank" rel="noopener">Umarti Digital</a>, consultoría y evolución digital.</p>
          <h2 id="contacto">Contacto</h2>
          <p>Para consultas, propuestas o publicidad escribinos a {correo()} o entrá a <a href="../contacto/">Contacto</a>.</p>'''
    return page("quienes-somos", "Quiénes somos", "Umarti Origen es un portal sobre productos, servicios y destinos con origen: productos regionales, viajes y comercio exterior, empezando por Argentina.", cuerpo, [], seccion="inst")


# ---------- Contacto ----------
def contacto():
    cuerpo = f'''          <p class="lead-lg">Escribinos a <b>{correo()}</b>.</p>
          <h2 id="motivos">¿Sobre qué podés escribirnos?</h2>
          <ul>
            <li><b>Consultas sobre el contenido</b> o errores que encuentres en una nota o una herramienta.</li>
            <li><b>Publicidad:</b> si querés anunciar tu marca, mirá también <a href="../publicidad/">Anunciá en Umarti</a>.</li>
            <li><b>Hub de Oportunidades y cupones:</b> para publicar una oferta, una búsqueda o un descuento.</li>
            <li><b>Privacidad:</b> para ejercer tus derechos sobre tus datos (ver la <a href="../legal/privacidad/">Política de privacidad</a>).</li>
          </ul>
          <h2 id="compras">¿Compraste un producto?</h2>
          <p>Las compras se hacen en el sitio de cada vendedor. Para envíos, cambios o devoluciones contactá directamente a la tienda donde compraste. Más información en <a href="../legal/arrepentimiento/">Compras y arrepentimiento</a>.</p>'''
    return page("contacto", "Contacto", "Cómo contactar a Umarti Origen: consultas, publicidad, Hub de Oportunidades y privacidad.", cuerpo, [], seccion="inst")


def main():
    escribir("legal/terminos/index.html", terminos())
    escribir("legal/privacidad/index.html", privacidad())
    escribir("legal/cookies/index.html", cookies())
    escribir("legal/arrepentimiento/index.html", arrepentimiento())
    escribir("quienes-somos/index.html", quienes_somos())
    escribir("contacto/index.html", contacto())


if __name__ == "__main__":
    main()
