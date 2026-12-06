const { chromium } = require('playwright');
const RECORDER = `(function(){var dl=window.dataLayer=window.dataLayer||[];window.__ga={hits:[]};function rec(a){a=Array.prototype.slice.call(a);
 if(a[0]==='config'){var o=a[2]||{};window.__ga.config=o;if(o.send_page_view!==false)window.__ga.hits.push({ev:'page_view',p:o});}
 else if(a[0]==='event'){window.__ga.hits.push({ev:a[1],p:a[2]||{}});}}dl.forEach(rec);var p=dl.push;dl.push=function(){rec(arguments[0]);return p.apply(dl,arguments);};})();`;
(async () => {
  const b = await chromium.launch({ args: ['--host-resolver-rules=MAP investormind94.com 127.0.0.1'] });
  const ctx = await b.newContext();
  await ctx.addInitScript(() => { try { localStorage.setItem('im94_consent_v1', 'granted'); } catch (e) {} });
  await ctx.route('**/*', r => { const u = new URL(r.request().url());
    if (u.hostname === 'www.googletagmanager.com') return r.fulfill({ contentType: 'text/javascript', body: RECORDER });
    if (u.hostname === 'investormind94.com') return r.continue();
    return r.fulfill({ status: 204, body: '' }); });
  const out = [];
  const errs = [];
  for (const [path, grp] of [['/crypto', 'Markets'], ['/macro', 'Market intelligence'], ['/news', 'News'],
      ['/news/boj-has-told-japan-government-it-plans-to-raise-rate-to-1-5-next-week-4e5ee38ffa72?utm_source=telegram&utm_medium=social&utm_campaign=investormind_bot', 'News story'], ['/', 'Home']]) {
    const p = await ctx.newPage(); p.on('pageerror', e => errs.push(path + ': ' + e.message));
    await p.goto('http://investormind94.com:8088' + path, { waitUntil: 'load' }); await p.waitForTimeout(1200);
    const g = await p.evaluate(() => window.__ga);
    const pv = g ? g.hits.filter(h => h.ev === 'page_view') : [];
    const active = await p.evaluate(() => [...document.querySelectorAll('.menu a.active')].map(a => a.getAttribute('href')).join(','));
    out.push({ path: path.split('?')[0].slice(0, 40), pv: pv.length, group: g && g.config.content_group, loc: g && g.config.page_location.replace('http://investormind94.com:8088', ''), active, want: grp });
    await p.close();
  }
  console.log(JSON.stringify(out, null, 0)); console.log('JS errors: ' + (errs.length ? errs.join(' | ') : 'none'));
  const ok = out.every(o => o.pv === 1 && o.group === o.want);
  console.log(ok ? 'GA on clean URLs: PASS' : 'GA on clean URLs: FAIL');
  await b.close();
})();
