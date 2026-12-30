/* Recursos digitales: conversor de monedas, calculadoras y tabla de talles */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var nf = function (d) { return new Intl.NumberFormat('es-AR', { minimumFractionDigits: d, maximumFractionDigits: d }); };
  var n0 = nf(0), n2 = nf(2);
  function num(id) { var v = parseFloat(($('#' + id) || {}).value); return isFinite(v) ? v : 0; }
  function plata(v, dec) { if (!isFinite(v)) return '—'; return (dec === 0 ? n0 : dec > 2 ? nf(dec) : n2).format(v); }
  function pct(v) { return isFinite(v) ? nf(1).format(v * 100) + '%' : '—'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function on(ids, fn) { ids.forEach(function (id) { var e = $('#' + id); if (e) { e.addEventListener('input', fn); e.addEventListener('change', fn); } }); }
  function kv(rows) { return '<dl class="kv">' + rows.map(function (r) { return '<div' + (r[2] ? ' class="' + r[2] + '"' : '') + '><dt>' + r[0] + '</dt><dd>' + r[1] + '</dd></div>'; }).join('') + '</dl>'; }

  /* ---------- pestañas ---------- */
  $$('.tabs-tool').forEach(function (tabs) {
    var btns = $$('[data-tab]', tabs);
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        btns.forEach(function (x) { x.setAttribute('aria-selected', String(x === b)); });
        var cont = tabs.parentNode;
        $$('[data-panel]', cont).forEach(function (p) { p.hidden = p.dataset.panel !== b.dataset.tab; });
        document.dispatchEvent(new CustomEvent('tab', { detail: b.dataset.tab }));
      });
    });
  });

  /* ---------- 1. Conversor de monedas ---------- */
  if ($('[data-tool="monedas"]')) (function () {
    var usd = null, dolar = {}, casa = 'oficial', act = { er: null, ar: null };
    var NOMBRES = { oficial: 'Oficial', bolsa: 'MEP', blue: 'Blue', tarjeta: 'Tarjeta', contadoconliqui: 'Contado con liquidación', mayorista: 'Mayorista', cripto: 'Cripto' };
    var de = $('#cv-de'), a = $('#cv-a');
    de.value = 'ARS'; a.value = 'MXN';
    function porUSD(c) {
      if (c === 'USD') return 1;
      if (c === 'ARS' && dolar[casa] && dolar[casa].venta) return dolar[casa].venta;
      return usd && usd[c];
    }
    function calc() {
      var tieneArs = de.value === 'ARS' || a.value === 'ARS';
      $('#cv-ars').hidden = !tieneArs || !Object.keys(dolar).length;
      var x = porUSD(de.value), y = porUSD(a.value), m = num('cv-monto');
      if (!x || !y) { if (usd) $('#cv-out').textContent = 'No hay cotización disponible para esa moneda.'; return; }
      var r = m / x * y;
      $('#cv-out').innerHTML = '<span class="from">' + plata(m, 2) + ' ' + de.value + ' =</span><b>' + plata(r, r >= 1000 ? 0 : 2) + ' ' + a.value + '</b>';
      var uno = y / x;
      var meta = '1 ' + de.value + ' = ' + plata(uno, uno < 0.01 ? 6 : uno < 1 ? 4 : 2) + ' ' + a.value;
      if (tieneArs && dolar[casa]) meta += ' · con dólar ' + NOMBRES[casa].toLowerCase() + ' a $ ' + plata(dolar[casa].venta, 2);
      var fechas = [act.ar && tieneArs ? 'dólar en Argentina ' + act.ar : '', act.er ? 'resto de las monedas ' + act.er : ''].filter(Boolean);
      $('#cv-meta').textContent = meta + (fechas.length ? '. Actualizado: ' + fechas.join(' · ') + '.' : '');
    }
    function hora(d) { return d.toLocaleString('es-AR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); }
    on(['cv-monto', 'cv-de', 'cv-a'], calc);
    $('#cv-swap').addEventListener('click', function () { var t = de.value; de.value = a.value; a.value = t; calc(); });
    $$('[data-casa]').forEach(function (b) { b.addEventListener('click', function () { casa = b.dataset.casa; $$('[data-casa]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); calc(); }); });

    var p1 = fetch('https://open.er-api.com/v6/latest/USD').then(function (r) { return r.json(); }).then(function (j) {
      if (j.result !== 'success') throw new Error('sin datos');
      usd = j.rates; act.er = hora(new Date(j.time_last_update_unix * 1000));
      var filas = ['ARS', 'MXN', 'EUR', 'BRL', 'CLP', 'UYU', 'COP', 'PEN', 'CAD', 'GBP', 'CNY'].map(function (c) {
        var u = usd[c], m = usd.MXN; if (!u) return '';
        return '<tr><td><b>' + c + '</b></td><td>' + plata(u, u < 10 ? 4 : 2) + '</td><td>' + plata(u / m, u / m < 10 ? 4 : 2) + '</td></tr>';
      }).join('');
      $('#cv-tabla-mx tbody').innerHTML = filas;
    }).catch(function () { $('#cv-tabla-mx tbody').innerHTML = '<tr><td colspan="3">No se pudieron cargar las cotizaciones. Probá de nuevo en un rato.</td></tr>'; });

    var p2 = fetch('https://dolarapi.com/v1/dolares').then(function (r) { return r.json(); }).then(function (lista) {
      var ultima = 0;
      lista.forEach(function (x) { dolar[x.casa] = x; var t = Date.parse(x.fechaActualizacion); if (t > ultima) ultima = t; });
      if (ultima) act.ar = hora(new Date(ultima));
      var orden = ['oficial', 'bolsa', 'blue', 'tarjeta', 'contadoconliqui', 'mayorista', 'cripto'];
      $('#cv-tabla-ar tbody').innerHTML = orden.filter(function (k) { return dolar[k]; }).map(function (k) {
        var x = dolar[k];
        return '<tr><td><b>' + (NOMBRES[k] || x.nombre) + '</b></td><td>' + (x.compra ? '$ ' + plata(x.compra, 2) : '—') + '</td><td>$ ' + plata(x.venta, 2) + '</td></tr>';
      }).join('');
    }).catch(function () { $('#cv-tabla-ar tbody').innerHTML = '<tr><td colspan="3">No se pudo cargar el dólar en Argentina. Se usa la cotización oficial internacional.</td></tr>'; });

    Promise.all([p1.catch(function () {}), p2.catch(function () {})]).then(function () {
      if (!usd && !Object.keys(dolar).length) { $('#cv-out').textContent = 'No se pudieron cargar las cotizaciones. Revisá tu conexión y recargá la página.'; return; }
      calc();
    });
  })();

  /* ---------- 2a. Factoraje ---------- */
  if ($('[data-tool="factoraje"]')) (function () {
    function calc() {
      var monto = num('fa-monto'), dias = num('fa-dias');
      $('#fa-dias-v').textContent = dias + ' días';
      var of = ['a', 'b'].map(function (k) {
        var ant = num('fa-' + k + '-ant') / 100, tasa = num('fa-' + k + '-tasa') / 100;
        var anticipo = monto * ant, costo = anticipo * tasa * dias / 30;
        return { k: k.toUpperCase(), ant: ant, tasa: tasa, anticipo: anticipo, costo: costo, neto: anticipo - costo, resto: monto - anticipo, anual: tasa * 12 };
      });
      var mejor = of[0].costo <= of[1].costo ? 0 : 1;
      $('#fa-out').innerHTML = '<div class="cmp">' + of.map(function (o, i) {
        return '<div class="cmp-col' + (i === mejor ? ' win' : '') + '">' + (i === mejor ? '<span class="win-badge">Menor costo</span>' : '') +
          '<h3>Oferta ' + o.k + '</h3>' + kv([
            ['Te adelantan (' + pct(o.ant).replace(',0', '') + ')', plata(o.anticipo, 2)],
            ['Costo del factoraje', plata(o.costo, 2), 'neg'],
            ['Recibís hoy', plata(o.neto, 2), 'big'],
            ['Cobrás al vencimiento', plata(o.resto, 2)],
            ['Costo sobre la factura', pct(monto ? o.costo / monto : 0)],
            ['Tasa anual equivalente', pct(o.anual)]
          ]) + '</div>';
      }).join('') + '</div>' +
        '<p class="res-note">Ahorro con la oferta ' + of[mejor].k + ': <b>' + plata(Math.abs(of[0].costo - of[1].costo), 2) + '</b> por factura. Con una factura así por mes, son <b>' + plata(Math.abs(of[0].costo - of[1].costo) * 12, 2) + '</b> al año.</p>';
    }
    on(['fa-monto', 'fa-dias', 'fa-a-ant', 'fa-a-tasa', 'fa-b-ant', 'fa-b-tasa'], calc); calc();
  })();

  /* ---------- 2b. Precio de exportación ---------- */
  if ($('[data-tool="precio-export"]')) (function () {
    function calc() {
      var cant = Math.max(1, num('pe-cant')), base = num('pe-costo') * cant + num('pe-emb');
      var ganancia = base * num('pe-margen') / 100;
      var exw = base + ganancia;
      var fobSin = exw + num('pe-flete-int') + num('pe-desp');
      var dex = num('pe-dex') / 100, fob = dex < 1 ? fobSin / (1 - dex) : NaN;
      var cfr = fob + num('pe-flete');
      var s = num('pe-seg') / 100, cif = s < 1 ? cfr / (1 - s) : NaN;
      var filas = [
        ['EXW', 'En tu depósito', exw], ['FOB', 'Cargado en el puerto de salida', fob],
        ['CFR', 'Con flete hasta el puerto de destino', cfr], ['CIF', 'Con flete y seguro hasta destino', cif]];
      var max = cif || 1;
      $('#pe-out').innerHTML = '<table class="tbl res"><thead><tr><th>Incoterm</th><th>Total</th><th>Por unidad</th></tr></thead><tbody>' +
        filas.map(function (f) { return '<tr><td><b>' + f[0] + '</b><small>' + f[1] + '</small><span class="bar" style="width:' + Math.max(4, f[2] / max * 100) + '%"></span></td><td>' + plata(f[2], 2) + '</td><td>' + plata(f[2] / cant, 2) + '</td></tr>'; }).join('') +
        '</tbody></table>' + kv([
          ['Tu ganancia', plata(ganancia, 2), 'big'],
          ['Derechos de exportación', plata(fob - fobSin, 2)],
          ['Seguro de carga', plata(cif - cfr, 2)]]) +
        '<p class="res-note">Cotizá FOB si el comprador contrata el flete, y CIF si lo contratás vos. En la nota de Incoterms está la diferencia en detalle.</p>';
    }
    on(['pe-costo', 'pe-cant', 'pe-margen', 'pe-emb', 'pe-flete-int', 'pe-desp', 'pe-dex', 'pe-flete', 'pe-seg'], calc); calc();
  })();

  /* ---------- 2c. Precio puesto en destino ---------- */
  if ($('[data-tool="destino"]')) (function () {
    $('#pd-pais').addEventListener('change', function () { if (this.value !== '') $('#pd-iva').value = this.value; calc(); });
    function calc() {
      var cif = num('pd-cif'), cant = Math.max(1, num('pd-cant'));
      var arancel = cif * num('pd-arancel') / 100, otros = cif * num('pd-otros') / 100;
      var iva = (cif + arancel + otros) * num('pd-iva') / 100, gastos = num('pd-gastos');
      var total = cif + arancel + otros + iva + gastos;
      var partes = [['Mercadería (CIF)', cif, 'c1'], ['Arancel', arancel, 'c2'], ['Otros cargos aduaneros', otros, 'c3'], ['IVA de importación', iva, 'c4'], ['Despachante y gastos locales', gastos, 'c5']];
      $('#pd-out').innerHTML = '<div class="stack">' + partes.map(function (p) { return '<span class="' + p[2] + '" style="flex:' + Math.max(p[1], 0) + '" title="' + p[0] + '"></span>'; }).join('') + '</div>' +
        kv(partes.map(function (p) { return ['<i class="dot ' + p[2] + '"></i>' + p[0], plata(p[1], 2)]; }).concat([
          ['Costo total puesto en destino', plata(total, 2), 'big'],
          ['Por unidad', plata(total / cant, 2)],
          ['Por unidad sin IVA (si el comprador lo recupera)', plata((total - iva) / cant, 2)],
          ['Sobrecosto sobre el CIF', pct(cif ? (total - cif) / cif : 0)]]));
    }
    on(['pd-cif', 'pd-cant', 'pd-arancel', 'pd-iva', 'pd-otros', 'pd-gastos'], calc); calc();
  })();

  /* ---------- 3. Calculadora de carga ---------- */
  if ($('[data-tool="carga"]')) (function () {
    var UNIDADES = [
      ['Pallet americano', '120 × 100 cm, hasta 145 cm de carga', [120, 100, 145], 1000],
      ['Pallet europeo', '120 × 80 cm, hasta 145 cm de carga', [120, 80, 145], 1000],
      ['Contenedor 20 pies', '589 × 235 × 239 cm · 33 m³', [589, 235, 239], 28000],
      ['Contenedor 40 pies', '1203 × 235 × 239 cm · 67 m³', [1203, 235, 239], 26500],
      ['Contenedor 40 High Cube', '1203 × 235 × 269 cm · 76 m³', [1203, 235, 269], 26500]];
    function cuantas(esp, caja, girar) {
      var l = caja[0], a = caja[1], h = caja[2];
      var ori = girar ? [[l, a, h], [a, l, h], [l, h, a], [h, l, a], [a, h, l], [h, a, l]] : [[l, a, h], [a, l, h]];
      return ori.reduce(function (m, o) { return Math.max(m, Math.floor(esp[0] / o[0]) * Math.floor(esp[1] / o[1]) * Math.floor(esp[2] / o[2])); }, 0);
    }
    function calc() {
      var l = num('cg-l'), a = num('cg-a'), h = num('cg-h'), p = num('cg-p'), n = Math.max(1, Math.round(num('cg-n'))), girar = $('#cg-rot').checked;
      var vol = l * a * h / 1e6, aereo = l * a * h / 6000, courier = l * a * h / 5000;
      var factA = Math.max(p, aereo), factC = Math.max(p, courier);
      var wm = Math.max(vol * n, p * n / 1000);
      $('#cg-out').innerHTML = kv([
        ['Volumen total', plata(vol * n, 3) + ' m³'],
        ['Peso real total', plata(p * n, 1) + ' kg'],
        ['Peso volumétrico aéreo (÷ 6000)', plata(aereo * n, 1) + ' kg'],
        ['Peso volumétrico paquetería (÷ 5000)', plata(courier * n, 1) + ' kg'],
        ['Te cobran en avión', plata(factA * n, 1) + ' kg', 'big'],
        ['Te cobran en paquetería', plata(factC * n, 1) + ' kg', 'big'],
        ['Marítimo consolidado (por m³ o tonelada)', plata(wm, 2) + ' unidades de flete']]) +
        '<p class="res-note">' + (aereo > p ? 'Tu caja paga por volumen: con una caja más chica o mejor llena, el flete aéreo baja.' : 'Tu caja paga por peso real: el tamaño está bien aprovechado.') + '</p>';
      $('#cg-tabla tbody').innerHTML = UNIDADES.map(function (u) {
        var porVol = cuantas(u[2], [l, a, h], girar), porPeso = p > 0 ? Math.floor(u[3] / p) : Infinity, entran = Math.min(porVol, porPeso);
        var nec = entran > 0 ? Math.ceil(n / entran) : 0, ocup = entran > 0 ? Math.min(1, n / (nec * entran)) : 0;
        return '<tr><td><b>' + u[0] + '</b></td><td>' + u[1] + '</td><td>' + n0.format(porVol) + '</td><td>' + (isFinite(porPeso) ? n0.format(porPeso) + ' <small>(máx. ' + n0.format(u[3]) + ' kg)</small>' : '—') + '</td><td><b>' + n0.format(entran) + '</b></td><td>' +
          (entran ? 'Necesitás <b>' + nec + '</b> · ocupación ' + pct(ocup) : 'No entra') + '</td></tr>';
      }).join('');
    }
    on(['cg-l', 'cg-a', 'cg-h', 'cg-p', 'cg-n', 'cg-rot'], calc); calc();
  })();

  /* ---------- 4. Precio y margen ---------- */
  if ($('[data-tool="margen"]')) (function () {
    var modo = 'gano';
    document.addEventListener('tab', function (e) {
      modo = e.detail;
      $$('[data-modo]').forEach(function (x) { x.hidden = x.dataset.modo !== modo; });
      calc();
    });
    function calc() {
      var r = num('mg-pais') / 100, costo = num('mg-costo'), c = num('mg-com') / 100;
      var fijos = num('mg-fijo') + num('mg-envio') + num('mg-otros');
      var P;
      if (modo === 'pongo') {
        var m = num('mg-objetivo') / 100, den = (1 - m) / (1 + r) - c;
        if (den <= 0) { $('#mg-out').innerHTML = '<p class="res-alert">Con esa comisión no se puede llegar a esa ganancia. Bajá el porcentaje que querés ganar o buscá una comisión menor.</p>'; return; }
        P = (costo + fijos) / den;
      } else P = num('mg-precio');
      var neto = P / (1 + r), iva = P - neto, com = P * c, gan = neto - com - fijos - costo;
      var partes = [['Costo del producto', costo, 'c1'], ['Comisión', com, 'c2'], ['Envío, cargo fijo y otros', fijos, 'c3'], ['IVA', iva, 'c4'], [gan >= 0 ? 'Tu ganancia' : 'Pérdida', Math.abs(gan), gan >= 0 ? 'c5' : 'cneg']];
      $('#mg-out').innerHTML = (modo === 'pongo' ? '<div class="res-hero"><small>Precio de venta sugerido</small><b>$ ' + plata(Math.ceil(P), 0) + '</b><span>con IVA, redondeado hacia arriba</span></div>' :
        '<div class="res-hero' + (gan < 0 ? ' neg' : '') + '"><small>' + (gan >= 0 ? 'Ganás por cada venta' : 'Perdés por cada venta') + '</small><b>$ ' + plata(Math.abs(gan), 2) + '</b><span>margen ' + pct(neto ? gan / neto : 0) + ' · markup ' + pct(costo ? gan / costo : 0) + '</span></div>') +
        '<div class="stack">' + partes.map(function (p) { return '<span class="' + p[2] + '" style="flex:' + Math.max(p[1], 0) + '" title="' + p[0] + '"></span>'; }).join('') + '</div>' +
        kv(partes.map(function (p) { return ['<i class="dot ' + p[2] + '"></i>' + p[0], '$ ' + plata(p[1], 2) + ' <small>' + pct(P ? p[1] / P : 0) + '</small>']; }).concat([
          ['Precio al público', '$ ' + plata(P, 2), 'big'],
          ['Precio sin IVA', '$ ' + plata(neto, 2)]]));
    }
    on(['mg-pais', 'mg-costo', 'mg-precio', 'mg-objetivo', 'mg-com', 'mg-fijo', 'mg-envio', 'mg-otros'], calc); calc();
  })();

  /* ---------- 5. Talles: buscador por largo del pie ---------- */
  if ($('[data-tool="pie"]')) (function () {
    var sexo = 'm';
    $$('[data-pie]').forEach(function (b) { b.addEventListener('click', function () { sexo = b.dataset.pie; $$('[data-pie]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); calc(); }); });
    function calc() {
      var cm = num('tl-cm'), filas = window.TALLES_PIE[sexo];
      var mejor = filas.reduce(function (m, f) { return Math.abs(parseFloat(f[0]) - cm) < Math.abs(parseFloat(m[0]) - cm) ? f : m; }, filas[0]);
      var fuera = cm < parseFloat(filas[0][0]) - 0.5 || cm > parseFloat(filas[filas.length - 1][0]) + 0.5;
      $('#tl-out').innerHTML = fuera ? '<p class="res-alert">Ese largo queda fuera de la tabla. Revisá la medida o consultá la tabla del vendedor.</p>' :
        '<div class="sizes">' + [['Argentina', mejor[4]], ['México', mejor[1]], ['Estados Unidos', mejor[2]], ['Europa', mejor[3]]].map(function (s) { return '<div><small>' + s[0] + '</small><b>' + esc(s[1]) + '</b></div>'; }).join('') + '</div>' +
          '<p class="res-note">Para un pie de ' + plata(cm, 1) + ' cm. Si quedás entre dos números, elegí el más grande.</p>';
      var panel = sexo === 'm' ? 'cm' : 'ch';
      $$('[data-panel="' + panel + '"] tbody tr').forEach(function (tr) { tr.classList.toggle('on', !fuera && tr.firstChild.textContent === String(mejor[0])); });
    }
    on(['tl-cm'], calc); calc();
  })();

  /* ---------- 6. Nomenclatura dental ---------- */
  if ($('[data-tool="dental"]')) (function () {
    var NOM_P = ['', 'Incisivo central', 'Incisivo lateral', 'Canino', 'Primer premolar', 'Segundo premolar', 'Primer molar', 'Segundo molar', 'Tercer molar'];
    var NOM_T = ['', 'Incisivo central', 'Incisivo lateral', 'Canino', 'Primer molar', 'Segundo molar'];
    var LADO = { 1: ['superior', 'derecho'], 2: ['superior', 'izquierdo'], 3: ['inferior', 'izquierdo'], 4: ['inferior', 'derecho'] };
    var PAL = { 1: function (x) { return x + '┘'; }, 2: function (x) { return '└' + x; }, 3: function (x) { return '┌' + x; }, 4: function (x) { return x + '┐'; } };
    var LET = 'ABCDEFGHIJKLMNOPQRST';
    function info(fdi) {
      var q = Math.floor(fdi / 10), n = fdi % 10, temp = q > 4, qb = temp ? q - 4 : q;
      var max = temp ? 5 : 8, uni;
      var idx = qb === 1 ? max - n : qb === 2 ? max + n - 1 : qb === 3 ? 3 * max - n : 3 * max + n - 1;
      uni = temp ? LET[idx] : String(idx + 1);
      var nom = (temp ? NOM_T : NOM_P)[n] + ' ' + LADO[qb][0] + ' ' + LADO[qb][1];
      return { fdi: String(fdi), uni: uni, pal: PAL[qb](temp ? 'ABCDE'[n - 1] : n), nom: nom, temp: temp, q: q, arc: LADO[qb][0], lado: LADO[qb][1] };
    }
    function lista(temp) {
      var max = temp ? 5 : 8, b = temp ? 4 : 0, sup = [], inf = [];
      for (var i = max; i >= 1; i--) sup.push((1 + b) * 10 + i);
      for (i = 1; i <= max; i++) sup.push((2 + b) * 10 + i);
      for (i = max; i >= 1; i--) inf.push((4 + b) * 10 + i);
      for (i = 1; i <= max; i++) inf.push((3 + b) * 10 + i);
      return [sup, inf];
    }
    var dent = 'p', sel = null, od = $('#dn-odonto'), out = $('#dn-out');
    function tipo(n) { n = n % 10; return dent === 't' ? (n <= 2 ? 'inc' : n === 3 ? 'can' : 'mol') : (n <= 2 ? 'inc' : n === 3 ? 'can' : n <= 5 ? 'pre' : 'mol'); }
    function dibujar() {
      var f = lista(dent === 't');
      od.innerHTML = f.map(function (fila, k) {
        return '<div class="od-fila ' + (k ? 'inf' : 'sup') + '"><span class="od-lbl">' + (k ? 'Inferior' : 'Superior') + '</span><div class="od-dientes">' + fila.map(function (x, i) {
          return (i === fila.length / 2 ? '<span class="od-medio"></span>' : '') + '<button type="button" class="od-d ' + tipo(x) + (x === sel ? ' on' : '') + '" data-fdi="' + x + '" title="' + esc(info(x).nom) + '"><i></i><span>' + x + '</span></button>';
        }).join('') + '</div></div>';
      }).join('') + '<div class="od-lados"><span>Derecha del paciente</span><span>Izquierda del paciente</span></div>';
    }
    function mostrar() {
      if (!sel) { out.innerHTML = '<p class="res-note">Elegí un diente para ver sus equivalencias.</p>'; return; }
      var d = info(sel);
      out.innerHTML = '<div class="res-hero"><small>' + (d.temp ? 'Diente temporal' : 'Diente permanente') + '</small><b style="font-size:1.6rem">' + esc(d.nom) + '</b></div>' +
        '<div class="dn-cods"><div><small>FDI</small><b>' + d.fdi + '</b></div><div><small>Universal</small><b>' + d.uni + '</b></div><div><small>Palmer</small><b>' + d.pal + '</b></div></div>' +
        kv([['Arcada', d.arc], ['Lado del paciente', d.lado], ['Cuadrante FDI', String(d.q)]]);
    }
    function elegir(fdi) { sel = fdi; dibujar(); mostrar(); }
    od.addEventListener('click', function (e) { var b = e.target.closest('[data-fdi]'); if (b) elegir(+b.dataset.fdi); });
    $$('[data-dent]').forEach(function (b) {
      b.addEventListener('click', function () {
        dent = b.dataset.dent; sel = null;
        $$('[data-dent]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        dibujar(); mostrar();
      });
    });
    $('#dn-form').addEventListener('submit', function (e) {
      e.preventDefault();
      var v = ($('#dn-in').value || '').trim().toUpperCase(), sis = $('#dn-sis').value, fdi = null;
      var todos = lista(false)[0].concat(lista(false)[1], lista(true)[0], lista(true)[1]);
      todos.forEach(function (x) { var d = info(x); if ((sis === 'fdi' && d.fdi === v) || (sis === 'uni' && d.uni === v)) fdi = x; });
      if (!fdi) { out.innerHTML = '<div class="res-alert">No encontramos "' + esc(v) + '" en el sistema ' + (sis === 'fdi' ? 'FDI' : 'Universal') + '. Probá con un número válido: FDI 11 a 48 o 51 a 85; Universal 1 a 32 o A a T.</div>'; return; }
      var temp = info(fdi).temp;
      if ((dent === 't') !== temp) { dent = temp ? 't' : 'p'; $$('[data-dent]').forEach(function (x) { x.setAttribute('aria-pressed', String(x.dataset.dent === dent)); }); }
      elegir(fdi);
    });
    function tabla(temp) {
      var f = lista(temp), xs = f[0].slice(0, f[0].length / 2).concat(f[0].slice(f[0].length / 2), f[1].slice(f[1].length / 2), f[1].slice(0, f[1].length / 2));
      xs.sort(function (a, b) { return a - b; });
      return '<table class="tbl"><thead><tr><th>Diente</th><th>FDI</th><th>Universal</th><th>Palmer</th></tr></thead><tbody>' + xs.map(function (x) { var d = info(x); return '<tr><td>' + esc(d.nom) + '</td><td>' + d.fdi + '</td><td>' + d.uni + '</td><td>' + d.pal + '</td></tr>'; }).join('') + '</tbody></table>';
    }
    $('#dn-tp').innerHTML = tabla(false); $('#dn-tt').innerHTML = tabla(true);
    dibujar(); mostrar();
  })();

  /* ---------- 7. Diferencia horaria ---------- */
  if ($('[data-tool="horario"]')) (function () {
    var de = $('#hz-de'), a = $('#hz-a'), local = Intl.DateTimeFormat().resolvedOptions().timeZone;
    var q = new URLSearchParams(location.search);
    a.value = q.get('a') && a.querySelector('option[value="' + q.get('a') + '"]') ? q.get('a') : 'America/Argentina/Buenos_Aires';
    if (q.get('de') && de.querySelector('option[value="' + q.get('de') + '"]')) de.value = q.get('de');
    function zona(sel) { return sel.value || local; }
    function nombre(sel) { return sel.value ? sel.options[sel.selectedIndex].text.split(',')[0] : 'Donde estás'; }
    function offset(tz, d) {
      var p = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' }).formatToParts(d);
      var o = {}; p.forEach(function (x) { o[x.type] = +x.value; });
      return (Date.UTC(o.year, o.month - 1, o.day, o.hour, o.minute) - Math.floor(d.getTime() / 60000) * 60000) / 60000;
    }
    function hora(tz, d) { return new Intl.DateTimeFormat('es-AR', { timeZone: tz, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).format(d); }
    function dia(tz, d) { return new Intl.DateTimeFormat('es-AR', { timeZone: tz, weekday: 'long', day: 'numeric', month: 'long' }).format(d); }
    function fmtDif(m) {
      var h = Math.floor(Math.abs(m) / 60), mm = Math.abs(m) % 60;
      return h + (h === 1 ? ' hora' : ' horas') + (mm ? ' y ' + mm + ' minutos' : '');
    }
    function pintar() {
      var now = new Date(), z1 = zona(de), z2 = zona(a);
      $('#hz-r1').innerHTML = '<b>' + hora(z1, now) + '</b><span>' + esc(dia(z1, now)) + '</span><small>' + esc(de.value ? nombre(de) : 'Tu zona: ' + local.replace(/_/g, ' ')) + '</small>';
      $('#hz-r2').innerHTML = '<b>' + hora(z2, now) + '</b><span>' + esc(dia(z2, now)) + '</span><small>' + esc((q.get('n') && a.value === q.get('a')) ? q.get('n') : nombre(a)) + '</small>';
      var dif = offset(z2, now) - offset(z1, now), dest = (q.get('n') && a.value === q.get('a')) ? q.get('n') : nombre(a);
      $('#hz-dif').innerHTML = dif === 0 ? '<b>Tienen la misma hora.</b>' : '<b>' + esc(dest) + ' está ' + fmtDif(dif) + (dif > 0 ? ' adelante' : ' atrás') + '</b><span>' + (dif > 0 ? 'Allá ya es más tarde que donde estás.' : 'Allá todavía es más temprano que donde estás.') + '</span>';
      var filas = '<thead><tr><th>' + esc(dest) + '</th><th>' + esc(de.value ? nombre(de) : 'Donde estás') + '</th></tr></thead><tbody>';
      [7, 9, 12, 15, 18, 21].forEach(function (h) {
        var m = ((h * 60 - dif) % 1440 + 1440) % 1440, dd = h * 60 - dif < 0 ? ' (día anterior)' : h * 60 - dif >= 1440 ? ' (día siguiente)' : '';
        filas += '<tr><td>' + String(h).padStart(2, '0') + ':00</td><td>' + String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0') + dd + '</td></tr>';
      });
      $('#hz-tabla').innerHTML = filas + '</tbody>';
    }
    de.addEventListener('change', pintar); a.addEventListener('change', pintar);
    $('#hz-swap').addEventListener('click', function () { var t = de.value; de.value = a.value; a.value = t || 'America/Argentina/Buenos_Aires'; q.delete('n'); pintar(); });
    pintar(); setInterval(pintar, 30000);
  })();

  /* ---------- 8. Conversor de unidades ---------- */
  if ($('[data-tool="unidades"]')) (function () {
    var U = {
      longitud: [['km', 'Kilómetros', 1000], ['m', 'Metros', 1], ['cm', 'Centímetros', 0.01], ['mi', 'Millas', 1609.344], ['yd', 'Yardas', 0.9144], ['ft', 'Pies', 0.3048], ['in', 'Pulgadas', 0.0254]],
      peso: [['kg', 'Kilos', 1], ['g', 'Gramos', 0.001], ['lb', 'Libras', 0.45359237], ['oz', 'Onzas', 0.028349523125], ['t', 'Toneladas', 1000]],
      volumen: [['l', 'Litros', 1], ['ml', 'Mililitros', 0.001], ['gal', 'Galones (EE. UU.)', 3.785411784], ['galuk', 'Galones (Reino Unido)', 4.54609], ['floz', 'Onzas líquidas', 0.0295735295625], ['pt', 'Pintas (Reino Unido)', 0.56826125]],
      temperatura: [['c', 'Grados Celsius'], ['f', 'Grados Fahrenheit'], ['k', 'Kelvin']],
      velocidad: [['kmh', 'Kilómetros por hora', 1], ['mph', 'Millas por hora', 1.609344], ['ms', 'Metros por segundo', 3.6], ['kn', 'Nudos', 1.852]],
      superficie: [['m2', 'Metros cuadrados', 1], ['ha', 'Hectáreas', 10000], ['km2', 'Kilómetros cuadrados', 1e6], ['ft2', 'Pies cuadrados', 0.09290304], ['ac', 'Acres', 4046.8564224]]
    };
    var DEF = { longitud: ['km', 'mi'], peso: ['kg', 'lb'], volumen: ['l', 'gal'], temperatura: ['c', 'f'], velocidad: ['kmh', 'mph'], superficie: ['m2', 'ft2'] };
    var RAP = { longitud: [['km', 'mi', [1, 5, 10, 100]], ['cm', 'in', [1, 10, 30]]], peso: [['kg', 'lb', [1, 5, 23]], ['g', 'oz', [100, 250]]], volumen: [['l', 'gal', [1, 10, 50]], ['ml', 'floz', [100, 500]]], temperatura: [['c', 'f', [-5, 0, 15, 25, 35]]], velocidad: [['kmh', 'mph', [50, 100, 120]]], superficie: [['m2', 'ft2', [1, 50, 100]]] };
    var tipo = 'longitud', de = $('#un-de'), a = $('#un-a'), v = $('#un-v');
    var fmt = function (x) { var ab = Math.abs(x); return new Intl.NumberFormat('es-AR', { maximumFractionDigits: ab >= 100 ? 1 : ab >= 1 ? 3 : 5 }).format(x); };
    function conv(x, u1, u2) {
      if (tipo === 'temperatura') { var c = u1 === 'c' ? x : u1 === 'f' ? (x - 32) * 5 / 9 : x - 273.15; return u2 === 'c' ? c : u2 === 'f' ? c * 9 / 5 + 32 : c + 273.15; }
      var f = function (k) { return U[tipo].filter(function (u) { return u[0] === k; })[0][2]; };
      return x * f(u1) / f(u2);
    }
    function nom(k) { return U[tipo].filter(function (u) { return u[0] === k; })[0][1]; }
    function cargar() {
      var o = U[tipo].map(function (u) { return '<option value="' + u[0] + '">' + u[1] + '</option>'; }).join('');
      de.innerHTML = o; a.innerHTML = o; de.value = DEF[tipo][0]; a.value = DEF[tipo][1]; calc();
    }
    function calc() {
      var x = parseFloat(v.value); if (!isFinite(x)) x = 0;
      $('#un-out').innerHTML = '<span class="from">' + fmt(x) + ' ' + esc(nom(de.value).toLowerCase()) + ' =</span><b>' + fmt(conv(x, de.value, a.value)) + '</b> <span>' + esc(nom(a.value).toLowerCase()) + '</span>';
      $('#un-tabla').innerHTML = '<tbody>' + RAP[tipo].map(function (r) { return r[2].map(function (n) { var save = [de.value, a.value]; return '<tr><td>' + fmt(n) + ' ' + esc(nom(r[0]).toLowerCase()) + '</td><td>' + fmt(conv(n, r[0], r[1])) + ' ' + esc(nom(r[1]).toLowerCase()) + '</td></tr>'; }).join(''); }).join('') + '</tbody>';
    }
    $$('[data-u]').forEach(function (b) { b.addEventListener('click', function () { tipo = b.dataset.u; $$('[data-u]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); cargar(); }); });
    [v, de, a].forEach(function (e) { e.addEventListener('input', calc); e.addEventListener('change', calc); });
    $('#un-swap').addEventListener('click', function () { var t = de.value; de.value = a.value; a.value = t; calc(); });
    var q = new URLSearchParams(location.search).get('tipo'); if (q && U[q]) { var bq = $('[data-u="' + q + '"]'); if (bq) { bq.click(); return; } }
    cargar();
  })();

  /* ---------- 9. Enchufes y corriente ---------- */
  if ($('[data-tool="enchufes"]')) (function () {
    var D = window.CORRIENTE, T = window.TIPOS_ENCHUFE, de = $('#en-de'), a = $('#en-a');
    var q = new URLSearchParams(location.search);
    de.value = q.get('de') && D[q.get('de')] ? q.get('de') : 'México';
    a.value = q.get('a') && D[q.get('a')] ? q.get('a') : 'Argentina';
    function grupo(v) { return v <= 130 ? 'bajo' : 'alto'; }
    function pintar() {
      var x = D[de.value], y = D[a.value];
      var comunes = y.t.filter(function (t) { return x.t.indexOf(t) >= 0; });
      var adapt = comunes.length === 0, trafo = grupo(x.v) !== grupo(y.v);
      var card = function (p, d) { return '<div class="en-pais"><small>' + esc(p) + '</small><b>' + d.v + ' V · ' + d.hz + ' Hz</b><div class="en-tipos">' + d.t.map(function (t) { return '<span title="' + esc(T[t] || '') + '">' + t + '</span>'; }).join('') + '</div></div>'; };
      var html = '<div class="en-cmp">' + card(de.value, x) + card(a.value, y) + '</div><ul class="en-res">';
      html += '<li class="' + (adapt ? 'si' : 'no') + '"><b>' + (adapt ? 'Necesitás adaptador' : comunes.length === y.t.length ? 'No necesitás adaptador' : 'Puede que necesites adaptador') + '</b><span>' +
        (adapt ? 'En ' + esc(a.value) + ' se usan enchufes tipo ' + y.t.join(', ') + ': ' + y.t.map(function (t) { return t + ': ' + esc(T[t]); }).join(' · ') + '.' :
          comunes.length === y.t.length ? 'Tus enchufes entran en los tomacorrientes de ' + esc(a.value) + '.' : 'Los tipo ' + comunes.join(', ') + ' coinciden, pero en ' + esc(a.value) + ' también hay tipo ' + y.t.filter(function (t) { return comunes.indexOf(t) < 0; }).join(', ') + '. Llevá un adaptador universal por las dudas.') + '</span></li>';
      html += '<li class="' + (trafo ? 'si' : 'no') + '"><b>' + (trafo ? 'Revisá el voltaje de tus aparatos' : 'El voltaje es compatible') + '</b><span>' +
        (trafo ? 'En ' + esc(a.value) + ' hay ' + y.v + ' V y en ' + esc(de.value) + ' ' + x.v + ' V. Los cargadores que dicen "100-240V" funcionan sin problema; los aparatos de un solo voltaje (secadores, planchitas, pavas) necesitan transformador.' : 'Los dos países tienen un voltaje parecido (' + x.v + ' V y ' + y.v + ' V): tus aparatos funcionan igual.') + '</span></li></ul>';
      $('#en-out').innerHTML = html;
    }
    de.addEventListener('change', pintar); a.addEventListener('change', pintar);
    $('#en-swap').addEventListener('click', function () { var t = de.value; de.value = a.value; a.value = t; pintar(); });
    pintar();
  })();

  /* =====================================================================
     Calculadoras, tanda 1 (diciembre de 2026)
     ===================================================================== */
  var n1 = nf(1);
  function vacio(id) { var e = $('#' + id); return !e || e.value.trim() === ''; }
  function pesos(v, dec) { return '$ ' + plata(v, dec === undefined ? (Math.abs(v) >= 1000 ? 0 : 2) : dec); }
  function segmento(sel, attr, fn) {
    var bs = $$(sel + ' [data-' + attr + ']');
    bs.forEach(function (b) {
      b.addEventListener('click', function () { bs.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); fn(b.dataset[attr]); });
    });
  }
  function barras(partes) {
    var tot = partes.reduce(function (s, p) { return s + Math.max(p[1], 0); }, 0);
    return '<div class="stack">' + partes.map(function (p) { return '<span class="' + p[2] + '" style="flex:' + Math.max(p[1], 0) + '" title="' + p[0] + '"></span>'; }).join('') + '</div>' +
      kv(partes.map(function (p) { return ['<i class="dot ' + p[2] + '"></i>' + p[0], p[3] + ' <small>' + pct(tot ? p[1] / tot : 0) + '</small>']; }));
  }
  /* dólar oficial de referencia (DolarApi): completa el campo si el usuario no escribió nada */
  function dolarOficial(idCampo, idNota, fn) {
    fetch('https://dolarapi.com/v1/dolares').then(function (r) { return r.json(); }).then(function (lista) {
      var of = lista.filter(function (x) { return x.casa === 'oficial'; })[0];
      var tj = lista.filter(function (x) { return x.casa === 'tarjeta'; })[0];
      if (!of || !of.venta) throw new Error('sin datos');
      var campo = $('#' + idCampo);
      if (campo.value.trim() === '') campo.value = of.venta;
      campo.placeholder = 'Pesos por dólar';
      var f = Date.parse(of.fechaActualizacion);
      $('#' + idNota).textContent = 'Dólar oficial de referencia (venta): $ ' + plata(of.venta, 2) + (f ? ', actualizado el ' + new Date(f).toLocaleString('es-AR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : '') + '. Podés cambiarlo.';
      if (fn) fn(of, tj);
    }).catch(function () {
      var campo = $('#' + idCampo);
      campo.placeholder = 'Ej.: el dólar oficial de hoy';
      $('#' + idNota).textContent = 'No se pudo cargar la cotización: escribí el dólar oficial de hoy.';
      if (fn) fn(null, null);
    });
  }

  /* ---------- 10. Impuestos por compras en el exterior ---------- */
  if ($('[data-tool="imp-exterior"]')) (function () {
    function calc() {
      $('#ie-perc-fld').hidden = !$('#ie-tarjeta').checked;
      var base = num('ie-precio') + num('ie-envio'), franq = num('ie-franq'), tc = num('ie-tc');
      var exc = Math.max(0, base - franq), trib = exc * num('ie-trib') / 100;
      var baseIva = $('#ie-iva-base').value === 'tot' ? base + trib : exc + trib, iva = baseIva * num('ie-iva') / 100;
      var gastos = num('ie-gastos'), totUsd = base + trib + iva + gastos;
      var perc = $('#ie-tarjeta').checked ? base * num('ie-perc') / 100 : 0;
      var faltan = vacio('ie-trib') && vacio('ie-iva');
      var html = '';
      if (tc > 0) {
        var totArs = (totUsd + perc) * tc;
        html += '<div class="res-hero"><small>Total estimado en pesos</small><b>' + pesos(totArs, 0) + '</b><span>US$ ' + plata(totUsd + perc, 2) + ' al tipo de cambio de $ ' + plata(tc, 2) + '</span></div>';
      } else {
        html += '<div class="res-hero"><small>Total estimado en dólares</small><b>US$ ' + plata(totUsd + perc, 2) + '</b><span>Cargá el tipo de cambio para verlo en pesos.</span></div>';
      }
      var fila = function (v) { return 'US$ ' + plata(v, 2) + (tc > 0 ? ' <small>$ ' + plata(v * tc, 0) + '</small>' : ''); };
      html += kv([
        ['Productos + envío', fila(base)],
        ['Excedente sobre la franquicia', fila(exc)],
        ['Tributos de importación', fila(trib)],
        ['IVA', fila(iva)],
        ['Gastos del courier', fila(gastos)]].concat($('#ie-tarjeta').checked ? [['Percepción con tarjeta', fila(perc)]] : []).concat([
        ['Impuestos sobre el precio', pct(base ? (trib + iva + perc) / base : 0), 'big']]));
      if (faltan) html += '<p class="res-alert">Completá los tributos y el IVA vigentes (están en arca.gob.ar) para ver cuánto pagás de impuestos.</p>';
      else if (franq > 0 && base <= franq) html += '<p class="res-note">Tu compra no supera la franquicia que cargaste: no pagás tributos sobre el excedente. Revisá si se aplica IVA sobre el total.</p>';
      $('#ie-out').innerHTML = html;
    }
    on(['ie-precio', 'ie-envio', 'ie-franq', 'ie-trib', 'ie-iva', 'ie-iva-base', 'ie-gastos', 'ie-tc', 'ie-tarjeta', 'ie-perc'], calc); calc();
    dolarOficial('ie-tc', 'ie-tc-nota', calc);
  })();

  /* ---------- 11. Dólar tarjeta ---------- */
  if ($('[data-tool="dolar-tarjeta"]')) (function () {
    function calc() {
      var usd = num('dt-monto'), tc = num('dt-tc');
      if (!(tc > 0)) { $('#dt-out').innerHTML = '<p class="res-alert">Cargá el dólar oficial de hoy para calcular.</p>'; return; }
      var base = usd * tc, perc = base * num('dt-perc') / 100, iva = base * num('dt-iva') / 100, iibb = base * num('dt-iibb') / 100;
      var tot = base + perc + iva + iibb;
      var html = '<div class="res-hero"><small>Pagás en pesos</small><b>' + pesos(tot, 2) + '</b><span>dólar tarjeta resultante: $ ' + plata(usd ? tot / usd : tc, 2) + ' por dólar</span></div>' +
        barras([['Consumo al dólar oficial', base, 'c1', pesos(base, 2)], ['Percepciones', perc, 'c2', pesos(perc, 2)], ['IVA servicios digitales', iva, 'c3', pesos(iva, 2)], ['Impuesto provincial', iibb, 'c4', pesos(iibb, 2)]]);
      if (vacio('dt-perc') && vacio('dt-iva')) html += '<p class="res-note">Sin percepciones ni impuestos cargados, el resultado es solo el consumo al dólar oficial. Completalos con los valores vigentes.</p>';
      $('#dt-out').innerHTML = html;
    }
    on(['dt-monto', 'dt-tc', 'dt-perc', 'dt-iva', 'dt-iibb'], calc); calc();
    dolarOficial('dt-tc', 'dt-tc-nota', function (of, tj) {
      if (tj && tj.venta) $('#dt-ref').innerHTML = 'Como referencia, DolarApi informa un dólar tarjeta de $ ' + plata(tj.venta, 2) + ' (fuente no oficial). Compará con tu resultado.';
      calc();
    });
  })();

  /* ---------- 12. Cuotas o contado ---------- */
  if ($('[data-tool="cuotas"]')) (function () {
    function va(cuota, n, i, dif) { var s = 0; for (var k = 0; k < n; k++) s += cuota / Math.pow(1 + i, k + (dif ? 1 : 0)); return s; }
    function calc() {
      var lista = num('cc-precio'), n = Math.max(1, Math.round(num('cc-n'))), dif = $('#cc-dif').checked;
      var contado = lista * (1 - num('cc-desc') / 100), totalCuotas = lista * (1 + num('cc-rec') / 100), cuota = totalCuotas / n;
      var i = num('cc-inf') / 100, v = va(cuota, n, i, dif), dif2 = contado - v;
      var conviene = Math.abs(dif2) < 0.005 * contado ? 'igual' : dif2 > 0 ? 'cuotas' : 'contado';
      // inflación mensual a la que las dos opciones dan lo mismo (búsqueda binaria)
      var eq = null;
      if (va(cuota, n, 0, dif) > contado) {
        var lo = 0, hi = 1;
        if (va(cuota, n, hi, dif) <= contado) { for (var it = 0; it < 80; it++) { var mid = (lo + hi) / 2; if (va(cuota, n, mid, dif) > contado) lo = mid; else hi = mid; } eq = (lo + hi) / 2; }
      } else eq = 0;
      var titulo = conviene === 'igual' ? 'Da prácticamente lo mismo' : conviene === 'cuotas' ? 'Conviene pagar en cuotas' : 'Conviene pagar de contado';
      var html = '<div class="res-hero' + (conviene === 'contado' ? ' neg' : '') + '"><small>Con ' + nf(1).format(i * 100) + '% de inflación mensual</small><b>' + titulo + '</b><span>' +
        (conviene === 'igual' ? 'La diferencia es menor al 0,5% del precio.' : 'Ahorrás ' + pesos(Math.abs(dif2), 0) + ' en pesos de hoy') + '</span></div>' +
        kv([['Precio de contado con descuento', pesos(contado, 0)],
            [n + ' cuotas de', pesos(cuota, 2)],
            ['Total en cuotas (sin descontar inflación)', pesos(totalCuotas, 0)],
            ['Valor actual de las cuotas', pesos(v, 0), 'big'],
            ['Inflación mensual que las iguala', eq === null ? 'más de 100%' : eq === 0 && va(cuota, n, 0, dif) <= contado ? 'las cuotas ya son más baratas' : nf(2).format(eq * 100) + '%']]) +
        '<p class="res-note">' + (eq !== null && eq > 0 ? 'Si esperás una inflación mensual mayor a <b>' + nf(2).format(eq * 100) + '%</b>, conviene financiar; si esperás menos, conviene el contado.' : '') + '</p>';
      $('#cc-out').innerHTML = html;
    }
    on(['cc-precio', 'cc-desc', 'cc-n', 'cc-rec', 'cc-inf', 'cc-dif'], calc); calc();
  })();

  /* ---------- 13. Interés compuesto ---------- */
  if ($('[data-tool="interes"]')) (function () {
    function calc() {
      var ini = num('ic-ini'), mes = num('ic-mes'), tasa = num('ic-tasa') / 100, anios = Math.min(50, Math.max(1, Math.round(num('ic-anios')))), cap = +$('#ic-cap').value;
      var r = Math.pow(1 + tasa / cap, cap / 12) - 1, saldo = ini, aportado = ini, filas = [];
      for (var m = 1; m <= anios * 12; m++) {
        saldo = saldo * (1 + r) + mes; aportado += mes;
        if (m % 12 === 0) filas.push([m / 12, aportado, saldo - aportado, saldo]);
      }
      var gan = saldo - aportado;
      $('#ic-out').innerHTML = '<div class="res-hero"><small>Saldo al cabo de ' + anios + (anios === 1 ? ' año' : ' años') + '</small><b>$ ' + plata(saldo, 0) + '</b><span>tasa efectiva anual: ' + nf(2).format((Math.pow(1 + r, 12) - 1) * 100) + '%</span></div>' +
        barras([['Lo que aportaste', aportado, 'c1', '$ ' + plata(aportado, 0)], ['Intereses ganados', gan, 'c5', '$ ' + plata(gan, 0)]]);
      var max = saldo || 1;
      $('#ic-tabla tbody').innerHTML = filas.map(function (f) {
        return '<tr><td><b>' + f[0] + '</b></td><td>$ ' + plata(f[1], 0) + '</td><td>$ ' + plata(f[2], 0) + '</td><td><b>$ ' + plata(f[3], 0) + '</b><span class="bar" style="width:' + (f[3] / max * 100).toFixed(1) + '%"></span></td></tr>';
      }).join('');
    }
    on(['ic-ini', 'ic-mes', 'ic-tasa', 'ic-anios', 'ic-cap'], calc); calc();
  })();

  /* ---------- 14. Presupuesto de viaje ---------- */
  if ($('[data-tool="presupuesto"]')) (function () {
    var D = window.PV_DESTINOS || [];
    var EJ = { ARS: [70000, 30000, 10000, 40000], MXN: [1500, 600, 250, 1000], USD: [80, 35, 15, 50] };
    var CAMPOS = ['pv-aloj', 'pv-com', 'pv-trans', 'pv-exc'], tocado = false;
    var SIM = { ARS: '$', MXN: 'MX$', USD: 'US$' };
    function ejemplo() { var e = EJ[$('#pv-mon').value]; CAMPOS.forEach(function (id, k) { $('#' + id).value = e[k]; }); $('#pv-ej').hidden = false; }
    function destino() {
      var s = $('#pv-dest').value, x = D.filter(function (d) { return d.s === s; })[0];
      if (x) {
        $('#pv-mon').value = x.k === 'argentina' ? 'ARS' : x.k === 'mexico' ? 'MXN' : 'USD';
        $('#pv-dias').value = x.d; $('#pv-noches').value = Math.max(0, x.d - 1);
        $('#pv-guia').innerHTML = 'Días recomendados en la guía: <b>' + esc(x.dias) + '</b>. <a href="' + esc(x.u) + '">Ver la guía de ' + esc(x.n) + ' →</a>';
      } else $('#pv-guia').innerHTML = '<a href="../../viajes/destinos/">Ver todos los destinos de Umarti Viajes →</a>';
      if (!tocado) ejemplo();
      calc();
    }
    function calc() {
      var s = SIM[$('#pv-mon').value], f = function (v) { return s + ' ' + plata(v, v >= 1000 || s !== 'US$' ? 0 : 2); };
      var dias = Math.max(1, Math.round(num('pv-dias'))), noches = Math.max(0, Math.round(num('pv-noches'))), pers = Math.max(1, Math.round(num('pv-pers')));
      var aloj = num('pv-aloj') * noches, com = num('pv-com') * pers * dias, trans = num('pv-trans') * dias, exc = num('pv-exc') * pers, pas = num('pv-pas') * pers, otros = num('pv-otros');
      var sub = aloj + com + trans + exc + pas + otros, imp = sub * num('pv-imp') / 100, tot = sub + imp;
      $('#pv-out').innerHTML = '<div class="res-hero"><small>Presupuesto total</small><b>' + f(tot) + '</b><span>' + f(tot / pers) + ' por persona · ' + f(tot / dias) + ' por día</span></div>' +
        barras([['Alojamiento', aloj, 'c1', f(aloj)], ['Comidas', com, 'c2', f(com)], ['Transporte', trans, 'c3', f(trans)], ['Excursiones y entradas', exc, 'c4', f(exc)],
                ['Pasajes y otros', pas + otros, 'c5', f(pas + otros)], ['Imprevistos', imp, 'cneg', f(imp)]]) +
        (tocado ? '' : '<p class="res-note">Estás viendo <b>valores de ejemplo</b>. Cambialos por tus precios para tener tu presupuesto real.</p>');
    }
    CAMPOS.forEach(function (id) { $('#' + id).addEventListener('input', function () { tocado = true; $('#pv-ej').hidden = true; }); });
    $('#pv-dest').addEventListener('change', destino);
    $('#pv-mon').addEventListener('change', function () { if (!tocado) ejemplo(); calc(); });
    on(['pv-dias', 'pv-noches', 'pv-pers', 'pv-imp', 'pv-aloj', 'pv-com', 'pv-trans', 'pv-exc', 'pv-pas', 'pv-otros'], calc);
    var q = new URLSearchParams(location.search).get('d');
    if (q && D.some(function (d) { return d.s === q; })) $('#pv-dest').value = q;
    destino();
  })();

  /* ---------- 15. Nafta para viajes ---------- */
  if ($('[data-tool="nafta"]')) (function () {
    function calc() {
      var iv = $('#nf-iv').checked ? 2 : 1, km = num('nf-km') * iv, litros = km * num('nf-cons') / 100;
      var comb = litros * num('nf-precio'), peajes = num('nf-peajes') * iv, tot = comb + peajes, pers = Math.max(1, Math.round(num('nf-pers')));
      $('#nf-out').innerHTML = '<div class="res-hero"><small>Costo total del viaje</small><b>' + pesos(tot, 0) + '</b><span>' + (pers > 1 ? pesos(tot / pers, 0) + ' por persona' : 'para ' + plata(km, 0) + ' km') + '</span></div>' +
        kv([['Distancia total', plata(km, 0) + ' km'], ['Combustible', n1.format(litros) + ' litros'], ['Costo del combustible', pesos(comb, 0)], ['Peajes', pesos(peajes, 0)],
            ['Costo por kilómetro', km ? pesos(tot / km, 2) : '—'], ['Por persona', pesos(tot / pers, 0), 'big']]);
    }
    on(['nf-km', 'nf-cons', 'nf-precio', 'nf-peajes', 'nf-pers', 'nf-iv'], calc); calc();
  })();

  /* ---------- 16. Propinas ---------- */
  if ($('[data-tool="propinas"]')) (function () {
    segmento('#pp-seg', 'pp', function (v) { $('#pp-pct').value = v; calc(); });
    function calc() {
      var monto = num('pp-monto'), p = num('pp-pct') / 100, pers = Math.max(1, Math.round(num('pp-pers'))), red = +$('#pp-red').value;
      $$('#pp-seg [data-pp]').forEach(function (b) { b.setAttribute('aria-pressed', String(+b.dataset.pp === num('pp-pct'))); });
      var prop = monto * p, cada = (monto + prop) / pers;
      if (red > 0) cada = Math.ceil(cada / red - 1e-9) * red;
      var total = red > 0 ? cada * pers : monto + prop, propFinal = total - monto;
      $('#pp-out').innerHTML = '<div class="res-hero"><small>Paga cada persona</small><b>$ ' + plata(cada, red >= 1 ? 0 : 2) + '</b><span>' + pers + (pers === 1 ? ' persona' : ' personas') + '</span></div>' +
        kv([['Propina (' + nf(1).format(p * 100) + '%)', '$ ' + plata(prop, 2)], ['Total con propina', '$ ' + plata(monto + prop, 2)]].concat(red > 0 ? [
          ['Total con redondeo', '$ ' + plata(total, 0), 'big'], ['Propina final', '$ ' + plata(propFinal, 2) + ' <small>' + pct(monto ? propFinal / monto : 0) + '</small>']] : [['Total a pagar', '$ ' + plata(total, 2), 'big']]));
    }
    on(['pp-monto', 'pp-pct', 'pp-pers', 'pp-red'], calc); calc();
  })();

  /* ---------- 17. Asado por persona ---------- */
  if ($('[data-tool="asado"]')) (function () {
    var ap = 1;
    segmento('#as-ap', 'ap', function (v) { ap = +v; calc(); });
    function calc() {
      var ad = Math.max(0, Math.round(num('as-ad'))), ni = Math.max(0, Math.round(num('as-ni'))), eq = (ad + ni / 2) * ap;
      var ch = function (id) { return $('#' + id).checked; };
      var carne = eq * 0.3, chor = ch('as-cho') ? Math.ceil(eq) : 0, morc = ch('as-cho') ? Math.ceil(eq / 2) : 0, ach = ch('as-ach') ? eq * 0.06 : 0;
      var pan = ch('as-ens') ? eq * 0.1 : 0, ens = ch('as-ens') ? eq * 0.2 : 0;
      var ambos = ch('as-vino') && ch('as-cer') ? 0.6 : 1;
      var vino = ch('as-vino') ? ad * 0.35 * ambos : 0, cer = ch('as-cer') ? ad * 0.6 * ambos : 0, gas = ch('as-gas') ? ad * 0.5 + ni * 0.75 : 0;
      var kgParrilla = carne + chor * 0.1 + morc * 0.1 + ach, carbon = ad + ni ? Math.max(3, kgParrilla) : 0;
      var kg = function (v) { return n1.format(v) + ' kg'; };
      var filas = [['Carne (cortes)', kg(carne), 'big']];
      if (ch('as-cho')) filas.push(['Chorizos', chor + ' u.'], ['Morcillas', morc + ' u.']);
      if (ch('as-ach')) filas.push(['Achuras', kg(ach)]);
      if (ch('as-ens')) filas.push(['Pan', kg(pan)], ['Verdura para ensaladas', kg(ens)]);
      if (ch('as-vino')) filas.push(['Vino', Math.ceil(vino / 0.75) + ' botellas de 750 ml <small>' + n1.format(vino) + ' l</small>']);
      if (ch('as-cer')) filas.push(['Cerveza', Math.ceil(cer) + ' litros <small>' + Math.ceil(cer / 0.473) + ' latas de 473 ml</small>']);
      if (ch('as-gas')) filas.push(['Gaseosa o agua', Math.ceil(gas / 2.25) + ' botellas de 2,25 l <small>' + n1.format(gas) + ' l</small>']);
      filas.push(['Carbón', kg(carbon) + ' <small>' + Math.ceil(carbon / 4) + ' bolsas de 4 kg</small>']);
      $('#as-out').innerHTML = (ad + ni ? '<div class="res-hero"><small>Para ' + (ad + ni) + ((ad + ni) === 1 ? ' persona' : ' personas') + '</small><b>' + kg(kgParrilla) + '</b><span>de carne, chorizos y achuras en total</span></div>' + kv(filas)
        : '<p class="res-alert">Cargá la cantidad de invitados.</p>');
    }
    on(['as-ad', 'as-ni', 'as-ach', 'as-cho', 'as-ens', 'as-vino', 'as-cer', 'as-gas'], calc); calc();
  })();

  /* ---------- 18. Consumo de yerba ---------- */
  if ($('[data-tool="yerba"]')) (function () {
    function calc() {
      var gDia = num('ym-veces') * num('ym-g') * Math.max(1, Math.round(num('ym-ceb'))), mes = gDia * 30 / 1000, anio = gDia * 365 / 1000;
      var precio = num('ym-precio'), pers = Math.max(1, Math.round(num('ym-pers')));
      var filas = [['Por día', plata(gDia, 0) + ' g'], ['Por mes (30 días)', plata(mes, 2) + ' kg', 'big'], ['Por año', n1.format(anio) + ' kg'],
                   ['Un kilo te dura', gDia ? n1.format(1000 / gDia) + ' días' : '—'], ['Paquetes de 1 kg por mes', gDia ? n1.format(mes) : '—']];
      if (precio > 0) filas.push(['Gasto por mes', pesos(mes * precio, 0)], ['Gasto por año', pesos(anio * precio, 0)]);
      if (precio > 0 && pers > 1) filas.push(['Gasto por persona por mes', pesos(mes * precio / pers, 0)]);
      $('#ym-out').innerHTML = '<div class="res-hero"><small>Consumís por mes</small><b>' + plata(mes, 2) + ' kg</b><span>' + n1.format(anio) + ' kg por año</span></div>' + kv(filas);
    }
    on(['ym-veces', 'ym-g', 'ym-ceb', 'ym-pers', 'ym-precio'], calc); calc();
  })();

  /* ---------- 19. Consumo eléctrico ---------- */
  if ($('[data-tool="electrico"]')) (function () {
    var tb = $('#ce-tabla tbody');
    function calc() {
      var precio = num('ce-precio'), dias = num('ce-dias'), tot = 0, items = [];
      $$('tr', tb).forEach(function (tr) {
        var v = function (c) { var x = parseFloat($(c, tr).value); return isFinite(x) ? x : 0; };
        var kwh = v('.ce-cant') * v('.ce-w') * v('.ce-h') * dias / 1000, on = $('.ce-on', tr).checked;
        tr.classList.toggle('off', !on);
        $('.ce-kwh', tr).textContent = n1.format(kwh);
        $('.ce-costo', tr).textContent = precio > 0 ? '$ ' + plata(kwh * precio, 0) : '—';
        if (on) { tot += kwh; var n = $('.ce-nombre', tr); items.push([n ? n.value || 'Otro artefacto' : tr.cells[0].textContent.trim(), kwh]); }
      });
      items.sort(function (a, b) { return b[1] - a[1]; });
      var top = items.slice(0, 3).filter(function (x) { return x[1] > 0; });
      $('#ce-out').innerHTML = '<div class="res-hero"><small>Consumo por mes de lo que marcaste</small><b>' + n1.format(tot) + ' kWh</b><span>' +
        (precio > 0 ? 'unos ' + pesos(tot * precio, 0) + ' por mes, sin cargos fijos ni impuestos' : 'cargá el precio del kWh para ver el costo') + '</span></div>' +
        (top.length ? '<p class="res-note">Lo que más consume: ' + top.map(function (x) { return '<b>' + esc(x[0]) + '</b> (' + n1.format(x[1]) + ' kWh, ' + pct(tot ? x[1] / tot : 0) + ')'; }).join(', ') + '.</p>' : '');
    }
    tb.addEventListener('input', calc); tb.addEventListener('change', calc);
    on(['ce-precio', 'ce-dias'], calc);
    $('#ce-add').addEventListener('click', function () {
      var tr = document.createElement('tr');
      tr.innerHTML = '<td><label class="chk-line"><input type="checkbox" class="ce-on" checked><input class="ce-in ce-nombre" type="text" placeholder="Nombre del artefacto" aria-label="Nombre del artefacto"></label></td>' +
        '<td data-l="Cantidad"><input class="ce-in ce-cant" type="number" min="0" step="1" value="1" aria-label="Cantidad"></td><td data-l="Watts"><input class="ce-in ce-w" type="number" min="0" step="any" value="100" aria-label="Potencia en W"></td>' +
        '<td data-l="Horas/día"><input class="ce-in ce-h" type="number" min="0" max="24" step="any" value="1" aria-label="Horas por día"></td><td class="ce-kwh" data-l="kWh/mes">—</td><td class="ce-costo" data-l="Costo/mes">—</td>';
      tb.appendChild(tr); $('.ce-nombre', tr).focus(); calc();
    });
    calc();
  })();

  /* =====================================================================
     Calculadoras, tanda 2 (diciembre de 2026)
     ===================================================================== */
  function p2(v) { return isFinite(v) ? nf(2).format(v * 100) + '%' : '—'; }
  function entre(v, a, b) { return Math.min(b, Math.max(a, v)); }
  /* selector Argentina / México: muestra los bloques [data-solo] del país elegido */
  function paisSeg(tool, attr, fn) {
    segmento('#' + attr + '-seg', attr, function (v) {
      $$('[data-tool="' + tool + '"] [data-solo]').forEach(function (x) { x.hidden = x.dataset.solo !== v; });
      fn(v);
    });
  }
  function mesesTxt(m) {
    var a = Math.floor(m / 12), r = m % 12;
    return (a ? a + (a === 1 ? ' año' : ' años') : '') + (a && r ? ' y ' : '') + (r || !a ? r + (r === 1 ? ' mes' : ' meses') : '');
  }

  /* ---------- 20. Cetes ---------- */
  if ($('[data-tool="cetes"]')) (function () {
    function calc() {
      var monto = num('ct-monto'), d = +$('#ct-plazo').value, r = num('ct-tasa') / 100, ret = num('ct-isr') / 100;
      var per = entre(Math.round(num('ct-per')), 1, 100), precio = 10 / (1 + r * d / 360);
      var cap = monto, bruto = 0, isr = 0, p1 = null;
      for (var k = 0; k < per; k++) {
        var tit = Math.floor(cap / precio + 1e-9), inv = tit * precio, sobra = cap - inv, g = tit * 10 - inv, rt = inv * ret * d / 365;
        if (!p1) p1 = { tit: tit, inv: inv, sobra: sobra };
        bruto += g; isr += rt; cap = inv + g - rt + sobra;
      }
      if (!p1.tit) { $('#ct-out').innerHTML = '<p class="res-alert">El monto no alcanza para comprar un título de $10. Ingresa un monto mayor.</p>'; return; }
      var neta = cap - monto, dias = d * per;
      $('#ct-out').innerHTML = '<div class="res-hero"><small>' + (per > 1 ? 'Tienes después de ' + per + ' plazos (' + dias + ' días)' : 'Recibes al vencimiento') + '</small><b>$ ' + plata(cap, 2) + '</b><span>ganancia neta de $ ' + plata(neta, 2) + '</span></div>' +
        kv([['Precio por título', '$ ' + plata(precio, 6)], ['Títulos que compras' + (per > 1 ? ' (primer plazo)' : ''), plata(p1.tit, 0)], ['Monto invertido', '$ ' + plata(p1.inv, 2)],
            ['Queda sin invertir', '$ ' + plata(p1.sobra, 2)], ['Ganancia bruta', '$ ' + plata(bruto, 2)], ['Retención de ISR', '− $ ' + plata(isr, 2), 'neg'],
            ['Ganancia neta', '$ ' + plata(neta, 2), 'big'], ['Rendimiento neto anual equivalente', p2(monto > 0 ? Math.pow(cap / monto, 365 / dias) - 1 : 0)]]);
    }
    on(['ct-monto', 'ct-plazo', 'ct-tasa', 'ct-isr', 'ct-per'], calc); calc();
  })();

  /* ---------- 21. Préstamos con CAT y CFT ---------- */
  if ($('[data-tool="prestamo"]')) (function () {
    var pais = 'mx', ivaTocado = false;
    $('#pr-iva').addEventListener('input', function () { ivaTocado = true; });
    segmento('#prp-seg', 'prp', function (v) {
      pais = v;
      if (!ivaTocado) $('#pr-iva').value = v === 'mx' ? 16 : 21;
      $('#pr-iva-ej').textContent = 'Ejemplo: verificá el valor vigente en ' + (v === 'mx' ? 'el SAT.' : 'ARCA.');
      calc();
    });
    function vp(fl, r) { var s = 0; for (var k = 0; k < fl.length; k++) s += fl[k] / Math.pow(1 + r, k + 1); return s; }
    /* tasa mensual que iguala lo recibido con los pagos (búsqueda binaria) */
    function tir(neto, fl) {
      if (!(neto > 0) || vp(fl, 0) < neto) return null;
      var lo = 0, hi = 1;
      while (vp(fl, hi) > neto && hi < 1e6) hi *= 2;
      for (var it = 0; it < 200; it++) { var m = (lo + hi) / 2; if (vp(fl, m) > neto) lo = m; else hi = m; }
      return (lo + hi) / 2;
    }
    function anual(r) { return r === null ? '—' : p2(Math.pow(1 + r, 12) - 1); }
    function calc() {
      var P = num('pr-monto'), n = entre(Math.round(num('pr-n')), 1, 360), i = num('pr-tasa') / 1200, iva = num('pr-iva') / 100, seg = num('pr-seg'), com = P * num('pr-com') / 100;
      if (!(P > 0)) { $('#pr-out').innerHTML = '<p class="res-alert">Cargá el monto del préstamo.</p>'; $('#pr-tabla tbody').innerHTML = ''; return; }
      var cuota = i > 0 ? P * i / (1 - Math.pow(1 + i, -n)) : P / n, saldo = P, f0 = [], f1 = [], filas = [], intTot = 0, ivaTot = 0;
      for (var k = 1; k <= n; k++) {
        var it = saldo * i, capi = cuota - it, iv = it * iva;
        saldo -= capi; if (Math.abs(saldo) < 1e-6) saldo = 0;
        intTot += it; ivaTot += iv; f0.push(cuota + seg); f1.push(cuota + iv + seg); filas.push([k, cuota + iv + seg, it, iv, capi, saldo]);
      }
      var mano = P - com * (1 + iva), r0 = tir(P - com, f0), r1 = tir(mano, f1);
      var total = f1.reduce(function (s, x) { return s + x; }, 0) + com * (1 + iva);
      var mx = pais === 'mx';
      $('#pr-out').innerHTML = '<div class="res-hero"><small>' + (mx ? 'CAT sin IVA (informativo)' : 'CFT efectivo anual con IVA') + '</small><b>' + anual(mx ? r0 : r1) + '</b><span>cuota de $ ' + plata(cuota, 2) + ' + IVA' + (seg ? ' y seguro' : '') + ', ' + n + (n === 1 ? ' mes' : ' meses') + '</span></div>' +
        kv([['Cuota (capital + interés)', '$ ' + plata(cuota, 2)], ['Primer pago con IVA' + (seg ? ' y seguro' : ''), '$ ' + plata(f1[0], 2)], ['Recibís en mano', '$ ' + plata(mano, 2)],
            ['Intereses', '$ ' + plata(intTot, 2)], ['IVA', '$ ' + plata(ivaTot + com * iva, 2)], ['Comisión de apertura', '$ ' + plata(com, 2)], ['Seguro y otros cargos', '$ ' + plata(seg * n, 2)],
            ['Total que pagás', '$ ' + plata(total, 2), 'big'], [mx ? 'CAT sin IVA' : 'CFT efectivo anual sin IVA', anual(r0)], [mx ? 'Costo anual con IVA' : 'CFT efectivo anual con IVA', anual(r1)]]);
      $('#pr-tabla tbody').innerHTML = filas.map(function (f) {
        return '<tr><td><b>' + f[0] + '</b></td><td>$ ' + plata(f[1], 2) + '</td><td>$ ' + plata(f[2], 2) + '</td><td>$ ' + plata(f[3], 2) + '</td><td>$ ' + plata(f[4], 2) + '</td><td>$ ' + plata(f[5], 2) + '</td></tr>';
      }).join('');
    }
    on(['pr-monto', 'pr-n', 'pr-tasa', 'pr-com', 'pr-seg', 'pr-iva'], calc); calc();
  })();

  /* ---------- 22. Meta de ahorro ---------- */
  if ($('[data-tool="meta"]')) (function () {
    var modo = 'aporte';
    segmento('#ma-seg', 'mm', function (v) { modo = v; $$('[data-mm-campo]').forEach(function (x) { x.hidden = x.dataset.mmCampo !== v; }); calc(); });
    function calc() {
      var M = num('ma-meta'), A0 = num('ma-ini'), i = num('ma-tasa') / 1200, $f = function (v) { return '$ ' + plata(v, 0); };
      if (modo === 'aporte') {
        var n = entre(Math.round(num('ma-n')), 1, 600), g = Math.pow(1 + i, n), falta = M - A0 * g;
        var ap = falta <= 0 ? 0 : i > 0 ? falta * i / (g - 1) : falta / n, fin = falta <= 0 ? A0 * g : M, aport = A0 + ap * n;
        $('#ma-out').innerHTML = (falta <= 0 ? '<div class="res-hero"><small>Ya llegás a tu meta</small><b>$ 0 por mes</b><span>con lo que tenés ahorrado alcanzás ' + $f(fin) + ' en ' + mesesTxt(n) + '</span></div>'
          : '<div class="res-hero"><small>Ahorrá por mes</small><b>$ ' + plata(ap, 2) + '</b><span>durante ' + mesesTxt(n) + '</span></div>') +
          kv([['Meta', $f(M)], ['Ahorro inicial', $f(A0)], ['Ahorro mensual en total', $f(ap * n)], ['Intereses ganados', $f(fin - aport)], ['Total al final', $f(fin), 'big']]);
      } else {
        var apm = num('ma-ap'), s = A0, m = 0;
        while (s < M - 1e-9 && m < 1200) { s = s * (1 + i) + apm; m++; }
        if (s < M - 1e-9) { $('#ma-out').innerHTML = '<p class="res-alert">Con ese ahorro mensual no llegás a la meta en 100 años. Probá con un ahorro mayor.</p>'; return; }
        $('#ma-out').innerHTML = '<div class="res-hero"><small>Llegás a tu meta en</small><b>' + (m ? mesesTxt(m) : 'ya llegaste') + '</b><span>ahorrando ' + $f(apm) + ' por mes</span></div>' +
          kv([['Meses', String(m)], ['Ahorro inicial', $f(A0)], ['Ahorro mensual en total', $f(apm * m)], ['Intereses ganados', $f(s - A0 - apm * m)], ['Saldo al llegar', $f(s), 'big']]);
      }
    }
    on(['ma-meta', 'ma-ini', 'ma-n', 'ma-ap', 'ma-tasa'], calc); calc();
  })();

  /* ---------- 23. Plazo fijo ---------- */
  if ($('[data-tool="plazo-fijo"]')) (function () {
    function calc() {
      var M = num('pf-monto'), d = Math.max(1, Math.round(num('pf-dias'))), tna = num('pf-tna') / 100, ren = entre(Math.round(num('pf-ren')), 1, 36);
      var f1 = 1 + tna * d / 365, int1 = M * tna * d / 365, tot = M * Math.pow(f1, ren), dias = d * ren;
      var filas = [['Intereses del primer plazo', pesos(int1, 2)], ['Intereses totales', pesos(tot - M, 2)], ['TEA (tasa efectiva anual)', p2(Math.pow(f1, 365 / d) - 1), 'big'], ['Tasa mensual equivalente', p2(Math.pow(f1, 30 / d) - 1)]];
      var nota = '';
      if (!vacio('pf-inf')) {
        var infTot = Math.pow(1 + num('pf-inf') / 100, dias / 30) - 1, real = M > 0 ? tot / (M * (1 + infTot)) - 1 : 0;
        filas.push(['Inflación estimada del período', p2(infTot)], ['Rendimiento real', p2(real), real >= 0 ? 'pos' : 'neg']);
        nota = '<p class="res-note">' + (real >= 0 ? 'Con la inflación que estimaste, <b>le ganás a la inflación</b>.' : 'Con la inflación que estimaste, <b>perdés contra la inflación</b>.') + '</p>';
      }
      $('#pf-out').innerHTML = '<div class="res-hero"><small>' + (ren > 1 ? 'Después de ' + ren + ' plazos (' + dias + ' días)' : 'Al vencimiento recibís') + '</small><b>' + pesos(tot, 2) + '</b><span>ganás ' + pesos(tot - M, 2) + '</span></div>' + kv(filas) + nota;
    }
    on(['pf-monto', 'pf-dias', 'pf-tna', 'pf-ren', 'pf-inf'], calc); calc();
  })();

  /* ---------- 24. Actualización de alquiler ---------- */
  if ($('[data-tool="alquiler"]')) (function () {
    var modo = 'mensual';
    segmento('#al-seg', 'am', function (v) { modo = v; $$('[data-am-campo]').forEach(function (x) { x.hidden = x.dataset.amCampo !== v; }); calc(); });
    function calc() {
      var per = +$('#al-per').value, monto = num('al-monto'), factor = 1, suma = 0;
      $$('.al-mes-fld').forEach(function (l, k) { l.hidden = k >= per; });
      if (modo === 'mensual') {
        $$('.al-mes').slice(0, per).forEach(function (e) { var v = parseFloat(e.value); v = isFinite(v) ? v : 0; suma += v; factor *= 1 + v / 100; });
      } else {
        var a = num('al-ini'), b = num('al-fin');
        if (!(a > 0)) { $('#al-out').innerHTML = '<p class="res-alert">Cargá el valor del índice al inicio del período.</p>'; return; }
        factor = b / a;
      }
      var nuevo = monto * factor, ind = $('#al-indice').value;
      $('#al-out').innerHTML = '<div class="res-hero"><small>Alquiler actualizado</small><b>' + pesos(nuevo, 2) + '</b><span>' + (nuevo >= monto ? 'aumenta ' : 'baja ') + pesos(Math.abs(nuevo - monto), 2) + ' por mes</span></div>' +
        kv([['Alquiler actual', pesos(monto, 2)], ['Variación del período', p2(factor - 1), 'big'], ['Promedio por mes', p2(Math.pow(factor, 1 / per) - 1)],
            ['Índice', ind === 'otro' ? 'Otro índice' : esc(ind)], ['Período', per + ' meses']]) +
        (modo === 'mensual' ? '<p class="res-note">Si sumaras los porcentajes darían ' + nf(2).format(suma) + '%; acumulados, como corresponde, son <b>' + p2(factor - 1) + '</b>.</p>' : '');
    }
    on(['al-monto', 'al-per', 'al-indice', 'al-ini', 'al-fin'], calc);
    $$('.al-mes').forEach(function (e) { e.addEventListener('input', calc); });
    calc();
  })();

  /* ---------- 25. Impuestos por paquetería (México) ---------- */
  if ($('[data-tool="paqueteria"]')) (function () {
    function calc() {
      var valor = num('pq-valor') + num('pq-envio'), fr = num('pq-franq'), tasa = num('pq-tasa') / 100, iva = num('pq-iva') / 100, tc = num('pq-tc'), cargos = num('pq-cargos');
      var supera = valor > fr, base = !supera ? 0 : $('#pq-base').value === 'tot' ? valor : valor - fr;
      var imp = base * tasa, ivaM = (base + imp) * iva, totUsd = valor + imp + ivaM;
      var fila = function (v) { return 'US$ ' + plata(v, 2) + (tc > 0 ? ' <small>$ ' + plata(v * tc, 2) + '</small>' : ''); };
      var html = tc > 0 ? '<div class="res-hero"><small>Total estimado en pesos</small><b>$ ' + plata(totUsd * tc + cargos, 2) + '</b><span>US$ ' + plata(totUsd, 2) + ' al tipo de cambio de $ ' + plata(tc, 2) + (cargos ? ', más cargos de la paquetería' : '') + '</span></div>'
        : '<div class="res-hero"><small>Total estimado en dólares</small><b>US$ ' + plata(totUsd, 2) + '</b><span>Ingresa el tipo de cambio para verlo en pesos.</span></div>';
      html += kv([['Valor del paquete (mercancía + envío)', fila(valor)], ['Base sobre la que se cobra', fila(base)], ['Tasa o impuesto', fila(imp)], ['IVA aparte', fila(ivaM)],
                  ['Cargos de la paquetería', '$ ' + plata(cargos, 2)], ['Impuestos sobre el valor', pct(valor ? (imp + ivaM) / valor : 0), 'big']]);
      if (!supera) html += '<p class="res-note">Tu paquete no supera la franquicia que ingresaste: no se calcula impuesto. Verifica que la franquicia aplique para el país de origen.</p>';
      $('#pq-out').innerHTML = html;
    }
    on(['pq-valor', 'pq-envio', 'pq-tc', 'pq-cargos', 'pq-franq', 'pq-tasa', 'pq-base', 'pq-iva'], calc); calc();
    fetch('https://open.er-api.com/v6/latest/USD').then(function (r) { return r.json(); }).then(function (j) {
      var v = j && j.rates && j.rates.MXN;
      if (!v) throw new Error('sin datos');
      var campo = $('#pq-tc');
      if (campo.value.trim() === '') campo.value = Math.round(v * 100) / 100;
      campo.placeholder = 'Pesos por dólar';
      $('#pq-tc-nota').textContent = 'Tipo de cambio de referencia: $ ' + plata(v, 2) + ' por dólar (ExchangeRate-API, fuente no oficial). Puedes cambiarlo.';
      calc();
    }).catch(function () {
      $('#pq-tc').placeholder = 'Ej.: el tipo de cambio de hoy';
      $('#pq-tc-nota').textContent = 'No se pudo cargar el tipo de cambio: ingresa el de hoy.';
    });
  })();

  /* ---------- 26. Aguinaldo ---------- */
  if ($('[data-tool="aguinaldo"]')) (function () {
    var pais = 'ar', diasTocado = false;
    function diasSem() { var a = Math.round(num('ag-anio')), bis = (a % 4 === 0 && a % 100 !== 0) || a % 400 === 0; return $('#ag-sem').value === '1' ? (bis ? 182 : 181) : 184; }
    $('#ag-dias').addEventListener('input', function () { diasTocado = true; });
    ['ag-sem', 'ag-anio'].forEach(function (id) { $('#' + id).addEventListener('change', function () { if (!diasTocado) $('#ag-dias').value = diasSem(); calc(); }); });
    paisSeg('aguinaldo', 'agp', function (v) { pais = v; calc(); });
    function calc() {
      var html;
      if (pais === 'ar') {
        var tot = diasSem(), dias = entre(num('ag-dias'), 0, tot), bruto = num('ag-sueldo') / 2 * dias / tot, ap = bruto * num('ag-ap') / 100;
        $('#ag-dias').max = tot;
        $('#ag-dias-nota').textContent = 'El semestre tiene ' + tot + ' días. Si lo trabajaste completo, dejá ' + tot + '.';
        html = '<div class="res-hero"><small>Aguinaldo neto estimado</small><b>' + pesos(bruto - ap, 2) + '</b><span>bruto: ' + pesos(bruto, 2) + '</span></div>' +
          kv([['Días del semestre', String(tot)], ['Días trabajados', plata(dias, 0)], ['Aguinaldo bruto', pesos(bruto, 2)], ['Aportes', '− ' + pesos(ap, 2), 'neg'], ['Aguinaldo neto', pesos(bruto - ap, 2), 'big']]);
      } else {
        var diario = num('ag-mx-sueldo') / 30, dAg = num('ag-mx-dias'), trab = entre(num('ag-mx-trab'), 0, 365), ag = diario * dAg * trab / 365;
        var ex = 30 * num('ag-mx-uma'), exento = Math.min(ag, ex), grav = Math.max(0, ag - ex);
        html = '<div class="res-hero"><small>Tu aguinaldo bruto</small><b>$ ' + plata(ag, 2) + '</b><span>exento de ISR: $ ' + plata(exento, 2) + '</span></div>' +
          kv([['Salario diario', '$ ' + plata(diario, 2)], ['Días de aguinaldo que te tocan', nf(2).format(dAg * trab / 365)], ['Aguinaldo bruto', '$ ' + plata(ag, 2)],
              ['Parte exenta (hasta 30 UMA)', '$ ' + plata(exento, 2)], ['Parte gravada', '$ ' + plata(grav, 2), 'big']]) +
          '<p class="res-note">' + (grav > 0 ? 'La parte gravada paga ISR según la tabla vigente; la retención la calcula tu empleador en la nómina.' : 'Todo tu aguinaldo queda dentro de la parte exenta de ISR.') + '</p>';
      }
      $('#ag-out').innerHTML = html;
    }
    on(['ag-sueldo', 'ag-dias', 'ag-ap', 'ag-mx-sueldo', 'ag-mx-dias', 'ag-mx-trab', 'ag-mx-uma'], calc); calc();
  })();

  /* ---------- 27. Sueldo neto ---------- */
  if ($('[data-tool="sueldo"]')) (function () {
    var pais = 'ar';
    paisSeg('sueldo', 'snp', function (v) { pais = v; calc(); });
    function calc() {
      var html;
      if (pais === 'ar') {
        var bruto = num('sn-bruto'), tope = num('sn-tope'), base = tope > 0 ? Math.min(bruto, tope) : bruto;
        var jub = base * num('sn-jub') / 100, os = base * num('sn-os') / 100, pami = base * num('sn-pami') / 100, sind = bruto * num('sn-sind') / 100, gan = num('sn-gan');
        var desc = jub + os + pami + sind + gan, neto = bruto - desc;
        html = '<div class="res-hero"><small>Sueldo neto (en mano)</small><b>' + pesos(neto, 2) + '</b><span>' + pct(bruto ? neto / bruto : 0) + ' del sueldo bruto</span></div>' +
          barras([['Neto', Math.max(neto, 0), 'c5', pesos(neto, 2)], ['Aportes', jub + os + pami, 'c2', pesos(jub + os + pami, 2)], ['Sindicato y retenciones', sind + gan, 'c3', pesos(sind + gan, 2)]]) +
          kv([['Jubilación', '− ' + pesos(jub, 2)], ['Obra social', '− ' + pesos(os, 2)], ['PAMI', '− ' + pesos(pami, 2)], ['Cuota sindical', '− ' + pesos(sind, 2)], ['Ganancias u otras retenciones', '− ' + pesos(gan, 2)],
              ['Total de descuentos', '− ' + pesos(desc, 2), 'neg']]) +
          (tope > 0 && bruto > tope ? '<p class="res-note">Los aportes se calcularon sobre el tope de ' + pesos(tope, 2) + '.</p>' : '');
      } else {
        var b = num('sn-mx-bruto'), li = num('sn-mx-li'), cf = num('sn-mx-cf'), pc = num('sn-mx-pc') / 100, sub = num('sn-mx-sub'), imss = b * num('sn-mx-imss') / 100;
        if (b < li) { $('#sn-out').innerHTML = '<p class="res-alert">Tu sueldo es menor que el límite inferior de la fila que ingresaste. Busca en la tabla del SAT la fila donde cae tu sueldo.</p>'; return; }
        var isr = cf + (b - li) * pc, netoMx = b - isr - imss + sub;
        html = '<div class="res-hero"><small>Sueldo neto mensual</small><b>$ ' + plata(netoMx, 2) + '</b><span>' + pct(b ? netoMx / b : 0) + ' del sueldo bruto</span></div>' +
          kv([['Sueldo bruto', '$ ' + plata(b, 2)], ['ISR', '− $ ' + plata(isr, 2), 'neg'], ['Cuotas IMSS', '− $ ' + plata(imss, 2), 'neg'], ['Subsidio para el empleo', '$ ' + plata(sub, 2)],
              ['Sueldo neto', '$ ' + plata(netoMx, 2), 'big'], ['Tasa efectiva de ISR', pct(b ? isr / b : 0)]]);
      }
      $('#sn-out').innerHTML = html;
    }
    on(['sn-bruto', 'sn-jub', 'sn-os', 'sn-pami', 'sn-tope', 'sn-sind', 'sn-gan', 'sn-mx-bruto', 'sn-mx-imss', 'sn-mx-li', 'sn-mx-cf', 'sn-mx-pc', 'sn-mx-sub'], calc); calc();
  })();

  /* ---------- 28. Vacaciones ---------- */
  if ($('[data-tool="vacaciones"]')) (function () {
    var pais = 'ar';
    paisSeg('vacaciones', 'vcp', function (v) { pais = v; calc(); });
    function diasAr(a) { return a < 5 ? 14 : a < 10 ? 21 : a < 20 ? 28 : 35; }
    function diasMx(a) { if (a < 1) return 12; if (a <= 5) return 12 + (a - 1) * 2; return 22 + Math.floor((a - 6) / 5) * 2; }
    function calc() {
      var html;
      if (pais === 'ar') {
        var mitad = $('#vc-mitad').value === 'si';
        $('#vc-trab-fld').hidden = mitad;
        var a = Math.max(0, Math.floor(num('vc-anios'))), s = num('vc-sueldo');
        var dias = mitad ? diasAr(a) : Math.floor(entre(num('vc-trab'), 0, 366) / 20);
        var pago = s / 25 * dias, plus = (s / 25 - s / 30) * dias, ap = pago * num('vc-ap') / 100;
        html = '<div class="res-hero"><small>Días de vacaciones</small><b>' + dias + ' días corridos</b><span>pago bruto: ' + pesos(pago, 2) + '</span></div>' +
          kv([['Antigüedad', a + (a === 1 ? ' año' : ' años')], ['Valor de cada día (sueldo ÷ 25)', pesos(s / 25, 2)], ['Pago de vacaciones bruto', pesos(pago, 2)],
              ['Plus vacacional (frente a sueldo ÷ 30)', pesos(plus, 2)], ['Aportes', '− ' + pesos(ap, 2), 'neg'], ['Pago de vacaciones neto', pesos(pago - ap, 2), 'big']]) +
          '<p class="res-note">' + (mitad ? 'Se cobran al comenzar las vacaciones. El período para tomarlas va del 1 de octubre al 30 de abril, salvo acuerdo.' : 'Como trabajaste menos de la mitad de los días hábiles del año, te corresponde 1 día cada 20 días trabajados.') + '</p>';
      } else {
        var an = Math.max(0, Math.floor(num('vc-mx-anios')));
        $('#vc-mx-meses-fld').hidden = an >= 1;
        var d = an >= 1 ? diasMx(an) : 12 * entre(num('vc-mx-meses'), 0, 11) / 12;
        var diario = num('vc-mx-sueldo') / 30, pago = diario * d, prima = pago * num('vc-mx-prima') / 100;
        var ex = 15 * num('vc-mx-uma'), exenta = Math.min(prima, ex), grav = Math.max(0, prima - ex);
        html = '<div class="res-hero"><small>Días de vacaciones</small><b>' + nf(an >= 1 ? 0 : 1).format(d) + ' días</b><span>vacaciones + prima: $ ' + plata(pago + prima, 2) + '</span></div>' +
          kv([['Años de servicio', an >= 1 ? String(an) : 'menos de 1 (proporcional)'], ['Salario diario', '$ ' + plata(diario, 2)], ['Pago por los días de vacaciones', '$ ' + plata(pago, 2)],
              ['Prima vacacional', '$ ' + plata(prima, 2)], ['Prima exenta de ISR (hasta 15 UMA)', '$ ' + plata(exenta, 2)], ['Prima gravada', '$ ' + plata(grav, 2)], ['Total bruto', '$ ' + plata(pago + prima, 2), 'big']]) +
          '<p class="res-note">' + (an >= 1 ? 'Al menos 12 días se disfrutan de forma continua; el resto puedes repartirlo como prefieras.' : 'Antes del primer año, si termina la relación laboral, se pagan las vacaciones en proporción al tiempo trabajado.') + '</p>';
      }
      $('#vc-out').innerHTML = html;
    }
    on(['vc-anios', 'vc-sueldo', 'vc-mitad', 'vc-trab', 'vc-ap', 'vc-mx-anios', 'vc-mx-meses', 'vc-mx-sueldo', 'vc-mx-prima', 'vc-mx-uma'], calc); calc();
  })();


  /* ---------- filtro de la portada ---------- */
  var fb = $$('.rc-filtros [data-grupo]');
  fb.forEach(function (b) {
    b.addEventListener('click', function () {
      var g = b.dataset.grupo;
      fb.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      $$('section.rc-grupo').forEach(function (s) { s.hidden = !!g && s.dataset.grupo !== g; });
    });
  });
})();
