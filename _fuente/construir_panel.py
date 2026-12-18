#!/usr/bin/env python3
"""Genera el Panel de administración en panel/index.html

Uso:  python3 _fuente/construir_panel.py

El panel es una página privada (no aparece en Google) que lee y guarda en Supabase.
Las listas de categorías, temas y destinos salen de las mismas fuentes que el sitio.
"""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "viajes"))
import comun  # noqa: E402
from comun import escribir  # noqa: E402
from construir_blog import CATEGORIAS, TEMAS as TEMAS_BLOG, TEMAS_INTERES, TEMAS_VIAJES  # noqa: E402
sys.path.insert(0, os.path.join(AQUI, "blog"))
from autores import AUTORES, TEMAS_OPINION  # noqa: E402
from destinos import DESTINOS, PAISES  # noqa: E402
import construir_viajes as cv  # noqa: E402
import construir_recursos as cr  # noqa: E402
import construir_cupones as ccu  # noqa: E402
from supabase_config import SUPABASE_URL, SUPABASE_KEY  # noqa: E402

cat = json.load(open(os.path.join(AQUI, "tienda", "catalogo.json"), encoding="utf-8"))
DATOS = {
    "supabase": {"url": SUPABASE_URL, "key": SUPABASE_KEY},
    "categorias": CATEGORIAS,
    "temas": [{"clave": t["clave"], "nombre": t["nombre"]} for t in cat.get("temas", [])],
    "destinos": [{"slug": d["slug"], "nombre": d["nombre"], "pais": PAISES[d["pais"]]["nombre"]} for d in DESTINOS],
    "paises": ["Argentina", "México", "Uruguay", "Paraguay", "Chile", "Brasil", "Otro"],
    "viajes": {
        "tipos": cv.TIPOS,
        "paises": [v["nombre"] for v in PAISES.values()],
        "notas": sorted([{"slug": n["slug"], "titulo": n["titulo"], "seccion": n.get("seccion", "")} for n in cv.NOTAS.values() if not n.get("borrador")], key=lambda n: n["titulo"]),
        "presupuestos": ["Bajo", "Medio", "Alto"],
    },
    "cupones": {"categorias": [c[0] for c in ccu.CATS], "paises": ["Argentina", "México", "En línea", "Uruguay", "Chile", "España", "Estados Unidos", "Otro"]},
    "blog": {"temas": TEMAS_BLOG, "temas_opinion": TEMAS_OPINION, "temas_interes": TEMAS_INTERES, "temas_viajes": TEMAS_VIAJES, "autores": {k: a["nombre"] for k, a in AUTORES.items()}},
    "paises_envio": ["Todos los países", "México", "Estados Unidos", "España", "Chile", "Uruguay", "Colombia", "Perú", "Canadá", "Brasil", "Italia", "Alemania"],
}

opts_zonas = "".join(f'<optgroup label="{g}">' + "".join(f'<option value="{z}">{n}</option>' for n, z in xs) + "</optgroup>" for g, xs in cr.ZONAS)

MODULOS = [("productos", "Productos", True), ("afiliados", "Afiliados", True), ("publicidad", "Publicidad", False), ("cupones", "Cupones", True), ("blog", "Blog", True), ("usuarios", "Usuarios", True),
           ("hub", "HUB", False), ("viajes", "Viajes", True)]

botonera = "".join(
    f'<button type="button" class="mod{" on" if k == "productos" else ""}" data-mod="{k}"{"" if activo else " disabled"}>{n}'
    f'{"" if activo else "<small>Pronto</small>"}</button>' for k, n, activo in MODULOS)

html = f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Panel · Umarti Origen</title>
  <meta name="robots" content="noindex, nofollow">
{comun.FUENTES}
  <link rel="stylesheet" href="../assets/css/panel.css">
</head>
<body>
  <header class="pn-top">
    <a class="pn-logo" href="../"><img src="../assets/img/marca/icono-blanco.png" alt="" width="259" height="236"><span>Umarti <span>Origen</span></span><small>Panel</small></a>
    <nav class="pn-mods" aria-label="Módulos">{botonera}</nav>
    <div class="pn-user" id="pn-user" hidden>
      <span id="pn-email"></span>
      <a href="../" target="_blank" rel="noopener">Ver sitio ↗</a>
      <button type="button" id="pn-salir">Salir</button>
    </div>
  </header>

  <main class="pn-main">
    <!-- Ingreso -->
    <section class="pn-login" id="v-login" hidden>
      <form class="card" id="f-login">
        <h1>Entrá al Panel</h1>
        <p class="muted" id="login-sub">Con tu correo y tu contraseña.</p>
        <label>Correo<input type="email" name="email" autocomplete="email" required></label>
        <label>Contraseña<input type="password" name="pass" autocomplete="current-password" minlength="8" required></label>
        <button class="btn pri" type="submit" id="login-btn">Entrar</button>
        <p class="msg" id="login-msg" role="status"></p>
        <p class="muted small"><button type="button" class="link" id="login-modo">¿Primera vez? Creá tu contraseña</button></p>
      </form>
    </section>

    <!-- Sin permiso -->
    <section class="pn-login" id="v-noadmin" hidden>
      <div class="card"><h1>Tu cuenta no tiene permiso</h1><p class="muted">Entraste como <b id="noadmin-email"></b>, pero esa cuenta no está habilitada para editar. Pedile al administrador que la agregue.</p><button class="btn" type="button" data-salir>Salir</button></div>
    </section>

    <!-- Lista de productos -->
    <section id="v-lista" hidden>
      <div class="pn-head">
        <div><h1>Productos</h1><p class="muted" id="l-resumen"></p></div>
        <button class="btn pri" type="button" id="b-nuevo">+ Nuevo producto</button>
      </div>
      <div class="pn-filtros">
        <input type="search" id="l-q" placeholder="Buscar por nombre, código o región" aria-label="Buscar">
        <div class="chips" id="l-estados" role="group" aria-label="Estado"></div>
        <select id="l-cat" aria-label="Categoría"><option value="">Todas las categorías</option></select>
      </div>
      <div class="pn-tabla" id="l-tabla"></div>
      <p class="pn-nota">Los cambios que guardás aparecen en el sitio en unos minutos. Solo se publican los productos en estado <b>Publicado</b> (y los de <b>Ejemplo</b>, mientras armás el catálogo).</p>
    </section>

    <!-- Editor -->
    <section id="v-editor" hidden>
      <div class="pn-head">
        <div>
          <button type="button" class="link back" id="e-volver">← Productos</button>
          <h1 id="e-titulo">Nuevo producto</h1>
          <p class="muted" id="e-sub"></p>
        </div>
      </div>
      <form id="f-prod" class="pn-editor" novalidate>
        <div class="pn-form">
          <fieldset class="card">
            <legend>Producto</legend>
            <label class="full"><span>Nombre <em>*</em></span><input name="nombre" required maxlength="90" placeholder="Por ejemplo: Mate de calabaza forrado en cuero"></label>
            <label class="full">Descripción<textarea name="descripcion" rows="3" maxlength="400" placeholder="Una o dos oraciones: material, origen, qué lo hace especial."></textarea><small class="count" data-for="descripcion"></small></label>
            <label><span>Categoría <em>*</em></span><select name="categoria" required></select></label>
            <label><span>Subcategoría <em>*</em></span><select name="subcategoria" required></select></label>
            <div class="full"><span class="lbl">Temas</span><div class="checks" id="e-temas"></div><small class="muted">El producto aparece también en la página de cada tema que marques.</small></div>
            <label>Vendedor<input name="vendedor" placeholder="Umarti Origen"></label>
            <label>Dirección en el sitio<span class="slug-wrap"><span>argentina/tienda/</span><input name="slug" required pattern="[a-z0-9-]+"><span>/</span></span></label>
          </fieldset>

          <fieldset class="card">
            <legend>Fotos</legend>
            <div class="fotos" id="e-fotos"></div>
            <label class="drop" id="e-drop">
              <input type="file" id="e-file" accept="image/jpeg,image/png,image/webp" multiple hidden>
              <b>Arrastrá las fotos acá o tocá para elegirlas</b>
              <small>JPG, PNG o WebP. Se achican solas a 1600 px. La primera es la principal: usá las flechas para ordenarlas.</small>
            </label>
          </fieldset>

          <fieldset class="card">
            <legend>Origen</legend>
            <label>País<select name="pais"></select></label>
            <label>Región o provincia<input name="region" placeholder="Por ejemplo: Misiones"></label>
            <label class="full">Guía de viaje relacionada<select name="destino"><option value="">Ninguna</option></select><small class="muted">Se muestra como "Conocé el origen" en la página del producto.</small></label>
          </fieldset>

          <fieldset class="card">
            <legend>Dónde se vende</legend>
            <div class="mercado" id="m-local">
              <div class="m-head">
                <label class="sw"><input type="checkbox" name="tienda_ar"><span></span><b>Mercado local</b></label>
                <small class="m-sub">Tienda Argentina · se vende y se envía dentro del país</small>
              </div>
              <div class="precio-local"><label class="precio">Precio<span class="money"><i id="pl-sim">$</i><input name="precio_ars" type="number" min="0" step="0.01" inputmode="decimal"><i id="pl-mon">ARS</i></span></label>
                <label class="mon-sel">Moneda<select name="moneda_local"><option value="ARS">Pesos</option><option value="USD">Dólares</option></select></label></div>
              <p class="m-aviso" id="m-local-aviso" hidden></p>
            </div>
            <div class="mercado" id="m-intl">
              <div class="m-head">
                <label class="sw"><input type="checkbox" name="international"><span></span><b>Mercado internacional</b></label>
                <small class="m-sub">International Shop · envíos al exterior, incluido México</small>
              </div>
              <label class="precio">Precio en dólares<span class="money"><i>US$</i><input name="precio_usd" type="number" min="0" step="0.01" inputmode="decimal"><i>USD</i></span></label>
              <div class="full envio-intl"><span class="lbl">Países a los que enviás</span><div class="tags" id="e-paises"></div>
                <div class="tag-add"><input id="e-pais-nuevo" list="l-paises" placeholder="Agregar país"><datalist id="l-paises"></datalist><button type="button" class="btn sm" id="e-pais-add">Agregar</button><button type="button" class="btn sm" id="e-pais-todos" title="Enviás a cualquier país">Todos</button></div></div>
            </div>
            <div class="mercado" id="m-hub">
              <div class="m-head">
                <label class="sw"><input type="checkbox" name="hub"><span></span><b>HUB</b></label>
                <small class="m-sub">Hub de Oportunidades · venta por volumen para exportar</small>
              </div>
              <div class="hub-campos">
                <label>Posición arancelaria<input name="hs" placeholder="Por ejemplo: 090300" inputmode="numeric"></label>
                <label>Volumen disponible<input name="volumen" placeholder="Por ejemplo: 20 toneladas por mes"></label>
                <label>Vigencia de la oferta<input name="vigencia_hub" type="date"></label>
              </div>
            </div>
            <label class="full">Link de pago (opcional)<input name="link_pago" type="url" placeholder="https://… (Mercado Pago, Stripe, etc.)"><small class="muted">Mientras no haya carrito, el botón Comprar lleva a este link.</small></label>
          </fieldset>
        </div>

        <aside class="pn-side">
          <div class="card pub">
            <label>Estado<select name="estado">
              <option value="Borrador">Borrador: no se ve en el sitio</option>
              <option value="Publicado">Publicado: visible en el sitio</option>
              <option value="Pausado">Pausado: oculto temporalmente</option>
              <option value="Ejemplo">Ejemplo: visible, marcado como ejemplo</option>
            </select></label>
            <button class="btn pri" type="submit" id="e-guardar">Guardar</button>
            <p class="msg" id="e-msg" role="status"></p>
            <div class="side-acts">
              <a class="link" id="e-ver" target="_blank" rel="noopener" hidden>Ver en el sitio ↗</a>
              <button type="button" class="link" id="e-duplicar" hidden>Duplicar</button>
              <button type="button" class="link danger" id="e-borrar" hidden>Eliminar</button>
            </div>
          </div>
          <div class="card prev">
            <span class="lbl">Así se ve en la Tienda</span>
            <div class="pv" id="e-preview"></div>
          </div>
          <div class="card check" id="e-check"></div>
        </aside>
      </form>
    </section>

    <!-- Viajes: lista de destinos -->
    <section id="v-vlista" hidden>
      <div class="pn-head">
        <div><div class="v-subnav"><button type="button" class="on" data-vsub="destinos">Destinos</button><button type="button" data-vsub="organiza">Organizá tu viaje</button></div>
          <h1>Viajes</h1><p class="muted" id="vl-resumen">Las guías de cada destino.</p></div>
        <button class="btn pri" type="button" id="vb-nuevo">+ Nuevo destino</button>
      </div>
      <div class="pn-filtros">
        <input type="search" id="vl-q" placeholder="Buscar por ciudad, provincia o país" aria-label="Buscar">
      </div>
      <div class="pn-tabla" id="vl-tabla"></div>
      <p class="pn-nota">Los destinos en estado <b>Publicado</b> aparecen en el sitio en unos minutos. Las guías que todavía no cargaste acá siguen mostrándose como están.</p>
    </section>

    <!-- Viajes: editor -->
    <section id="v-veditor" hidden>
      <div class="pn-head">
        <div>
          <button type="button" class="link back" id="ve-volver">← Viajes</button>
          <h1 id="ve-titulo">Nuevo destino</h1>
          <p class="muted" id="ve-sub"></p>
        </div>
      </div>
      <form id="f-dest" class="pn-editor" novalidate>
        <div class="pn-form">
          <fieldset class="card">
            <legend>Ubicación</legend>
            <label><span>País <em>*</em></span><input name="pais" list="vl-paises" required placeholder="Argentina"><datalist id="vl-paises"></datalist></label>
            <label><span>Ciudad o destino <em>*</em></span><input name="ciudad" required maxlength="80" placeholder="Buenos Aires"></label>
            <label>Estado o provincia<input name="region" maxlength="80" placeholder="Ciudad Autónoma de Buenos Aires"></label>
            <label>Dirección en el sitio<span class="slug-wrap"><span id="ve-slug-pre">viajes/…/</span><input name="slug" required pattern="[a-z0-9-]+"><span>/</span></span></label>
          </fieldset>

          <fieldset class="card">
            <legend>Presentación</legend>
            <label class="full">Resumen<textarea name="resumen" rows="2" maxlength="260" placeholder="Una o dos oraciones que inviten a ir."></textarea><small class="count" data-for="resumen"></small></label>
            <div class="full"><span class="lbl">Tags</span><div class="checks" id="ve-tags"></div></div>
            <div class="full"><span class="lbl">Foto principal</span>
              <div class="ve-foto" id="ve-foto"></div>
              <label class="drop sm" id="ve-foto-drop"><input type="file" accept="image/jpeg,image/png,image/webp" hidden><b>Subir foto principal</b><small>Horizontal, idealmente. Se achica sola a 1600 px.</small></label>
              <label class="inline">Encuadre<select name="foto_pos"><option value="center">Centro</option><option value="center 25%">Más arriba</option><option value="center 75%">Más abajo</option><option value="left center">Izquierda</option><option value="right center">Derecha</option></select></label>
            </div>
            <label>Tipo de lugar<select name="lugar"><option value="">Sin indicar</option><option>Ciudad</option><option>Pueblo</option><option>Destino natural</option></select></label>
            <label class="chk-pm" id="ve-pm-box"><input type="checkbox" name="pueblo_magico"> <span><b>Pueblo Mágico</b><small class="muted">Se muestra como sticker en el sitio (solo México).</small></span></label>
            <label>Días ideales<input name="dias" maxlength="40" placeholder="3 a 4 días"></label>
            <label>Presupuesto<select name="presupuesto"><option value="">Sin indicar</option></select></label>
            <label class="full">Clima del lugar<input name="clima" placeholder="Código de yr.no, por ejemplo 2-3435910, o pegá el código del widget"><small class="muted">Buscá la ciudad en <a href="https://www.yr.no/en" target="_blank" rel="noopener">yr.no</a> y copiá el código que aparece en la dirección (por ejemplo …/forecast/daily-table/<b>2-3435910</b>/…). Se muestra en "Cuándo ir".</small></label>
            <label class="full">Mejor época (resumen)<input name="mejor_epoca" maxlength="120" placeholder="Primavera (septiembre a noviembre) y otoño (marzo a mayo)"><small class="muted">Se muestra arriba, junto a los días y el presupuesto.</small></label>
          </fieldset>

          <fieldset class="card">
            <legend>Datos prácticos</legend>
            <p class="muted full">Cada dato se muestra con un acceso a su herramienta en Recursos digitales. Los que dejes vacíos no aparecen.</p>
            <label class="full">Moneda<input name="moneda" maxlength="160" placeholder="Peso argentino (ARS). Se aceptan tarjetas en casi todos lados."></label>
            <label class="full">Corriente eléctrica<input name="corriente" maxlength="160" placeholder="220 V · 50 Hz. Enchufes tipo I y C."></label>
            <label>Huso horario<select name="huso"><option value="">Según el país</option>{opts_zonas}</select></label>
            <label>Unidades de medida<input name="unidades" maxlength="160" placeholder="Sistema métrico"></label>
            <label class="full">Sistema de talles<input name="talles" maxlength="160" placeholder="Talles argentinos: en calzado, un número menos que el europeo."></label>
          </fieldset>

          <fieldset class="card">
            <legend>Contenido de la guía</legend>
            <p class="muted full ve-ayuda">Para dar formato: <b>**negrita**</b>, una línea con <b>- </b> al principio para listas, <b>### </b> para un subtítulo, y una línea en blanco entre párrafos. Los botones de cada campo lo hacen por vos. Los campos vacíos no se muestran en el sitio.</p>
            <div class="full ve-campos" id="ve-campos"></div>
          </fieldset>

          <fieldset class="card">
            <legend>Requisitos para viajar</legend>
            <div class="full"><div class="ve-campo-h"><span class="muted">Documentos, visas, seguro médico obligatorio, vacunas. Se muestra después de "Cuándo ir".</span>
              <span class="ve-tools" data-for="requisitos"><button type="button" data-fmt="b"><b>B</b></button><button type="button" data-fmt="ul">• Lista</button><button type="button" data-fmt="a">Link</button></span></div>
              <textarea name="requisitos" rows="5" placeholder="- **Seguro médico:** obligatorio para turistas extranjeros…"></textarea></div>
            <label class="full">Fuente<input name="requisitos_fuente" placeholder="https://www.argentina.gob.ar/interior/migraciones o el nombre de la norma"></label>
          </fieldset>

          <fieldset class="card">
            <legend>Preguntas frecuentes</legend>
            <div class="full" id="ve-faqs"></div>
            <button type="button" class="btn sm" id="ve-faq-add">+ Agregar pregunta</button>
          </fieldset>

          <fieldset class="card">
            <legend id="ve-det-leg">Conocé el destino en detalle</legend>
            <p class="muted full">Sumá textos, fotos y videos en el orden que quieras. Para videos podés pegar un link de YouTube o Vimeo, o subir un video corto (hasta 50 MB).</p>
            <div class="full ve-bloques" id="ve-bloques"></div>
            <div class="full ve-add">
              <button type="button" class="btn sm" data-bloque="texto">+ Texto</button>
              <button type="button" class="btn sm" data-bloque="foto">+ Foto</button>
              <button type="button" class="btn sm" data-bloque="video">+ Video</button>
            </div>
          </fieldset>

          <fieldset class="card">
            <legend>Vincular</legend>
            <div class="full"><span class="lbl">Notas del Blog</span><small class="muted">Aparecen en "Para leer antes de viajar", y la nota muestra el destino.</small>
              <input type="search" class="ve-buscar" id="ve-notas-q" placeholder="Buscar nota">
              <div class="checks col" id="ve-notas"></div></div>
            <div class="full"><span class="lbl">Categorías de la Tienda</span><small class="muted">Se muestran como accesos en "Llevate el destino a casa".</small><div class="checks" id="ve-cats"></div></div>
            <div class="full"><span class="lbl">Productos de la Tienda</span><small class="muted">Se muestran como tarjetas con foto y precio.</small><div class="checks col" id="ve-prods"></div></div>
          </fieldset>
        </div>

        <aside class="pn-side">
          <div class="card pub">
            <label>Estado<select name="estado">
              <option value="Borrador">Borrador: no se ve en el sitio</option>
              <option value="Publicado">Publicado: visible en el sitio</option>
              <option value="Pausado">Pausado: oculto temporalmente</option>
            </select></label>
            <button class="btn pri" type="submit" id="ve-guardar">Guardar</button>
            <p class="msg" id="ve-msg" role="status"></p>
            <div class="side-acts">
              <a class="link" id="ve-ver" target="_blank" rel="noopener" hidden>Ver en el sitio ↗</a>
              <button type="button" class="link danger" id="ve-borrar" hidden>Eliminar</button>
            </div>
          </div>
          <div class="card ve-indice">
            <span class="lbl">Secciones de la guía</span>
            <ol id="ve-indice"></ol>
          </div>
        </aside>
      </form>
    </section>

    <!-- Viajes: Organizá tu viaje -->
    <section id="v-vorg" hidden>
      <div class="pn-head">
        <div><div class="v-subnav"><button type="button" data-vsub="destinos">Destinos</button><button type="button" class="on" data-vsub="organiza">Organizá tu viaje</button></div>
          <h1>Organizá tu viaje</h1><p class="muted">Aliados (programas de afiliados), opciones propias de cada destino y cupones, por servicio.</p></div>
      </div>
      <div class="vo-servs" id="vo-servs" role="tablist"></div>
      <div class="vo-wrap">
        <div>
          <div class="pn-head sm"><h2 id="vo-titulo"></h2>
            <div class="vo-btns"><button class="btn" type="button" id="vo-add-aliado">+ Aliado (afiliados)</button><button class="btn pri" type="button" id="vo-add-propio">+ Opción propia</button></div></div>
          <p class="muted vo-nota" id="vo-nota"></p>
          <div class="pn-tabla" id="vo-tabla"></div>
        </div>
        <form class="card vo-conf" id="f-serv">
          <span class="lbl">Página del servicio</span>
          <label class="sw"><input type="checkbox" name="activo"><span></span><b>Mostrar como disponible</b></label>
          <small class="muted">Si tiene opciones publicadas, se muestra disponible igual.</small>
          <label>Bajada<textarea name="bajada" rows="2" maxlength="220"></textarea></label>
          <label>Información del servicio
            <span class="ve-tools" data-for="#vo-cont"><button type="button" data-fmt="b"><b>B</b></button><button type="button" data-fmt="ul">• Lista</button><button type="button" data-fmt="h">Subtítulo</button><button type="button" data-fmt="a">Link</button></span>
            <textarea id="vo-cont" name="contenido" rows="9" placeholder="Por ejemplo, en Vuelos: requisitos de entrada, equipaje, qué aviones vuelan, consejos para el vuelo."></textarea></label>
          <button class="btn pri" type="submit">Guardar página</button>
          <p class="msg" id="vo-msg"></p>
        </form>
      </div>
    </section>

    <!-- Viajes: editor de opción -->
    <section id="v-voferta" hidden>
      <div class="pn-head">
        <div><button type="button" class="link back" id="vf-volver">← Organizá tu viaje</button>
          <h1 id="vf-titulo">Nueva opción</h1><p class="muted" id="vf-sub"></p></div>
      </div>
      <form id="f-oferta" class="pn-editor" novalidate>
        <div class="pn-form">
          <fieldset class="card">
            <legend>Datos</legend>
            <label><span>Servicio <em>*</em></span><select name="servicio" required></select></label>
            <label><span>Tipo</span><select name="tipo"><option value="aliado">Aliado: programa de afiliados</option><option value="propio">Opción propia: la publica el prestador</option></select></label>
            <label><span>Nombre <em>*</em></span><input name="nombre" required maxlength="90" placeholder="Booking, Cabañas del Bosque…"></label>
            <label>Etiqueta<input name="etiqueta" maxlength="40" placeholder="Hotel, Cabaña, eSIM, Vuelos…"></label>
            <label class="full">Descripción<textarea name="descripcion" rows="3" maxlength="400"></textarea></label>
            <label class="full"><span id="vf-link-lbl">Link de afiliado</span><input name="link" type="url" placeholder="https://…"></label>
          </fieldset>
          <fieldset class="card" id="vf-propio">
            <legend>Opción propia</legend>
            <div class="full"><span class="lbl">Foto</span><div class="ve-foto" id="vf-foto"></div>
              <label class="drop sm" id="vf-foto-drop"><input type="file" accept="image/jpeg,image/png,image/webp" hidden><b>Subir foto</b></label></div>
            <label>Ubicación<input name="ubicacion" maxlength="80" placeholder="Villa La Angostura, Neuquén"></label>
            <label>Precio desde<input name="precio_desde" maxlength="40" placeholder="$ 45.000 la noche"></label>
            <label>WhatsApp<input name="whatsapp" maxlength="30" placeholder="+54 9 11 1234-5678"></label>
            <label>Correo<input name="email" type="email"></label>
          </fieldset>
          <fieldset class="card">
            <legend>Destinos</legend>
            <p class="muted full">Si no marcás ninguno, aparece en todos los destinos.</p>
            <div class="full checks" id="vf-destinos"></div>
          </fieldset>
          <fieldset class="card">
            <legend>Cupón de descuento</legend>
            <label>Código<input name="cupon_codigo" maxlength="30" placeholder="UMARTI10"></label>
            <label>Qué ofrece<input name="cupon_texto" maxlength="90" placeholder="10% de descuento en tu primera reserva"></label>
          </fieldset>
        </div>
        <aside class="pn-side">
          <div class="card pub">
            <label>Estado<select name="estado"><option value="Borrador">Borrador: no se ve en el sitio</option><option value="Publicado">Publicado: visible en el sitio</option><option value="Pausado">Pausado: oculto temporalmente</option></select></label>
            <button class="btn pri" type="submit" id="vf-guardar">Guardar</button>
            <p class="msg" id="vf-msg" role="status"></p>
            <div class="side-acts"><button type="button" class="link danger" id="vf-borrar" hidden>Eliminar</button></div>
          </div>
          <div class="card vo-ayuda"><span class="lbl">Programas de afiliados sugeridos</span>
            <ul><li><b>Alojamiento:</b> Booking.com, Despegar</li><li><b>Vuelos:</b> Despegar · chip eSIM: Holafly</li><li><b>Autos y paquetes:</b> Despegar</li><li><b>Excursiones:</b> Civitatis</li><li><b>Seguro médico:</b> Assist Card, Universal Assistance</li><li><b>Dónde comer:</b> TheFork, o restaurantes con cupón propio</li><li><b>Traslados:</b> Civitatis, Welcome Pickups</li></ul></div>
        </aside>
      </form>
    </section>

    <!-- Afiliados: carga rápida en tabla -->
    <section id="v-afiliados" hidden>
      <div class="pn-head">
        <div><h1>Afiliados</h1><p class="muted" id="af-resumen">Productos de Amazon México, Mercado Libre y AliExpress. En el sitio se ven mezclados en la Tienda, más chicos y sin decir "afiliado".</p></div>
        <div class="af-acciones"><button class="btn" type="button" id="af-sync" title="Revisa ahora precio y stock de los productos de Mercado Libre">Sincronizar precios ahora</button>
        <button class="btn pri" type="button" id="af-guardar" disabled>Guardar cambios</button></div>
      </div>
      <div class="af-carga">
        <label for="af-links"><b>Pegá uno o varios links</b> <small class="muted">uno por renglón · Amazon México, Mercado Libre (Argentina o México) o AliExpress</small></label>
        <textarea id="af-links" rows="3" placeholder="https://amzn.to/...&#10;https://meli.la/...&#10;https://s.click.aliexpress.com/..."></textarea>
        <div class="af-carga-pie"><button class="btn" type="button" id="af-agregar">Agregar a la tabla</button><span class="muted" id="af-estado-carga"></span></div>
      </div>
      <div class="pn-filtros">
        <input type="search" id="af-q" placeholder="Buscar por título o código" aria-label="Buscar">
        <div class="chips" id="af-filtro-pl" role="group" aria-label="Tienda de origen"></div>
      </div>
      <div class="pn-tabla af-tabla" id="af-tabla"></div>
      <p class="pn-nota">Completamos el título y la foto solos cuando la tienda lo permite (Amazon a veces lo bloquea: escribilos a mano). El título lo podés cambiar siempre. <b>Mercado Libre</b>: el precio y el stock se actualizan solos cada 4 horas; si la publicación se pausa o se queda sin stock, se pausa en el sitio y vuelve sola cuando está disponible. <b>Amazon no permite mostrar precios escritos a mano</b>: en sus productos dejá el precio vacío y el sitio dice "Ver precio". Los <b>Publicados</b> aparecen en el sitio en unos minutos.</p>
    </section>

    <!-- Cupones: lista -->
    <section id="v-clista" hidden>
      <div class="pn-head">
        <div><h1>Cupones</h1><p class="muted" id="cl-resumen"></p></div>
        <button class="btn pri" type="button" id="cb-nuevo">+ Nuevo cupón</button>
      </div>
      <div class="pn-filtros">
        <input type="search" id="cl-q" placeholder="Buscar por título, comercio, código o ciudad" aria-label="Buscar">
        <div class="chips" id="cl-estados" role="group" aria-label="Estado"></div>
        <select id="cl-cat" aria-label="Categoría"><option value="">Todas las categorías</option></select>
      </div>
      <div class="pn-tabla" id="cl-tabla"></div>
      <p class="pn-nota">Los cupones <b>Publicados</b> (y los de <b>Ejemplo</b>) aparecen en la Cuponera en unos minutos. Los vencidos se ocultan solos.</p>
    </section>

    <!-- Cupones: editor -->
    <section id="v-ceditor" hidden>
      <div class="pn-head"><div><button type="button" class="link back" id="ce-volver">← Cupones</button><h1 id="ce-titulo">Nuevo cupón</h1><p class="muted" id="ce-sub"></p></div></div>
      <form id="f-cupon" class="pn-editor" novalidate>
        <div class="pn-form">
          <fieldset class="card">
            <legend>Cupón</legend>
            <label class="full"><span>Título <em>*</em></span><input name="titulo" required maxlength="90" placeholder="20% en tu primer masaje"></label>
            <label><span>Comercio <em>*</em></span><input name="comercio" required maxlength="60" placeholder="Spa Agua Termal"></label>
            <label><span>Categoría <em>*</em></span><select name="categoria" required></select></label>
            <label><span>Descuento <em>*</em></span><input name="descuento" required maxlength="20" placeholder="20%, 2x1, Gratis…"><small class="muted">Lo que se ve grande en la tarjeta.</small></label>
            <label>Tipo<select name="tipo"><option value="Código">Código: el cliente copia un código</option><option value="Oferta">Oferta: se muestra en el local</option></select></label>
            <label id="ce-cod">Código del cupón<input name="cupon" maxlength="30" placeholder="SPA20" style="text-transform:uppercase"></label>
            <label><span>Vence <em>*</em></span><input name="vence" type="date" required></label>
            <label class="full">Descripción<textarea name="descripcion" rows="2" maxlength="220"></textarea></label>
            <label class="full">Condiciones<textarea name="condiciones" rows="2" maxlength="260" placeholder="Días, horarios, compra mínima, si es acumulable…"></textarea></label>
            <label class="full">Link (opcional)<input name="link" placeholder="https://… o una página del sitio, por ejemplo argentina/tienda/…/"></label>
          </fieldset>
          <fieldset class="card">
            <legend>Dónde aplica</legend>
            <label>País<select name="pais"></select></label>
            <label>Ciudad<input name="ciudad" maxlength="60" placeholder="Buenos Aires"></label>
            <label>Destino de Viajes<select name="destino"><option value="">Ninguno</option></select><small class="muted">El cupón aparece en la guía de ese destino.</small></label>
            <label>Tema<select name="tema"><option value="">Ninguno</option></select></label>
          </fieldset>
          <fieldset class="card">
            <legend>Destacar</legend>
            <label class="sw"><input type="checkbox" name="destacado"><span></span><b>Destacado</b> <small class="muted">aparece en la portada de la Cuponera</small></label>
            <label class="sw"><input type="checkbox" name="exclusivo"><span></span><b>Exclusivo Umarti</b></label>
          </fieldset>
        </div>
        <aside class="pn-side">
          <div class="card pub">
            <label>Estado<select name="estado"><option value="Borrador">Borrador: no se ve en el sitio</option><option value="Publicado">Publicado: visible en el sitio</option><option value="Pausado">Pausado: oculto temporalmente</option><option value="Ejemplo">Ejemplo: visible, marcado como ejemplo</option></select></label>
            <button class="btn pri" type="submit" id="ce-guardar">Guardar</button>
            <p class="msg" id="ce-msg" role="status"></p>
            <div class="side-acts"><button type="button" class="link" id="ce-duplicar" hidden>Duplicar</button><button type="button" class="link danger" id="ce-borrar" hidden>Eliminar</button></div>
          </div>
          <div class="card prev"><span class="lbl">Así se ve en la Cuponera</span><div class="cpv" id="ce-prev"></div></div>
        </aside>
      </form>
    </section>

    <!-- Usuarios registrados -->
    <section id="v-usuarios" hidden>
      <div class="pn-head">
        <div><h1>Usuarios</h1><p class="muted" id="us-resumen"></p></div>
        <button class="btn" type="button" id="us-csv">Descargar CSV</button>
      </div>
      <div class="us-kpis" id="us-kpis"></div>
      <div class="us-tabs" role="tablist"><button type="button" class="on" data-tab="usuarios">Usuarios registrados</button><button type="button" data-tab="suscriptores">Suscriptores a novedades</button></div>
      <div data-panel="usuarios">
        <div class="pn-filtros">
          <input type="search" id="us-q" placeholder="Buscar por nombre, correo o país" aria-label="Buscar">
          <div class="chips" id="us-filtros" role="group" aria-label="Filtro"></div>
        </div>
        <div class="pn-tabla" id="us-tabla"></div>
      </div>
      <div data-panel="suscriptores" hidden>
        <div class="pn-tabla" id="us-sus"></div>
      </div>
      <p class="pn-nota">Los datos vienen de las cuentas creadas en <b>Mi cuenta</b>. Las <b>compras</b> se van a registrar acá cuando se active el pago dentro del sitio; por ahora los pagos se hacen con links externos y no quedan asociados a la cuenta.</p>
      <div class="us-det" id="us-det" hidden></div>
    </section>

    <!-- Blog: lista -->
    <section id="v-blista" hidden>
      <div class="pn-head">
        <div><h1>Blog</h1><p class="muted" id="bl-resumen"></p></div>
        <button class="btn pri" type="button" id="bb-nueva">+ Nueva nota</button>
      </div>
      <div class="pn-filtros">
        <input type="search" id="bl-q" placeholder="Buscar por título, tema o etiqueta" aria-label="Buscar">
        <div class="chips" id="bl-estados" role="group" aria-label="Estado"></div>
        <select id="bl-sec" aria-label="Sección"><option value="">Todas las secciones</option><option value="productos">Productos</option><option value="negocios">Negocios</option><option value="viajes">Viajes</option><option value="interes">Interés general</option><option value="opinion">Opinión</option></select>
      </div>
      <div class="bl-sel" id="bl-sel" hidden><b id="bl-sel-n"></b><button type="button" class="link" id="bl-sel-limpiar">Desmarcar</button><button type="button" class="btn bl-del" id="bl-sel-borrar">Eliminar</button></div>
      <div class="pn-tabla" id="bl-tabla"></div>
      <p class="pn-nota">Las notas <b>Publicadas</b> aparecen en el blog en unos minutos. Las que están en <b>Borrador</b> no se ven en el sitio. En la columna <b>Para completar</b> te marcamos lo que le falta a cada nota para quedar redonda: foto de portada, texto corto, subtítulos o etiquetas.</p>
    </section>

    <!-- Blog: editor -->
    <section id="v-beditor" hidden>
      <div class="pn-head"><div><button type="button" class="link back" id="be-volver">← Blog</button><h1 id="be-titulo">Nueva nota</h1><p class="muted" id="be-sub"></p></div></div>
      <form id="f-nota" class="pn-editor" novalidate>
        <div class="pn-form">
          <fieldset class="card">
            <legend>Nota</legend>
            <label class="full"><span>Título <em>*</em></span><input name="titulo" required maxlength="110" placeholder="Cómo preparar un buen mate, paso a paso"><small class="count" data-for="titulo"></small></label>
            <label class="full"><span>Resumen <em>*</em></span><textarea name="resumen" rows="2" maxlength="240" placeholder="Una o dos oraciones: se ven en las tarjetas del blog y en Google."></textarea><small class="count" data-for="resumen"></small></label>
            <label class="full">Dirección<span class="be-url"><span class="muted">umartiorigen.com/blog/</span><input name="slug" maxlength="90" pattern="[a-z0-9-]+" placeholder="se-arma-sola-con-el-titulo"></span><small class="muted" id="be-slug-nota">Se arma sola con el título.</small></label>
          </fieldset>
          <fieldset class="card">
            <legend>Dónde va</legend>
            <label>Sección<select name="seccion"><option value="productos">Productos: guías de la Tienda</option><option value="negocios">Negocios: comercio exterior</option><option value="viajes">Viajes: tips de viaje</option><option value="interes">Interés general: nostalgia y notas especiales</option><option value="opinion">Opinión: columna</option></select></label>
            <label id="be-cat-l">Categoría<select name="categoria"></select></label>
            <label id="be-sub-l">Subcategoría<select name="subcategoria"></select></label>
            <label id="be-tema-l">Tema<select name="tema"></select></label>
            <label id="be-autor-l">Autor<select name="autor"></select></label>
            <label>Fecha<input name="fecha" type="date"></label>
            <label class="full">Etiquetas<input name="tags" maxlength="120" placeholder="mate, yerba mate, preparación"><small class="muted">Dos o tres, separadas por coma. Cada etiqueta tiene su página en el blog.</small></label>
          </fieldset>
          <fieldset class="card be-texto">
            <legend>Texto</legend>
            <div class="be-tabs" role="tablist"><button type="button" class="on" data-vista="escribir">Escribir</button><button type="button" data-vista="previa">Vista previa</button><span class="muted small" id="be-palabras"></span></div>
            <div class="be-barra" id="be-barra">
              <button type="button" data-md="h2" title="Subtítulo">Subtítulo</button>
              <button type="button" data-md="h3" title="Subtítulo chico">Subtítulo chico</button>
              <button type="button" data-md="b" title="Negrita"><b>N</b></button>
              <button type="button" data-md="i" title="Cursiva"><i>C</i></button>
              <button type="button" data-md="ul" title="Lista">• Lista</button>
              <button type="button" data-md="ol" title="Lista numerada">1. Pasos</button>
              <button type="button" data-md="tip" title="Recuadro de consejo">Consejo</button>
              <button type="button" data-md="link" title="Enlace">Enlace</button>
              <label class="be-fotobtn" title="Insertar una foto en el texto"><input type="file" id="be-foto-texto" accept="image/jpeg,image/png,image/webp" hidden>+ Foto</label>
            </div>
            <textarea name="cuerpo" id="be-cuerpo" rows="22" spellcheck="true" placeholder="Empezá con un párrafo que enganche. Después usá Subtítulo para separar las partes de la nota."></textarea>
            <div class="be-previa" id="be-previa" hidden></div>
            <details class="be-ayuda"><summary>Cómo dar formato</summary>
              <p><code>## Subtítulo</code> · <code>### Subtítulo chico</code> · <code>**negrita**</code> · <code>*cursiva*</code> · <code>[texto](https://enlace)</code> · líneas que empiezan con <code>- </code> (lista) o <code>1. </code> (pasos) · <code>&gt; </code> para un recuadro de consejo · tablas con <code>|</code> · fotos con el botón <b>+ Foto</b> (dos fotos seguidas se ven una al lado de la otra).</p>
            </details>
          </fieldset>
        </div>
        <aside class="pn-side">
          <div class="card pub">
            <label>Estado<select name="estado"><option value="Borrador">Borrador: no se ve en el sitio</option><option value="Publicado">Publicado: visible en el blog</option></select></label>
            <label class="sw"><input type="checkbox" name="destacada"><span></span><b>Destacada</b> <small class="muted">aparece arriba en la portada del blog</small></label>
            <button class="btn pri" type="submit" id="be-guardar">Guardar</button>
            <p class="msg" id="be-msg" role="status"></p>
            <div class="side-acts"><a class="link" id="be-ver" href="#" target="_blank" rel="noopener" hidden>Ver en el sitio ↗</a><button type="button" class="link danger" id="be-borrar" hidden>Eliminar</button></div>
          </div>
          <div class="card">
            <span class="lbl">Foto de portada</span>
            <div class="ve-foto" id="be-foto"></div>
            <label class="drop sm" id="be-foto-drop"><input type="file" accept="image/jpeg,image/png,image/webp" hidden><b>Subir foto de portada</b><small>Horizontal. Se achica sola y lleva la marca de agua.</small></label>
            <label>Descripción de la foto<input name="imagen_alt" maxlength="160" placeholder="Mate de madera con bombilla sobre una mesa"><small class="muted">Para Google y para quien no puede verla.</small></label>
            <label>Encuadre en las tarjetas<select name="imagen_pos"><option value="">Centro</option><option value="center 25%">Más arriba</option><option value="center 75%">Más abajo</option><option value="left center">Izquierda</option><option value="right center">Derecha</option></select></label>
          </div>
          <div class="card be-check"><span class="lbl">Para que quede completa</span><ul id="be-check"></ul></div>
        </aside>
      </form>
    </section>
  </main>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script>window.PANEL = {json.dumps(DATOS, ensure_ascii=False)};</script>
  <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.min.js"></script>
  <script src="../assets/js/panel.js"></script>
  <script src="../assets/js/panel-viajes.js"></script>
  <script src="../assets/js/panel-cupones.js"></script>
  <script src="../assets/js/panel-afiliados.js"></script>
  <script src="../assets/js/panel-blog.js"></script>
  <script src="../assets/js/panel-usuarios.js"></script>
</body>
</html>
'''

escribir("panel/index.html", html)
