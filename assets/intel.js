/* InvestorMind94 — intelligence pages: data from the intel service (official sources only).
   Never shows a number that did not come from the API; every figure carries its status, date and source. */
(function () {
  'use strict';
  var IM = window.IM = window.IM || {};
  var I = IM.intel = {};
  var meta = document.querySelector('meta[name="intel-api"]');
  I.API = meta ? meta.content.replace(/\/$/, '') : '';
  var mode = document.querySelector('meta[name="intel-mode"]');
  I.STAGING = !mode || mode.content !== 'production';
  /* true when at least one item carries a real value */
  I.has = function (items) {
    return (items || []).some(function (x) { return x && x.status !== 'unavailable' && x.value != null; });
  };
  /* production hides a section that has no real data yet; staging keeps it, marked */
  I.section = function (id, ok) {
    var s = document.getElementById(id);
    if (!s || ok) return;
    if (!I.STAGING) { s.hidden = true; return; }
    if (!s.querySelector('.stage-hide')) s.querySelector('.wrap').insertAdjacentHTML('afterbegin',
      '<div class="stage-hide">Staging only: this section is hidden on the live site until real data is connected.</div>');
  };

  I.TIMEOUT_MS = 12000;
  /* Data sections (data-intel) stay out of the layout until every request of the page has settled, then appear
     together: sections never collapse or jump in front of the reader (layout shift). A section the page marks
     as having no data stays hidden. Fallback: everything settles within the request timeout. */
  var pending = 0, revealed = false;
  function reveal() {
    if (revealed) return;
    revealed = true;
    [].forEach.call(document.querySelectorAll('[data-intel]'), function (sec) { sec.classList.add('intel-ready'); });
    document.documentElement.classList.add('intel-done');
  }
  function settle() { if (--pending <= 0) setTimeout(reveal, 0); }
  setTimeout(reveal, I.TIMEOUT_MS + 1000);
  window.addEventListener('load', function () { setTimeout(function () { if (pending <= 0) reveal(); }, 0); });
  I.get = function (path) {
    pending++;
    return I._get(path).then(function (d) { setTimeout(settle, 0); return d; }, function (e) { setTimeout(settle, 0); throw e; });
  };
  I._get = function (path) {
    if (!I.API) return Promise.reject(new Error('not_connected'));
    var ctl = window.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { if (ctl) ctl.abort(); }, I.TIMEOUT_MS);
    return fetch(I.API + path, { cache: 'no-store', signal: ctl ? ctl.signal : undefined }).then(function (r) {
      clearTimeout(t);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }, function (e) {
      clearTimeout(t);
      throw new Error(e && e.name === 'AbortError' ? 'timeout' : 'network');
    });
  };

  var LABEL = { actual: 'Official', derived: 'Calculated', estimated: 'Estimate', stale: 'Stale',
                unavailable: 'Unavailable', delayed: 'Delayed', paused: 'Paused' };
  I.badge = function (status) {
    var s = LABEL[status] ? status : 'unavailable';
    return '<span class="dstat dstat-' + s + '">' + LABEL[s] + '</span>';
  };

  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  I.date = function (d, freq) {
    if (!d) return '—';
    var p = String(d).split('-'), y = +p[0], m = +p[1], day = +p[2];
    if (freq === 'monthly') return MON[m - 1] + ' ' + y;
    if (freq === 'quarterly') return 'Q' + (Math.floor((m - 1) / 3) + 1) + ' ' + y;
    if (freq === 'annual') return 'FY ' + y;
    return day + ' ' + MON[m - 1] + ' ' + y + (freq === 'weekly' ? ' (week)' : '');
  };

  I.num = function (v, unit, short) {
    if (v == null || isNaN(v)) return '—';
    if (unit === 'usd') {
      if (!short) return '$' + Math.round(v).toLocaleString('en-US');
      return IM.big(v);
    }
    if (unit === 'percent') return Number(v).toFixed(2) + '%';
    if (unit === 'percentage points') return (v >= 0 ? '+' : '') + Number(v).toFixed(2) + ' pts';
    if (unit === 'count') return Math.round(v).toLocaleString('en-US');
    return Number(v).toLocaleString('en-US', { maximumFractionDigits: 2 });
  };

  var WHY = { insufficient_history: 'The source has not published the comparison period',
              previous_month_missing: 'Previous month not published by the source',
              no_data: 'Not available yet' };
  I.why = function (it) {
    if (!it) return 'Not available yet';
    if (it.reason && it.reason.indexOf('licence') === 0) return 'Waiting for the provider\u2019s permission';
    return WHY[it.reason] || 'Not available yet';
  };

  /* one figure as a card: label, value, status badge, observation date, source link */
  I.card = function (it, opt) {
    opt = opt || {};
    if (!it || it.status === 'unavailable' || it.value == null) {
      return '<div class="stat"><div class="stat-l">' + IM.esc(opt.label || (it && it.name) || '') + '</div>' +
        '<div class="stat-v muted">—</div><div class="stat-s">' + I.badge('unavailable') + ' ' + IM.esc(I.why(it)) + '</div></div>';
    }
    var src = it.source_url ? ' · <a class="src" href="' + IM.esc(it.source_url) + '" target="_blank" rel="noopener">Source</a>' : '';
    return '<div class="stat"><div class="stat-l">' + IM.esc(opt.label || it.name) + '</div>' +
      '<div class="stat-v">' + (opt.fmt ? opt.fmt(it.value) : I.num(it.value, it.unit, opt.short !== false)) + '</div>' +
      '<div class="stat-s">' + I.badge(it.status) + ' ' + IM.esc(opt.dateLabel || 'As of') + ' ' +
      IM.esc(I.date(it.date, /week/i.test(opt.dateLabel || '') ? null : it.freq)) + src + '</div>' + (opt.note ? '<div class="stat-s">' + opt.note + '</div>' : '') + '</div>';
  };

  I.waiting = function (el, msg) {
    el.innerHTML = '<div class="stat" style="grid-column:1/-1"><div class="stat-s">' +
      IM.esc(msg || 'This section shows verified official data only. It appears here as soon as the data service has confirmed the latest release.') +
      '</div></div>';
  };

  /* lightweight SVG line chart with crosshair tooltip */
  I.chart = function (el, points, opt) {
    opt = opt || {};
    if (!points || points.length < 2) { el.innerHTML = '<div class="chart-empty">Not enough history yet.</div>'; return; }
    var narrow = (el.clientWidth || 800) < 560;          // phones: smaller drawing so labels stay readable
    var W = narrow ? 400 : 800, H = narrow ? 230 : 260, L = 64, R = 14, T = 14, B = 28;
    var xs = points.map(function (p) { return Date.parse(p[0] + 'T00:00:00Z'); });
    var ys = points.map(function (p) { return p[1]; });
    var x0 = xs[0], x1 = xs[xs.length - 1], y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    var pad = (y1 - y0) * 0.08 || Math.abs(y1) * 0.02 || 1; y0 -= pad; y1 += pad;
    var X = function (t) { return L + (t - x0) / ((x1 - x0) || 1) * (W - L - R); };
    var Y = function (v) { return T + (y1 - v) / ((y1 - y0) || 1) * (H - T - B); };
    var fmt = opt.fmt || function (v) { return I.num(v, opt.unit, true); };
    var grid = '';
    for (var k = 0; k <= 4; k++) {
      var v = y0 + (y1 - y0) * k / 4, yy = Y(v).toFixed(1);
      grid += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + yy + '" y2="' + yy + '" class="ch-grid"/>' +
        '<text x="' + (L - 8) + '" y="' + (+yy + 4) + '" class="ch-ax" text-anchor="end">' + IM.esc(fmt(v)) + '</text>';
    }
    function shortDate(t, span) {
      var dt = new Date(t), m = MON[dt.getUTCMonth()];
      return span > 400 * 864e5 ? m + ' ' + dt.getUTCFullYear() : dt.getUTCDate() + ' ' + m + (span > 120 * 864e5 ? ' ' + String(dt.getUTCFullYear()).slice(2) : '');
    }
    function xTicks() {
      var n = narrow ? 3 : 5, out = '', span = x1 - x0;
      for (var k = 0; k < n; k++) {
        var t = x0 + span * k / (n - 1), anchor = k === 0 ? 'start' : k === n - 1 ? 'end' : 'middle';
        out += '<line class="ch-tick" x1="' + X(t).toFixed(1) + '" x2="' + X(t).toFixed(1) + '" y1="' + (H - B) + '" y2="' + (H - B + 4) + '"/>' +
          '<text x="' + X(t).toFixed(1) + '" y="' + (H - 8) + '" class="ch-ax" text-anchor="' + anchor + '">' + IM.esc(shortDate(t, span)) + '</text>';
      }
      return out;
    }
    var d = points.map(function (p, i) { return (i ? 'L' : 'M') + X(xs[i]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join('');
    var area = d + 'L' + X(x1).toFixed(1) + ' ' + (H - B) + 'L' + L + ' ' + (H - B) + 'Z';
    el.innerHTML = '<div class="chart"><svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + IM.esc(opt.label || 'Chart') + '">' +
      grid + '<path d="' + area + '" class="ch-area"/><path d="' + d + '" class="ch-line"/>' +
      xTicks() +
      '<line class="ch-x" y1="' + T + '" y2="' + (H - B) + '" x1="-10" x2="-10"/><circle class="ch-dot" r="4" cx="-10" cy="-10"/></svg>' +
      '<div class="ch-tip" hidden></div></div>';
    var svg = el.querySelector('svg'), tip = el.querySelector('.ch-tip'), xl = el.querySelector('.ch-x'), dot = el.querySelector('.ch-dot');
    function move(ev) {
      var r = svg.getBoundingClientRect(), cx = ((ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left) / r.width * W;
      var t = x0 + (cx - L) / (W - L - R) * (x1 - x0), best = 0;
      for (var i = 1; i < xs.length; i++) if (Math.abs(xs[i] - t) < Math.abs(xs[best] - t)) best = i;
      var px = X(xs[best]), py = Y(ys[best]);
      xl.setAttribute('x1', px); xl.setAttribute('x2', px); dot.setAttribute('cx', px); dot.setAttribute('cy', py);
      tip.hidden = false; tip.textContent = I.date(points[best][0]) + ' · ' + fmt(ys[best]);
      tip.style.left = Math.min(Math.max(px / W * 100, 8), 82) + '%';
    }
    svg.addEventListener('mousemove', move); svg.addEventListener('touchmove', move, { passive: true });
    svg.addEventListener('mouseleave', function () { tip.hidden = true; xl.setAttribute('x1', -10); xl.setAttribute('x2', -10); dot.setAttribute('cx', -10); });
  };

  /* period selector + history chart for one series. Periods the stored history cannot fill are disabled. */
  var DAYS = { '1M': 31, '3M': 92, '1Y': 366, '5Y': 1827 };
  I.historyChart = function (box, series, opt) {
    opt = opt || {};
    var periods = opt.periods || ['1M', '3M', '1Y', '5Y', 'MAX'], cur = opt.start || '1Y';
    box.innerHTML = '<div class="tabs per" role="tablist">' + periods.map(function (p) {
      return '<button type="button" data-p="' + p + '" disabled>' + p + '</button>';
    }).join('') + '</div><div class="ch-body"><div class="chart-empty">Loading…</div></div><div class="note ch-note"></div>';
    var body = box.querySelector('.ch-body'), note = box.querySelector('.ch-note'), cache = {};
    function empty() {
      body.innerHTML = '<div class="chart-empty">History is not available yet.</div>'; note.textContent = '';
      if (opt.onEmpty) opt.onEmpty();
    }
    function fetchP(p) {
      if (cache[p]) return Promise.resolve(cache[p]);
      return I.get('/v1/history?series=' + encodeURIComponent(series) + '&period=' + p).then(function (h) {
        if (h.status !== 'actual' || !h.points || h.points.length < 2) throw 0;
        return (cache[p] = h);
      });
    }
    function draw(p) {
      cur = p;
      box.querySelectorAll('.per button').forEach(function (b) { b.classList.toggle('on', b.dataset.p === p); });
      fetchP(p).then(function (h) {
        I.chart(body, h.points, { unit: h.unit, label: opt.label || h.name, fmt: opt.fmt });
        note.innerHTML = 'Source: <a class="src" href="' + IM.esc(h.source_url) + '" target="_blank" rel="noopener">' +
          IM.esc(opt.sourceName || 'official release') + '</a> · ' + h.points.length + ' observations, ' +
          IM.esc(I.date(h.points[0][0])) + ' to ' + IM.esc(I.date(h.points[h.points.length - 1][0]));
      }).catch(empty);
    }
    /* the full stored history decides which periods have enough data (start within 10% of the window) */
    fetchP('MAX').then(function (h) {
      var first = Date.parse(h.points[0][0] + 'T00:00:00Z'), last = Date.parse(h.points[h.points.length - 1][0] + 'T00:00:00Z'),
          span = (last - first) / 864e5, ok = {};
      periods.forEach(function (p) { ok[p] = p === 'MAX' || span >= DAYS[p] * 0.9; });
      box.querySelectorAll('.per button').forEach(function (b) {
        b.disabled = !ok[b.dataset.p];
        b.title = b.disabled ? 'Not enough history yet for this period' : '';
      });
      if (!ok[cur]) cur = periods.filter(function (p) { return ok[p] && p !== 'MAX'; }).pop() || 'MAX';
      draw(cur);
    }).catch(function () { empty(); });
    box.addEventListener('click', function (e) { var b = e.target.closest('.per button'); if (b && !b.disabled) draw(b.dataset.p); });
  };

  /* estimated debt counter: separate from the official figure, rounded to $1M, method shown */
  I.counter = function (el, c) {
    if (!c || c.status === 'unavailable') { el.innerHTML = '<div class="stat-s">' + I.badge('unavailable') + ' Counter not available.</div>'; return false; }
    var why = { insufficient_history: 'not enough history yet', official_data_stale: 'official data is out of date',
                debt_flat_or_falling: 'the debt is not rising on the 90-day trend (for example during a debt-limit period)' };
    var head = '<div class="stat-l">Estimated running total ' + I.badge(c.status === 'paused' ? 'paused' : 'estimated') + '</div>';
    var foot = '<div class="stat-s">' + IM.esc(c.method || '') + '</div>';
    if (c.status === 'paused') {
      el.innerHTML = head + '<div class="stat-v muted">Paused</div><div class="stat-s">Paused: ' + IM.esc(why[c.reason] || c.reason) + '.</div>' + foot;
      return true;
    }
    var r = c.usd_per_second, rates = [['second', r], ['minute', r * 60], ['hour', r * 3600], ['day', r * 86400],
                                        ['week', r * 604800], ['30 days', r * 2592000]];
    function money(v) { return v >= 1e9 ? IM.big(v) : '$' + Math.round(v).toLocaleString('en-US'); }
    el.innerHTML = head + '<div class="stat-v counter mono" aria-live="off"></div>' +
      '<div class="stat-s">Not an official figure. Based on the average daily change from ' + IM.esc(I.date(c.basis_from)) +
      ' to ' + IM.esc(I.date(c.anchor_date)) + ' (90 calendar days).</div>' +
      '<div class="rates">' + rates.map(function (x) { return '<div><span>Per ' + x[0] + '</span><b class="mono">≈ +' + money(x[1]) + '</b></div>'; }).join('') + '</div>' + foot;
    var v = el.querySelector('.counter'), round = c.round_to || 1e6;
    function tick() {
      var est = c.anchor_value + r * (Date.now() / 1000 - c.anchor_ts);
      v.textContent = '~$' + (Math.round(est / round) * round).toLocaleString('en-US');
    }
    tick(); setInterval(tick, 1000);
    return true;
  };

  /* yield curve: tenors on an evenly spaced axis; today vs. a year ago, each from ONE date */
  I.curve = function (el, now, ago) {
    if (!now || !now.values) { el.innerHTML = '<div class="chart-empty">Yield curve not available yet.</div>'; return; }
    var narrow = (el.clientWidth || 800) < 560, W = narrow ? 400 : 800, H = narrow ? 230 : 260, L = 48, R = 14, T = 14, B = 30;
    var all = now.values.concat(ago && ago.values ? ago.values : []);
    var y0 = Math.min.apply(null, all), y1 = Math.max.apply(null, all), pad = (y1 - y0) * 0.12 || 0.25; y0 -= pad; y1 += pad;
    var n = now.tenors.length, X = function (i) { return L + i / (n - 1) * (W - L - R); },
        Y = function (v) { return T + (y1 - v) / (y1 - y0) * (H - T - B); };
    var g = '';
    for (var k = 0; k <= 4; k++) { var v = y0 + (y1 - y0) * k / 4, yy = Y(v).toFixed(1);
      g += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + yy + '" y2="' + yy + '" class="ch-grid"/><text x="' + (L - 6) + '" y="' + (+yy + 4) + '" class="ch-ax" text-anchor="end">' + v.toFixed(2) + '%</text>'; }
    now.tenors.forEach(function (t, i) { if (!narrow || i % 2 === 0 || i === n - 1) g += '<text x="' + X(i).toFixed(1) + '" y="' + (H - 9) + '" class="ch-ax" text-anchor="middle">' + t.toUpperCase() + '</text>'; });
    function line(c, cls) { return '<path class="' + cls + '" d="' + c.values.map(function (v, i) { return (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1); }).join('') + '"/>' +
      c.values.map(function (v, i) { return '<circle class="' + cls + '-pt" r="3" cx="' + X(i).toFixed(1) + '" cy="' + Y(v).toFixed(1) + '"><title>' + c.tenors[i].toUpperCase() + ': ' + v.toFixed(2) + '%</title></circle>'; }).join(''); }
    el.innerHTML = '<div class="chart"><svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="US Treasury yield curve">' + g +
      (ago && ago.values ? line(ago, 'cv-ago') : '') + line(now, 'cv-now') + '</svg></div>' +
      '<div class="cv-key"><span class="cv-k now"></span>' + IM.esc(I.date(now.date)) +
      (ago && ago.values ? ' <span class="cv-k ago"></span>' + IM.esc(I.date(ago.date)) : '') + '</div>';
  };

  /* ── Live US debt clock ─────────────────────────────────────────────────────────────
     Estimate = latest official Debt to the Penny total + 90-day average change per second x seconds since
     the official record date (21:00 UTC). Absolute time, so a page refresh never resets it. Runs fully in the
     browser; the official data is re-checked every 10 minutes and the clock re-anchors when Treasury publishes. */
  function digitsHTML(str) {
    return str.split('').map(function (ch) {
      return /\d/.test(ch) ? '<span class="dg"><span>' + ch + '</span></span>' : '<span class="sep">' + ch + '</span>';
    }).join('');
  }
  I.debtClock = function (el, opt) {
    opt = opt || {};
    var c = null, official = null, timer = null, shown = '';
    el.classList.add('dclock', opt.compact ? 'dclock-sm' : 'dclock-lg');
    el.innerHTML = '<div class="dc-label"><span class="dc-live"><i></i>LIVE ESTIMATE</span> Not an official real-time figure</div>' +
      '<div class="dc-num mono" aria-live="off" role="img" aria-label="Live estimate of the US national debt (not an official real-time figure)"></div><div class="dc-sub"></div>' + (opt.compact ? '' : '<div class="rates dc-rates"></div>') +
      '<div class="dc-prec">Whole-dollar digits move for animation only. They are not a real-time measurement: the Treasury publishes the official total once a day.</div>';
    var num = el.querySelector('.dc-num'), sub = el.querySelector('.dc-sub'), rates = el.querySelector('.dc-rates');
    function valueNow() { return c.anchor_value + c.usd_per_second * (Date.now() / 1000 - c.anchor_ts); }
    function paint() {
      var v = Math.round(valueNow()), str = '$' + v.toLocaleString('en-US');
      num.setAttribute('aria-label', 'Estimated US national debt ' + str);
      if (str.length !== shown.length) { num.innerHTML = digitsHTML(str); shown = str; return; }
      var spans = num.children;
      for (var i = 0; i < str.length; i++) {
        if (str[i] !== shown[i] && spans[i] && spans[i].classList.contains('dg')) {
          spans[i].innerHTML = '<span class="roll">' + str[i] + '</span>';
        }
      }
      shown = str;
    }
    function render() {
      if (timer) { clearInterval(timer); timer = null; }
      if (!c || c.status === 'unavailable') {
        num.textContent = '—'; sub.innerHTML = I.badge('unavailable') + ' The live estimate is not available right now.'; return;
      }
      var offTxt = official && official.value != null ? 'Official total ' + IM.big(official.value) + ' on ' + IM.esc(I.date(official.date)) +
        ' · <a class="src" href="' + IM.esc(official.source_url) + '" target="_blank" rel="noopener">US Treasury</a>' : '';
      if (c.status === 'paused') {
        var why = { insufficient_history: 'not enough history', official_data_stale: 'the official data is out of date',
                    debt_flat_or_falling: 'the debt is not rising on the 90-day trend (for example during a debt-limit period)' };
        num.innerHTML = digitsHTML('$' + Math.round(c.anchor_value).toLocaleString('en-US'));
        sub.innerHTML = I.badge('paused') + ' Paused: ' + IM.esc(why[c.reason] || c.reason) + '. Showing the latest official total. ' + offTxt;
        if (rates) rates.innerHTML = '';
        return;
      }
      var r = c.usd_per_second;
      sub.innerHTML = '≈ +' + IM.big(r * 86400) + ' a day, based on the average change from ' + IM.esc(I.date(c.basis_from)) + ' to ' +
        IM.esc(I.date(c.anchor_date)) + ' (90 days). ' + offTxt;
      if (rates) {
        var list = [['second', r], ['minute', r * 60], ['hour', r * 3600], ['day', r * 86400], ['week', r * 604800], ['30 days', r * 2592000]];
        rates.innerHTML = list.map(function (x) {
          return '<div><span>Per ' + x[0] + '</span><b class="mono">+' + (x[1] >= 1e9 ? IM.big(x[1]) : '$' + Math.round(x[1]).toLocaleString('en-US')) + '</b></div>';
        }).join('');
      }
      shown = ''; paint(); timer = setInterval(paint, 1000);
    }
    function load() {
      return I.get('/v1/debt').then(function (d) {
        var nc = d.counter, changed = !c || !nc || nc.anchor_date !== c.anchor_date || nc.status !== c.status;
        official = (d.official || [])[0] || null;
        if (changed) { c = nc; render(); }
        if (opt.onData) opt.onData(d);
        return d;
      });
    }
    var first = load().catch(function () { c = null; render(); });
    setInterval(function () { if (!document.hidden) load().catch(function () {}); }, 600000);
    document.addEventListener('visibilitychange', function () { if (!document.hidden) load().catch(function () {}); });
    return first;
  };

  /* ── Share: branded, timestamped summary image for X and Telegram (made in the browser) ── */
  I.share = function (title, rows, note) {
    var W = 1200, H = 675, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var g = cv.getContext('2d'), now = new Date();
    var grd = g.createRadialGradient(W * 0.75, -100, 50, W * 0.6, H * 0.4, 900);
    grd.addColorStop(0, '#2a1f0c'); grd.addColorStop(1, '#080604'); g.fillStyle = grd; g.fillRect(0, 0, W, H);
    g.fillStyle = '#c9a84c'; g.fillRect(0, 0, W, 6); g.fillRect(0, H - 6, W, 6);
    g.font = '800 26px "Space Grotesk", sans-serif'; g.fillStyle = '#c9a84c'; g.fillText('INVESTORMIND', 56, 62);
    g.font = '500 20px "DM Mono", monospace'; g.fillStyle = '#a3957a'; g.textAlign = 'right';
    g.fillText(now.toLocaleString('en-GB', { timeZone: 'Asia/Dubai', day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' GST', W - 56, 62);
    g.textAlign = 'left'; g.font = '700 50px "Playfair Display", serif'; g.fillStyle = '#f0ebe0'; g.fillText(title, 56, 140);
    var y = 210, colW = (W - 112) / 2;
    rows.slice(0, 6).forEach(function (r, i) {
      var x = 56 + (i % 2) * colW, yy = y + Math.floor(i / 2) * 130;
      g.font = '500 19px "DM Mono", monospace'; g.fillStyle = '#a3957a'; g.fillText(r[0].toUpperCase(), x, yy);
      g.font = '700 46px "Space Grotesk", sans-serif'; g.fillStyle = r[2] === 'estimate' ? '#e8c97a' : '#f0ebe0'; g.fillText(r[1], x, yy + 52);
      if (r[3]) { g.font = '500 17px "DM Mono", monospace'; g.fillStyle = '#c2b494'; g.fillText(r[3], x, yy + 82); }
    });
    g.font = '500 17px "DM Mono", monospace'; g.fillStyle = '#a3957a';
    g.fillText(note || 'Sources: US Treasury, Federal Reserve via FRED. Estimates are labelled.', 56, H - 40);
    g.textAlign = 'right'; g.fillStyle = '#c9a84c'; g.font = '700 20px "Space Grotesk", sans-serif'; g.fillText('investormind94.com · @InvestorMind94', W - 56, H - 40);
    return new Promise(function (res) { cv.toBlob(function (b) { res(b); }, 'image/png'); });
  };
  I.shareButton = function (btn, build) {
    btn.addEventListener('click', function () {
      var spec = build(); if (!spec) return;
      I.share(spec.title, spec.rows, spec.note).then(function (blob) {
        var name = 'investormind94-' + spec.slug + '-' + new Date().toISOString().slice(0, 16).replace(/[:T]/g, '') + '.png';
        var file = new File([blob], name, { type: 'image/png' });
        var text = spec.text + ' ' + location.href.split('#')[0] + ' via @InvestorMind94';
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          navigator.share({ files: [file], text: text }).catch(function () {});
          return;
        }
        var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
        setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
        var box = btn.parentNode.querySelector('.share-links');
        if (box) box.innerHTML = 'Image saved. Post it with: <a class="src" target="_blank" rel="noopener" href="https://x.com/intent/post?text=' +
          encodeURIComponent(text) + '">X</a> · <a class="src" target="_blank" rel="noopener" href="https://t.me/share/url?url=' +
          encodeURIComponent(location.href.split('#')[0]) + '&text=' + encodeURIComponent(spec.text) + '">Telegram</a>';
      });
    });
  };

  I.footer = function (el, data) {
    if (!el || !data) return;
    el.innerHTML = (data.fred_notice ? IM.esc(data.fred_notice) + ' <a class="src" href="https://fred.stlouisfed.org/docs/api/terms_of_use.html" target="_blank" rel="noopener">FRED terms</a>. ' : '') +
      'Data checked ' + IM.esc((data.generated_at || '').replace('T', ' ').replace('Z', ' UTC')) + '.';
  };
})();
