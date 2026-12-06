<?php
/* Google News sitemap: articles from the last 2 days (Google's rule), newest first, at most 1,000. */
require __DIR__ . '/inc/lib.php';

$items = [];
$before = null;
$since = time() - 2 * 86400;
for ($page = 0; $page < 10 && count($items) < 1000; $page++) {
    $d = im_api('/api/feed.json?limit=100&kind=news' . ($before ? '&before=' . $before : ''));
    $batch = $d['items'] ?? [];
    if (!$batch) break;
    foreach ($batch as $it) {
        if ((int)$it['time'] < $since) break 2;
        $items[] = $it;
    }
    $before = end($batch)['time'];
}

header('Content-Type: application/xml; charset=utf-8');
header('Cache-Control: public, max-age=300');
echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n";
echo '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">' . "\n";
foreach ($items as $it) {
    echo '<url><loc>' . im_esc(im_article_url($it)) . '</loc><news:news><news:publication><news:name>InvestorMind94</news:name>' .
         '<news:language>en</news:language></news:publication><news:publication_date>' . gmdate('c', (int)$it['time']) .
         '</news:publication_date><news:title>' . im_esc(im_headline($it['text'])) . '</news:title></news:news></url>' . "\n";
}
echo '</urlset>' . "\n";
