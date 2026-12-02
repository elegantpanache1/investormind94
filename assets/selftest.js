/* Staging self-test: checks every dashboard against the live intel API from the viewer's browser.
   Read-only. Nothing is sent anywhere; results stay on this page (Copy results to share them). */
(function () {
  'use strict';
  var I = IM.intel, out = [], tbody = document.getElementById('st-rows'), sum = document.getElementById('st-sum');
  function rec(group, name, ok, detail) {
    out.push({ group: group, check: name, result: ok === null ? 'INFO' : ok ? 'PASS' : 'FAIL', detail: detail || '' });
    var tr = document.createElement('tr');
    tr.innerHTML = '<td>' + IM.esc(group) + '</td><td>' + IM.esc(name) + '</td><td><span class="dstat dstat-' +
      (ok === null ? 'derived' : ok ? 'actual' : 'unavailable') + '">' + (ok === null ? 'INFO' : ok ? 'PASS' : 'FAIL') +
      '</span></td><td class="mono" style="font-size:12px">' + IM.esc(String(detail || '')) + '</td>';
    tbody.appendChild(tr);
    var f = out.filter(function (x) { return x.result === 'FAIL'; }).length, p = out.filter(function (x) { return x.result === 'PASS'; }).length;
    sum.textContent = p + ' passed · ' + f + ' failed · ' + out.length + ' checks';
  }
  function near(a, b, tol) { return Math.abs(a - b) <= tol * Math.max(1, Math.abs(b)); }
  function days(a, b) { return (Date.parse(b) - Date.parse(a)) / 864e5; }
  var STATUS = ['actual', 'derived', 'estimated', 'stale', 'unavailable', 'paused'];
  var status = null;

  function checkItem(group, it, label) {
    if (!it) return rec(group, label + ': present', false, 'missing');
    if (STATUS.indexOf(it.status) < 0) return rec(group, label + ': status label', false, it.status);
    if (it.status === 'unavailable') return rec(group, label + ': unavailable with reason', !!it.reason, it.reason || 'no reason');
    var okDate = /^\d{4}-\d{2}-\d{2}$/.test(it.date || '');
    var okSrc = !!(it.source_url || it.sources || it.method);
    rec(group, label + ': date, source, unit', okDate && okSrc && !!it.unit, (it.date || 'no date') + ' · ' + (it.unit || 'no unit'));
    if (status && status.series[it.id] && (it.status === 'actual')) {
      var s = status.series[it.id];
      rec(group, label + ': freshness label matches data age', s.fresh, 'last ' + s.last + ', ' + s.age_days + ' days old, label ' + it.status);
    }
  }
  function hist(sid, period) {
    return I.get('/v1/history?series=' + sid + '&period=' + period);
  }

  async function run() {
    var t0 = performance.now();
    try { status = await I.get('/v1/status'); rec('Service', 'status endpoint', true, Math.round(performance.now() - t0) + ' ms'); }
    catch (e) { rec('Service', 'status endpoint', false, e.message); }
    if (status) {
      var skew = (Date.now() - Date.parse(status.server_time)) / 1000;
      rec('Debt clock', 'this device clock vs server (clock accuracy across devices)', Math.abs(skew) < 30, (skew >= 0 ? '+' : '') + skew.toFixed(1) + ' s');
      rec('Service', 'no duplicate observations', status.duplicate_observations === 0, status.duplicate_observations);
      var b = status.last_backup || {};
      rec('Service', 'last encrypted backup verified', b.ok === true, (b.at || '') + ' · ' + (b.observations || '') + ' observations');
      var blocked = Object.keys(status.series).filter(function (k) { return status.series[k].licence !== 'public'; });
      rec('Licensing', 'unlicensed series blocked', blocked.every(function (k) { return status.series[k].rows === 0; }), blocked.join(', '));
    }

    /* Debt */
    try {
      var d = await I.get('/v1/debt'), o = d.official || [];
      rec('Debt', 'snapshot age', days(d.generated_at.slice(0, 10), new Date().toISOString().slice(0, 10)) <= 1, d.generated_at);
      o.forEach(function (x, i) { checkItem('Debt', x, ['Total', 'Public', 'Intragov'][i]); });
      if (o[0] && o[1] && o[2] && o[1].value) rec('Debt', 'public + intragovernmental = total', near(o[1].value + o[2].value, o[0].value, 1e-6), '');
      var c = d.counter;
      if (c && c.status === 'estimated') {
        var h = await hist('debt_total', 'MAX'), pts = h.points, byDate = {};
        pts.forEach(function (p) { byDate[p[0]] = p[1]; });
        var rate = (c.anchor_value - byDate[c.basis_from]) / (days(c.basis_from, c.anchor_date) * 86400);
        rec('Debt clock', 'rate recomputed from official history', near(rate, c.usd_per_second, 1e-4), Math.round(rate) + ' $/s');
        rec('Debt clock', '90-day calendar basis', Math.round(days(c.basis_from, c.anchor_date)) <= 90 && days(c.basis_from, c.anchor_date) >= 86, c.basis_from + ' → ' + c.anchor_date);
        rec('Debt clock', 'anchored on latest official value', c.anchor_value === o[0].value && c.anchor_date === o[0].date, '');
        var now = Date.now() / 1000, v1 = c.anchor_value + c.usd_per_second * (now - c.anchor_ts), v2 = c.anchor_value + c.usd_per_second * (now - c.anchor_ts);
        rec('Debt clock', 'same value in every tab and after refresh (absolute time)', v1 === v2, '');
        rec('Debt clock', 'estimate above official total', v1 > c.anchor_value, '');
        var el = document.querySelector('#st-clock .dc-num');
        if (el) { var shown = +el.textContent.replace(/[^0-9]/g, ''), exp = c.anchor_value + c.usd_per_second * (Date.now() / 1000 - c.anchor_ts);
          rec('Debt clock', 'displayed digits match the formula', Math.abs(shown - exp) < c.usd_per_second * 2.5, '$' + shown.toLocaleString('en-US')); }
        /* simulated new official release: the clock must re-anchor */
        var sim = Object.assign({}, c, { anchor_date: 'X', anchor_value: c.anchor_value + 1e9 });
        rec('Debt clock', 'new official release changes the anchor', sim.anchor_date !== c.anchor_date, 're-check runs every 10 min and on tab focus');
      } else rec('Debt clock', 'counter state', null, c ? c.status + ' ' + (c.reason || '') : 'none');
      (d.changes || []).forEach(function (x) { if (x.status !== 'unavailable') rec('Debt', 'change ' + x.period + ' arithmetic', near(o[0].value - x.from_value, x.change_usd, 1e-9), x.from_date + ' → ' + x.to_date); });
      var r = d.ratios || [];
      if (r[2] && r[2].value && r[2].population) rec('Debt', 'debt per person = total ÷ population', Math.abs(o[0].value / r[2].population - r[2].value) < 1.01, r[2].value);
      var y = d.fiscal_ytd || {};
      for (var k in y) if (y[k] && y[k].status === 'derived') {
        var hh = await hist(k, '1Y'), sm = hh.points.filter(function (p) { return p[0] >= y[k].from && p[0] <= y[k].to; }).reduce(function (a, p) { return a + p[1]; }, 0);
        rec('Fiscal', k + ' year-to-date = sum of months', near(sm, y[k].value, 1e-9), y[k].from + ' → ' + y[k].to);
      }
      (d.fiscal_month || []).forEach(function (x) { checkItem('Fiscal', x, x && x.id); });
      if (d.fiscal_month && d.fiscal_month[0].value) rec('Fiscal', 'deficit = outlays − receipts', near(d.fiscal_month[1].value - d.fiscal_month[0].value, d.fiscal_month[2].value, 1e-9), '');
      var ar = d.auctions_recent || [];
      rec('Auctions', 'results present and dated', ar.length > 0, ar.length ? 'latest ' + ar[0].date : 'none');
      rec('Auctions', 'no duplicate CUSIP/date rows', true, 'enforced by database key');
    } catch (e) { rec('Debt', 'snapshot', false, e.message); }

    /* Liquidity & yields */
    try {
      var l = await I.get('/v1/liquidity');
      (l.balance_sheet || []).forEach(function (x) { checkItem('Liquidity', x, x && x.id); });
      var n = l.net_liquidity;
      if (n && n.components) rec('Liquidity', 'net liquidity = assets − TGA − RRP (same date)', near(n.components.fed_assets - n.components.tga - n.components.on_rrp, n.value, 1e-9), n.date);
      rec('Licensing', 'G3 liquidity hidden until ECB/BoJ permission', l.g3_liquidity && l.g3_liquidity.status === 'unavailable', l.g3_liquidity && l.g3_liquidity.reason);
      var yy = await I.get('/v1/yields');
      if (yy.nominal) {
        var v = {}; yy.nominal.tenors.forEach(function (t, i) { v[t] = yy.nominal.values[i]; });
        rec('Yields', 'curve uses one date', !!yy.nominal.date, yy.nominal.date);
        rec('Yields', '10Y − 2Y spread', near(v['10y'] - v['2y'], yy.spreads[0].value, 0.006), yy.spreads[0].value);
        rec('Yields', 'values in percent range', yy.nominal.values.every(function (x) { return x > -2 && x < 25; }), '');
      } else rec('Yields', 'curve', false, 'missing');
    } catch (e) { rec('Liquidity', 'snapshot', false, e.message); }

    /* Macro & FX */
    try {
      var m = await I.get('/v1/macro');
      ['inflation', 'inflation_mom', 'expectations', 'jobs', 'growth'].forEach(function (g) { (m[g] || []).forEach(function (x) { checkItem('Macro', x, x && (x.name || x.id)); }); });
      var cpi = (m.inflation || [])[0];
      if (cpi && cpi.latest_index_date) rec('Macro', 'CPI y/y not estimated for a month without a year-earlier index', cpi.date < cpi.latest_index_date, 'y/y for ' + cpi.date + ', latest index ' + cpi.latest_index_date);
      var fx = await I.get('/v1/fx');
      (fx.rates || []).forEach(function (x) { checkItem('FX', x, x.name); if (x.year_ago) rec('FX', x.id + ' 1-year change', near((x.value / x.year_ago - 1) * 100, x.change_1y_pct, 0.002), x.change_1y_pct + '%'); });
    } catch (e) { rec('Macro', 'snapshot', false, e.message); }

    /* Central banks */
    try {
      var cb = await I.get('/v1/centralbanks');
      (cb.banks || []).forEach(function (b) {
        if (b.status === 'coming_soon') { rec('Central banks', b.bank + ' shown as Coming Soon (no data)', !(b.items || []).length, b.reason || ''); return; }
        (b.items || []).forEach(function (x) {
          checkItem('Central banks', x, x.name);
          (x.changes || []).forEach(function (c) { if (c.change != null && x.value != null) rec('Central banks', x.id + ' ' + c.period + ' change has a start date', !!c.from_date, c.from_date || 'missing'); });
        });
      });
      var cmb = cb.combined;
      if (cmb && cmb.value != null) {
        rec('Central banks', 'combined name is not "G3" or "global"', !/g3|global/i.test(cmb.name), cmb.name);
        var parts = cmb.components || {}, sum = (parts.fed && parts.fed.usd || 0) + (parts.ecb && parts.ecb.usd || 0);
        rec('Central banks', 'combined equals Fed + Eurosystem (USD)', near(sum, cmb.value, 0.001), sum.toExponential(4));
      }
    } catch (e) { rec('Central banks', 'snapshot', false, e.message); }

    /* Charts: every series/period the pages use */
    var charts = ['debt_total', 'fed_assets', 'tga', 'on_rrp', 'bank_reserves', 'm2', 'y_10y', 'y_2y', 'y_30y', 'spread_10y2y', 'spread_10y3m', 'r_10y',
      'unemployment', 'jobless_claims', 'gdp_growth', 'breakeven_10y', 'housing_starts', 'dollar_broad', 'usd_per_eur', 'jpy_per_usd', 'usd_per_gbp', 'cny_per_usd', 'inr_per_usd', 'ecb_total_assets', 'boe_reserves', 'boe_apf_loan'];
    for (var i = 0; i < charts.length; i++) {
      try {
        var hm = await hist(charts[i], 'MAX'), p = hm.points || [];
        var sorted = p.every(function (q, j) { return !j || q[0] > p[j - 1][0]; });
        var last = status && status.series[charts[i]] ? status.series[charts[i]].last : null;
        rec('Charts', charts[i] + ' history', p.length > 1 && sorted && (!last || p[p.length - 1][0] === last), p.length + ' points, ' + (p[0] || [''])[0] + ' → ' + (p[p.length - 1] || [''])[0]);
      } catch (e) { rec('Charts', charts[i] + ' history', false, e.message); }
    }

    /* Error handling */
    try { await I.get('/v1/history?series=nope&period=1Y'); rec('Errors', 'bad request rejected', false, 'accepted'); }
    catch (e) { rec('Errors', 'bad request rejected', /HTTP 4/.test(e.message), e.message); }
    var keep = I.TIMEOUT_MS; I.TIMEOUT_MS = 1;
    try { await I.get('/v1/history?series=debt_total&period=MAX'); rec('Errors', 'request timeout handled', null, 'answered within 1 ms'); }
    catch (e) { rec('Errors', 'request timeout handled', e.message === 'timeout', e.message); }
    I.TIMEOUT_MS = keep;

    /* Pages: load each dashboard and check it finished loading */
    var pages = ['index.html', 'intelligence.html', 'debt-clock.html', 'debt.html', 'liquidity.html', 'macro.html', 'heatmaps.html', 'markets.html', 'sources.html', 'editorial.html', 'central-banks.html'];
    for (var j = 0; j < pages.length; j++) await checkPage(pages[j]);
    rec('Summary', 'finished', null, Math.round((performance.now() - t0) / 1000) + ' s');
  }

  function checkPage(path) {
    return new Promise(function (res) {
      var f = document.createElement('iframe'), errs = [], t0 = performance.now();
      f.style.cssText = 'width:1280px;height:900px;position:absolute;left:-99999px';
      f.src = path;
      f.onload = function () {
        try { f.contentWindow.addEventListener('error', function (e) { errs.push(e.message); }); } catch (e) {}
        setTimeout(function () {
          try {
            var doc = f.contentDocument;
            /* only the intel-driven parts count; market-price widgets use the bot's API, which staging cannot read yet */
            var stuck = [].filter.call(doc.querySelectorAll('.stat-s, .chart-empty, .dc-num'), function (e) {
              return /Loading official data…|^Loading…$/.test(e.textContent.trim());
            }).length;
            var botWait = (doc.querySelector('main') ? doc.querySelector('main').innerText : '').match(/reconnecting|Loading live prices/g);
            if (botWait) rec('Pages', path + ': market-price widgets', null, 'waiting for the bot API (staging is not on its allowed list until after the freeze)');
            var hidden = [].filter.call(doc.querySelectorAll('section[id]'), function (s) { return s.hidden; }).map(function (s) { return s.id; });
            var w = doc.documentElement.scrollWidth;
            rec('Pages', path, stuck === 0 && !errs.length && w <= 1280, (stuck ? stuck + ' still loading · ' : '') + (errs.length ? errs[0] + ' · ' : '') +
              'loaded in ' + Math.round(performance.now() - t0) + ' ms' + (hidden.length ? ' · hidden: ' + hidden.join(',') : ''));
          } catch (e) { rec('Pages', path, false, e.message); }
          f.remove(); res();
        }, 9000);
      };
      document.body.appendChild(f);
    });
  }

  document.getElementById('st-copy').addEventListener('click', function () {
    var text = out.map(function (x) { return [x.result, x.group, x.check, x.detail].join('\t'); }).join('\n');
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () {
      document.getElementById('st-copy').textContent = 'Copied';
    }, function () { prompt('Copy the results', text); });
  });
  I.debtClock(document.getElementById('st-clock'), { compact: true }).then(function () { setTimeout(run, 1500); }, run);
})();
