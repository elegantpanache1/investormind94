<?php
/* InvestorMind94 server-side helpers (Package 1). No secrets: reads the public feed API only. */

const IM_SITE = 'https://investormind94.com';
const IM_API = 'https://investormind94-bot-production.up.railway.app';
const IM_FRESH = 60;          // seconds a cached API answer is used without asking again
const IM_STALE = 86400;       // if the API is down, serve a copy up to a day old rather than an error

function im_esc($s) { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }

/* GET a JSON endpoint of the feed API, with a small file cache (shared by all visitors). */
function im_api($path) {
    $dir = sys_get_temp_dir() . '/im94-cache';
    if (!is_dir($dir)) @mkdir($dir, 0700, true);
    $file = $dir . '/' . sha1($path) . '.json';
    $age = is_file($file) ? time() - filemtime($file) : PHP_INT_MAX;
    if ($age < IM_FRESH) {
        $d = json_decode((string)@file_get_contents($file), true);
        if (is_array($d)) return $d;
    }
    $url = (getenv('IM_API') ?: IM_API) . $path;
    $body = false;
    if (function_exists('curl_init')) {
        $c = curl_init($url);
        curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 5, CURLOPT_CONNECTTIMEOUT => 3,
                               CURLOPT_USERAGENT => 'InvestorMind94-site/1.0']);
        $body = curl_exec($c);
        if (curl_getinfo($c, CURLINFO_HTTP_CODE) !== 200) $body = false;
        curl_close($c);
    } else {
        $ctx = stream_context_create(['http' => ['timeout' => 5, 'header' => "User-Agent: InvestorMind94-site/1.0\r\n"]]);
        $body = @file_get_contents($url, false, $ctx);
    }
    $d = $body !== false ? json_decode($body, true) : null;
    if (is_array($d)) {
        @file_put_contents($file . '.tmp', $body);
        @rename($file . '.tmp', $file);
        return $d;
    }
    if ($age < IM_STALE) {                        // API unreachable: a recent copy is better than an error
        $d = json_decode((string)@file_get_contents($file), true);
        if (is_array($d)) return $d;
    }
    return null;
}

/* Headline text without labels, the "via" line or trailing full stop. */
function im_headline($text) {
    $t = preg_replace('/\n+via [^\n]+$/u', '', (string)$text);
    $t = preg_replace('/^\s*(🚨\s*)?(BREAKING|JUST IN|UPDATE):\s*/u', '', $t);
    return trim(preg_replace('/\s+/u', ' ', $t));
}

/* URL slug from the headline. Must match IM.slug() in assets/site.js (a mismatch only costs one 301). */
function im_slug($text) {
    $t = strtolower(im_headline($text));
    $t = preg_replace('/[^a-z0-9]+/', '-', $t);
    $t = trim($t, '-');
    if (strlen($t) > 70) {
        $t = substr($t, 0, 70);
        $cut = strrpos($t, '-');
        if ($cut !== false && $cut > 30) $t = substr($t, 0, $cut);
    }
    return $t === '' ? 'story' : $t;
}

function im_article_url($item) { return IM_SITE . '/news/' . im_slug($item['text'] ?? '') . '-' . $item['id']; }

/* The site's own page shell (header, navigation, footer, analytics, cookie consent) from news.html, so every
   server-rendered page looks and behaves exactly like the rest of the site. */
function im_shell() {
    static $shell = null;
    if ($shell !== null) return $shell;
    $html = (string)@file_get_contents(__DIR__ . '/../news.html');
    $head_end = strpos($html, '</head>');
    $main_start = strpos($html, '<main');
    $main_end = strpos($html, '</main>');
    $foot_end = strpos($html, '</footer>');
    $head = substr($html, 0, $head_end);
    // keep only the shared, page-independent head parts: charset, viewport, fonts, styles, icons, analytics
    $keep = [];
    if (preg_match_all('#<meta charset[^>]*>|<meta name="viewport"[^>]*>|<link rel="(?:preconnect|stylesheet|icon|apple-touch-icon)"[^>]*>|<script src="assets/analytics\.js[^"]*" defer></script>|<meta name="theme-color"[^>]*>#', $head, $m)) $keep = $m[0];
    $body_open = strpos($html, '<body');
    return $shell = [
        'head' => implode("\n", $keep),
        'header' => substr($html, $body_open, $main_start - $body_open),
        'footer' => substr($html, $main_end + strlen('</main>'), $foot_end + strlen('</footer>') - $main_end - strlen('</main>')),
        'scripts' => preg_match('#<script src="assets/site\.js[^"]*"></script>#', $html, $s) ? $s[0] : '',
    ];
}

function im_page($status, $title, $meta_html, $main_html) {
    http_response_code($status);
    header('Content-Type: text/html; charset=utf-8');
    $s = im_shell();
    echo "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<base href=\"/\">\n" . $s['head'] . "\n<title>" . im_esc($title) .
         "</title>\n" . $meta_html . "\n</head>\n" . $s['header'] . $main_html . $s['footer'] . "\n" . $s['scripts'] . "\n</body>\n</html>\n";
}

function im_dubai_time($ts) {
    $d = new DateTime('@' . (int)$ts);
    $d->setTimezone(new DateTimeZone('Asia/Dubai'));
    return $d;
}
