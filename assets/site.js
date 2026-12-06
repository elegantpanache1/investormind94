/* InvestorMind94 — shared behaviour and renderers (all pages) */
(function () {
  'use strict';
  var IM = window.IM = window.IM || {};
  IM.API = 'https://investormind94-bot-production.up.railway.app';

  /* ── helpers ── */
  IM.esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  IM.ago = function (t) {
    var s = Math.max(0, Date.now() / 1000 - t);
    if (s < 60) return 'now';
    if (s < 3600) return Math.floor(s / 60) + 'm ago';
    if (s < 86400) return Math.floor(s / 3600) + 'h ago';
    return Math.floor(s / 86400) + 'd ago';
  };
  IM.gst = function (t) {
    if (!t) return '—';
    var d = new Date(t * 1000), now = new Date();
    var opt = { timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit' };
    if (now - d > 20 * 3600 * 1000) { opt.day = 'numeric'; opt.month = 'short'; }
    return d.toLocaleString('en-GB', opt) + ' GST';
  };
  IM.fmt = function (v, dec) {
    if (v == null || isNaN(v)) return '—';
    return Number(v).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  };
  IM.big = function (v) {
    if (v == null || isNaN(v)) return '—';
    var a = Math.abs(v);
    if (a >= 1e12) return '$' + (v / 1e12).toFixed(2) + 'T';
    if (a >= 1e9) return '$' + (v / 1e9).toFixed(1) + 'B';
    if (a >= 1e6) return '$' + (v / 1e6).toFixed(1) + 'M';
    return '$' + IM.fmt(v, 0);
  };
  IM.pct = function (v) {
    if (v == null || isNaN(v)) return '<span class="muted">N/A</span>';
    return '<span class="' + (v >= 0 ? 'up' : 'dn') + '">' + (v >= 0 ? '▲ +' : '▼ ') + Number(v).toFixed(2) + '%</span>';
  };
  IM.change = function (m) {
    if (m.change_bps != null) return '<span class="' + (m.change_bps >= 0 ? 'up' : 'dn') + '">' + (m.change_bps >= 0 ? '▲ +' : '▼ ') + m.change_bps.toFixed(1) + ' bps</span>';
    return IM.pct(m.change_pct);
  };
  IM.price = function (m) {
    var v = IM.fmt(m.price, m.decimals);
    return m.unit === '%' ? v + '%' : (m.unit || '') + v;
  };
  IM.getJSON = function (path) {
    return fetch(IM.API + path, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    });
  };
  IM.spark = function (vals, up) {
    if (!vals || vals.length < 2) return '<div class="spark"></div>';
    var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals), rng = (max - min) || 1;
    var pts = vals.map(function (v, i) {
      return (i / (vals.length - 1) * 100).toFixed(2) + ',' + (28 - (v - min) / rng * 26 - 1).toFixed(2);
    }).join(' ');
    return '<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true">' +
      '<polyline points="' + pts + '" fill="none" stroke="' + (up ? 'var(--up)' : 'var(--dn)') + '" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>';
  };
  /* coin / company logo with a letter fallback if the image fails */
  IM.icon = function (url, sym) {
    var fb = '<span class="coin-fb" aria-hidden="true">' + IM.esc(String(sym || '?').charAt(0)) + '</span>';
    if (!url) return fb;
    return '<img class="coin-ic" loading="lazy" alt="" src="' + IM.esc(url) + '" onerror="this.outerHTML=\'' + fb.replace(/'/g, "\\'").replace(/"/g, '&quot;') + '\'">';
  };

  /* ── shared market data (one request per page) ── */
  IM.LINKS = { btc: '/crypto', eth: '/crypto', gold: '/gold', silver: '/gold', oil: '/gold', brent: '/gold',
    sp500: '/stocks', nasdaq: '/stocks', dow: '/stocks', vix: '/stocks', kse100: '/psx',
    us10y: '/macro', us30y: '/macro', dxy: '/forex', eurusd: '/forex', gbpusd: '/forex',
    usdjpy: '/forex', usdpkr: '/forex', usdaed: '/forex', usdinr: '/forex' };
  var mkPromise = null;
  IM.markets = function (fresh) {
    if (!mkPromise || fresh) mkPromise = IM.getJSON('/api/markets.json');
    return mkPromise;
  };
  IM.card = function (m) {
    var up = (m.change_bps != null ? m.change_bps : (m.change_pct || 0)) >= 0, src = (m.source || '').split(' (')[0];
    var st = m.status === '24/7' ? '<span class="mk-st always"><i></i>24/7</span>'
      : '<span class="mk-st ' + (m.status === 'open' ? 'open' : '') + '"><i></i>' + (m.status === 'open' ? 'Open' : 'Closed') + '</span>';
    return '<a class="mk" href="' + (IM.LINKS[m.key] || '/markets') + '" title="' + IM.esc(m.source) + '">' +
      '<div class="mk-top"><span class="mk-name">' + IM.esc(m.name) + '</span><span class="mk-grp">' + IM.esc(m.group) + '</span></div>' +
      '<div class="mk-px">' + IM.price(m) + '</div><div class="mk-chg">' + IM.change(m) + '</div>' + IM.spark(m.spark, up) +
      '<div class="mk-meta">' + st + '<span><span class="mk-src">' + IM.esc(src) + ' · </span>' + IM.gst(m.time) + '</span></div></a>';
  };
  IM.NAMES = { btc: 'Bitcoin', eth: 'Ethereum', gold: 'Gold', silver: 'Silver', oil: 'Crude oil', brent: 'Brent', sp500: 'S&P 500',
    nasdaq: 'Nasdaq', dow: 'Dow Jones', vix: 'VIX', kse100: 'KSE-100', us10y: 'US 10Y', us30y: 'US 30Y', dxy: 'US Dollar',
    eurusd: 'EUR/USD', gbpusd: 'GBP/USD', usdjpy: 'USD/JPY', usdpkr: 'USD/PKR', usdaed: 'USD/AED', usdinr: 'USD/INR' };
  IM.skeleton = function (names) {
    return names.map(function (n) {
      return '<div class="mk"><div class="mk-top"><span class="mk-name">' + IM.esc(n) + '</span></div><div class="mk-px muted">—</div>' +
        '<div class="mk-chg">&nbsp;</div><div class="spark"></div><div class="mk-meta"><span>Loading…</span></div></div>';
    }).join('');
  };
  /* Fill a .mkts grid with the given asset keys; updEl shows the refresh time */
  IM.fillMarkets = function (el, keys, updEl) {
    if (!el) return;
    // reserve the grid's final size straight away (placeholder cards), so nothing below jumps when prices arrive
    if (!el.children.length) el.innerHTML = IM.skeleton(keys.map(function (k) { return IM.NAMES[k] || k.toUpperCase(); }));
    function run(fresh) {
      IM.markets(fresh).then(function (d) {
        var by = {}; (d.items || []).forEach(function (m) { by[m.key] = m; });
        var html = keys.filter(function (k) { return by[k]; }).map(function (k) { return IM.card(by[k]); }).join('');
        if (html) el.innerHTML = html;
        if (updEl) updEl.textContent = 'Updated ' + IM.gst(d.updated) + ' · refreshes every minute';
      }).catch(function () { if (updEl) updEl.textContent = 'Live prices are reconnecting…'; });
    }
    run(false);
    setInterval(function () { run(true); }, 60000);
  };

  /* ── permanent story URL: /news/<headline>-<id>. IM.slug must match im_slug() in inc/lib.php ── */
  IM.slug = function (text) {
    var t = String(text || '').replace(/\n+via [^\n]+$/, '').replace(/^\s*(🚨\s*)?(BREAKING|JUST IN|UPDATE):\s*/, '')
      .replace(/\s+/g, ' ').trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
    if (t.length > 70) { t = t.slice(0, 70); var cut = t.lastIndexOf('-'); if (cut > 30) t = t.slice(0, cut); }
    return t || 'story';
  };
  IM.storyPath = function (i) { return '/news/' + IM.slug(i.text) + '-' + i.id; };

  /* ── wire item renderer (home + news page) ── */
  IM.wireItem = function (i) {
    var raw = String(i.text || '');
    var clean = raw.replace(/\n+via [^\n]+$/, '').trim();
    var text = IM.esc(clean).replace(/\$([A-Z]{1,5}(?:\.[A-Z])?)\b/g, function (m, s) {
      return '<a class="tag" href="https://x.com/search?q=%24' + s + '" target="_blank" rel="noopener">$' + s + '</a>';
    }).replace(/([\uD83C][\uDDE6-\uDDFF])([\uD83C][\uDDE6-\uDDFF])/g, function (m, a, b) {
      /* flag emoji → small flag picture (Windows shows flag emoji as two letters) */
      var cc = String.fromCharCode(a.charCodeAt(1) - 0xDDE6 + 97, b.charCodeAt(1) - 0xDDE6 + 97);
      return '<img class="flag" src="https://flagcdn.com/w40/' + cc + '.png" alt="' + cc.toUpperCase() + '" width="20" height="15">';
    });
    var kind = /BREAKING/.test(raw) ? '<span class="wi-kind breaking">Breaking</span>'
      : '<span class="wi-kind">' + ({ news: 'News', alert: 'Price alert', odds: 'Odds', report: 'Report' }[i.kind] || i.kind) + '</span>';
    var cat = i.category ? '<span>' + IM.esc(i.category) + '</span>' : '';
    var imgs = (i.images || []).slice(0, 2);
    var pub = i.source_image && /^https:\/\//.test(i.source_image) && i.link && (IM.storyView || !imgs.length);
    if (pub) imgs = [];
    var media = pub ? '<a class="wi-pub" href="' + IM.esc(i.link) + '" target="_blank" rel="noopener nofollow">' +
      '<img loading="lazy" decoding="async" width="1200" height="675" referrerpolicy="no-referrer" src="' + IM.esc(i.source_image) + '" alt="Photo for: ' + IM.esc(clean.slice(0, 90)) +
      '" onerror="this.parentNode.remove()"><span>Image: ' + IM.esc(i.source || 'publisher') + '</span></a>' : imgs.length ? '<div class="wi-imgs' + (imgs.length === 1 ? ' one' : '') + '">' + imgs.map(function (u) {
      return '<img loading="lazy" decoding="async" width="1200" height="675" src="' + IM.API + u + '" alt="Image for: ' + IM.esc(clean.slice(0, 90)) + '">';
    }).join('') + '</div>' : '';
    var story = i.kind === 'news' && i.id ? IM.storyPath(i) : null;
    var page = 'https://investormind94.com' + (story || '/news');
    var share = 'https://x.com/intent/post?text=' + encodeURIComponent(clean.replace(/^🚨 BREAKING: |^JUST IN: /, '') + '\n\nvia @InvestorMind94') +
      '&url=' + encodeURIComponent(page);
    var acts = (i.kind === 'news' && i.id && !IM.storyView ? '<a href="' + story + '">Open story →</a>' : '') +
      (i.link ? '<a href="' + IM.esc(i.link) + '" target="_blank" rel="noopener nofollow">Read the full article at ' + IM.esc(i.source || 'the source') + ' ↗</a>' : '') +
      '<a href="' + share + '" target="_blank" rel="noopener">Share on 𝕏</a>';
    var sum = i.summary ? '<p class="wi-sum">' + IM.esc(i.summary) + '</p>' : '';
    if (i.source && i.kind === 'news') cat += '<span>Source: ' + IM.esc(i.source) + '</span>';
    var when = new Date(i.time * 1000);
    return '<li class="wi"><div class="wi-meta">' + kind + cat + '<time datetime="' + when.toISOString() + '" title="' +
      when.toLocaleString('en-GB', { timeZone: 'Asia/Dubai' }) + ' GST">' + IM.ago(i.time) + '</time></div>' +
      '<div class="wi-text">' + text + '</div>' + sum + media + '<div class="wi-act">' + acts + '</div></li>';
  };

  /* ── market hours (status strip) ── */
  function local(tz) {
    var p = new Intl.DateTimeFormat('en-US', { timeZone: tz, weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false })
      .formatToParts(new Date()).reduce(function (o, x) { o[x.type] = x.value; return o; }, {});
    return { day: p.weekday, mins: (parseInt(p.hour, 10) % 24) * 60 + parseInt(p.minute, 10) };
  }
  IM.isOpen = function (tz, from, to) {
    var l = local(tz);
    if (l.day === 'Sat' || l.day === 'Sun') return false;
    return l.mins >= from && l.mins < to;
  };
  /* minutes until the session opens (or closes, if open now); weekends skipped; holidays not included */
  var WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  IM.nextChange = function (x) {
    var l = local(x.tz), wd = WD.indexOf(l.day);
    if (IM.isOpen(x.tz, x.from, x.to)) return { open: true, mins: x.to - l.mins };
    for (var d = 0; d < 8; d++) {
      var day = (wd + d) % 7, m = d * 1440 + x.from - l.mins;
      if (day !== 0 && day !== 6 && m > 0) return { open: false, mins: m };
    }
    return { open: false, mins: 0 };
  };
  IM.dur = function (mins) {
    var d = Math.floor(mins / 1440), h = Math.floor(mins % 1440 / 60), m = Math.round(mins % 60);
    return d ? d + 'd ' + h + 'h' : (h ? h + 'h ' + m + 'm' : m + 'm');
  };
  /* FOMC decision days (Federal Reserve calendar); statement at 2:00 pm New York */
  IM.FOMC = ['2026-12-09', '2027-01-27', '2027-03-17', '2027-04-28', '2027-06-09', '2027-07-28', '2027-09-15', '2027-11-17', '2028-01-26'];
  /* Oct 26–27 2027 is a strategy-only meeting with no rate decision (Fed release, 12 Nov 2026) */
  IM.fomcLabel = function (f) {
    var dt = IM.fomcTime(f.date);
    return dt.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'Asia/Dubai' }) + ', ' +
      dt.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Dubai' }) + ' GST';
  };
  IM.vixLevel = function (v) { return v < 15 ? 'Calm' : v < 20 ? 'Normal' : v < 30 ? 'Elevated' : 'High stress'; };
  /* Fed + sentiment tiles, shared by the home page and Macro */
  IM.sentiment = function (el) {
    if (!el) return;
    Promise.all([IM.getJSON('/api/macro.json').catch(function () { return {}; }), IM.markets().catch(function () { return {}; })]).then(function (r) {
      var d = r[0] || {}, by = {}, h = '', nf = IM.nextFomc(), fo = d.fed_odds;
      ((r[1] || {}).items || []).forEach(function (m) { by[m.key] = m; });
      if (nf) {
        var top = fo && fo.outcomes && fo.outcomes.length && fo.meeting === nf.date ? fo.outcomes.slice().sort(function (a, b) { return b.probability - a.probability; })[0] : null;
        h += '<a class="stat stat-link" href="/macro#fed"><div class="stat-l">Next Fed decision</div><div class="stat-v">' + IM.dur(nf.ms / 60000) + '</div>' +
          '<div class="stat-s">' + IM.fomcLabel(nf) + (top ? ' · ' + IM.esc(top.label) + ' ' + top.probability.toFixed(0) + '%' : '') + '</div></a>';
      }
      var f = d.fear_greed;
      if (f) h += '<a class="stat stat-link" href="/crypto#sentiment-sec"><div class="stat-l">Crypto Fear &amp; Greed</div><div class="stat-v">' + f.value + ' <span class="muted" style="font-size:15px">' + IM.esc(f.label) + '</span></div>' +
        '<div class="gauge"><i style="left:' + f.value + '%"></i></div><div class="stat-s">alternative.me · daily</div></a>';
      var v = by.vix;
      if (v) h += '<a class="stat stat-link" href="/stocks"><div class="stat-l">VIX volatility</div><div class="stat-v">' + IM.fmt(v.price, 2) + ' <span class="muted" style="font-size:15px">' + IM.vixLevel(v.price) + '</span></div>' +
        '<div class="stat-s">' + IM.pct(v.change_pct) + ' · Yahoo, delayed</div></a>';
      var g = d.crypto_global;
      if (g) h += '<a class="stat stat-link" href="/crypto"><div class="stat-l">Bitcoin dominance</div><div class="stat-v">' + g.btc_dominance.toFixed(1) + '%</div>' +
        '<div class="stat-s">' + (g.eth_dominance != null ? 'ETH ' + g.eth_dominance.toFixed(1) + '% · ' : '') + IM.esc(g.source || 'CoinGecko') + '</div></a>';
      el.innerHTML = h || '<p class="muted">Sentiment data is reconnecting…</p>';
    });
  };
  IM.fomcTime = function (d) {          /* the statement time, 2:00 pm New York, as a Date (handles daylight saving) */
    for (var h = 18; h <= 19; h++) {
      var t = new Date(d + 'T' + h + ':00:00Z');
      if (t.toLocaleString('en-US', { timeZone: 'America/New_York', hour: 'numeric', hour12: false }) === '14') return t;
    }
    return new Date(d + 'T19:00:00Z');
  };
  IM.nextFomc = function () {
    var now = Date.now();
    for (var i = 0; i < IM.FOMC.length; i++) {
      var t = IM.fomcTime(IM.FOMC[i]).getTime();
      if (t > now - 3600e3) return { date: IM.FOMC[i], at: t, ms: Math.max(0, t - now) };
    }
    return null;
  };
  IM.EXCHANGES = [
    { label: 'US stocks', tz: 'America/New_York', from: 570, to: 960, city: 'New York' },
    { label: 'PSX', tz: 'Asia/Karachi', from: 570, to: 930, city: 'Karachi' },
    { label: 'UAE (DFM/ADX)', tz: 'Asia/Dubai', from: 600, to: 900, city: 'Dubai' },
    { label: 'London', tz: 'Europe/London', from: 480, to: 990, city: 'London' },
    { label: 'Tokyo', tz: 'Asia/Tokyo', from: 540, to: 930, city: 'Tokyo' }
  ];
  function renderStatus() {
    var box = document.getElementById('status-items');
    if (box) box.innerHTML = IM.EXCHANGES.slice(0, 4).map(function (m) {
      var o = IM.isOpen(m.tz, m.from, m.to);
      return '<span class="st-item"><span class="st-dot' + (o ? ' open' : '') + '"></span>' + m.label + ' ' + (o ? 'open' : 'closed') + '</span>';
    }).join('') + '<span class="st-item"><span class="st-dot always"></span>Crypto 24/7</span>';
    var clock = document.getElementById('status-clock');
    if (clock) clock.textContent = 'Dubai ' + new Date().toLocaleTimeString('en-GB', { timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit' });
  }
  renderStatus();
  setInterval(renderStatus, 30000);

  /* ── live ticker under the navigation ── */
  var TICK = ['btc', 'eth', 'gold', 'silver', 'sp500', 'nasdaq', 'kse100', 'us10y', 'oil', 'dxy', 'eurusd', 'usdpkr'];
  function renderTicker() {
    var tr = document.getElementById('ticker-track');
    if (!tr) return;
    IM.markets(true).then(function (d) {
      var by = {}; (d.items || []).forEach(function (m) { by[m.key] = m; });
      var html = TICK.filter(function (k) { return by[k]; }).map(function (k) {
        var m = by[k];
        return '<a class="tk" href="' + (IM.LINKS[k] || '/markets') + '">' + IM.esc(m.name) + ' <b>' + IM.price(m) + '</b> ' + IM.change(m) + '</a>';
      }).join('');
      if (html) tr.innerHTML = html + html;      /* doubled for a seamless loop */
    }).catch(function () { tr.innerHTML = '<span class="tk">Live prices reconnecting…</span>'; });
  }
  renderTicker();
  setInterval(renderTicker, 60000);

  /* ── navigation ── */
  document.querySelectorAll('.menu > li > button').forEach(function (b) {
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      var li = b.parentElement, was = li.classList.contains('open');
      document.querySelectorAll('.menu > li.open').forEach(function (x) { x.classList.remove('open'); x.querySelector('button').setAttribute('aria-expanded', 'false'); });
      if (!was) { li.classList.add('open'); b.setAttribute('aria-expanded', 'true'); }
    });
  });
  document.addEventListener('click', function () {
    document.querySelectorAll('.menu > li.open').forEach(function (x) { x.classList.remove('open'); });
  });
  var burger = document.getElementById('burger'), mnav = document.getElementById('mnav');
  if (burger && mnav) burger.addEventListener('click', function () {
    var o = mnav.classList.toggle('open');
    burger.setAttribute('aria-expanded', o ? 'true' : 'false');
  });
  var here = '/' + (location.pathname.split('/').filter(Boolean)[0] || '').replace(/\.html$/, '').replace(/^index$/, '');
  document.querySelectorAll('.menu a, .dd a').forEach(function (a) {
    if (a.getAttribute('href') === here) a.classList.add('active');
  });

  /* ── search: markets, coins and pages ── */
  var INDEX = [
    ['Bitcoin BTC', '/crypto', 'Crypto'], ['Ethereum ETH', '/crypto', 'Crypto'], ['Top 10 crypto rankings', '/crypto', 'Crypto'],
    ['Crypto Fear & Greed index', '/crypto#sentiment', 'Crypto'], ['Bitcoin dominance', '/crypto#sentiment', 'Crypto'],
    ['Gold XAU', '/gold', 'Commodities'], ['Silver XAG', '/gold', 'Commodities'], ['Crude oil WTI Brent', '/gold', 'Commodities'],
    ['S&P 500 SPX', '/stocks', 'US stocks'], ['Nasdaq', '/stocks', 'US stocks'], ['Dow Jones', '/stocks', 'US stocks'], ['VIX volatility', '/stocks', 'US stocks'],
    ['Nvidia NVDA', '/stocks#megacaps', 'US stocks'], ['Apple AAPL', '/stocks#megacaps', 'US stocks'], ['Microsoft MSFT', '/stocks#megacaps', 'US stocks'],
    ['Tesla TSLA', '/stocks#megacaps', 'US stocks'], ['Amazon AMZN', '/stocks#megacaps', 'US stocks'],
    ['KSE-100 PSX Pakistan', '/psx', 'Pakistan'], ['OGDC MEBL FFC LUCK PPL HBL', '/psx#bluechips', 'Pakistan'], ['USD/PKR rupee', '/forex', 'Forex'],
    ['DFM Dubai Financial Market', '/uae', 'UAE'], ['ADX Abu Dhabi', '/uae', 'UAE'], ['Emaar ADNOC Aldar FAB IHC', '/uae#stocks', 'UAE'],
    ['EUR/USD GBP/USD USD/JPY', '/forex', 'Forex'], ['US Dollar DXY', '/forex', 'Forex'], ['USD/AED dirham', '/forex', 'Forex'],
    ['US 10Y Treasury yield', '/macro', 'Macro'], ['Fed rate odds FOMC', '/macro#fed', 'Macro'], ['Polymarket prediction markets', '/macro#odds', 'Macro'],
    ['InvestorMind Wire news', '/news', 'News'], ['Economic calendar', '/calendar', 'Calendar'], ['Heatmaps', '/heatmaps', 'Tools'],
    ['Asset screener', '/screener', 'Tools'], ['Financial calculators tools', '/tools', 'Tools'], ['Global market overview', '/markets', 'Markets'],
    ['Market analysis', '/analysis', 'Research'], ['About InvestorMind94', '/about', 'Info'], ['Contact', '/contact', 'Info']
  ];
  var sBox = document.getElementById('search'), sIn = document.getElementById('search-in'), sRes = document.getElementById('search-res');
  function openSearch() { if (!sBox) return; sBox.classList.add('open'); sIn.value = ''; renderSearch(''); setTimeout(function () { sIn.focus(); }, 30); }
  function closeSearch() { if (sBox) sBox.classList.remove('open'); }
  function renderSearch(q) {
    q = q.toLowerCase().trim();
    var hits = INDEX.filter(function (r) { return !q || r[0].toLowerCase().indexOf(q) >= 0 || r[2].toLowerCase().indexOf(q) >= 0; }).slice(0, 10);
    var tv = q.length >= 2 ? '<a href="https://www.tradingview.com/symbols/' + encodeURIComponent(q.toUpperCase()) + '/" target="_blank" rel="noopener">Look up “' + IM.esc(q.toUpperCase()) + '” on TradingView ↗<small>External</small></a>' : '';
    sRes.innerHTML = hits.map(function (r) { return '<a href="' + r[1] + '">' + IM.esc(r[0]) + '<small>' + r[2] + '</small></a>'; }).join('') + tv ||
      '<div class="search-hint">No matches.</div>';
  }
  document.querySelectorAll('[data-open-search]').forEach(function (b) { b.addEventListener('click', openSearch); });
  if (sBox) {
    sBox.addEventListener('click', function (e) { if (e.target === sBox) closeSearch(); });
    sIn.addEventListener('input', function () { renderSearch(sIn.value); });
    sIn.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeSearch();
      if (e.key === 'Enter') { var a = sRes.querySelector('a'); if (a) a.click(); }
    });
  }
  document.addEventListener('keydown', function (e) {
    if ((e.key === '/' || (e.key === 'k' && (e.metaKey || e.ctrlKey))) && document.activeElement.tagName !== 'INPUT') { e.preventDefault(); openSearch(); }
  });

  /* ── lazy TradingView widgets with a fallback if they fail to load ──
     <div class="tv tv-lazy" style="height:500px" data-src="…embed-widget-x.js" data-config='{…}' data-fallback="https://…"> */
  function loadTV(el) {
    if (el.dataset.loaded) return;
    el.dataset.loaded = '1';
    var inner = document.createElement('div');
    inner.className = 'tradingview-widget-container__widget';
    inner.style.height = '100%';
    el.classList.add('tradingview-widget-container');
    el.appendChild(inner);
    var s = document.createElement('script');
    s.src = el.dataset.src;
    s.async = true;
    s.text = el.dataset.config || '{}';
    s.onerror = function () { fallback(el); };
    el.appendChild(s);
    setTimeout(function () { if (!el.querySelector('iframe')) fallback(el); }, 12000);
  }
  function fallback(el) {
    if (el.dataset.failed) return;
    el.dataset.failed = '1';
    var link = el.dataset.fallback || 'https://www.tradingview.com/';
    el.innerHTML = '<div class="tv-fallback">This chart could not load right now. <a href="' + link + '" target="_blank" rel="noopener">Open it on TradingView ↗</a></div>';
    // keep the reserved height: the page below must not jump when a chart cannot load (e.g. blocked)
  }
  var lazy = document.querySelectorAll('.tv-lazy');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (en) { if (en.isIntersecting) { loadTV(en.target); io.unobserve(en.target); } });
    }, { rootMargin: '300px' });
    lazy.forEach(function (el) { io.observe(el); });
  } else {
    lazy.forEach(loadTV);
  }

  /* ── tabs helper: <div class="tabs" data-tabs="group"> buttons with data-show="id" ── */
  document.querySelectorAll('[data-tabs]').forEach(function (g) {
    g.querySelectorAll('button[data-show]').forEach(function (b) {
      b.addEventListener('click', function () {
        g.querySelectorAll('button').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-selected', 'false'); });
        b.classList.add('on'); b.setAttribute('aria-selected', 'true');
        document.querySelectorAll('[data-tab-group="' + g.dataset.tabs + '"]').forEach(function (p) {
          p.hidden = p.id !== b.dataset.show;
          if (!p.hidden) p.querySelectorAll('.tv-lazy').forEach(loadTV);
        });
      });
    });
  });

  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
