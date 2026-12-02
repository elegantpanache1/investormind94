"""All InvestorMind94 pages. Each entry: path, title, description, body (+ head/scripts)."""
import re
from pathlib import Path
from build import page_hd, tv
import page_home

TVT = {'colorTheme': 'dark', 'isTransparent': True, 'locale': 'en'}


def T(**kw):
    d = dict(TVT)
    d.update(kw)
    return d


def cards_section(eyebrow, title, keys, note, sid='mk'):
    return f'''<section class="sec" style="padding-top:18px"><div class="wrap">
<div class="sec-hd"><div><div class="eyebrow">{eyebrow}</div><h2 class="h2">{title}</h2></div><span class="mono muted" id="{sid}-upd" style="font-size:11px">Loading live prices…</span></div>
<div class="mkts" id="{sid}">{''}</div><p class="note">{note}</p></div></section>'''


def fill(sid, keys, names):
    return (f"<script>(function(){{var el=document.getElementById('{sid}');el.innerHTML=IM.skeleton({names!r});"
            f"IM.fillMarkets(el,{keys!r},document.getElementById('{sid}-upd'));}})();</script>")


YF_NOTE = 'Source: Yahoo Finance — delayed up to 15 minutes; gold, silver and oil are front-month futures, not spot.'
FX_NOTE = 'Source: Yahoo Finance — indicative rates, may be delayed. USD/AED is pegged at 3.6725 by the UAE Central Bank.'


def panel(title, inner, foot=''):
    f = f'<div class="panel-foot">{foot}</div>' if foot else ''
    return f'<div class="panel"><div class="panel-hd"><div class="panel-title">{title}</div></div>{inner}{f}</div>'


def sec(inner, pt=''):
    return f'<section class="sec"{pt}><div class="wrap">{inner}</div></section>'


def hd2(eyebrow, title, more=''):
    return f'<div class="sec-hd"><div><div class="eyebrow">{eyebrow}</div><h2 class="h2">{title}</h2></div>{more}</div>'


ALL = []


def add(path, title, desc, body, head='', scripts=''):
    ALL.append({'path': path, 'title': title, 'description': desc, 'body': body, 'head': head, 'scripts': scripts})


# ── Home ──────────────────────────────────────────────────
add(page_home.PATH, page_home.TITLE, page_home.DESCRIPTION, page_home.BODY, page_home.HEAD, page_home.SCRIPTS)

# ── Global overview ──────────────────────────────────────
ALL_KEYS = ['btc', 'eth', 'gold', 'silver', 'oil', 'brent', 'sp500', 'nasdaq', 'dow', 'vix', 'kse100',
            'us10y', 'us30y', 'dxy', 'eurusd', 'usdpkr']
ALL_NAMES = ['Bitcoin', 'Ethereum', 'Gold', 'Silver', 'WTI Crude', 'Brent Crude', 'S&P 500', 'Nasdaq', 'Dow Jones', 'VIX',
             'KSE-100', 'US 10Y', 'US 30Y', 'US Dollar', 'EUR/USD', 'USD/PKR']
clock = '''<div class="grid3" id="clock" style="grid-template-columns:repeat(5,minmax(0,1fr))"></div>
<style>@media(max-width:900px){#clock{grid-template-columns:repeat(2,minmax(0,1fr))!important}}</style>'''
add('markets.html', 'Global Market Overview — Live Prices & Market Hours | InvestorMind94',
    'Live overview of global markets: crypto, US indices, KSE-100, gold, oil, Treasury yields and forex, with exchange hours in Dubai time.',
    page_hd('Markets', 'Global market <em>overview</em>', 'Every market we track on one page — live where the source allows, clearly marked where delayed.', 'Global overview') +
    cards_section('All markets', 'Live <em>prices</em>', ALL_KEYS, 'Crypto: Binance (USDT, live). ' + YF_NOTE) +
    sec(hd2('Global market clock', 'Who is <em>trading</em> now') + clock +
        '<p class="note">Local time at each exchange, regular sessions only. Countdowns skip weekends but not public holidays.</p>', ' id="clock-sec"') +
    sec(hd2('TradingView', 'Market <em>overview</em> chart') +
        '<div class="panel">' + tv('market-overview', T(width='100%', height='100%', showChart=True, dateRange='1D', tabs=[
            {'title': 'Indices', 'symbols': [{'s': 'FOREXCOM:SPXUSD', 'd': 'S&P 500'}, {'s': 'FOREXCOM:NSXUSD', 'd': 'Nasdaq 100'},
                                              {'s': 'FOREXCOM:DJI', 'd': 'Dow 30'}, {'s': 'INDEX:NKY', 'd': 'Nikkei 225'}, {'s': 'INDEX:DEU40', 'd': 'DAX'}]},
            {'title': 'Commodities', 'symbols': [{'s': 'TVC:GOLD', 'd': 'Gold'}, {'s': 'TVC:SILVER', 'd': 'Silver'},
                                                  {'s': 'TVC:USOIL', 'd': 'WTI'}, {'s': 'TVC:UKOIL', 'd': 'Brent'}]},
            {'title': 'Crypto', 'symbols': [{'s': 'BINANCE:BTCUSDT', 'd': 'BTC/USDT'}, {'s': 'BINANCE:ETHUSDT', 'd': 'ETH/USDT'},
                                             {'s': 'CRYPTOCAP:BTC.D', 'd': 'BTC dominance'}]},
            {'title': 'Bonds', 'symbols': [{'s': 'TVC:US10Y', 'd': 'US 10Y'}, {'s': 'TVC:US02Y', 'd': 'US 2Y'}, {'s': 'TVC:US30Y', 'd': 'US 30Y'}]}]),
            560, 'https://www.tradingview.com/markets/') + '</div>'),
    scripts=fill('mk', ALL_KEYS, ALL_NAMES) + '''<script>(function(){
var el=document.getElementById('clock');
function run(){el.innerHTML=IM.EXCHANGES.map(function(x){var c=IM.nextChange(x);
 var t=new Date().toLocaleTimeString('en-GB',{timeZone:x.tz,hour:'2-digit',minute:'2-digit'});
 return '<div class="stat"><div class="stat-l">'+x.label+' · '+x.city+'</div><div class="stat-v">'+t+'</div><div class="stat-s"><span class="'+(c.open?'up':'muted')+'">● '+(c.open?'Open':'Closed')+'</span></div><div class="stat-s">'+(c.open?'Closes in ':'Opens in ')+IM.dur(c.mins)+'</div></div>';}).join('');}
run();setInterval(run,30000);})();</script>''')

# ── Crypto ───────────────────────────────────────────────
add('crypto.html', 'Crypto Prices Today — Bitcoin, Ethereum & Top 10 | InvestorMind94',
    'Live Bitcoin and Ethereum prices from Binance, top 10 cryptocurrencies by market cap, BTC dominance and the Crypto Fear & Greed Index.',
    page_hd('Digital assets', '<em>Crypto</em> markets', 'Live BTC and ETH from Binance, rankings from CoinGecko, sentiment from the Fear &amp; Greed Index.', 'Crypto') +
    cards_section('Majors', 'Bitcoin &amp; <em>Ethereum</em>', ['btc', 'eth'], 'Source: Binance spot (USDT pairs), updated every minute.') +
    sec(hd2('Sentiment', 'Market <em>mood</em>') + '<div class="grid3" id="sentiment"><div class="stat"><div class="stat-l">Loading sentiment…</div></div></div>', ' id="sentiment-sec"') +
    sec(hd2('Rankings', 'Top 10 by <em>market cap</em>') +
        '<div class="panel"><div class="tbl-wrap"><table class="tbl"><thead><tr><th>#</th><th>Asset</th><th class="r">Price</th><th class="r hide-sm">1h</th>'
        '<th class="r">24h</th><th class="r hide-sm">7d</th><th class="r hide-sm">Market cap</th></tr></thead><tbody id="t10"><tr><td colspan="7" class="empty">Loading…</td></tr></tbody></table></div>'
        '<div class="panel-foot"><span id="t10-upd">Source: CoinGecko</span><span>Tokenized real-world assets excluded</span></div></div>') +
    sec(hd2('Screener', 'Full crypto <em>market</em>') + '<div class="panel">' + tv('screener', T(width='100%', height='100%', defaultColumn='overview', screener_type='crypto_mkt', displayCurrency='USD'), 560, 'https://www.tradingview.com/crypto-coins-screener/') + '</div>') +
    sec(hd2('Coming next', 'ETF <em>flows</em>') + '<div class="panel panel-body"><span class="soon">Coming soon</span><p class="lead" style="margin-top:10px">Daily Bitcoin and Ethereum ETF inflows and outflows. We will add this once a reliable free data source is in place — we won\'t show estimated numbers.</p></div>'),
    scripts=fill('mk', ['btc', 'eth'], ['Bitcoin', 'Ethereum']) + '''<script>(function(){
function t10(){IM.getJSON('/api/top10.json').then(function(d){var it=d.items||[];if(!it.length)throw 0;
 document.getElementById('t10').innerHTML=it.map(function(c){var dec=c.price>=100?0:(c.price>=1?2:4);
 return '<tr><td class="rk">'+c.rank+'</td><td><div class="nm">'+IM.icon(c.image,c.symbol)+'<span>'+IM.esc(c.name)+' <span class="sym">'+IM.esc(c.symbol)+'</span></span></div></td><td class="r">$'+IM.fmt(c.price,dec)+'</td><td class="r hide-sm">'+IM.pct(c.change_1h)+'</td><td class="r">'+IM.pct(c.change_24h)+'</td><td class="r hide-sm">'+IM.pct(c.change_7d)+'</td><td class="r hide-sm">'+IM.big(c.market_cap)+'</td></tr>';}).join('');
 document.getElementById('t10-upd').textContent='Source: CoinGecko · '+IM.gst(d.updated);}).catch(function(){document.getElementById('t10').innerHTML='<tr><td colspan="7" class="empty">Rankings are reconnecting…</td></tr>';});}
function mood(){IM.getJSON('/api/macro.json').then(function(d){var f=d.fear_greed,g=d.crypto_global,h='';
 if(f)h+='<div class="stat"><div class="stat-l">Fear &amp; Greed index</div><div class="stat-v">'+f.value+' <span style="font-size:16px" class="muted">/ 100</span></div><div class="gauge"><i style="left:'+f.value+'%"></i></div><div class="stat-s">'+IM.esc(f.label)+' · alternative.me</div></div>';
 if(g){h+='<div class="stat"><div class="stat-l">Bitcoin dominance</div><div class="stat-v">'+g.btc_dominance.toFixed(1)+'%</div><div class="stat-s">'+(g.eth_dominance!=null?'ETH '+g.eth_dominance.toFixed(1)+'% · ':'')+IM.esc(g.source||'CoinGecko')+'</div></div>';
  h+='<div class="stat"><div class="stat-l">Total crypto market cap</div><div class="stat-v">'+IM.big(g.total_market_cap)+'</div><div class="stat-s">'+IM.pct(g.mcap_change_24h)+' 24h · Vol '+IM.big(g.total_volume)+'</div></div>';}
 document.getElementById('sentiment').innerHTML=h||'<p class="muted">Sentiment data is reconnecting…</p>';}).catch(function(){document.getElementById('sentiment').innerHTML='<p class="muted">Sentiment data is reconnecting…</p>';});}
t10();mood();setInterval(t10,300000);setInterval(mood,120000);})();</script>''')

# ── US stocks ─────────────────────────────────────────────
MEGA = [['NASDAQ:NVDA', 'Nvidia'], ['NASDAQ:AAPL', 'Apple'], ['NASDAQ:MSFT', 'Microsoft'], ['NASDAQ:AMZN', 'Amazon'],
        ['NASDAQ:GOOGL', 'Alphabet'], ['NASDAQ:META', 'Meta'], ['NASDAQ:TSLA', 'Tesla'], ['NASDAQ:AVGO', 'Broadcom'],
        ['NYSE:BRK.B', 'Berkshire'], ['NYSE:JPM', 'JPMorgan']]
add('stocks.html', 'US Stock Market Today — S&P 500, Nasdaq, Dow | InvestorMind94',
    'Live S&P 500, Nasdaq and Dow Jones, the VIX, mega-cap stocks, top gainers and losers, and the S&P 500 sector heatmap.',
    page_hd('US equities', 'US stock <em>markets</em>', 'Indices and volatility from Yahoo Finance, mega-caps and movers from TradingView.', 'US stocks') +
    cards_section('Indices', 'Major <em>indices</em>', ['sp500', 'nasdaq', 'dow', 'vix'], YF_NOTE) +
    f'<section class="sec" id="megacaps"><div class="wrap">' + hd2('Mega-caps', 'The stocks that move the <em>index</em>') +
    '<div class="panel">' + tv('market-quotes', T(width='100%', height='100%', symbolsGroups=[{'name': 'Mega-caps', 'symbols': [{'name': s, 'displayName': n} for s, n in MEGA]}]), 520,
                              'https://www.tradingview.com/markets/stocks-usa/market-movers-large-cap/') + '</div></div></section>' +
    sec(hd2('Movers', 'Top gainers &amp; <em>losers</em>') + '<div class="panel">' + tv('hotlists', T(exchange='US', dateRange='1D', showChart=True, width='100%', height='100%', showSymbolLogo=True), 560, 'https://www.tradingview.com/markets/stocks-usa/market-movers-gainers/') + '</div>') +
    sec(hd2('Sectors', 'S&amp;P 500 <em>heatmap</em>', '<a class="more" href="heatmaps.html">All heatmaps →</a>') + '<div class="panel">' + tv('stock-heatmap', T(exchanges=[], dataSource='SPX500', grouping='sector', blockSize='market_cap_basic', blockColor='change', hasTopBar=False, isZoomEnabled=True, width='100%', height='100%'), 520, 'https://www.tradingview.com/heatmap/stock/') + '</div>'),
    scripts=fill('mk', ['sp500', 'nasdaq', 'dow', 'vix'], ['S&P 500', 'Nasdaq', 'Dow Jones', 'VIX']))

# ── Pakistan PSX ──────────────────────────────────────────
PSX = [['OGDC', 'OGDC'], ['UBL', 'UBL'], ['MEBL', 'Meezan Bank'], ['MARI', 'Mari Energies'], ['FFC', 'Fauji Fertilizer'], ['LUCK', 'Lucky Cement'],
       ['PPL', 'Pakistan Petroleum'], ['MCB', 'MCB Bank'], ['HBL', 'HBL'], ['ENGROH', 'Engro Holdings'], ['NBP', 'National Bank'], ['FATIMA', 'Fatima Fertilizer']]
add('psx.html', 'PSX Today — KSE-100 Index & Pakistan Blue Chips | InvestorMind94',
    'KSE-100 index level, Pakistan blue-chip stocks, USD/PKR and PSX trading hours, with Pakistan market news from the InvestorMind Wire.',
    page_hd('Pakistan Stock Exchange', 'PSX &amp; <em>KSE-100</em>', 'Trading hours Mon–Fri 09:30–15:30 PKT (08:30–14:30 Dubai). Index data may be delayed.', 'Pakistan PSX') +
    cards_section('Pakistan', 'Index &amp; <em>rupee</em>', ['kse100', 'usdpkr'], 'Source: Yahoo Finance — delayed. If the KSE-100 feed is unavailable, use the chart below.') +
    sec(hd2('Chart', 'KSE-100 <em>chart</em>') + '<div class="panel">' + tv('symbol-overview', T(symbols=[['KSE-100', 'PSX:KSE100|1M']], chartOnly=False, width='100%', height='100%', showVolume=False, chartType='area', lineColor='#c9a84c', topColor='rgba(201,168,76,0.25)', bottomColor='rgba(201,168,76,0)'), 420, 'https://www.tradingview.com/symbols/PSX-KSE100/') + '</div>') +
    f'<section class="sec" id="bluechips"><div class="wrap">' + hd2('Blue chips', 'Largest PSX <em>companies</em>') +
    '<div class="panel">' + tv('market-quotes', T(width='100%', height='100%', symbolsGroups=[{'name': 'PSX large caps', 'symbols': [{'name': 'PSX:' + s, 'displayName': n} for s, n in PSX]}]), 600, 'https://www.tradingview.com/markets/stocks-pakistan/market-movers-large-cap/') +
    '</div><p class="note">Prices in PKR via TradingView. Largest companies by market cap on PSX.</p></div></section>' +
    sec(hd2('News', 'Pakistan market <em>news</em>', '<a class="more" href="news.html#pakistan">All →</a>') + '<div class="panel"><ul class="wire" id="pk-wire"><li class="empty">Loading…</li></ul></div>'),
    scripts=fill('mk', ['kse100', 'usdpkr'], ['KSE-100', 'USD/PKR']) + '''<script>IM.getJSON('/api/feed.json?limit=6&category=PAKISTAN').then(function(d){var it=d.items||[];document.getElementById('pk-wire').innerHTML=it.length?it.map(IM.wireItem).join(''):'<li class="empty">No Pakistan stories in the last 30 days yet.</li>';}).catch(function(){document.getElementById('pk-wire').innerHTML='<li class="empty">News is reconnecting…</li>';});</script>''')

# ── UAE ──────────────────────────────────────────────────
UAE = [['DFM:EMAAR', 'Emaar Properties'], ['DFM:EMIRATESNBD', 'Emirates NBD'], ['DFM:DEWA', 'DEWA'], ['DFM:DIB', 'Dubai Islamic Bank'],
       ['ADX:IHC', 'International Holding Co.'], ['ADX:ADNOCGAS', 'ADNOC Gas'], ['ADX:FAB', 'First Abu Dhabi Bank'], ['ADX:ETISALAT', 'e& (Etisalat)'],
       ['ADX:ADCB', 'ADCB'], ['ADX:ADNOCDRILL', 'ADNOC Drilling'], ['ADX:ALDAR', 'Aldar Properties'], ['ADX:ADIB', 'Abu Dhabi Islamic Bank']]
add('uae.html', 'UAE Stock Markets Today — DFM & ADX | InvestorMind94',
    'Dubai Financial Market (DFM) and Abu Dhabi Securities Exchange (ADX) indices, the largest UAE stocks, trading hours and UAE market news.',
    page_hd('United Arab Emirates', 'UAE <em>markets</em>', 'DFM and ADX trade Monday–Friday, 10:00–15:00 Dubai time. The dirham is pegged to the US dollar at 3.6725.', 'UAE markets') +
    sec(hd2('Indices', 'DFM &amp; <em>ADX</em>') + '<div class="grid2">' +
        '<div class="panel">' + tv('symbol-overview', T(symbols=[['DFM General Index', 'DFM:DFMGI|1M']], width='100%', height='100%', chartType='area', lineColor='#c9a84c', topColor='rgba(201,168,76,0.25)', bottomColor='rgba(201,168,76,0)'), 380, 'https://www.tradingview.com/symbols/DFM-DFMGI/') + '</div>' +
        '<div class="panel">' + tv('symbol-overview', T(symbols=[['FTSE ADX General', 'ADX:FADGI|1M']], width='100%', height='100%', chartType='area', lineColor='#c9a84c', topColor='rgba(201,168,76,0.25)', bottomColor='rgba(201,168,76,0)'), 380, 'https://www.tradingview.com/symbols/ADX-FADGI/') + '</div></div>', ' style="padding-top:18px"') +
    f'<section class="sec" id="stocks"><div class="wrap">' + hd2('Largest companies', 'UAE <em>blue chips</em>') +
    '<div class="panel">' + tv('market-quotes', T(width='100%', height='100%', symbolsGroups=[{'name': 'UAE large caps', 'symbols': [{'name': s, 'displayName': n} for s, n in UAE]}]), 600, 'https://www.tradingview.com/markets/stocks-uae/market-movers-large-cap/') +
    '</div><p class="note">Prices in AED via TradingView; some UAE quotes may be delayed.</p></div></section>' +
    sec(hd2('News', 'UAE market <em>news</em>', '<a class="more" href="news.html#uae">All →</a>') + '<div class="panel"><ul class="wire" id="ae-wire"><li class="empty">Loading…</li></ul></div>'),
    scripts='''<script>IM.getJSON('/api/feed.json?limit=6&category=UAE').then(function(d){var it=d.items||[];document.getElementById('ae-wire').innerHTML=it.length?it.map(IM.wireItem).join(''):'<li class="empty">No UAE stories in the last 30 days yet.</li>';}).catch(function(){document.getElementById('ae-wire').innerHTML='<li class="empty">News is reconnecting…</li>';});</script>''')

# ── Gold & commodities ───────────────────────────────────
add('gold.html', 'Gold, Silver & Oil Prices Today | InvestorMind94',
    'Gold and silver futures, WTI and Brent crude, the gold-to-silver ratio and a live gold chart.',
    page_hd('Commodities', 'Gold, silver &amp; <em>oil</em>', 'Front-month futures prices from Yahoo Finance (COMEX, NYMEX, ICE), delayed up to 15 minutes.', 'Gold &amp; commodities') +
    cards_section('Metals &amp; energy', 'Commodity <em>prices</em>', ['gold', 'silver', 'oil', 'brent'], YF_NOTE) +
    sec(hd2('Ratio', 'Gold / silver <em>ratio</em>') + '<div class="grid3"><div class="stat"><div class="stat-l">Gold ÷ silver</div><div class="stat-v" id="gsr">—</div><div class="stat-s">Ounces of silver per ounce of gold (futures)</div></div>'
        '<div class="stat"><div class="stat-l">US Dollar (DXY)</div><div class="stat-v" id="dxy">—</div><div class="stat-s">A weaker dollar usually supports gold</div></div>'
        '<div class="stat"><div class="stat-l">US 10Y yield</div><div class="stat-v" id="y10">—</div><div class="stat-s">Higher real yields usually weigh on gold</div></div></div>') +
    sec(hd2('Chart', 'Gold <em>chart</em>') + '<div class="panel">' + tv('advanced-chart', T(symbol='TVC:GOLD', interval='D', timezone='Asia/Dubai', theme='dark', style='1', autosize=True, allow_symbol_change=True, hide_side_toolbar=True), 520, 'https://www.tradingview.com/symbols/TVC-GOLD/') + '</div>'),
    scripts=fill('mk', ['gold', 'silver', 'oil', 'brent'], ['Gold', 'Silver', 'WTI Crude', 'Brent Crude']) + '''<script>IM.markets().then(function(d){var b={};(d.items||[]).forEach(function(m){b[m.key]=m;});
if(b.gold&&b.silver)document.getElementById('gsr').textContent=(b.gold.price/b.silver.price).toFixed(1);
if(b.dxy)document.getElementById('dxy').innerHTML=IM.price(b.dxy)+' <span style="font-size:14px">'+IM.change(b.dxy)+'</span>';
if(b.us10y)document.getElementById('y10').innerHTML=IM.price(b.us10y)+' <span style="font-size:14px">'+IM.change(b.us10y)+'</span>';}).catch(function(){});</script>''')

# ── Forex ────────────────────────────────────────────────
FXK = ['dxy', 'eurusd', 'gbpusd', 'usdjpy', 'usdpkr', 'usdaed', 'usdinr']
add('forex.html', 'Forex Today — USD, EUR, PKR & AED Rates | InvestorMind94',
    'US Dollar Index, EUR/USD, GBP/USD, USD/JPY, USD/PKR, USD/AED and USD/INR, plus a live forex cross-rates table and currency heatmap.',
    page_hd('Currencies', '<em>Forex</em> markets', 'Major pairs plus the currencies that matter in the Gulf and South Asia.', 'Forex') +
    cards_section('Rates', 'Key <em>currencies</em>', FXK, FX_NOTE) +
    sec(hd2('Cross rates', 'Major <em>crosses</em>') + '<div class="panel">' + tv('forex-cross-rates', T(width='100%', height='100%', currencies=['EUR', 'USD', 'JPY', 'GBP', 'CHF', 'AUD', 'CAD', 'CNY', 'AED', 'PKR']), 480, 'https://www.tradingview.com/markets/currencies/cross-rates-overview-prices/') + '</div>') +
    sec(hd2('Heatmap', 'Currency <em>strength</em>') + '<div class="panel">' + tv('forex-heat-map', T(width='100%', height='100%', currencies=['EUR', 'USD', 'JPY', 'GBP', 'CHF', 'AUD', 'CAD', 'CNY']), 460, 'https://www.tradingview.com/markets/currencies/cross-rates-overview-heat-map/') + '</div>'),
    scripts=fill('mk', FXK, ['US Dollar', 'EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/PKR', 'USD/AED', 'USD/INR']))

# ── Macro ────────────────────────────────────────────────
add('macro.html', 'Macro Intelligence — Fed Rate Odds, Yields & Prediction Markets | InvestorMind94',
    'FedWatch-style Fed rate odds, US inflation (CPI, core PCE), unemployment, Fed balance sheet and M2, Treasury yields in basis points, the dollar, volatility and Polymarket prediction-market odds.',
    page_hd('Research', 'Macro <em>intelligence</em>', 'The forces behind every market: Fed policy, yields, the dollar and what traders are betting on.', 'Macro intelligence') +
    f'<section class="sec" id="fed" style="padding-top:18px"><div class="wrap">' + hd2('Fed rate monitor', 'Next FOMC <em>decision</em>') +
    '<div class="grid3" id="fedbox"><div class="stat"><div class="stat-l">Loading Fed odds…</div></div></div>'
    '<p class="note" id="fed-note">Implied from CME 30-Day Fed Funds futures (delayed) and the NY Fed target range — the same method as CME FedWatch. Meeting dates: federalreserve.gov.</p></div></section>' +
    sec(hd2('Sentiment', 'Market <em>mood</em>') + '<div class="grid4" id="sent"></div>', ' id="sentiment"') +
    sec(hd2('Economy &amp; liquidity', 'Inflation, jobs &amp; <em>money supply</em>', '<span class="mono muted" id="eco-upd" style="font-size:11px"></span>') +
        '<div class="grid4" id="eco"><div class="stat"><div class="stat-l">Loading economic data…</div></div></div>'
        '<p class="note">Source: FRED, Federal Reserve Bank of St. Louis. Official releases: monthly (inflation, jobs, M2), weekly (Fed balance sheet), daily (yield curve). Each card shows the period it covers.</p>', ' id="economy"') +

    cards_section('Rates &amp; risk', 'Yields, dollar &amp; <em>volatility</em>', ['us10y', 'us30y', 'dxy', 'vix'], 'Treasury yield changes shown in basis points. Source: Yahoo Finance, delayed.', 'mk') +
    f'<section class="sec" id="odds"><div class="wrap">' + hd2('Prediction markets', 'What traders are <em>betting</em> on') +
    '<div class="panel"><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Market</th><th class="r">Yes probability</th></tr></thead><tbody id="poly"><tr><td colspan="2" class="empty">Loading…</td></tr></tbody></table></div>'
    '<div class="panel-foot"><span>Source: Polymarket — politics, macro, crypto and geopolitics markets above $1M volume</span></div></div></div></section>' +
    sec(hd2('Next up', 'Prepared for later') + '<div class="grid3">'
        '<div class="stat"><div class="stat-l">Bitcoin &amp; Ethereum ETF flows</div><div class="stat-s" style="margin-top:10px"><span class="soon">Coming soon</span></div></div>'
        '<div class="stat"><div class="stat-l">Dividend &amp; earnings calendar</div><div class="stat-s" style="margin-top:10px"><span class="soon">Coming soon</span></div></div>'
        '<div class="stat"><div class="stat-l">Custom price alerts</div><div class="stat-s" style="margin-top:10px"><span class="soon">Coming soon</span></div></div></div>'),
    scripts=fill('mk', ['us10y', 'us30y', 'dxy', 'vix'], ['US 10Y', 'US 30Y', 'US Dollar', 'VIX']) + '''<script>(function(){
IM.sentiment(document.getElementById('sent'));
(function(){var ORDER=['cpi','core_cpi','core_pce','unemployment','fed_balance','m2_level','m2','curve'],el=document.getElementById('eco');
function per(it){var d=new Date(it.date+'T12:00:00Z');return it.freq==='Monthly'?d.toLocaleDateString('en-GB',{month:'short',year:'numeric'}):d.toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});}
function val(it,v){return it.unit==='$T'?'$'+v.toFixed(2)+'T':it.unit==='bps'?(v>0?'+':'')+v.toFixed(0)+' bps':v.toFixed(it.unit==='%'?1:2)+'%';}
function spark(h){if(!h||h.length<2)return '';var mn=Math.min.apply(null,h),mx=Math.max.apply(null,h),r=(mx-mn)||1;
 return '<svg class="spark" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points="'+h.map(function(v,i){return (i/(h.length-1)*100).toFixed(1)+','+(27-(v-mn)/r*26).toFixed(1);}).join(' ')+'" fill="none" stroke="var(--gold)" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>';}
IM.getJSON('/api/indicators.json').then(function(d){var it=d.items||{};var keys=ORDER.filter(function(k){return it[k];});
 if(!d.available||!keys.length)throw 0;
 el.innerHTML=keys.map(function(k){var x=it[k],ch=x.value-x.prior,dec=x.unit==='$T'?2:(x.unit==='bps'?0:2);
  var chs=Math.abs(ch)<1e-9?'unchanged':x.unit==='$T'?(ch>=0?'+':'−')+'$'+Math.abs(ch*1000).toFixed(0)+'B':(ch>=0?'+':'−')+Math.abs(ch).toFixed(dec)+(x.unit==='bps'?' bps':' pts');
  return '<div class="stat"><div class="stat-l">'+IM.esc(x.name)+'</div><div class="stat-v">'+val(x,x.value)+'</div>'+spark(x.history)+
  '<div class="stat-s">'+IM.esc(per(x))+' · '+chs+(Math.abs(ch)<1e-9?'':' vs prior')+'</div></div>';}).join('');
 document.getElementById('eco-upd').textContent='FRED · checked '+IM.gst(d.updated);
}).catch(function(){el.innerHTML='<div class="stat" style="grid-column:1/-1"><div class="stat-s">Economic data is unavailable right now — it will appear here automatically.</div></div>';});})();
IM.getJSON('/api/macro.json').then(function(d){
 var f=d.fed_odds,box=document.getElementById('fedbox'),nf=IM.nextFomc();
 var cd=nf?'<div class="stat"><div class="stat-l">Next FOMC decision</div><div class="stat-v" id="fed-cd">'+IM.dur(nf.ms/60000)+'</div><div class="stat-s">'+IM.fomcLabel(nf)+'</div></div>':'';
 if(f){var m=new Date(f.meeting+'T12:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
  var bars=(f.outcomes||[]).map(function(o){return '<div class="pb"><span>'+IM.esc(o.label)+'</span><div class="pb-bar"><i style="width:'+Math.min(100,o.probability)+'%"></i></div><b>'+o.probability.toFixed(1)+'%</b></div>';}).join('');
  box.innerHTML=cd+'<div class="stat" style="grid-column:span 2"><div class="stat-l">Rate probabilities · '+m+'</div>'+(bars||'<div class="stat-v" style="font-size:20px;line-height:1.35">'+IM.esc(f.sentence)+'</div>')+'<div class="stat-s" style="margin-top:12px">Updated '+IM.gst(f.time)+'</div></div>'+
  '<div class="stat"><div class="stat-l">Current target range</div><div class="stat-v">'+f.target_low.toFixed(2)+'–'+f.target_high.toFixed(2)+'%</div><div class="stat-s">NY Fed</div></div>'+
  '<div class="stat"><div class="stat-l">Implied rate after meeting</div><div class="stat-v">'+f.implied_post.toFixed(2)+'%</div><div class="stat-s">'+((f.implied_post-f.implied_pre)*100>=0?'+':'')+((f.implied_post-f.implied_pre)*100).toFixed(1)+' bps vs today</div></div>'+
  '<div class="stat"><div class="stat-l">In plain words</div><div class="stat-s" style="font:400 15px/1.5 var(--sans);color:var(--fg);margin-top:8px">'+IM.esc(f.sentence)+'</div></div>';}
 else box.innerHTML=cd+'<div class="stat"><div class="stat-l">Fed odds</div><div class="stat-s">Waiting for the next futures update…</div></div>';
 var p=d.polymarket||[];document.getElementById('poly').innerHTML=p.length?p.map(function(x){return '<tr><td style="white-space:normal">'+IM.esc(x.question)+'</td><td class="r"><b>'+x.probability.toFixed(0)+'%</b></td></tr>';}).join(''):'<tr><td colspan="2" class="empty">Markets are loading — check back in a few minutes.</td></tr>';
}).catch(function(){document.getElementById('fedbox').innerHTML='<div class="stat"><div class="stat-s">Macro data is reconnecting…</div></div>';});})();</script>''')

# ── News (full wire) ─────────────────────────────────────
CATS = [('', 'All'), ('CRYPTO', 'Crypto'), ('MARKETS', 'Markets'), ('FED & RATES', 'Fed & rates'), ('ECONOMY', 'Economy'),
        ('GEOPOLITICS', 'Geopolitics'), ('POLITICS', 'Politics'), ('ENERGY', 'Energy'), ('COMMODITIES', 'Commodities'),
        ('PAKISTAN', 'Pakistan'), ('UAE', 'UAE')]
cat_btns = ''.join(f'<button class="tab{" on" if not c else ""}" data-cat="{c}">{n}</button>' for c, n in CATS)
add('news.html', 'InvestorMind Wire — Breaking Market News Live | InvestorMind94',
    'Live breaking news across crypto, markets, the Fed, geopolitics, Pakistan and the UAE — each headline linked to its original publisher.',
    page_hd('Live news', 'InvestorMind <em>Wire</em>', 'Every post from @InvestorMind94 in one place: breaking news with links to the original reporting, price alerts and market odds.', 'InvestorMind Wire') +
    '<section class="sec" id="story-sec" style="padding-top:12px" hidden><div class="wrap"><div class="panel story"><ul class="wire" id="story"></ul>'
    '<p class="story-note">Summary and photo from the publisher. InvestorMind links to the original reporting — follow the link above for the full article.</p></div></div></section>'
    '<section class="sec" style="padding-top:12px"><div class="wrap"><div class="panel">'
    '<div class="panel-hd"><div class="panel-title"><span class="live-dot"></span>Live wire</div>'
    '<div class="tabs" id="kinds"><button class="tab on" data-kind="">Everything</button><button class="tab" data-kind="news">News</button><button class="tab" data-kind="alert">Price alerts</button><button class="tab" data-kind="odds">Odds</button></div></div>'
    f'<div class="panel-hd" style="border-top:0"><div class="tabs" id="cats" aria-label="Category">{cat_btns}</div></div>'
    '<ul class="wire" id="wire"><li class="empty">Loading…</li></ul>'
    '<div class="panel-foot"><span>Headlines belong to their publishers — follow the link to read the full story.</span><button class="btn btn-line" id="more" type="button">Load more</button></div></div></div></section>',
    scripts='''<script>(function(){
var kind='',cat='',last=null,list=document.getElementById('wire'),more=document.getElementById('more');
var map={crypto:'CRYPTO',markets:'MARKETS',economy:'ECONOMY',geopolitics:'GEOPOLITICS',pakistan:'PAKISTAN',uae:'UAE',fed:'FED & RATES',energy:'ENERGY'};
if(location.hash&&map[location.hash.slice(1)]){cat=map[location.hash.slice(1)];}
var sid=(location.search.match(/[?&]id=([0-9a-f]{12})/)||[])[1];
if(sid){IM.getJSON('/api/feed.json?limit=1&id='+sid).then(function(d){var it=(d.items||[])[0];if(!it)return;
 IM.storyView=true;document.getElementById('story').innerHTML=IM.wireItem(it);IM.storyView=false;document.getElementById('story-sec').hidden=false;
 document.title=it.text.replace(/^🚨 BREAKING: |^JUST IN: /,'').slice(0,90)+' | InvestorMind94';}).catch(function(){});}
function q(){return '/api/feed.json?limit=20'+(kind?'&kind='+kind:'')+(cat?'&category='+encodeURIComponent(cat):'');}
function load(append){IM.getJSON(q()+(append&&last?'&before='+last:'')).then(function(d){var it=d.items||[];
 if(!append)list.innerHTML='';
 if(!it.length&&!append){list.innerHTML='<li class="empty">Nothing here yet — stories appear as they break.</li>';}
 list.insertAdjacentHTML('beforeend',it.map(IM.wireItem).join(''));
 if(it.length)last=it[it.length-1].time;more.hidden=it.length<20;}).catch(function(){if(!append)list.innerHTML='<li class="empty">The wire is reconnecting…</li>';});}
function bind(id,attr,set){document.querySelectorAll('#'+id+' .tab').forEach(function(b){
 if(attr==='cat'&&b.dataset.cat===cat){document.querySelectorAll('#cats .tab').forEach(function(x){x.classList.remove('on');});b.classList.add('on');}
 b.addEventListener('click',function(){document.querySelectorAll('#'+id+' .tab').forEach(function(x){x.classList.remove('on');});b.classList.add('on');set(b.dataset[attr]);last=null;load(false);});});}
bind('kinds','kind',function(v){kind=v;});bind('cats','cat',function(v){cat=v;});
more.addEventListener('click',function(){load(true);});
load(false);setInterval(function(){if(!last||list.scrollTop===0)load(false);},60000);})();</script>''')

# ── Heatmaps ─────────────────────────────────────────────
add('heatmaps.html', 'Market Heatmaps — S&P 500, Crypto & ETFs | InvestorMind94',
    'Interactive heatmaps for the S&P 500 by sector, the crypto market by market cap and US ETFs.',
    page_hd('Tools', 'Market <em>heatmaps</em>', 'See the whole market at a glance — block size is market cap, colour is today’s change.', 'Heatmaps') +
    sec('<div class="tabs" data-tabs="hm" role="tablist" style="margin-bottom:14px"><button class="tab on" data-show="hm-spx">S&amp;P 500</button><button class="tab" data-show="hm-crypto">Crypto</button><button class="tab" data-show="hm-etf">ETFs</button></div>'
        '<div class="panel" id="hm-spx" data-tab-group="hm">' + tv('stock-heatmap', T(dataSource='SPX500', grouping='sector', blockSize='market_cap_basic', blockColor='change', hasTopBar=True, isZoomEnabled=True, width='100%', height='100%'), 640, 'https://www.tradingview.com/heatmap/stock/') + '</div>'
        '<div class="panel" id="hm-crypto" data-tab-group="hm" hidden>' + tv('crypto-coins-heatmap', T(dataSource='Crypto', blockSize='market_cap_calc', blockColor='change', hasTopBar=True, isZoomEnabled=True, width='100%', height='100%'), 640, 'https://www.tradingview.com/heatmap/crypto/') + '</div>'
        '<div class="panel" id="hm-etf" data-tab-group="hm" hidden>' + tv('etf-heatmap', T(dataSource='AllUSEtf', blockSize='aum', blockColor='change', grouping='asset_class', hasTopBar=True, isZoomEnabled=True, width='100%', height='100%'), 640, 'https://www.tradingview.com/heatmap/etf/') + '</div>', ' style="padding-top:14px"'))

# ── Screener ─────────────────────────────────────────────
add('screener.html', 'Asset Screener — Stocks, Crypto & Forex | InvestorMind94',
    'Screen US stocks, Pakistan and UAE stocks, cryptocurrencies and forex pairs by performance, valuation and technical rating.',
    page_hd('Tools', 'Asset <em>screener</em>', 'Filter markets by performance, valuation and technical rating. Powered by TradingView.', 'Asset screener') +
    sec('<div class="tabs" data-tabs="sc" role="tablist" style="margin-bottom:14px"><button class="tab on" data-show="sc-us">US stocks</button><button class="tab" data-show="sc-pk">Pakistan</button><button class="tab" data-show="sc-ae">UAE</button><button class="tab" data-show="sc-cr">Crypto</button><button class="tab" data-show="sc-fx">Forex</button></div>'
        '<div class="panel" id="sc-us" data-tab-group="sc">' + tv('screener', T(width='100%', height='100%', defaultColumn='overview', defaultScreen='most_capitalized', market='america', showToolbar=True), 640, 'https://www.tradingview.com/screener/') + '</div>'
        '<div class="panel" id="sc-pk" data-tab-group="sc" hidden>' + tv('screener', T(width='100%', height='100%', defaultColumn='overview', defaultScreen='most_capitalized', market='pakistan', showToolbar=True), 640, 'https://www.tradingview.com/screener/') + '</div>'
        '<div class="panel" id="sc-ae" data-tab-group="sc" hidden>' + tv('screener', T(width='100%', height='100%', defaultColumn='overview', defaultScreen='most_capitalized', market='uae', showToolbar=True), 640, 'https://www.tradingview.com/screener/') + '</div>'
        '<div class="panel" id="sc-cr" data-tab-group="sc" hidden>' + tv('screener', T(width='100%', height='100%', defaultColumn='overview', screener_type='crypto_mkt', displayCurrency='USD'), 640, 'https://www.tradingview.com/crypto-coins-screener/') + '</div>'
        '<div class="panel" id="sc-fx" data-tab-group="sc" hidden>' + tv('screener', T(width='100%', height='100%', defaultColumn='overview', defaultScreen='general', market='forex', showToolbar=True), 640, 'https://www.tradingview.com/forex-screener/') + '</div>', ' style="padding-top:14px"'))

# ── Calendar ─────────────────────────────────────────────
add('calendar.html', 'Economic Calendar — Fed, CPI, Jobs & Global Events | InvestorMind94',
    'Upcoming economic events for the US, Europe, the UK, China, Japan, the UAE and Pakistan, plus the 2026–2027 FOMC meeting dates.',
    page_hd('Calendar', 'Economic <em>calendar</em>', 'High and medium-importance releases. Times are shown in your browser’s time zone.', 'Economic calendar') +
    sec('<div class="duo"><div class="panel">' + tv('events', T(width='100%', height='100%', importanceFilter='0,1', countryFilter='us,eu,gb,cn,jp,ae,pk,in,sa'), 720, 'https://www.tradingview.com/economic-calendar/') + '</div>'
        '<div class="panel"><div class="panel-hd"><div class="panel-title">FOMC meetings</div></div><div class="tbl-wrap"><table class="tbl"><tbody id="fomc"><tr><td class="empty">Loading…</td></tr></tbody></table></div>'
        '<div class="panel-foot"><span>Source: federalreserve.gov · decision day shown</span></div></div></div>', ' style="padding-top:14px"'),
    scripts='''<script>(function(){var now=Date.now();
document.getElementById('fomc').innerHTML=IM.FOMC.map(function(d){var dt=IM.fomcTime(d),past=dt.getTime()<now;
return '<tr><td'+(past?' class="muted"':'')+'>'+dt.toLocaleDateString('en-GB',{weekday:'short',day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Dubai'})+'</td><td class="r '+(past?'muted':'')+'">'+(past?'Done':dt.toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})+' GST')+'</td></tr>';}).join('')+
'<tr><td colspan="2" class="muted" style="white-space:normal">26–27 Oct 2027 is a strategy-only meeting with no rate decision.</td></tr>';})();</script>''')

# ── Analysis ─────────────────────────────────────────────
add('analysis.html', 'Market Analysis & Research | InvestorMind94',
    'InvestorMind94 market analysis on macro, crypto, gold and the Pakistan Stock Exchange, with live data and the latest market-moving news.',
    page_hd('Research', 'Market <em>analysis</em>', 'Long-form research is being rebuilt on live data. Until then, the latest analysis is posted on X and the most important stories are below.', 'Market analysis') +
    sec('<div class="follow"><div><h3>Analysis on 𝕏</h3><p>Trade ideas, levels and macro takes are posted first on @InvestorMind94.</p></div>'
        '<a class="btn btn-gold" href="https://x.com/InvestorMind94" target="_blank" rel="noopener">Read on 𝕏</a></div>', ' style="padding-top:18px"') +
    sec(hd2('Market-moving', 'Latest <em>breaking</em> stories', '<a class="more" href="news.html">Full wire →</a>') + '<div class="panel"><ul class="wire" id="an-wire"><li class="empty">Loading…</li></ul></div>'),
    scripts='''<script>IM.getJSON('/api/feed.json?limit=8&kind=news').then(function(d){var it=d.items||[];document.getElementById('an-wire').innerHTML=it.length?it.map(IM.wireItem).join(''):'<li class="empty">No stories yet.</li>';}).catch(function(){document.getElementById('an-wire').innerHTML='<li class="empty">News is reconnecting…</li>';});</script>''')

# ── Tools (existing calculators, kept intact) ────────────
def _tools():
    src = Path('/tmp/claude-0/-home-claude/c82fc821-8b5f-56e5-bfbf-0c2fce92b158/scratchpad/orig/tools.html').read_text(encoding='utf-8')
    css = src[src.index('<style>') + 7: src.index('</style>')]
    drop = re.compile(r'^\s*(:root|\*|html|body|\.ticker|\.tick-|\.nav|\.logo|\.btn-ghost|\.btn-gold|\.hamburger|\.mobile-menu|'
                      r'footer|\.footer|\.page-header|\.page-eyebrow|\.page-title|\.page-sub|\.eyebrow-dot|\.up|\.dn)\b')
    out, depth, buf = [], 0, ''
    for ch in css:                      # split into top-level rules, keep tool-specific ones
        buf += ch
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                sel = buf.strip().split('{', 1)[0]
                if sel.startswith('@media'):
                    inner = buf[buf.index('{') + 1: buf.rindex('}')]
                    rules = re.findall(r'[^{}]+\{[^{}]*\}', inner)
                    rules = [r for r in rules if not drop.match(r.split('{', 1)[0])]
                    if rules:
                        out.append(sel + '{' + ''.join(rules) + '}')
                elif sel.startswith('@keyframes') or not drop.match(sel):
                    out.append(buf.strip())
                buf = ''
    body = src[src.index('<!-- TOOLS -->'): src.index('<footer>')]
    scripts = src[src.index('</footer>') + 9:]
    scripts = scripts[: scripts.index('</body>')] if '</body>' in scripts else scripts
    scripts = re.sub(r'<script>\s*function toggleMobileMenu.*?</script>', '', scripts, flags=re.S)
    scripts = re.sub(r"const FRED_KEY\s*=\s*'[^']*';", "const FRED_KEY = '';  // key now kept on the server", scripts)
    scripts = scripts.replace("https://api.stlouisfed.org/fred/series/observations?series_id=${series}&api_key=${FRED_KEY}&file_type=json&sort_order=desc&limit=${limit}",
                              "${IM.API}/api/fred.json?series_id=${series}&limit=${limit}")
    scripts = scripts.replace("https://api.stlouisfed.org/fred/series/observations?series_id=GFDEBTN&api_key=${FRED_KEY}&file_type=json&sort_order=desc&limit=2",
                              "${IM.API}/api/fred.json?series_id=GFDEBTN&limit=2")
    assert 'api_key=' not in scripts, 'FRED key still referenced'
    return '<style>' + '\n'.join(out) + '\n.tools-area{max-width:var(--wrap);margin:0 auto}.tools-grid>*,.tool-panel,.tool-panel *{min-width:0}.proj-table-wrap{max-width:100%}</style>', body, scripts


_tcss, _tbody, _tjs = _tools()
add('tools.html', 'Free Investment Tools — PSX Projector & US Debt Tracker | InvestorMind94',
    'Free investor tools: the PSX portfolio projector (financial freedom calculator) and a live US national debt tracker.',
    page_hd('Tools', 'Investor <em>toolkit</em>', 'Practical calculators to plan your investing — more tools are on the way.', 'Calculators') + _tbody,
    head=_tcss, scripts=_tjs)

# ── Company & legal ──────────────────────────────────────
CONTACT_EMAIL = '__CONTACT_EMAIL__'


def info(path, title, desc, h1, crumb, html):
    add(path, title, desc, page_hd('InvestorMind94', h1, desc, crumb) + sec('<div class="prose">' + html + '</div>', ' style="padding-top:8px"'))


info('about.html', 'About InvestorMind94', 'InvestorMind94 is an independent markets account and website from Dubai covering macro, crypto, gold, US stocks, PSX and UAE markets.',
     'About <em>InvestorMind94</em>', 'About', '''
<p>InvestorMind94 is an independent market-intelligence project based in Dubai, UAE. We cover the markets our readers actually trade and follow: Bitcoin and crypto, US stocks, gold and commodities, the Pakistan Stock Exchange and the UAE markets.</p>
<h2>What we publish</h2>
<ul><li><b>The InvestorMind Wire</b> — breaking market news gathered from established publishers, filtered for relevance and always linked to the original source.</li>
<li><b>Price alerts</b> — automatic posts when Bitcoin, Ethereum, gold or the S&amp;P 500 cross key round-number levels.</li>
<li><b>Market odds</b> — Fed rate expectations implied from futures, and prediction-market odds from Polymarket.</li>
<li><b>Market pages</b> — live and delayed prices with the data source and time shown on every number.</li></ul>
<h2>How we handle data</h2>
<p>Crypto prices come from Binance and CoinGecko; most other prices come from Yahoo Finance and can be delayed by up to 15 minutes; charts and screeners are provided by TradingView. We label delayed data and never show sample numbers as live prices.</p>
<p>Nothing on this site is financial advice. Please read our <a href="disclaimer.html">financial disclaimer</a>.</p>''')

info('contact.html', 'Contact InvestorMind94', 'How to reach InvestorMind94 for feedback, corrections and partnerships.', '<em>Contact</em> us', 'Contact', f'''
<p>The fastest way to reach us is a direct message on 𝕏: <a href="https://x.com/InvestorMind94" target="_blank" rel="noopener">@InvestorMind94</a>.</p>
<p>Get every alert and headline on Telegram: <a href="https://t.me/investormind_94" target="_blank" rel="noopener">@investormind_94</a>.</p>
{('<p>Email: <b class="mono">' + CONTACT_EMAIL + '</b></p>') if '@' in CONTACT_EMAIL else ''}
<h2>Corrections</h2><p>If you spot an error in a post or on this site, send us the link and the correction. We fix factual errors as quickly as possible.</p>
<h2>Partnerships &amp; advertising</h2><p>We are open to relevant partnerships with financial education and data companies. We do not accept paid promotion of specific tokens or stocks.</p>''')

info('disclaimer.html', 'Financial Disclaimer | InvestorMind94', 'InvestorMind94 provides market information for educational purposes only. It is not financial, investment or trading advice.',
     'Financial <em>disclaimer</em>', 'Financial disclaimer', '''
<p><b>Not financial advice.</b> All content published by InvestorMind94 — on this website, on 𝕏 and on any other channel — is for general information and education only. It is not financial, investment, tax, legal or trading advice, and it is not a recommendation to buy or sell any security, cryptocurrency or other asset.</p>
<h2>Do your own research</h2><p>Markets are risky. Prices of stocks, cryptocurrencies, commodities and currencies can fall as well as rise, and you can lose some or all of your money. Consider your own circumstances and, where appropriate, speak to a licensed financial adviser before making any decision.</p>
<h2>Data accuracy</h2><p>Prices and data come from third parties (including Binance, CoinGecko, Yahoo Finance, TradingView, Polymarket, the New York Fed and the Federal Reserve). Data can be delayed, incomplete or wrong, and services can be interrupted. Futures prices are not spot prices. We do not guarantee the accuracy, completeness or timeliness of any information.</p>
<h2>News and third-party content</h2><p>Headlines on the InvestorMind Wire are summaries of reporting by other publishers and link to the original article. Those publishers are responsible for their reporting. Prediction-market odds reflect traders’ bets, not facts or forecasts by InvestorMind94.</p>
<h2>No liability</h2><p>InvestorMind94 accepts no liability for any loss arising from use of this website or its content.</p>''')

info('privacy.html', 'Privacy Policy | InvestorMind94', 'How InvestorMind94 collects and uses data on investormind94.com, including Google Analytics.',
     'Privacy <em>policy</em>', 'Privacy policy', f'''
<p>This policy explains what data investormind94.com collects and why. Last updated: 30 November 2026.</p>
<h2>What we collect</h2><ul>
<li><b>Analytics.</b> We use Google Analytics 4 to understand how visitors use the site (pages viewed, approximate location at country/city level, device and browser type, referring site). Google Analytics uses cookies. We do not use this data to identify you personally.</li>
<li><b>Embedded content.</b> Charts and screeners are embedded from TradingView, and live prices are loaded from our own server. These services may receive your IP address and set their own cookies under their own privacy policies.</li>
<li><b>Contact.</b> If you message or email us, we use your message only to reply.</li></ul>
<h2>What we don’t do</h2><p>We do not sell personal data. We do not run user accounts or collect payment details on this site.</p>
<h2>Your choices</h2><p>You can block or delete cookies in your browser settings, and you can opt out of Google Analytics with Google’s browser add-on. To ask about your data, {('email ' + CONTACT_EMAIL) if '@' in CONTACT_EMAIL else 'send a direct message to @InvestorMind94 on X'}.</p>
<h2>Changes</h2><p>We will update this page if our practices change.</p>''')

info('terms.html', 'Terms of Use | InvestorMind94', 'The terms that apply when you use investormind94.com and InvestorMind94 content.',
     'Terms of <em>use</em>', 'Terms of use', '''
<p>By using investormind94.com you agree to these terms. Last updated: 30 November 2026.</p>
<h2>Information only</h2><p>The site provides market information for education and general information. It is not financial advice — see the <a href="disclaimer.html">financial disclaimer</a>.</p>
<h2>Third-party data and links</h2><p>Prices, charts and news links come from third parties. We are not responsible for third-party websites or for interruptions, delays or errors in their data.</p>
<h2>Our content</h2><p>The InvestorMind94 name, logo, designs and original text are ours. You may share links to our pages and posts. Please don’t copy or republish our original content or graphics without permission.</p>
<h2>Acceptable use</h2><p>Don’t misuse the site — for example by scraping it at high volume, attempting to break its security, or using it for anything unlawful.</p>
<h2>Changes and law</h2><p>We may update these terms. These terms are governed by the laws of the United Arab Emirates as applied in the Emirate of Dubai.</p>''')
