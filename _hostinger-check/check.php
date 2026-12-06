<?php
// Staging-only diagnostics. Fixed public URLs; no credentials, environment dumps or response bodies.
if (strtolower($_SERVER['HTTP_HOST'] ?? '') !== 'staging.investormind94.com') {
    http_response_code(404);
    exit;
}
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow, noarchive');
$extensions = [];
foreach (['curl','openssl','json','mbstring','dom','xml','simplexml'] as $name) {
    $extensions[$name] = extension_loaded($name);
}
function im94_probe($url, $expectedKey = null) {
    if (!function_exists('curl_init')) return ['ok'=>false,'reason'=>'curl unavailable'];
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER=>true, CURLOPT_CONNECTTIMEOUT=>3, CURLOPT_TIMEOUT=>6,
        CURLOPT_FOLLOWLOCATION=>false, CURLOPT_SSL_VERIFYPEER=>true, CURLOPT_SSL_VERIFYHOST=>2,
        CURLOPT_USERAGENT=>'InvestorMind94-staging-check/1.0', CURLOPT_HTTPHEADER=>['Accept: application/json']
    ]);
    $body = curl_exec($ch);
    $status = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $error = curl_errno($ch);
    curl_close($ch);
    $data = is_string($body) ? json_decode($body, true) : null;
    $ok = !$error && $status === 200 && is_array($data) &&
        ($expectedKey === null || array_key_exists($expectedKey, $data));
    return ['ok'=>$ok,'http_status'=>$status,'curl_errno'=>$error,'json'=>is_array($data)];
}
$result = [
    'php_8_or_newer'=>PHP_VERSION_ID >= 80000,
    'extensions'=>$extensions,
    'rewritten_route'=>parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH) === '/_hostinger-check/result',
    'utm_preserved'=>($_GET['utm_source'] ?? null) === 'compatibility',
    'bot_api'=>im94_probe('https://investormind94-bot-production.up.railway.app/api/feed.json?limit=1','items'),
    'intel_api'=>im94_probe('https://investormind94-intel-production.up.railway.app/v1/health')
];
$result['pass'] = $result['php_8_or_newer'] && !in_array(false,$extensions,true) &&
    $result['rewritten_route'] && $result['utm_preserved'] && $result['bot_api']['ok'] && $result['intel_api']['ok'];
echo json_encode($result, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
