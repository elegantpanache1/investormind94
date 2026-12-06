<?php
/* InvestorMind Wire story page, rendered on the server: crawlable headline, attribution, timestamps, canonical
   URL, Open Graph and NewsArticle structured data. Content is our own one-line headline plus a short attributed
   summary and a link to the original article (never the publisher's full text). */
require __DIR__ . '/inc/lib.php';

$id = isset($_GET['id']) && preg_match('/^[0-9a-f]{12}$/', $_GET['id']) ? $_GET['id'] : null;
$d = $id ? im_api('/api/feed.json?limit=1&id=' . $id) : null;
$item = $d && !empty($d['items'][0]) && ($d['items'][0]['id'] ?? '') === $id ? $d['items'][0] : null;

if (!$item || ($item['kind'] ?? '') !== 'news') {
    if ($id && $d === null) {                         // feed API unreachable: temporary, not "gone"
        header('Retry-After: 300');
        im_page(503, 'InvestorMind Wire — temporarily unavailable | InvestorMind94',
                '<meta name="robots" content="noindex">',
                '<main id="main"><section class="page-hd"><div class="wrap"><h1>Story temporarily unavailable</h1>' .
                '<p>Please try again in a few minutes, or read the <a href="/news">latest InvestorMind Wire</a>.</p></div></section></main>');
        exit;
    }
    im_page(404, 'Story not found | InvestorMind94', '<meta name="robots" content="noindex">',
            '<main id="main"><section class="page-hd"><div class="wrap"><h1>Story not found</h1>' .
            '<p>This story is no longer available. Read the <a href="/news">latest InvestorMind Wire</a>.</p></div></section></main>');
    exit;
}

/* one permanent URL per story: anything else 301s here, keeping campaign tags (utm_*) */
$canonical = im_article_url($item);
$path = parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH);
$keep = array_filter($_GET, function ($v, $k) { return preg_match('/^utm_(source|medium|campaign|content|term)$/', $k); }, ARRAY_FILTER_USE_BOTH);
parse_str((string)parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_QUERY), $orig_q);
if ($path !== parse_url($canonical, PHP_URL_PATH) || array_key_exists('id', $orig_q)) {
    // Keep test redirects inside staging; canonical metadata remains production-oriented.
    header('Location: ' . parse_url($canonical, PHP_URL_PATH) . ($keep ? '?' . http_build_query($keep) : ''), true, 301);
    exit;
}

$head = im_headline($item['text']);
$source = (string)($item['source'] ?? '');
$cat = (string)($item['category'] ?? '');
$pub = im_dubai_time($item['time']);
$iso = gmdate('c', (int)$item['time']);
$breaking = (bool)preg_match('/BREAKING/u', (string)$item['text']);
$summary = trim((string)($item['summary'] ?? ''));
if (mb_strlen($summary) > 300) {
    $cut = mb_strrpos(mb_substr($summary, 0, 300), ' ');
    $summary = rtrim(mb_substr($summary, 0, $cut !== false && $cut > 150 ? $cut : 300)) . '…';
}
$desc = $summary !== '' ? $summary : $head . ($source ? ' Source: ' . $source . '.' : '');
$own = !empty($item['images'][0]) ? IM_API . $item['images'][0] : null;     // our own branded image
$og_img = $own ?: IM_SITE . '/og-image-v3.jpg';

$ld = [
    '@context' => 'https://schema.org', '@type' => 'NewsArticle',
    'headline' => mb_substr($head, 0, 110), 'description' => mb_substr($desc, 0, 300),
    'datePublished' => $iso, 'dateModified' => $iso,
    'mainEntityOfPage' => ['@type' => 'WebPage', '@id' => $canonical],
    'image' => [$og_img],
    'author' => ['@type' => 'Organization', 'name' => 'InvestorMind94', 'url' => IM_SITE . '/about'],
    'publisher' => ['@type' => 'Organization', 'name' => 'InvestorMind94',
                    'logo' => ['@type' => 'ImageObject', 'url' => IM_SITE . '/apple-touch-icon.png']],
    'articleSection' => $cat ?: 'Markets',
];
if (!empty($item['link'])) $ld['isBasedOn'] = $item['link'];

$meta = '<meta name="description" content="' . im_esc(mb_substr($desc, 0, 160)) . '">' . "\n" .
    '<link rel="canonical" href="' . im_esc($canonical) . '">' . "\n" .
    '<meta name="robots" content="index, follow, max-image-preview:large">' . "\n" .
    '<meta property="og:site_name" content="InvestorMind94">' . "\n" .
    '<meta property="og:type" content="article">' . "\n" .
    '<meta property="og:title" content="' . im_esc($head) . '">' . "\n" .
    '<meta property="og:description" content="' . im_esc(mb_substr($desc, 0, 200)) . '">' . "\n" .
    '<meta property="og:url" content="' . im_esc($canonical) . '">' . "\n" .
    '<meta property="og:image" content="' . im_esc($og_img) . '">' . "\n" .
    '<meta property="article:published_time" content="' . $iso . '">' . "\n" .
    '<meta property="article:modified_time" content="' . $iso . '">' . "\n" .
    ($cat ? '<meta property="article:section" content="' . im_esc($cat) . '">' . "\n" : '') .
    '<meta name="twitter:card" content="summary_large_image">' . "\n" .
    '<meta name="twitter:site" content="@InvestorMind94">' . "\n" .
    '<meta name="twitter:title" content="' . im_esc($head) . '">' . "\n" .
    '<meta name="twitter:description" content="' . im_esc(mb_substr($desc, 0, 200)) . '">' . "\n" .
    '<meta name="twitter:image" content="' . im_esc($og_img) . '">' . "\n" .
    '<script type="application/ld+json">' . json_encode($ld, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG) . '</script>';

/* related stories: same category first, then the latest wire (internal links) */
$rel = [];
$more = im_api('/api/feed.json?limit=20&kind=news' . ($cat ? '&category=' . rawurlencode($cat) : ''));
foreach (($more['items'] ?? []) as $r) {
    if (($r['id'] ?? '') !== $id && count($rel) < 5) $rel[] = $r;
}
$rel_html = '';
foreach ($rel as $r) {
    $rel_html .= '<li><a href="' . im_esc(im_article_url($r)) . '">' . im_esc(im_headline($r['text'])) . '</a> <time datetime="' .
        gmdate('c', (int)$r['time']) . '">' . im_dubai_time($r['time'])->format('j M, H:i') . ' GST</time></li>';
}

$share = 'https://x.com/intent/post?text=' . rawurlencode($head . "\n\nvia @InvestorMind94") . '&url=' . rawurlencode($canonical);
$main = '<main id="main"><article class="sec story-page" itemscope itemtype="https://schema.org/NewsArticle"><div class="wrap"><div class="prose">' .
    '<div class="crumbs"><a href="/">Home</a> / <a href="/news">InvestorMind Wire</a>' . ($cat ? ' / ' . im_esc($cat) : '') . '</div>' .
    '<div class="wi-meta">' . ($breaking ? '<span class="wi-kind breaking">Breaking</span>' : '<span class="wi-kind">News</span>') .
    ($cat ? '<span>' . im_esc($cat) . '</span>' : '') . '<time itemprop="datePublished" datetime="' . $iso . '">' .
    $pub->format('j M Y, H:i') . ' GST</time></div>' .
    '<h1 itemprop="headline">' . im_esc($head) . '</h1>' .
    ($own ? '<figure class="story-img"><img src="' . im_esc($own) . '" alt="' . im_esc('Illustration for: ' . mb_substr($head, 0, 90)) .
            '" width="1200" height="675" fetchpriority="high"><figcaption>InvestorMind94 illustration</figcaption></figure>' : '') .
    ($summary !== '' ? '<blockquote class="wi-sum">' . im_esc($summary) . '<footer>Summary from ' . im_esc($source ?: 'the publisher') .
                       '</footer></blockquote>' : '') .
    '<p class="story-src">Source: <strong>' . im_esc($source ?: 'publisher') . '</strong>' .
    (!empty($item['link']) ? ' · <a href="' . im_esc($item['link']) . '" target="_blank" rel="noopener nofollow">Read the full article at ' .
                              im_esc($source ?: 'the source') . ' ↗</a>' : '') . '</p>' .
    '<p class="wi-act"><a href="' . im_esc($share) . '" target="_blank" rel="noopener">Share on 𝕏</a> · <a href="/news">More from InvestorMind Wire →</a></p>' .
    ($rel_html ? '<h2>Related stories</h2><ul class="story-rel">' . $rel_html . '</ul>' : '') .
    '<p class="note">InvestorMind94 reports market news in brief with attribution. Not financial advice — see our <a href="/disclaimer">disclaimer</a>.</p>' .
    '</div></div></article></main>';

header('Cache-Control: public, max-age=60');
header('Last-Modified: ' . gmdate('D, d M Y H:i:s', (int)$item['time']) . ' GMT');
im_page(200, mb_substr($head, 0, 90) . ' | InvestorMind94', $meta, $main);
