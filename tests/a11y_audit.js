// Accessibility audit (axe-core, WCAG 2 A/AA) of every page. usage: node tests/a11y_audit.js <base> <suffix> <axe.min.js>
const { chromium } = require('playwright');
const fs = require('fs');
const [BASE, SUF, AXE] = process.argv.slice(2);
const PAGES = ['index', 'news', 'markets', 'crypto', 'stocks', 'psx', 'uae', 'gold', 'forex', 'macro', 'heatmaps', 'screener',
  'calendar', 'analysis', 'tools', 'about', 'contact', 'disclaimer', 'privacy', 'terms', 'data-deletion', '404'];
(async () => {
  const b = await chromium.launch({ args: ['--no-proxy-server', '--host-resolver-rules=MAP investormind94.com 127.0.0.1'] });
  const all = {};
  for (const pg of PAGES) {
    const ctx = await b.newContext({ viewport: { width: 1366, height: 900 } });
    await ctx.route('**/*', r => new URL(r.request().url()).hostname === 'investormind94.com' ? r.continue() : r.abort());
    const p = await ctx.newPage();
    const r = await p.goto(BASE + (pg === 'index' ? '/' : '/' + pg + SUF), { waitUntil: 'load' }).catch(() => null);
    if (!r) { await ctx.close(); continue; }
    await p.waitForTimeout(800);
    await p.addScriptTag({ content: fs.readFileSync(AXE, 'utf8') });
    const res = await p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa'] })).violations
      .map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, ex: v.nodes[0] && v.nodes[0].target.join(' ') })));
    for (const v of res) { const k = v.id; all[k] = all[k] || { impact: v.impact, pages: 0, nodes: 0, ex: v.ex }; all[k].pages++; all[k].nodes += v.n; }
    await ctx.close();
  }
  console.log(JSON.stringify(all, null, 1));
  await b.close();
})();
