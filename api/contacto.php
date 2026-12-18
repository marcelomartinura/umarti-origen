<?php
/*
 * Umarti Origen: recibe los formularios del sitio y los manda por correo.
 *
 *   formulario=publicidad  -> "Anunciá en Umarti" (blog/publicidad)
 *   formulario=newsletter  -> suscripción a novedades (portada)
 *
 * Sin claves ni servicios externos: usa mail() del hosting.
 * Antispam: campo trampa "sitio_web" (oculto) y un límite de envíos por IP.
 * Responde JSON si el pedido viene del JS (fetch); si no, una página simple.
 */

const DESTINO   = 'origen@umartidigital.com';
const REMITENTE = 'no-responder@umartiorigen.com';
const LIMITE    = 5;     // envíos por IP...
const VENTANA   = 600;   // ...cada 10 minutos

$FORMULARIOS = [
    'publicidad' => [
        'asunto' => '[Origen] Nuevo anunciante',
        'campos' => [
            'nombre'     => ['Nombre', 120, true],
            'empresa'    => ['Empresa o marca', 160, true],
            'correo'     => ['Correo', 160, true],
            'tel'        => ['Teléfono o WhatsApp', 60, false],
            'categorias' => ['Notas en las que quiere aparecer', 300, false],
            'mensaje'    => ['Mensaje', 3000, false],
        ],
        'volver' => '../publicidad/',
        'ok'     => '¡Gracias! Recibimos tu consulta. Te vamos a escribir para contarte formatos y precios.',
    ],
    'newsletter' => [
        'asunto' => '[Origen] Nueva suscripción al newsletter',
        'campos' => [
            'correo' => ['Correo', 160, true],
            'origen' => ['Desde', 40, false],
        ],
        'volver' => '../',
        'ok'     => '¡Listo! Ya estás suscripto. Te vamos a escribir con las novedades.',
    ],
];

function es_ajax() {
    return (isset($_SERVER['HTTP_ACCEPT']) && strpos($_SERVER['HTTP_ACCEPT'], 'application/json') !== false)
        || (isset($_SERVER['HTTP_X_REQUESTED_WITH']) && strtolower($_SERVER['HTTP_X_REQUESTED_WITH']) === 'fetch');
}

function responder($codigo, $ok, $mensaje, $volver = '../') {
    http_response_code($codigo);
    header('Cache-Control: no-store');
    header('X-Content-Type-Options: nosniff');
    if (es_ajax()) {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['ok' => $ok, 'mensaje' => $mensaje], JSON_UNESCAPED_UNICODE);
    } else {
        header('Content-Type: text/html; charset=utf-8');
        $m = htmlspecialchars($mensaje, ENT_QUOTES, 'UTF-8');
        $v = htmlspecialchars($volver, ENT_QUOTES, 'UTF-8');
        echo "<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
           . "<meta name=\"robots\" content=\"noindex\"><title>Umarti Origen</title>"
           . "<style>body{font-family:system-ui,sans-serif;max-width:560px;margin:15vh auto;padding:0 20px;color:#2b2420;line-height:1.5}a{color:#a8502a}</style></head>"
           . "<body><h1>Umarti Origen</h1><p>$m</p><p><a href=\"$v\">Volver al sitio</a></p></body></html>";
    }
    exit;
}

/* Quita caracteres de control (incluidos saltos de línea, salvo en textos largos) */
function limpiar($valor, $max, $multilinea) {
    if (!is_string($valor)) return '';
    $valor = trim($valor);
    if (function_exists('mb_substr')) $valor = mb_substr($valor, 0, $max, 'UTF-8');
    else $valor = substr($valor, 0, $max);
    $patron = $multilinea ? '/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u' : '/[\x00-\x1F\x7F]/u';
    $valor = preg_replace($patron, ' ', $valor);
    return $valor === null ? '' : $valor;
}

/* Límite simple por IP (archivo en la carpeta temporal del hosting) */
function excede_limite() {
    $ip = isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : 'x';
    $archivo = rtrim(sys_get_temp_dir(), '/') . '/umarti-form-' . hash('sha256', $ip . __DIR__) . '.json';
    $ahora = time();
    $marcas = [];
    if (is_readable($archivo)) {
        $marcas = json_decode((string) @file_get_contents($archivo), true);
        if (!is_array($marcas)) $marcas = [];
    }
    $marcas = array_values(array_filter($marcas, function ($t) use ($ahora) { return is_int($t) && $t > $ahora - VENTANA; }));
    if (count($marcas) >= LIMITE) return true;
    $marcas[] = $ahora;
    @file_put_contents($archivo, json_encode($marcas), LOCK_EX);
    return false;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    responder(405, false, 'Este formulario solo acepta envíos.');
}

$tipo = isset($_POST['formulario']) && is_string($_POST['formulario']) ? $_POST['formulario'] : '';
if (!isset($FORMULARIOS[$tipo])) {
    responder(400, false, 'Formulario desconocido.');
}
$def = $FORMULARIOS[$tipo];

// Trampa para robots: si el campo oculto viene completo, fingimos éxito y no mandamos nada.
if (!empty($_POST['sitio_web'])) {
    responder(200, true, $def['ok'], $def['volver']);
}

$datos = [];
foreach ($def['campos'] as $clave => list($etiqueta, $max, $requerido)) {
    $valor = limpiar($_POST[$clave] ?? '', $max, $clave === 'mensaje');
    if ($requerido && $valor === '') {
        responder(422, false, 'Falta completar: ' . $etiqueta . '.', $def['volver']);
    }
    $datos[$clave] = $valor;
}

$correo = filter_var($datos['correo'], FILTER_VALIDATE_EMAIL);
if ($correo === false || preg_match('/[\r\n,;<>"]/', $datos['correo'])) {
    responder(422, false, 'Revisá el correo: parece que no es válido.', $def['volver']);
}

if (excede_limite()) {
    responder(429, false, 'Recibimos varios envíos seguidos. Probá de nuevo en unos minutos.', $def['volver']);
}

$cuerpo = '';
foreach ($def['campos'] as $clave => list($etiqueta)) {
    if ($datos[$clave] !== '') $cuerpo .= $etiqueta . ': ' . $datos[$clave] . "\n";
}
$cuerpo .= "\nFecha: " . date('d/m/Y H:i') . "\nPágina: " . limpiar($_SERVER['HTTP_REFERER'] ?? '', 300, false) . "\n"
         . "\n--\nEnviado desde el formulario de umartiorigen.com. Respondé este correo para contestarle a la persona.\n";

$asunto = '=?UTF-8?B?' . base64_encode($def['asunto']) . '?=';
$cabeceras = implode("\r\n", [
    'From: Umarti Origen <' . REMITENTE . '>',
    'Reply-To: ' . $correo,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
    'X-Mailer: Umarti Origen',
]);

$enviado = @mail(DESTINO, $asunto, $cuerpo, $cabeceras, '-f' . REMITENTE);
if (!$enviado) {
    responder(500, false, 'No se pudo enviar. Probá de nuevo en un rato.', $def['volver']);
}
responder(200, true, $def['ok'], $def['volver']);
