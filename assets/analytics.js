/* InvestorMind94 — Google Analytics 4 (free standard) with Google Consent Mode v2.
 *
 * Privacy first:
 *  - Nothing from Google loads until the visitor clicks "Accept analytics" (basic consent mode).
 *    Advertising storage, ad user data and ad personalisation are always denied; Google signals are off.
 *  - The choice is kept in this browser (localStorage) and can be changed from "Cookie settings" in the footer.
 *  - Only the production site counts (investormind94.com, not /staging/, previews or local copies).
 *  - Page addresses sent to Google keep only ?id= (news stories) and utm_* campaign tags; anything else is dropped.
 *    Search terms that look like an email address or a long number are never sent.
 *
 * Reports this enables (GA4 standard reports unless noted):
 *  - Realtime, daily/weekly/monthly active users, countries, traffic sources, new vs returning, device category,
 *    pages and engagement time: automatic.
 *  - Popular news: news story pages send ONE page_view after the headline loads (page title = headline).
 *  - Website search: GA4 'search' event with search_term.
 *  - Section visits: content_group on every page view (Market intelligence, Heatmaps, US Debt Clock,
 *    Economic calendar, News, Markets, ...); the debt tracker on tools.html also sends 'debt_clock_view'.
 *  - Social clicks: 'social_click' {platform} for X, Telegram, Facebook, Instagram, TikTok links; 'share' for
 *    the "share on X" buttons.
 *  - Social traffic: utm_source / utm_medium / utm_campaign on links posted by the bot (Traffic acquisition).
 */
(function () {
  'use strict';
  if (window.__im94Analytics) return;               // one instance per page, however often the file is included
  window.__im94Analytics = true;

  var ID = 'G-3NTYTRSCJ4';
  var KEY = 'im94_consent_v1';                     // 'granted' | 'denied'
  var path = location.pathname;
  var params = new URLSearchParams(location.search);
  var PROD = /^(www\.)?investormind94\.com$/i.test(location.hostname) && !/^\/staging(\/|$)/.test(path);
  var DEBUG = params.get('ga_debug') === '1';       // DebugView: add ?ga_debug=1 to any page (after consent)

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;

  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied'
  });

  function store(v) { try { if (v === undefined) return localStorage.getItem(KEY); localStorage.setItem(KEY, v); } catch (e) { return null; } }

  /* ── what to send ─────────────────────────────────────── */
  // clean URLs (/crypto, /news/<headline>-<id>) and legacy ones (/crypto.html) map to the same page names
  var segs = path.toLowerCase().split('/').filter(Boolean);
  var storyId = segs[0] === 'news' && segs[1] ? (segs[1].match(/([0-9a-f]{12})$/) || [])[1] : null;
  var file = storyId ? 'news.html' : (segs[segs.length - 1] || 'index.html').replace(/\.html$/, '') + '.html';
  var GROUPS = [
    [/^(macro|intelligence|liquidity|central-bank|overview|data-sources|sources|economy)[\w-]*\.html$/, 'Market intelligence'],
    [/^heatmaps?[\w-]*\.html$/, 'Heatmaps'],
    [/^debt[\w-]*\.html$/, 'US Debt Clock'],
    [/^calendar[\w-]*\.html$/, 'Economic calendar'],
    [/^news\.html$/, storyId || params.get('id') ? 'News story' : 'News'],
    [/^(markets|crypto|stocks|psx|uae|gold|forex|screener)\.html$/, 'Markets'],
    [/^tools\.html$/, 'Tools'],
    [/^analysis\.html$/, 'Research'],
    [/^index\.html$/, 'Home']
  ];
  var group = 'Info';
  for (var i = 0; i < GROUPS.length; i++) if (GROUPS[i][0].test(file)) { group = GROUPS[i][1]; break; }

  function cleanLocation() {
    var u = new URL(location.href), keep = new URLSearchParams();
    u.searchParams.forEach(function (v, k) { if (k === 'id' || /^utm_(source|medium|campaign|content|term)$/.test(k)) keep.set(k, v); });
    u.search = keep.toString() ? '?' + keep.toString() : '';
    return u.toString();
  }
  function safeTerm(t) {
    t = String(t || '').trim().toLowerCase().slice(0, 60);
    if (!t || /@/.test(t) || /\d{6,}/.test(t)) return '';
    return t;
  }

  /* ── loading (only after consent, only on the live site) ─ */
  var loaded = false;
  function load() {
    if (loaded || !PROD) return;
    loaded = true;
    gtag('consent', 'update', { analytics_storage: 'granted' });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
    gtag('js', new Date());
    var story = group === 'News story' && !storyId;     // /news/<headline>-<id> is rendered on the server
    var cfg = {
      page_location: cleanLocation(), content_group: group,
      allow_google_signals: false, allow_ad_personalization_signals: false,
      send_page_view: !story                       // story pages send their page_view once the headline is known
    };
    if (DEBUG) cfg.debug_mode = true;
    gtag('config', ID, cfg);
    if (story) storyPageView();
    watchDebtTracker();
  }

  function storyPageView() {
    var sent = false, start = document.title;
    function send() {
      if (sent) return;
      sent = true;
      gtag('event', 'page_view', { page_title: document.title, page_location: cleanLocation(), content_group: group });
    }
    var t = document.querySelector('title');
    if (t && window.MutationObserver) new MutationObserver(function () { if (document.title !== start) send(); })
      .observe(t, { childList: true, characterData: true, subtree: true });
    setTimeout(send, 4000);                        // story missing or slow: still exactly one page view
  }

  function watchDebtTracker() {
    var el = document.getElementById('debt-counter') || document.getElementById('debt-total');
    if (!el || file !== 'tools.html' || !window.IntersectionObserver) return;
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); gtag('event', 'debt_clock_view', { content_group: 'US Debt Clock' }); }
    }, { threshold: 0.4 });
    io.observe(el);
  }

  /* ── events (queued in dataLayer; sent only if gtag.js was loaded) ── */
  var SOCIAL = [[/(^|\.)(x|twitter)\.com$/, 'X'], [/(^|\.)(t\.me|telegram\.me|telegram\.org)$/, 'Telegram'],
                [/(^|\.)(facebook|fb)\.com$/, 'Facebook'], [/(^|\.)instagram\.com$/, 'Instagram'], [/(^|\.)tiktok\.com$/, 'TikTok']];
  document.addEventListener('click', function (e) {
    if (!loaded) return;
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (a.closest('#search-res')) { searchEvent(); return; }
    var u;
    try { u = new URL(a.href, location.href); } catch (err) { return; }
    if (u.hostname === location.hostname) return;
    for (var j = 0; j < SOCIAL.length; j++) if (SOCIAL[j][0].test(u.hostname)) {
      if (/\/intent\/(post|tweet)/.test(u.pathname)) gtag('event', 'share', { method: SOCIAL[j][1], content_type: group });
      else gtag('event', 'social_click', { platform: SOCIAL[j][1], link_domain: u.hostname, link_url: u.origin + u.pathname });
      return;
    }
  }, true);

  var lastTerm = '';
  function searchEvent() {
    var box = document.getElementById('search-in'), term = safeTerm(box && box.value);
    if (!term || term === lastTerm) return;
    lastTerm = term;
    gtag('event', 'search', { search_term: term });
  }
  document.addEventListener('keydown', function (e) {
    if (loaded && e.key === 'Enter' && e.target && e.target.id === 'search-in') searchEvent();
  }, true);

  /* ── consent banner ───────────────────────────────────── */
  function css() {
    if (document.getElementById('im94-consent-css')) return;
    var st = document.createElement('style');
    st.id = 'im94-consent-css';
    st.textContent =
      '.im94-consent{position:fixed;left:16px;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:9999;' +
      'max-width:560px;margin:0 auto;background:#0d0d0d;color:#e8e2d0;border:1px solid #c9a646;border-radius:10px;' +
      'padding:16px 18px;font:14px/1.5 "Space Grotesk",system-ui,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.45)}' +
      '.im94-consent p{margin:0 0 12px}.im94-consent a{color:#c9a646}' +
      '.im94-consent .row{display:flex;gap:10px;flex-wrap:wrap}' +
      '.im94-consent button{flex:1 1 140px;min-height:40px;border-radius:6px;font:600 14px "Space Grotesk",system-ui,sans-serif;cursor:pointer}' +
      '.im94-consent .ok{background:#c9a646;color:#0d0d0d;border:1px solid #c9a646}' +
      '.im94-consent .no{background:transparent;color:#e8e2d0;border:1px solid #555}' +
      '.im94-cookie-link{background:none;border:0;padding:0;color:inherit;text-decoration:underline;cursor:pointer;font:inherit}';
    document.head.appendChild(st);
  }
  function banner() {
    if (document.getElementById('im94-consent')) return;
    css();
    var d = document.createElement('div');
    d.id = 'im94-consent';
    d.className = 'im94-consent';
    d.setAttribute('role', 'dialog');
    d.setAttribute('aria-label', 'Analytics cookies');
    d.innerHTML = '<p>We use Google Analytics cookies to see which pages are read and where visitors come from. ' +
      'No advertising, and nothing that identifies you. <a href="privacy.html#analytics">Privacy policy</a></p>' +
      '<div class="row"><button type="button" class="ok">Accept analytics</button>' +
      '<button type="button" class="no">Decline</button></div>';
    d.querySelector('.ok').addEventListener('click', function () { store('granted'); d.remove(); load(); });
    d.querySelector('.no').addEventListener('click', function () { store('denied'); d.remove(); revoke(); });
    document.body.appendChild(d);
  }
  function revoke() {
    if (!loaded) return;
    gtag('consent', 'update', { analytics_storage: 'denied' });
    // remove the analytics cookies already set on this domain
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (/^_ga/.test(n)) ['', '.' + location.hostname.replace(/^www\./, '')].forEach(function (dom) {
        document.cookie = n + '=; Max-Age=0; path=/' + (dom ? '; domain=' + dom : '');
      });
    });
  }
  function footerLink() {
    var bot = document.querySelector('.foot-bot');
    if (!bot || document.getElementById('im94-cookie-settings')) return;
    css();
    var b = document.createElement('button');
    b.type = 'button';
    b.id = 'im94-cookie-settings';
    b.className = 'im94-cookie-link';
    b.textContent = 'Cookie settings';
    b.addEventListener('click', banner);
    var span = bot.querySelector('span');
    (span || bot).appendChild(document.createTextNode(' · '));
    (span || bot).appendChild(b);
  }

  window.IM94Consent = { open: banner, status: function () { return store() || 'unset'; } };

  function start() {
    footerLink();
    if (!PROD) return;                              // previews, staging and local copies never count
    var c = store();
    if (c === 'granted') load();
    else if (c !== 'denied') banner();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
