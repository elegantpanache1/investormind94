// Package 3 lab measurements (Playwright + Chromium, real browser APIs; not estimates).
// usage: node tests/perf_measure.js <base url e.g. http://investormind94.com:8088> <suffix ".html" or ""> <out.json>
// Third-party hosts (fonts, TradingView, flags, data API) are blocked identically for every run, so results compare
// our own pages; real-world numbers also include those services' network time.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const [BASE, SUF, OUT] = [process.argv[2], process.argv[3] || '', process.argv[4] || 'perf.json'];
const PAGES = ['index', 'news', 'markets', 'crypto', 'stocks', 'psx', 'uae', 'gold', 'forex', 'macro', 'heatmaps', 'screener',
  'calendar', 'analysis', 'tools', 'about', 'contact', 'disclaimer', 'privacy', 'terms', 'data-deletion'];
const PROFILES = {
  desktop: { viewport: { width: 1366, height: 900 }, net: null, cpu: 1 },
  android_slow4g: { ...devices['Pixel 7'], net: { latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 }, cpu: 4 },
  iphone: { ...devices['iPhone 13'], net: { latency: 70, downloadThroughput: 9e6 / 8, uploadThroughput: 3e6 / 8 }, cpu: 2 },
  tablet: { ...devices['iPad Mini'], net: { latency: 40, downloadThroughput: 20e6 / 8, uploadThroughput: 5e6 / 8 }, cpu: 1 },
};
const OBS = () => {
  window.__m = { lcp: 0, cls: 0, inp: 0, lt: [] };
  new PerformanceObserver(l => { for (const e of l.getEntries()) window.__m.lcp = e.renderTime || e.loadTime || e.startTime; })
    .observe({ type: 'largest-contentful-paint', buffered: true });
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__m.cls += e.value; })
    .observe({ type: 'layout-shift', buffered: true });
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.interactionId) window.__m.inp = Math.max(window.__m.inp, e.duration); })
    .observe({ type: 'event', buffered: true, durationThreshold: 16 });
  new PerformanceObserver(l => { for (const e of l.getEntries()) window.__m.lt.push([e.startTime, e.duration]); })
    .observe({ type: 'longtask', buffered: true });
};
(async () => {
  const b = await chromium.launch({ args: ['--no-proxy-server', '--host-resolver-rules=MAP investormind94.com 127.0.0.1'] });
  const res = {};
  for (const [pname, prof] of Object.entries(PROFILES)) {
    const { net, cpu, ...ctxOpts } = prof;
    for (const pg of PAGES) {
      const ctx = await b.newContext({ ...ctxOpts, ignoreHTTPSErrors: true });
      await ctx.addInitScript(OBS);
      let bytes = 0, reqs = 0;
      await ctx.route('**/*', r => {
        const u = new URL(r.request().url());
        if (u.hostname === 'investormind94.com') return r.continue();
        return r.abort();
      });
      const page = await ctx.newPage();
      const errs = [];
      page.on('pageerror', e => errs.push(e.message.slice(0, 100)));
      page.on('response', async resp => { reqs++; try { const h = await resp.headerValue('content-length'); bytes += h ? +h : (await resp.body()).length; } catch (e) {} });
      const cdp = await ctx.newCDPSession(page);
      if (net) await cdp.send('Network.emulateNetworkConditions', { offline: false, ...net });
      if (cpu > 1) await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
      const path = pg === 'index' ? '/' : '/' + pg + SUF;
      const t0 = Date.now();
      await page.goto(BASE + path, { waitUntil: 'load', timeout: 60000 });
      const loadMs = Date.now() - t0;
      await page.waitForTimeout(1500);
      // interactions for INP: open the menu (mobile) or a dropdown, then the search box
      try {
        if (await page.isVisible('#burger')) { await page.click('#burger'); await page.waitForTimeout(250); await page.click('#burger'); }
        else { const s = page.locator('.menu summary, .menu button, .menu a').first(); if (await s.count()) await s.hover(); }
        await page.waitForTimeout(250);
        const so = page.locator('[data-open-search]').first();
        if (await so.isVisible()) { await so.click(); await page.waitForTimeout(250); await page.keyboard.press('Escape'); }
      } catch (e) {}
      await page.waitForTimeout(500);
      const m = await page.evaluate(() => {
        const nav = performance.getEntriesByType('navigation')[0] || {};
        const tbt = window.__m.lt.filter(([s]) => s > (performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime || 0)
          .reduce((a, [, d]) => a + Math.max(0, d - 50), 0);
        const imgs = [...document.images];
        return { lcp: Math.round(window.__m.lcp), cls: +window.__m.cls.toFixed(3), inp: Math.round(window.__m.inp), tbt: Math.round(tbt),
          fcp: Math.round((performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime || 0),
          overflowX: document.documentElement.scrollWidth > innerWidth + 1,
          imgNoSize: imgs.filter(i => !i.getAttribute('width') && !i.getAttribute('height') && !i.style.aspectRatio).length,
          tinyTap: [...document.querySelectorAll('a,button')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height && (r.height < 24 || r.width < 24) && getComputedStyle(e).display !== 'inline'; }).length };
      });
      res[`${pname}|${pg}`] = { ...m, loadMs, kb: Math.round(bytes / 1024), reqs, errs };
      await ctx.close();
    }
    process.stderr.write(pname + ' done\n');
  }
  fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
  await b.close();
})();
