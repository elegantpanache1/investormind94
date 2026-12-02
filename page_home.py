PATH = 'index.html'
TITLE = 'InvestorMind94 | Live Markets, Crypto, Gold, PSX & UAE'
DESCRIPTION = ('Live prices and breaking market news for Bitcoin, gold, US stocks, the Pakistan Stock '
               'Exchange (KSE-100) and UAE markets, from @InvestorMind94 in Dubai.')

HEAD = '''<style>
.hero{padding:30px 0 4px}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:28px;align-items:end}
.hero h1{font-family:var(--serif);font-size:clamp(30px,4.4vw,50px);line-height:1.06;font-weight:700;letter-spacing:-.01em;text-wrap:balance}
.hero h1 em{color:var(--gold);font-style:italic}
.hero p{color:var(--muted2);max-width:58ch;margin-top:12px;font-size:16px}
.hero-ctas{display:flex;gap:10px;flex-wrap:wrap;justify-content:flex-end}
@media(max-width:820px){.hero-grid{grid-template-columns:1fr;gap:14px}.hero-ctas{justify-content:flex-start}.hero p{font-size:15px}}
@media(max-width:620px){.hero{padding-top:20px}.hero p{display:none}.hero-ctas{display:none}}
.t10 td{padding:11px 18px}
@media(max-width:620px){.t10 td{padding:10px 10px}.t10 .sym{display:none}}
.cal{height:460px}
</style>'''

BODY = '''
<section class="hero"><div class="wrap hero-grid">
  <div>
    <div class="eyebrow">Macro · Crypto · Gold · PSX · UAE</div>
    <h1>Global markets, <em>decoded</em> in real time.</h1>
    <p>Live prices, breaking news and market odds — the same feed that powers @InvestorMind94, with a link to every original source.</p>
  </div>
  <div class="hero-ctas">
    <a class="btn btn-gold" href="#wire">Live wire</a>
    <a class="btn btn-line" href="markets.html">All markets</a>
  </div>
</div></section>

<section class="sec" style="padding-top:18px" aria-labelledby="mk-h">
  <div class="wrap">
    <div class="sec-hd">
      <div><div class="eyebrow">Market overview</div><h2 class="h2" id="mk-h">Today&rsquo;s <em>markets</em></h2></div>
      <span class="mono muted" id="mk-upd" style="font-size:11px">Loading live prices…</span>
    </div>
    <div class="mkts collapsible" id="mkts"></div>
    <button class="btn btn-line mk-more" id="mk-more" type="button" aria-controls="mkts" aria-expanded="false">View all markets</button>
    <p class="note">Crypto: Binance (USDT, live). Gold and oil are front-month futures. Indices, yields, oil and DXY: Yahoo Finance, delayed up to 15 minutes.</p>
  </div>
</section>

<section class="sec" id="wire" style="padding-top:6px">
  <div class="wrap duo">
    <div class="panel">
      <div class="panel-hd">
        <div class="panel-title"><span class="live-dot"></span>InvestorMind Wire</div>
        <div class="tabs" role="tablist" aria-label="Filter the wire">
          <button class="tab on" data-kind="">All</button><button class="tab" data-kind="news">News</button>
          <button class="tab" data-kind="alert">Alerts</button><button class="tab" data-kind="odds">Odds</button>
        </div>
      </div>
      <ul class="wire" id="wire-list"><li class="empty">Loading the latest posts…</li></ul>
      <div class="panel-foot"><span>Updates every minute · headlines link to the original publisher</span><a class="more" href="news.html">View full wire →</a></div>
    </div>

    <div class="panel">
      <div class="panel-hd"><div class="panel-title">Top 10 crypto</div><a class="more" href="crypto.html">Rankings →</a></div>
      <table class="tbl t10" aria-label="Top 10 cryptocurrencies by market cap"><tbody id="t10"><tr><td class="empty" colspan="4">Loading…</td></tr></tbody></table>
      <div class="panel-foot"><span id="t10-upd">Source: CoinGecko</span><span>24h change</span></div>
    </div>
  </div>
</section>

<section class="sec" style="padding-top:10px" aria-labelledby="se-h">
  <div class="wrap">
    <div class="sec-hd"><div><div class="eyebrow">Fed &amp; sentiment</div><h2 class="h2" id="se-h">Market <em>mood</em></h2></div><a class="more" href="macro.html">Macro →</a></div>
    <div class="grid4" id="sent"></div>
  </div>
</section>

<section class="sec" aria-labelledby="ex-h">
  <div class="wrap">
    <div class="sec-hd"><div><div class="eyebrow">Explore</div><h2 class="h2" id="ex-h">Go deeper by <em>market</em></h2></div></div>
    <div class="explore">
      <a class="ex" href="crypto.html"><i>Crypto</i><b>Cryptocurrency</b><span>Prices, rankings, sentiment</span></a>
      <a class="ex" href="stocks.html"><i>Equities</i><b>US stocks</b><span>Indices, mega-caps, movers</span></a>
      <a class="ex" href="psx.html"><i>Pakistan</i><b>PSX &amp; KSE-100</b><span>Index, blue chips, rupee</span></a>
      <a class="ex" href="uae.html"><i>UAE</i><b>DFM &amp; ADX</b><span>Dubai and Abu Dhabi markets</span></a>
      <a class="ex" href="gold.html"><i>Commodities</i><b>Gold, silver &amp; oil</b><span>Futures, ratio, chart</span></a>
      <a class="ex" href="forex.html"><i>Currencies</i><b>Forex</b><span>Majors, USD/PKR, AED</span></a>
      <a class="ex" href="macro.html"><i>Research</i><b>Macro &amp; the Fed</b><span>Rate odds, yields, bets</span></a>
      <a class="ex" href="heatmaps.html"><i>Tools</i><b>Heatmaps &amp; screener</b><span>See the whole market</span></a>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="cal-h">
  <div class="wrap">
    <div class="sec-hd"><div><div class="eyebrow">This week</div><h2 class="h2" id="cal-h">Economic <em>calendar</em></h2></div><a class="more" href="calendar.html">Full calendar →</a></div>
    <div class="panel"><div class="cal tv tv-lazy" data-src="https://s3.tradingview.com/external-embedding/embed-widget-events.js"
      data-fallback="https://www.tradingview.com/economic-calendar/"
      data-config='{"colorTheme":"dark","isTransparent":true,"width":"100%","height":"100%","locale":"en","importanceFilter":"0,1","countryFilter":"us,eu,gb,cn,jp,ae,pk"}'></div></div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="follow">
      <div><h3>Never miss a market move.</h3><p>Price alerts, breaking news and Fed odds — posted the moment they happen on 𝕏 and Telegram.</p></div>
      <div class="follow-btns"><a class="btn btn-gold" href="https://x.com/InvestorMind94" target="_blank" rel="noopener">Follow on 𝕏</a>
      <a class="btn btn-line" href="https://t.me/investormind_94" target="_blank" rel="noopener">Join on Telegram</a></div>
    </div>
  </div>
</section>
'''

SCRIPTS = '''<script>
(function(){
  'use strict';
  var IM = window.IM;
  var KEYS = ['btc','eth','gold','sp500','kse100','us10y','oil','dxy'];
  var box = document.getElementById('mkts');
  box.innerHTML = IM.skeleton(['Bitcoin','Ethereum','Gold','S&P 500','KSE-100','US 10Y','WTI Crude','US Dollar']);
  IM.fillMarkets(box, KEYS, document.getElementById('mk-upd'));
  var more = document.getElementById('mk-more');
  more.addEventListener('click', function(){
    var open = box.classList.toggle('expanded');
    more.textContent = open ? 'Show fewer markets' : 'View all markets';
    more.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  var list = document.getElementById('wire-list'), kind = '', SHOW = 2, open = false;
  function loadWire(){
    IM.getJSON('/api/feed.json?limit=8'+(kind?'&kind='+kind:'')).then(function(d){
      var items = d.items||[];
      if (!items.length) { list.innerHTML = '<li class="empty">No posts here yet — check back soon.</li>'; return; }
      var extra = items.length - SHOW;
      list.innerHTML = items.slice(0, SHOW).map(IM.wireItem).join('') +
        (extra > 0 ? '<li class="wire-more"><button class="btn btn-line" type="button" aria-expanded="' + open + '">' +
          (open ? 'Show less ▴' : 'Show ' + extra + ' more ▾') + '</button></li>' +
          (open ? items.slice(SHOW).map(IM.wireItem).join('') : '') : '');
      var b = list.querySelector('.wire-more button');
      if (b) b.addEventListener('click', function () { open = !open; loadWire(); });
    }).catch(function(){ list.innerHTML = '<li class="empty">The live wire is reconnecting — posts will appear shortly.</li>'; });
  }
  document.querySelectorAll('#wire .tab').forEach(function(b){
    b.addEventListener('click',function(){
      document.querySelectorAll('#wire .tab').forEach(function(x){x.classList.remove('on');});
      b.classList.add('on'); kind=b.dataset.kind; open=false; loadWire();
    });
  });

  function loadTop10(){
    IM.getJSON('/api/top10.json').then(function(d){
      var items = d.items||[]; if(!items.length) throw new Error('empty');
      document.getElementById('t10').innerHTML = items.map(function(c){
        var dec = c.price >= 100 ? 0 : (c.price >= 1 ? 2 : 4);
        return '<tr><td class="rk">'+c.rank+'</td><td><div class="nm">'+IM.icon(c.image,c.symbol)+
               '<span>'+IM.esc(c.name)+' <span class="sym">'+IM.esc(c.symbol)+'</span></span></div></td>'+
               '<td class="r">$'+IM.fmt(c.price,dec)+'</td><td class="r">'+IM.pct(c.change_24h)+'</td></tr>';
      }).join('');
      document.getElementById('t10-upd').textContent = 'CoinGecko · ' + IM.gst(d.updated);
    }).catch(function(){ document.getElementById('t10').innerHTML = '<tr><td class="empty" colspan="4">Rankings are reconnecting…</td></tr>'; });
  }

  IM.sentiment(document.getElementById('sent'));
  loadWire(); loadTop10();
  setInterval(loadWire, 60000); setInterval(loadTop10, 300000);
})();
</script>'''
