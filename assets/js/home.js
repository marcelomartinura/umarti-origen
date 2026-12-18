/* Portada: suscripción a novedades por correo.
   Guarda el correo en Supabase (función "suscribir") y avisa por correo a Umarti Origen (api/contacto.php). */
(function () {
  'use strict';
  var f = document.getElementById('h-sus'); if (!f || !window.fetch || !window.FormData) return;
  var msg = document.querySelector('.h-sus-msg');
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var correo = f.correo.value.trim();
    if (!f.checkValidity() || !correo) { msg.textContent = 'Escribí un correo válido.'; msg.className = 'h-sus-msg err'; return; }
    var b = f.querySelector('button'); b.disabled = true; msg.textContent = 'Enviando…'; msg.className = 'h-sus-msg';
    var supa = fetch(f.dataset.url + '/rest/v1/rpc/suscribir', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', apikey: f.dataset.key, Authorization: 'Bearer ' + f.dataset.key },
      body: JSON.stringify({ p_correo: correo, p_origen: 'portada' })
    }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    var aviso = fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); }).catch(function () { return { ok: false }; });
    Promise.all([supa, aviso]).then(function (res) {
      var s = res[0], a = res[1] || {};
      if (s === true || a.ok) { f.reset(); msg.textContent = '¡Listo! Ya estás suscripto. Te vamos a escribir con las novedades.'; msg.className = 'h-sus-msg ok'; }
      else if (s === false || a.mensaje) { msg.textContent = a.mensaje || 'Revisá el correo: parece que no es válido.'; msg.className = 'h-sus-msg err'; }
      else { msg.textContent = 'No se pudo enviar. Probá de nuevo en un rato.'; msg.className = 'h-sus-msg err'; }
    }).then(function () { b.disabled = false; });
  });
})();
