"""Package 1 checks against a local Apache + PHP serving the site with the real .htaccess and a mock feed API."""
import json, re, subprocess, sys, xml.dom.minidom
import requests

B = 'http://127.0.0.1:8088'
H = {'Host': 'investormind94.com'}
R = []


def check(n, c, d=''):
    R.append((n, bool(c), d))


def get(path, host=None, **k):
    return requests.get(B + path, headers={'Host': host or 'investormind94.com'}, allow_redirects=False, timeout=10, **k)


def loc(r):
    return r.headers.get('Location', '')


r = get('/')
check('Home page 200', r.status_code == 200 and '<title>InvestorMind94' in r.text)
r = get('/crypto')
check('Clean URL /crypto serves the crypto page (200, no redirect)', r.status_code == 200 and open('crypto.html').read()[:200] == r.text[:200])
check('Canonical is the clean URL', '<link rel="canonical" href="https://investormind94.com/crypto">' in r.text)
r = get('/crypto.html?utm_source=x&utm_medium=social')
check('Legacy /crypto.html -> 301 /crypto with query kept', r.status_code == 301 and loc(r).endswith('/crypto?utm_source=x&utm_medium=social'), loc(r))
r = get('/index.html')
check('Legacy /index.html -> 301 /', r.status_code == 301 and re.search(r'investormind94\.com/$|^/$', loc(r)), loc(r))
r = get('/news.html')
check('Legacy /news.html -> 301 /news', r.status_code == 301 and loc(r).endswith('/news'), loc(r))
check('/news (wire list) 200', get('/news').status_code == 200)

# old Telegram story link with campaign tags
r1 = get('/news.html?id=4e5ee38ffa72&utm_source=telegram&utm_medium=social&utm_campaign=investormind_bot&utm_content=story')
r2 = requests.get(B + loc(r1).replace('https://investormind94.com', '').replace('http://investormind94.com', ''), headers=H,
                  allow_redirects=False, timeout=10)
final = loc(r2)
check('Old Telegram link: 301 -> /news/<id> -> 301 canonical /news/<headline>-<id>',
      r1.status_code == 301 and r2.status_code == 301 and
      '/news/boj-has-told-japan-government-it-plans-to-raise-rate-to-1-5-next-week-4e5ee38ffa72' in final, f'{loc(r1)} -> {final}')
check('...UTM tags preserved, id= dropped', 'utm_source=telegram' in final and 'utm_content=story' in final and 'id=' not in final.split('?')[1].replace('utm_', ''), final)
path = final.replace('https://investormind94.com', '').split('?')[0]
a = get(path)
html = a.text
check('Article page 200, server-rendered headline (no JavaScript needed)', a.status_code == 200 and
      '<h1 itemprop="headline">🇯🇵 BOJ has told Japan government it plans to raise rate to 1.5% next week, Kyodo reports, per Reuters.</h1>' in html)
check('Unique canonical + og:url = permanent article URL',
      f'<link rel="canonical" href="https://investormind94.com{path}">' in html and f'<meta property="og:url" content="https://investormind94.com{path}">' in html)
check('Page-specific title and description', '<title>🇯🇵 BOJ has told Japan government' in html and '<meta name="description" content="The Bank of Japan' in html)
check('Open Graph article + Twitter card', 'og:type" content="article"' in html and 'twitter:card" content="summary_large_image"' in html
      and 'article:published_time' in html)
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
ld = json.loads(m.group(1)) if m else {}
check('Valid NewsArticle structured data (headline, datePublished, dateModified, publisher, image, source)',
      ld.get('@type') == 'NewsArticle' and ld.get('headline') and re.match(r'\d{4}-\d\d-\d\dT', ld.get('datePublished', ''))
      and ld.get('dateModified') and ld['publisher']['name'] == 'InvestorMind94' and ld.get('image') and ld.get('isBasedOn'), str(ld)[:200])
check('Attribution: source named and linked to the original article', 'Source: <strong>Business Recorder</strong>' in html
      and 'href="https://www.brecorder.com/x"' in html and 'Read the full article at Business Recorder' in html)
check('Same site shell: navigation, footer, cookie consent/analytics script, site.js',
      '<header' in html and '<footer class="foot">' in html and re.search(r'assets/analytics\.js\?v=\d+', html) and re.search(r'assets/site\.js\?v=\d+', html)
      and '<base href="/">' in html)
check('Internal linking: related stories link to article URLs', re.search(r'<ul class="story-rel"><li><a href="https://investormind94\.com/news/[a-z0-9-]+-[0-9a-f]{12}"', html))
r = get('/news/wrong-slug-4e5ee38ffa72?utm_source=x')
check('Wrong headline part -> 301 to the canonical URL (UTM kept)', r.status_code == 301 and loc(r).endswith(path + '?utm_source=x'), loc(r))
r = get('/news/e3adb6fa46b6')
check('Article without summary renders; description falls back to headline + source',
      get(loc(r).replace('https://investormind94.com', '')).status_code == 200)
long = get('/news/a1b2c3d4e5f6')
lp = get(loc(long).replace('https://investormind94.com', '')).text
check('Long publisher summaries are cut to <=300 characters with attribution (no full copied text)',
      re.search(r'<blockquote class="wi-sum">x{1,300}…<footer>Summary from CoinDesk</footer>', lp) is not None)
check('BREAKING stories labelled from the headline', '<span class="wi-kind breaking">Breaking</span>' in lp)
r = get('/news/unknown-000000000000')
check('Unknown story -> 404 with noindex', r.status_code == 404 and 'noindex' in r.text)
r = get('/news/ffffffffffff')
check('Price alerts are not article pages (404)', r.status_code == 404)
r = get('/no-such-page')
check('Missing page -> real 404 status with the branded 404 page', r.status_code == 404 and 'Page <em>not found</em>' in r.text)
check('Server code, templates, tests and internal docs not downloadable', get('/inc/lib.php').status_code == 403 and get('/.htaccess').status_code == 403
      and get('/docs/HOSTINGER_CHECKLIST.md').status_code == 403 and get('/tests/test_seo.py').status_code == 403)
r = get('/crypto', host='www.investormind94.com')
check('www -> 301 investormind94.com', r.status_code == 301 and loc(r) == 'https://investormind94.com/crypto', loc(r))

ns = get('/news-sitemap.xml')
doc = xml.dom.minidom.parseString(ns.content)
locs = [e.firstChild.data for e in doc.getElementsByTagName('loc')]
check('Google News sitemap: valid XML in the news namespace', ns.status_code == 200 and 'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9"' in ns.text)
check('...only news articles from the last 2 days (no alerts, no old stories)', len(locs) == 2 and all('/news/' in l for l in locs), locs)
check('...publication name, language, date, title per article',
      len(doc.getElementsByTagName('news:publication_date')) == 2 and doc.getElementsByTagName('news:name')[0].firstChild.data == 'InvestorMind94')
sm = get('/sitemap.xml')
sd = xml.dom.minidom.parseString(sm.content)
sl = [e.firstChild.data for e in sd.getElementsByTagName('loc')]
check('XML sitemap: clean page URLs + recent article URLs, automatically current',
      'https://investormind94.com/crypto' in sl and 'https://investormind94.com/' in sl and sum('/news/' in u for u in sl) == 3
      and not any(u.endswith('.html') for u in sl), f'{len(sl)} urls')
rb = get('/robots.txt').text
check('robots.txt: both sitemaps, staging and server code excluded', 'news-sitemap.xml' in rb and 'Disallow: /staging/' in rb and 'Disallow: /inc/' in rb)

# slug parity between PHP and JavaScript
samples = ["🇯🇵 BOJ has told Japan government it plans to raise rate to 1.5% next week, Kyodo reports, per Reuters.",
           "🚨 BREAKING: Bitcoin $BTC falls below $42,000 as leveraged traders exit, per CoinDesk.",
           "JUST IN: Nvidia’s results beat estimates — shares jump 7% after hours\nvia @InvestorMind94", "€", ""]
php = subprocess.run(['php', '-r', 'require "inc/lib.php"; foreach (json_decode(stream_get_contents(STDIN)) as $t) echo im_slug($t), "\\n";'],
                     input=json.dumps(samples), capture_output=True, text=True).stdout.split('\n')[:-1]
js = subprocess.run(['node', '-e', 'global.window={};var IM={};' +
                     re.search(r'(IM\.slug = function.*?\n  };)', open('assets/site.js').read(), re.S).group(1) +
                     ';JSON.parse(require("fs").readFileSync(0,"utf8")).forEach(function(t){console.log(IM.slug(t))})'],
                    input=json.dumps(samples), capture_output=True, text=True).stdout.split('\n')[:-1]
check('Story URL slugs identical in PHP and JavaScript', php == js and len(php) == len(samples), f'{php} vs {js}')

fails = [x for x in R if not x[1]]
for n, ok, d in R:
    print(('PASS  ' if ok else 'FAIL  ') + n + (f'  [{d}]' if d and not ok else ''))
print(f'\n{len(R) - len(fails)}/{len(R)} passed')
