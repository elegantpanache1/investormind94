<?php
/* XML sitemap, always current: every public page (lastmod = the file's own change time) plus the article pages of
   the last 30 days. Served at /sitemap.xml. */
require __DIR__ . '/inc/lib.php';

$pages = ['index' => ['', 'hourly', '1.0'], 'news' => ['news', 'always', '0.9'], 'markets' => ['markets', 'hourly', '0.8'],
          'crypto' => ['crypto', 'hourly', '0.8'], 'stocks' => ['stocks', 'hourly', '0.8'], 'psx' => ['psx', 'hourly', '0.8'],
          'uae' => ['uae', 'hourly', '0.8'], 'gold' => ['gold', 'hourly', '0.8'], 'forex' => ['forex', 'hourly', '0.7'],
          'macro' => ['macro', 'daily', '0.8'], 'intelligence' => ['intelligence', 'daily', '0.8'], 'debt-clock' => ['debt-clock', 'daily', '0.8'],
          'debt' => ['debt', 'daily', '0.7'], 'liquidity' => ['liquidity', 'weekly', '0.7'], 'central-banks' => ['central-banks', 'weekly', '0.6'],
          'sources' => ['sources', 'monthly', '0.4'], 'editorial' => ['editorial', 'monthly', '0.3'], 'heatmaps' => ['heatmaps', 'daily', '0.7'], 'screener' => ['screener', 'weekly', '0.6'],
          'calendar' => ['calendar', 'daily', '0.7'], 'analysis' => ['analysis', 'weekly', '0.6'], 'tools' => ['tools', 'weekly', '0.7'],
          'about' => ['about', 'monthly', '0.4'], 'contact' => ['contact', 'monthly', '0.3'], 'disclaimer' => ['disclaimer', 'yearly', '0.2'],
          'privacy' => ['privacy', 'yearly', '0.2'], 'terms' => ['terms', 'yearly', '0.2'], 'data-deletion' => ['data-deletion', 'yearly', '0.1']];

header('Content-Type: application/xml; charset=utf-8');
header('Cache-Control: public, max-age=600');
echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n" . '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' . "\n";
foreach ($pages as $file => [$path, $freq, $prio]) {
    $f = __DIR__ . '/' . $file . '.html';
    if (!is_file($f)) continue;
    echo '<url><loc>' . IM_SITE . '/' . $path . '</loc><lastmod>' . gmdate('Y-m-d', filemtime($f)) . '</lastmod><changefreq>' . $freq .
         '</changefreq><priority>' . $prio . '</priority></url>' . "\n";
}
$before = null;
$since = time() - 30 * 86400;
for ($page = 0; $page < 20; $page++) {
    $d = im_api('/api/feed.json?limit=100&kind=news' . ($before ? '&before=' . $before : ''));
    $batch = $d['items'] ?? [];
    if (!$batch) break;
    foreach ($batch as $it) {
        if ((int)$it['time'] < $since) break 2;
        echo '<url><loc>' . im_esc(im_article_url($it)) . '</loc><lastmod>' . gmdate('c', (int)$it['time']) . '</lastmod></url>' . "\n";
    }
    $before = end($batch)['time'];
}
echo '</urlset>' . "\n";
