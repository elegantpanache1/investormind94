"""Builds the static InvestorMind94 site from shared partials. Run: python3 build.py"""
from datetime import date
from pathlib import Path
import html as _h
import json

import os, shutil
ROOT = Path(__file__).parent
STAGING = os.environ.get('STAGING') == '1'
OUT = Path('/home/claude/staging') if STAGING else ROOT
SITE = 'https://investormind94.com/'
VER = '7'
GA = ('<script async src="https://www.googletagmanager.com/gtag/js?id=G-N8VBQT1L74"></script>'
      "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
      "gtag('js',new Date());gtag('config','G-N8VBQT1L74');</script>")

NAV = [
    ('Markets', [('Global overview', 'markets.html', ''), ('Cryptocurrency', 'crypto.html', ''),
                 ('US stocks', 'stocks.html', ''), ('Pakistan PSX', 'psx.html', 'KSE-100'),
                 ('UAE markets', 'uae.html', 'DFM · ADX'), ('Gold & commodities', 'gold.html', ''),
                 ('Forex', 'forex.html', '')]),
    ('News', [('InvestorMind Wire', 'news.html', 'Live'), ('Crypto news', 'news.html#crypto', ''),
              ('Markets & stocks', 'news.html#markets', ''), ('Economy & Fed', 'news.html#economy', ''),
              ('Geopolitics', 'news.html#geopolitics', '')]),
    ('Research', [('Macro intelligence', 'macro.html', ''), ('Federal Reserve odds', 'macro.html#fed', ''),
                  ('Prediction markets', 'macro.html#odds', ''), ('Market analysis', 'analysis.html', '')]),
    ('Tools', [('Heatmaps', 'heatmaps.html', ''), ('Asset screener', 'screener.html', ''),
               ('Financial calculators', 'tools.html', '')]),
]

if os.environ.get('INTEL_PAGES') == '1':      # Phase A 7-item menu: staging only until approved
    NAV = [
        ('Markets', [('Overview & FX', 'markets.html', ''), ('Cryptocurrency', 'crypto.html', ''), ('US stocks', 'stocks.html', ''),
                     ('Pakistan PSX', 'psx.html', 'KSE-100'), ('UAE markets', 'uae.html', 'DFM · ADX'), ('Gold & commodities', 'gold.html', '')]),
        ('Intelligence', [('Intelligence dashboard', 'intelligence.html', ''), ('US debt clock', 'debt-clock.html', 'Live'),
                          ('US debt & fiscal', 'debt.html', ''), ('Fed liquidity & yields', 'liquidity.html', ''),
                          ('Central bank liquidity', 'central-banks.html', 'New'),
                          ('Macro dashboard', 'macro.html', ''), ('Heatmaps & sectors', 'heatmaps.html', '')]),
        ('News', [('InvestorMind Wire', 'news.html', 'Live'), ('Crypto news', 'news.html#crypto', ''),
                  ('Markets & stocks', 'news.html#markets', ''), ('Economy & Fed', 'news.html#economy', ''),
                  ('Geopolitics', 'news.html#geopolitics', '')]),
        ('Analysis', 'analysis.html'),
        ('Calendar', 'calendar.html'),
        ('Tools', [('Financial calculators', 'tools.html', '')]),
        ('About', [('About InvestorMind94', 'about.html', ''), ('Data sources', 'sources.html', ''),
                   ('Editorial standards', 'editorial.html', ''), ('Contact', 'contact.html', '')]),
    ]

TG_URL = 'https://t.me/investormind_94'
TG_ICON = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
           '<path d="M21.9 4.3 18.7 19.4c-.2 1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.4-5 9.1-8.2c.4-.4-.1-.6-.6-.2L6.2 13 1.4 11.5c-1-.3-1-1 .2-1.5L20.5 2.8c.9-.3 1.6.2 1.4 1.5z"/></svg>')
SEARCH_ICON = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
               'aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>')


STAGE_HEAD = '<meta name="robots" content="noindex,nofollow">'
STAGE_BAR = ('<div style="background:#7a1c1c;color:#fff;font:600 12px/1.4 system-ui,sans-serif;text-align:center;padding:6px 12px">'
             'STAGING PREVIEW — not the live website. Hidden from search engines; Google Analytics is off here.</div>')


def header():
    items = []
    seven = any(isinstance(links, str) for _, links in NAV)      # Phase A menu carries its own Calendar link
    for name, links in NAV:
        if isinstance(links, str):
            items.append(f'<li><a href="{links}">{name}</a></li>')
            continue
        dd = ''.join(f'<a href="{h}">{t}{f"<small>{s}</small>" if s else ""}</a>' for t, h, s in links)
        items.append(f'<li><button type="button" aria-expanded="false" aria-haspopup="true">{name}<span class="chev"></span></button>'
                     f'<div class="dd">{dd}</div></li>')
    if not seven:
        items.append('<li><a href="calendar.html">Calendar</a></li>')
    mob = ''.join((f'<a class="mnav-l" href="{links}">{name}</a>' if isinstance(links, str) else
                   '<details><summary>' + name + '</summary>' + ''.join(f'<a href="{h}">{t}</a>' for t, h, _ in links) + '</details>')
                  for name, links in NAV)
    if seven:
        mob_cal = ''
    else:
        mob_cal = '<details><summary>Calendar</summary><a href="calendar.html">Economic calendar</a></details>'
    return f'''<a class="sr-only" href="#main">Skip to content</a>
<div class="status" role="status" aria-label="Market hours"><div class="wrap"><span id="status-items"></span><span class="st-clock mono" id="status-clock"></span></div></div>
<header class="nav">
<div class="wrap nav-row">
<a class="logo" href="index.html" aria-label="InvestorMind94 home"><span class="im">Investor</span><span class="m">Mind</span><sup>94</sup></a>
<nav aria-label="Main"><ul class="menu">{''.join(items)}</ul></nav>
<div class="nav-cta"><button class="icon-btn" type="button" data-open-search aria-label="Search markets (press /)">{SEARCH_ICON}</button>
<a class="icon-btn" href="{TG_URL}" target="_blank" rel="noopener" aria-label="Join our Telegram channel" title="Telegram @investormind_94">{TG_ICON}</a>
<a class="btn btn-gold" href="https://x.com/InvestorMind94" target="_blank" rel="noopener">Follow on 𝕏</a></div>
<div class="mob-tools"><button class="icon-btn" type="button" data-open-search aria-label="Search markets">{SEARCH_ICON}</button>
<button class="burger" id="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav"><span></span><span></span><span></span></button></div>
</div>
<div class="ticker" aria-label="Live prices"><div class="ticker-track" id="ticker-track"><span class="tk">Loading live prices…</span></div></div>
<div class="mnav" id="mnav">{mob}{mob_cal}
<a class="mnav-x" href="https://x.com/InvestorMind94" target="_blank" rel="noopener">Follow @InvestorMind94 on 𝕏 ↗</a>
<a class="mnav-x" href="{TG_URL}" target="_blank" rel="noopener">Join @investormind_94 on Telegram ↗</a></div>
</header>
<div class="search" id="search" role="dialog" aria-modal="true" aria-label="Search"><div class="search-box">
<input id="search-in" type="search" placeholder="Search markets, coins, stocks, pages…" autocomplete="off" aria-label="Search">
<div class="search-res" id="search-res"></div><div class="search-hint">Press Esc to close · / to open</div></div></div>'''


def footer():
    return '''<footer class="foot"><div class="wrap">
<div class="foot-grid">
<div class="foot-brand"><a class="logo" href="index.html"><span class="im">Investor</span><span class="m">Mind</span><sup>94</sup></a>
<p class="foot-tag">Macro, crypto, gold, PSX and UAE market intelligence. Based in Dubai, UAE.</p></div>
<div><h4>Markets</h4><ul><li><a href="markets.html">Global overview</a></li><li><a href="crypto.html">Crypto</a></li><li><a href="stocks.html">US stocks</a></li><li><a href="psx.html">Pakistan PSX</a></li><li><a href="uae.html">UAE markets</a></li><li><a href="gold.html">Gold &amp; commodities</a></li><li><a href="forex.html">Forex</a></li></ul></div>
<div><h4>News &amp; research</h4><ul><li><a href="news.html">InvestorMind Wire</a></li><li><a href="macro.html">Macro intelligence</a></li><li><a href="analysis.html">Market analysis</a></li><li><a href="calendar.html">Economic calendar</a></li><li><a href="heatmaps.html">Heatmaps</a></li><li><a href="screener.html">Asset screener</a></li><li><a href="tools.html">Calculators</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="about.html">About</a></li><li><a href="contact.html">Contact</a></li><li><a href="https://x.com/InvestorMind94" target="_blank" rel="noopener">X / Twitter</a></li><li><a href="https://t.me/investormind_94" target="_blank" rel="noopener">Telegram</a></li></ul></div>
<div><h4>Legal</h4><ul><li><a href="disclaimer.html">Financial disclaimer</a></li><li><a href="privacy.html">Privacy policy</a></li><li><a href="terms.html">Terms of use</a></li></ul></div>
</div>
<div class="foot-bot"><span>© <span id="year">2026</span> InvestorMind94</span>
<p>Not financial advice — see our <a href="disclaimer.html" style="color:inherit">disclaimer</a>. Crypto prices from Binance (USDT) and CoinGecko; other prices from Yahoo Finance and may be delayed. Charts by TradingView.</p></div>
</div></footer>'''


def footer_for_build():
    """Phase A footer links (staging only): same layout, updated destinations."""
    f = footer()
    if os.environ.get('INTEL_PAGES') != '1':
        return f
    f = f.replace('<li><a href="forex.html">Forex</a></li>', '<li><a href="markets.html#fx">Overview &amp; FX</a></li>')
    f = f.replace('<li><a href="macro.html">Macro intelligence</a></li>',
                  '<li><a href="intelligence.html">Intelligence dashboard</a></li><li><a href="debt-clock.html">US debt clock</a></li><li><a href="macro.html">Macro dashboard</a></li>')
    f = f.replace('<li><a href="screener.html">Asset screener</a></li>', '')
    f = f.replace('<li><a href="contact.html">Contact</a></li>',
                  '<li><a href="contact.html">Contact</a></li><li><a href="sources.html">Data sources</a></li><li><a href="editorial.html">Editorial standards</a></li>')
    return f


def page(title, description, path, body, extra_head='', extra_scripts='', crumbs=None, jsonld=None):
    canonical = SITE + ('' if path == 'index.html' else path)
    ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ''
    t, d = _h.escape(title), _h.escape(description)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
{STAGE_HEAD if STAGING else GA}
<meta name="description" content="{d}">
<link rel="canonical" href="{canonical}">
<meta property="og:site_name" content="InvestorMind94">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}og-image-v3.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@InvestorMind94">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{SITE}og-image-v3.jpg">
<meta name="theme-color" content="#080604">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,700&family=Space+Grotesk:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap">
<link rel="preconnect" href="https://investormind94-bot-production.up.railway.app">
<link rel="stylesheet" href="assets/site.css?v={VER}">
{ld}
{extra_head}
</head>
<body>
{STAGE_BAR if STAGING else ''}{header()}
<main id="main">
{body}
</main>
{footer_for_build()}
<script src="assets/site.js?v={VER}"></script>
{extra_scripts}
</body>
</html>
'''


def page_hd(eyebrow, title_html, sub, crumb):
    return (f'<section class="page-hd"><div class="wrap"><div class="crumbs"><a href="index.html">Home</a> / {crumb}</div>'
            f'<div class="eyebrow">{eyebrow}</div><h1>{title_html}</h1><p>{sub}</p></div></section>')


def tv(script, config, height, fallback, extra_style=''):
    """Lazy TradingView widget block."""
    cfg = _h.escape(json.dumps(config), quote=True)
    return (f'<div class="tv tv-lazy" style="height:{height}px{extra_style}" '
            f'data-src="https://s3.tradingview.com/external-embedding/embed-widget-{script}.js" '
            f'data-config="{cfg}" data-fallback="{fallback}"></div>')


def build_all():
    import pages, pages_intel
    out = []
    all_pages = pages.ALL
    if pages_intel.ENABLED:                     # Phase A pages replace same-named pages (staging only)
        new = {p['path']: p for p in pages_intel.ALL}
        all_pages = [pages_intel.patch_home(p) if p['path'] == 'index.html' else new.pop(p['path'], p) for p in pages.ALL] + list(new.values())
    OUT.mkdir(exist_ok=True)
    for p in all_pages:
        (OUT / p['path']).write_text(page(p['title'], p['description'], p['path'], p['body'],
                                           p.get('head', ''), p.get('scripts', ''), jsonld=p.get('jsonld')),
                                      encoding='utf-8')
        out.append(p['path'])
    today = date.today().isoformat()
    urls = ''.join(f'<url><loc>{SITE}{"" if p == "index.html" else p}</loc><lastmod>{today}</lastmod>'
                   f'<changefreq>{"hourly" if p in ("index.html", "news.html") else "weekly"}</changefreq></url>' for p in out)
    if STAGING:
        OUT.mkdir(exist_ok=True)
        shutil.copytree(ROOT / 'assets', OUT / 'assets', dirs_exist_ok=True)
        print('staging build:', len(out), 'pages in', OUT)
        return
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    print('built', len(out), 'pages + sitemap.xml + robots.txt')


if __name__ == '__main__':
    build_all()
