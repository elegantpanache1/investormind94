// Browser tests for assets/analytics.js. Usage: node ga4_test.js <site dir> [--baseline]
// Pages are served as https://investormind94.com/... from the local files. Google's gtag.js is replaced by a
// recorder that reads the dataLayer exactly as gtag would (config -> page_view unless send_page_view:false; events).
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const SITE = process.argv[2];
const R = [];
const check = (n, c, d = '') => R.push([n, !!c, d]);

const RECORDER = `(function(){var dl=window.dataLayer=window.dataLayer||[];window.__ga={loads:(window.__ga&&window.__ga.loads||0)+1,hits:[],consent:[]};
function rec(a){a=Array.prototype.slice.call(a);var c=a[0];
 if(c==='config'){var o=a[2]||{};window.__ga.config=o;window.__ga.id=a[1];if(o.send_page_view!==false)window.__ga.hits.push({ev:'page_view',p:o});}
 else if(c==='event'){window.__ga.hits.push({ev:a[1],p:a[2]||{}});}
 else if(c==='consent'){window.__ga.consent.push([a[1],a[2]]);}}
dl.forEach(rec);var push=dl.push;dl.push=function(){rec(arguments[0]);return push.apply(dl,arguments);};})();`;

const STORY = { items: [{ id: '0123456789ab', kind: 'news', text: 'JUST IN: Fed holds rates steady, per Reuters.', time: 1796544000,
  category: 'ECONOMY', images: [], link: 'https://www.reuters.com/x', source: 'Reuters' }] };

async function ctxFor(browser, opts = {}) {
  const ctx = await browser.newContext(opts);
  const gtagReqs = [];
  await ctx.route('**/*', async (route) => {
    const u = new URL(route.request().url());
    if (u.hostname === 'www.googletagmanager.com') { gtagReqs.push(u.toString()); return route.fulfill({ contentType: 'text/javascript', body: RECORDER }); }
    if (/google-analytics\.com|analytics\.google\.com/.test(u.hostname)) { gtagReqs.push(u.toString()); return route.fulfill({ status: 204, body: '' }); }
    if (/(^|\.)investormind94\.com$/.test(u.hostname) || u.hostname === 'localhost') {
      let p = decodeURIComponent(u.pathname); if (p.endsWith('/')) p += 'index.html';
      const f = path.join(SITE, p);
      if (fs.existsSync(f) && fs.statSync(f).isFile()) {
        const ext = path.extname(f);
        const type = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' }[ext] || 'application/octet-stream';
        return route.fulfill({ contentType: type, body: fs.readFileSync(f) });
      }
      return route.fulfill({ status: 404, body: 'nf' });
    }
    if (u.hostname.endsWith('railway.app')) {
      if (u.pathname === '/api/feed.json' && u.searchParams.get('id')) return route.fulfill({ contentType: 'application/json', body: JSON.stringify(STORY) });
      return route.fulfill({ contentType: 'application/json', body: '{"items":[]}' });
    }
    if (/fonts\.(googleapis|gstatic)\.com/.test(u.hostname)) return route.fulfill({ status: 200, body: '' });
    return route.abort();                                   // TradingView, x.com etc: not needed for these tests
  });
  return { ctx, gtagReqs };
}
const ga = (page) => page.evaluate(() => window.__ga || null);
const pv = (g) => (g ? g.hits.filter(h => h.ev === 'page_view') : []);

(async () => {
  const browser = await chromium.launch();
  const BASE = 'https://investormind94.com/';
  let ctx, gtagReqs, page, g, views, loc;
  if (process.argv[3] !== '--baseline') {

  // 1. First visit: no consent yet
  ({ ctx, gtagReqs } = await ctxFor(browser));
  page = await ctx.newPage();
  await page.goto(BASE + 'index.html', { waitUntil: 'load' });
  await page.waitForTimeout(400);
  check('First visit: consent banner shown', await page.isVisible('#im94-consent'));
  check('First visit: Google Analytics NOT loaded and no request to Google before consent', gtagReqs.length === 0 && !(await ga(page)), gtagReqs.join());
  check('First visit: no _ga cookies', !(await ctx.cookies()).some(c => c.name.startsWith('_ga')));
  const dl0 = await page.evaluate(() => JSON.stringify(window.dataLayer));
  check('Consent Mode default: analytics, ad storage, ad user data, ad personalisation all denied',
    /"1":"default","2":\{"ad_storage":"denied","ad_user_data":"denied","ad_personalization":"denied","analytics_storage":"denied"\}/.test(dl0), dl0);
  check('Old property G-N8VBQT1L74 no longer on the page', !(await page.content()).includes('G-N8VBQT1L74'));

  // 2. Accept
  await page.click('#im94-consent .ok');
  await page.waitForTimeout(500);
  g = await ga(page);
  check('Accept: gtag.js loaded once with the correct Measurement ID G-3NTYTRSCJ4',
    gtagReqs.length === 1 && gtagReqs[0].includes('id=G-3NTYTRSCJ4') && g && g.id === 'G-3NTYTRSCJ4' && g.loads === 1, gtagReqs.join());
  check('Accept: exactly one page_view', pv(g).length === 1, JSON.stringify(g && g.hits));
  check('Accept: analytics_storage granted; ad consent stays denied', g.consent.some(c => c[0] === 'update' && c[1].analytics_storage === 'granted' && !('ad_storage' in c[1])));
  check('Google signals and ad personalisation off', g.config.allow_google_signals === false && g.config.allow_ad_personalization_signals === false);
  check('Home page content group', g.config.content_group === 'Home');
  check('Banner closed after choice', !(await page.isVisible('#im94-consent')));

  // 3. Navigation to other pages: one page_view each, correct section
  const SECTIONS = { 'macro.html': 'Market intelligence', 'heatmaps.html': 'Heatmaps', 'calendar.html': 'Economic calendar',
    'tools.html': 'Tools', 'news.html': 'News', 'crypto.html': 'Markets', 'about.html': 'Info' };
  let allOne = true, groupsOk = true, details = [];
  for (const [f, grp] of Object.entries(SECTIONS)) {
    gtagReqs.length = 0;
    await page.goto(BASE + f, { waitUntil: 'load' });
    await page.waitForTimeout(500);
    g = await ga(page);
    const n = pv(g).length;
    if (n !== 1 || gtagReqs.length !== 1) allOne = false;
    if (!g || g.config.content_group !== grp) groupsOk = false;
    details.push(`${f}:${n}:${g && g.config.content_group}`);
  }
  check('Navigation: every page sends exactly one page_view (no duplicates), no banner after consent', allOne && !(await page.isVisible('#im94-consent')), details.join(' '));
  check('Section reporting: Market intelligence, Heatmaps, Economic calendar, Tools, News, Markets', groupsOk, details.join(' '));

  // 4. Debt tracker on tools.html
  await page.goto(BASE + 'tools.html', { waitUntil: 'load' });
  await page.waitForTimeout(300);
  await page.evaluate(() => { const e = document.getElementById('debt-counter') || document.getElementById('debt-total'); e && e.scrollIntoView(); });
  await page.waitForTimeout(600);
  g = await ga(page);
  check('US Debt Tracker: debt_clock_view sent once when the tracker is on screen', g.hits.filter(h => h.ev === 'debt_clock_view').length === 1, JSON.stringify(g.hits.map(h => h.ev)));

  // 5. News story page: one page_view with the headline as title
  await page.goto(BASE + 'news.html?id=0123456789ab&utm_source=telegram&utm_medium=social&utm_campaign=investormind_bot&utm_content=story&email=a@b.com', { waitUntil: 'load' });
  await page.waitForTimeout(1500);
  g = await ga(page);
  views = pv(g);
  check('News story: exactly one page_view, titled with the headline', views.length === 1 && /Fed holds rates steady/.test(views[0].p.page_title || ''), JSON.stringify(views));
  check('News story: content group "News story"', views.length && views[0].p.content_group === 'News story');
  loc = views.length ? new URL(views[0].p.page_location) : null;
  check('Social attribution: utm_source/medium/campaign/content kept in page_location (Traffic acquisition)',
    loc && loc.searchParams.get('utm_source') === 'telegram' && loc.searchParams.get('utm_medium') === 'social' && loc.searchParams.get('utm_campaign') === 'investormind_bot');
  check('No personal data: other URL parameters (e.g. email=) stripped before sending', loc && !loc.search.includes('email') && loc.searchParams.get('id') === '0123456789ab', loc && loc.search);
  await page.waitForTimeout(3000);
  g = await ga(page);
  check('News story: still one page_view after the 4-second fallback (no duplicate)', pv(g).length === 1);

  // 6. Site search
  await page.goto(BASE + 'index.html', { waitUntil: 'load' });
  await page.waitForTimeout(300);
  await page.evaluate(() => document.querySelector('[data-open-search]').click());
  await page.fill('#search-in', 'Bitcoin');
  await page.evaluate(() => document.getElementById('search-res').addEventListener('click', e => e.preventDefault()));
  await page.press('#search-in', 'Enter');
  await page.waitForTimeout(400);
  g = await ga(page).catch(() => null);
  const s = g ? g.hits.filter(h => h.ev === 'search') : [];
  check('Website search: one search event with the term', s.length === 1 && s[0].p.search_term === 'bitcoin', JSON.stringify(s));
  await page.goto(BASE + 'index.html', { waitUntil: 'load' });
  await page.waitForTimeout(300);
  await page.evaluate(() => document.querySelector('[data-open-search]').click());
  await page.fill('#search-in', 'someone@mail.com');
  await page.press('#search-in', 'Enter');
  await page.waitForTimeout(300);
  g = await ga(page);
  check('Website search: email-like terms never sent', !g.hits.some(h => h.ev === 'search'));

  // 7. Social outbound clicks
  await page.goto(BASE + 'index.html', { waitUntil: 'load' });
  await page.waitForTimeout(300);
  for (const sel of ['footer a[href^="https://x.com/InvestorMind94"]', 'footer a[href^="https://t.me/"]']) {
    await page.evaluate((q) => { const a = document.querySelector(q); a.removeAttribute('target'); a.addEventListener('click', e => e.preventDefault()); a.click(); }, sel);
  }
  await page.evaluate(() => { ['https://www.facebook.com/1405126349360247', 'https://www.instagram.com/investormind_94/'].forEach(h => {
    const a = document.createElement('a'); a.href = h; a.textContent = 'x'; document.body.appendChild(a); a.addEventListener('click', e => e.preventDefault()); a.click(); }); });
  await page.waitForTimeout(300);
  g = await ga(page);
  const plats = g.hits.filter(h => h.ev === 'social_click').map(h => h.p.platform);
  check('Social clicks: X, Telegram, Facebook, Instagram recorded as social_click', ['X', 'Telegram', 'Facebook', 'Instagram'].every(p => plats.includes(p)), plats.join());

  // 8. Cookie settings -> Decline revokes
  check('Footer has "Cookie settings"', await page.isVisible('#im94-cookie-settings'));
  await page.click('#im94-cookie-settings');
  await page.click('#im94-consent .no');
  await page.waitForTimeout(200);
  const dl1 = await page.evaluate(() => JSON.stringify(window.dataLayer.filter(a => a[0] === 'consent')));
  check('Decline after accepting: analytics_storage set back to denied', /"1":"update","2":\{"analytics_storage":"denied"\}\}\]$/.test(dl1), dl1);
  gtagReqs.length = 0;
  await page.goto(BASE + 'markets.html', { waitUntil: 'load' });
  await page.waitForTimeout(400);
  check('After declining: next page loads no analytics and shows no banner', gtagReqs.length === 0 && !(await ga(page)) && !(await page.isVisible('#im94-consent')));
  await ctx.close();

  // 9. Decline on first visit
  ({ ctx, gtagReqs } = await ctxFor(browser));
  page = await ctx.newPage();
  await page.goto(BASE + 'index.html', { waitUntil: 'load' });
  await page.click('#im94-consent .no');
  await page.goto(BASE + 'news.html', { waitUntil: 'load' });
  await page.waitForTimeout(400);
  check('Decline on first visit: nothing sent on any page', gtagReqs.length === 0 && !(await ga(page)));
  await ctx.close();

  // 10. Staging and non-production hosts never count
  ({ ctx, gtagReqs } = await ctxFor(browser));
  page = await ctx.newPage();
  await page.addInitScript(() => { try { localStorage.setItem('im94_consent_v1', 'granted'); } catch (e) {} });
  await page.goto(BASE + 'staging/index.html', { waitUntil: 'load' }).catch(() => {});
  await page.goto('http://localhost/index.html', { waitUntil: 'load' });
  await page.waitForTimeout(400);
  check('Staging pages and local/preview copies: no analytics even with consent', gtagReqs.length === 0);
  await ctx.close();

  // 11. DebugView
  ({ ctx, gtagReqs } = await ctxFor(browser));
  page = await ctx.newPage();
  await page.addInitScript(() => { try { localStorage.setItem('im94_consent_v1', 'granted'); } catch (e) {} });
  await page.goto(BASE + 'index.html?ga_debug=1', { waitUntil: 'load' });
  await page.waitForTimeout(400);
  g = await ga(page);
  check('?ga_debug=1 turns on debug_mode for GA4 DebugView (and is not sent as part of the page address)',
    g && g.config.debug_mode === true && !g.config.page_location.includes('ga_debug'));
  await ctx.close();

  // 12. Phone: banner fits, no horizontal scroll, page still usable
  ({ ctx, gtagReqs } = await ctxFor(browser, { ...devices['iPhone 13'] }));
  page = await ctx.newPage();
  await page.goto(BASE + 'index.html', { waitUntil: 'load' });
  await page.waitForTimeout(400);
  const m = await page.evaluate(() => { const b = document.getElementById('im94-consent').getBoundingClientRect();
    return { w: innerWidth, l: b.left, r: b.right, sw: document.documentElement.scrollWidth }; });
  check('Phone: banner inside the screen, no horizontal scroll', m.l >= 0 && m.r <= m.w && m.sw <= m.w, JSON.stringify(m));
  await page.screenshot({ path: path.join(__dirname, 'ga4_banner_phone.png') });
  await ctx.close();

  }
  // 13. Existing features: JS errors on every page (compare with the live version)
  ({ ctx, gtagReqs } = await ctxFor(browser));
  const errors = {};
  for (const f of fs.readdirSync(SITE).filter(f => f.endsWith('.html') && f !== 'tools_original.html')) {
    page = await ctx.newPage();
    const e = [];
    page.on('pageerror', x => e.push(String(x.message).slice(0, 120)));
    await page.goto(BASE + f, { waitUntil: 'load' });
    await page.waitForTimeout(700);
    errors[f] = e;
    await page.close();
  }
  fs.writeFileSync(path.join(__dirname, process.argv[3] === '--baseline' ? 'errors_main.json' : 'errors_branch.json'), JSON.stringify(errors, null, 1));
  await browser.close();

  if (process.argv[3] === '--baseline') { console.log('baseline written'); return; }
  const fails = R.filter(r => !r[1]);
  R.forEach(([n, ok, d]) => console.log((ok ? 'PASS  ' : 'FAIL  ') + n + (!ok && d ? '  [' + d + ']' : '')));
  console.log(`\n${R.length - fails.length}/${R.length} passed`);
})();
