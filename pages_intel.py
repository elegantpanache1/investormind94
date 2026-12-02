"""Phase A intelligence pages. Data comes only from the separate intel service (official sources).
These pages are built ONLY when INTEL_PAGES=1 (staging) until the owner approves production."""
import os
from build import page_hd

INTEL_API = os.environ.get('INTEL_API', '')          # e.g. https://<intel-service>.up.railway.app
ENABLED = os.environ.get('INTEL_PAGES') == '1'
import build as _b
HEAD = (f'<meta name="intel-api" content="{INTEL_API}">' if INTEL_API else '') + \
       f'<meta name="intel-mode" content="{"staging" if _b.STAGING else "production"}">' + \
       '<link rel="stylesheet" href="assets/intel.css?v=2">'
JS = '<script src="assets/intel.js?v=2"></script>'

ALL = []


def add(path, title, desc, body, scripts=''):
    ALL.append({'path': path, 'title': title, 'description': desc, 'body': body, 'head': HEAD,
                'scripts': JS + scripts})


def sec(inner, sid='', pt=''):
    return f'<section class="sec"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}{pt}><div class="wrap">{inner}</div></section>'


def hd2(eyebrow, title, more=''):
    return f'<div class="sec-hd"><div><div class="eyebrow">{eyebrow}</div><h2 class="h2">{title}</h2></div>{more}</div>'


LOADING = '<div class="stat"><div class="stat-s">Loading official data…</div></div>'

# ── US Debt & Fiscal ──────────────────────────────────────
add('debt.html', 'US National Debt & Fiscal Tracker — Official Treasury Data | InvestorMind94',
    'The US national debt from Treasury Debt to the Penny, a clearly labelled estimated counter, debt-to-GDP, '
    'monthly receipts, outlays, deficit and interest, and Treasury auction results — with dates and sources.',
    page_hd('Research', 'US debt &amp; <em>fiscal</em>',
            'Official figures from the US Treasury and FRED. Every number shows its date, its source and whether it is official, calculated or estimated.',
            'US debt &amp; fiscal') +
    sec(hd2('Debt to the Penny', 'Total public debt <em>outstanding</em>', '<span class="mono muted" id="d-upd" style="font-size:11px"></span>') +
        f'<div class="grid3" id="d-official">{LOADING}</div>'
        '<div class="grid2" style="margin-top:16px"><div class="stat" id="d-counter"><div class="stat-s">Loading…</div></div>'
        '<div class="stat"><div class="stat-l">How to read this</div><div class="stat-s" style="line-height:1.6">'
        'The <b>official</b> total is published by the Treasury for the previous business day. '
        'The <b>estimated running total</b> is our projection between releases and is never shown as an official figure.</div></div></div>',
        'debt', ' style="padding-top:18px"') +
    sec(hd2('History', 'Total debt <em>over time</em>') + '<div class="panel"><div class="panel-body" id="d-hist"></div></div>', 'history') +
    sec(hd2('Size of the debt', 'Debt-to-GDP &amp; <em>per person</em>') + f'<div class="grid3" id="d-ratios">{LOADING}</div>', 'ratios') +
    sec(hd2('Monthly Treasury Statement', 'Receipts, outlays &amp; <em>interest</em>', '<span class="mono muted" id="f-upd" style="font-size:11px"></span>') +
        f'<div class="grid4" id="f-month">{LOADING}</div>'
        '<div class="panel" style="margin-top:16px"><div class="panel-hd"><div class="panel-title" id="f-ytd-t">Fiscal year to date</div></div>'
        '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Item</th><th class="r">Fiscal year to date</th><th>Period</th><th>Status</th></tr></thead>'
        '<tbody id="f-ytd"><tr><td colspan="4" class="empty">Loading…</td></tr></tbody></table></div>'
        '<div class="panel-foot"><span>US fiscal year starts 1 October. Year-to-date totals are our sum of the official monthly statements and are shown only when no month is missing.</span></div></div>',
        'fiscal') +
    sec(hd2('Treasury auctions', 'Recent results &amp; <em>upcoming</em>') +
        '<div class="grid2"><div class="panel"><div class="panel-hd"><div class="panel-title">Recent results</div></div><div class="tbl-wrap"><table class="tbl">'
        '<thead><tr><th>Date</th><th>Security</th><th class="r">High yield</th><th class="r">Bid-to-cover</th><th class="r">Size</th></tr></thead>'
        '<tbody id="a-recent"><tr><td colspan="5" class="empty">Loading…</td></tr></tbody></table></div></div>'
        '<div class="panel"><div class="panel-hd"><div class="panel-title">Upcoming</div></div><div class="tbl-wrap"><table class="tbl">'
        '<thead><tr><th>Date</th><th>Security</th><th class="r">Offering</th></tr></thead>'
        '<tbody id="a-next"><tr><td colspan="3" class="empty">Loading…</td></tr></tbody></table></div></div></div>'
        '<p class="note" id="a-note"></p><p class="note">Source: US Treasury Fiscal Data — auctions query and upcoming auctions.</p>', 'auctions') +
    sec('<p class="method" id="d-foot"></p>'),
    scripts='''<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};
function rows(tb,html,n){tb.innerHTML=html||'<tr><td colspan="'+n+'" class="empty">Not available yet.</td></tr>';}
I.get('/v1/debt').then(function(d){
 var o=d.official||[];
 $('d-official').innerHTML=I.card(o[0],{label:'Total public debt',short:false})+I.card(o[1],{label:'Held by the public'})+I.card(o[2],{label:'Intragovernmental holdings'});
 I.counter($('d-counter'),d.counter);if(o[0]&&o[0].date)$('d-upd').textContent='Official data as of '+I.date(o[0].date);
 I.section('debt',I.has(o));
 var r=d.ratios||[];if(r[1]&&!r[1].date&&r[1].debt_date)r[1].date=r[1].debt_date;
 $('d-ratios').innerHTML=I.card(r[0],{label:'Debt-to-GDP (official, quarterly)'})+
  I.card(r[1],{label:'Debt-to-GDP (latest debt ÷ latest GDP)',dateLabel:'Debt as of',fmt:function(v){return v.toFixed(1)+'%';},note:r[1]&&r[1].gdp_quarter?'GDP: '+IM.esc(I.date(r[1].gdp_quarter,'quarterly')):''})+
  I.card(r[2],{label:'Debt per person',short:false});
 I.section('ratios',I.has(r));
 var f=d.fiscal_month||[];
 $('f-month').innerHTML=I.card(f[0],{label:'Receipts (month)'})+I.card(f[1],{label:'Outlays (month)'})+
  I.card(f[2],{label:'Deficit (month)',note:'Positive = deficit'})+I.card(f[3],{label:'Interest on debt held by the public (month)'});
 I.section('fiscal',I.has(f));
 I.section('auctions',(d.auctions_recent||[]).length+(d.auctions_upcoming||[]).length>0);
 var ar=d.auctions_recent||[];if(ar.length){var age=(Date.now()-Date.parse(ar[0].date+'T00:00:00Z'))/864e5;
  if(age>21)$('a-note').innerHTML=I.badge('stale')+' Treasury’s auction dataset has not published results after '+IM.esc(I.date(ar[0].date))+'. Shown as published.';}
 if(!(d.auctions_upcoming||[]).length){var pn=$('a-next').closest('.panel');pn.hidden=true;pn.parentNode.style.gridTemplateColumns='1fr';}
 var names={mts_receipts:'Receipts',mts_outlays:'Outlays',mts_deficit:'Deficit (positive = deficit)',interest_expense:'Interest expense'},y=d.fiscal_ytd||{},h='',fy='';
 Object.keys(names).forEach(function(k){var x=y[k];if(!x)return;
  if(x.status==='derived'){fy=x.fiscal_year;h+='<tr><td>'+names[k]+'</td><td class="r mono">'+IM.big(x.value)+'</td><td class="mono">'+IM.esc(I.date(x.from,'monthly'))+' – '+IM.esc(I.date(x.to,'monthly'))+'</td><td>'+I.badge('derived')+'</td></tr>';}
  else h+='<tr><td>'+names[k]+'</td><td class="r">—</td><td></td><td>'+I.badge('unavailable')+'</td></tr>';});
 rows($('f-ytd'),h,4);if(fy)$('f-ytd-t').textContent='Fiscal year '+fy+' to date';
 rows($('a-recent'),(d.auctions_recent||[]).map(function(a){return '<tr><td class="mono">'+IM.esc(I.date(a.date))+'</td><td>'+IM.esc(a.term+' '+a.type)+'</td><td class="r mono">'+(a.high_yield!=null?Number(a.high_yield).toFixed(3)+'%':'—')+'</td><td class="r mono">'+(a.bid_to_cover!=null?Number(a.bid_to_cover).toFixed(2)+'x':'—')+'</td><td class="r mono">'+(a.offering_usd?IM.big(a.offering_usd):'—')+'</td></tr>';}).join(''),5);
 rows($('a-next'),(d.auctions_upcoming||[]).map(function(a){return '<tr><td class="mono">'+IM.esc(I.date(a.date))+'</td><td>'+IM.esc(a.term+' '+a.type)+'</td><td class="r mono">'+(a.offering_usd?IM.big(a.offering_usd):'—')+'</td></tr>';}).join(''),3);
 I.footer($('d-foot'),d);
}).catch(function(){['d-official','d-ratios','f-month'].forEach(function(id){I.waiting($(id));});
 $('d-counter').innerHTML='<div class="stat-s">'+I.badge('unavailable')+' Counter not available.</div>';
 rows($('f-ytd'),'',4);rows($('a-recent'),'',5);rows($('a-next'),'',3);
 ['debt','ratios','fiscal','auctions'].forEach(function(id){I.section(id,false);});});
I.historyChart($('d-hist'),'debt_total',{label:'Total public debt',sourceName:'US Treasury, Debt to the Penny',start:'5Y',onEmpty:function(){I.section('history',false);}});
})();</script>''')

# ── Fed liquidity & Treasury yields ───────────────────────
SWITCH_JS = '''function sw(box,opts,start,sid){box.innerHTML='<div class="sw">'+opts.map(function(o){return '<button type="button" data-s="'+o[0]+'">'+o[1]+'</button>';}).join('')+'</div><div class="swc"></div>';
 var c=box.querySelector('.swc');function go(id){box.querySelectorAll('.sw button').forEach(function(b){b.classList.toggle('on',b.dataset.s===id);});
  var o=opts.filter(function(x){return x[0]===id;})[0];IM.intel.historyChart(c,id,{label:o[1],sourceName:o[2],start:'5Y',onEmpty:id===start?function(){IM.intel.section(sid,false);}:null});}
 box.querySelector('.sw').addEventListener('click',function(e){var b=e.target.closest('button');if(b)go(b.dataset.s);});go(start);}'''

add('liquidity.html', 'Fed Liquidity & Treasury Yields — Balance Sheet, Net Liquidity, Yield Curve | InvestorMind94',
    'Federal Reserve balance sheet, Treasury General Account, reverse repo, bank reserves, M2, a same-date net '
    'liquidity proxy, the full Treasury yield curve, TIPS real yields and curve spreads — official data with dates.',
    page_hd('Research', 'Fed liquidity &amp; <em>yields</em>',
            'How much money the Federal Reserve is putting into — or taking out of — the system, and what bond markets are pricing. Official Federal Reserve and Treasury data via FRED.',
            'Fed liquidity &amp; yields') +
    sec(hd2('Policy rate', 'Fed funds <em>target range</em>') + f'<div class="grid3" id="l-policy">{LOADING}</div>', 'policy', ' style="padding-top:18px"') +
    sec(hd2('Fed balance sheet', 'Assets, Treasury cash &amp; <em>reverse repo</em>', '<span class="mono muted" style="font-size:11px">H.4.1 · weekly (Wednesday)</span>') +
        f'<div class="grid4" id="l-bs">{LOADING}</div>'
        '<div class="grid2" style="margin-top:16px"><div class="stat" id="l-net"><div class="stat-s">Loading…</div></div>'
        f'<div class="stat" id="l-money"><div class="stat-s">Loading…</div></div></div>', 'balance-sheet') +
    sec(hd2('History', 'Liquidity <em>over time</em>') + '<div class="panel"><div class="panel-body" id="l-hist"></div></div>', 'liquidity-history') +
    sec(hd2('Treasury yields', 'The yield <em>curve</em>', '<span class="mono muted" id="y-upd" style="font-size:11px"></span>') +
        '<div class="panel"><div class="panel-body" id="y-curve"><div class="chart-empty">Loading…</div></div></div>'
        f'<div class="grid3" id="y-spreads" style="margin-top:16px">{LOADING}</div>'
        '<div class="panel" style="margin-top:16px"><div class="panel-hd"><div class="panel-title">Yields by maturity</div></div><div class="tbl-wrap"><table class="tbl">'
        '<thead><tr><th>Maturity</th><th class="r">Nominal</th><th class="r">A year earlier</th><th class="r">Change</th><th class="r">Real (TIPS)</th></tr></thead>'
        '<tbody id="y-tbl"><tr><td colspan="5" class="empty">Loading…</td></tr></tbody></table></div>'
        '<div class="panel-foot"><span id="y-foot">Source: Federal Reserve H.15 via FRED. Each column is one date; dates are never mixed.</span></div></div>', 'yields') +
    sec(hd2('History', 'Yields &amp; spreads <em>over time</em>') + '<div class="panel"><div class="panel-body" id="y-hist"></div></div>', 'yields-history') +
    sec('<p class="method" id="l-foot"></p>'),
    scripts='<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};' + SWITCH_JS + r'''
I.get('/v1/liquidity').then(function(d){
 var p=d.policy||{},lo=p.target_low,hi=p.target_high,rng;
 if(lo&&hi&&lo.value!=null&&hi.value!=null&&lo.date===hi.date)rng='<div class="stat"><div class="stat-l">Target range</div><div class="stat-v">'+lo.value.toFixed(2)+'% – '+hi.value.toFixed(2)+'%</div><div class="stat-s">'+I.badge(lo.status)+' As of '+IM.esc(I.date(lo.date))+' · <a class="src" href="'+IM.esc(lo.source_url)+'" target="_blank" rel="noopener">Source</a></div></div>';
 else rng=I.card(null,{label:'Target range'});
 $('l-policy').innerHTML=rng+I.card(p.effr,{label:'Effective fed funds rate'})+
  '<div class="stat"><div class="stat-l">Next decision</div><div class="stat-s" style="line-height:1.6">Market-implied odds for the next FOMC meeting are on <a class="src" href="macro.html#fed">Macro intelligence</a>.</div></div>';
 var b=d.balance_sheet||[];
 $('l-bs').innerHTML=I.card(b[0],{label:'Fed total assets'})+I.card(b[1],{label:'Bank reserves'})+I.card(b[2],{label:'Treasury General Account'})+I.card(b[3],{label:'Overnight reverse repo'});
 I.section('policy',I.has([p.effr,lo]));I.section('balance-sheet',I.has(b));
 var n=d.net_liquidity;
 if(n&&n.status!=='unavailable'){var c=n.components||{};
  $('l-net').innerHTML='<div class="stat-l">Net liquidity proxy '+I.badge(n.status)+'</div><div class="stat-v">'+IM.big(n.value)+'</div>'+
   '<div class="stat-s">Week of '+IM.esc(I.date(n.date))+': assets '+IM.big(c.fed_assets)+' − TGA '+IM.big(c.tga)+' − RRP '+IM.big(c.on_rrp)+'</div><div class="stat-s">'+IM.esc(n.method)+'</div>';}
 else $('l-net').innerHTML='<div class="stat-l">Net liquidity proxy</div><div class="stat-v muted">—</div><div class="stat-s">'+I.badge('unavailable')+' Not available yet</div>';
 var m=d.money||[];
 $('l-money').innerHTML=m[0]&&m[0].status!=='unavailable'?'<div class="stat-l">M2 money supply '+I.badge(m[0].status)+'</div><div class="stat-v">'+IM.big(m[0].value)+'</div><div class="stat-s">'+IM.esc(I.date(m[0].date,'monthly'))+
   (m[1]&&m[1].value!=null?' · '+(m[1].value>=0?'+':'')+m[1].value.toFixed(1)+'% vs a year earlier '+I.badge(m[1].status):'')+'</div>':'<div class="stat-l">M2 money supply</div><div class="stat-v muted">—</div><div class="stat-s">'+I.badge('unavailable')+' Not available yet</div>';
 I.footer($('l-foot'),d);
}).catch(function(){['l-policy','l-bs'].forEach(function(id){I.waiting($(id));});['policy','balance-sheet'].forEach(function(id){I.section(id,false);});['l-net','l-money'].forEach(function(id){$(id).innerHTML='<div class="stat-s">'+I.badge('unavailable')+' Not available yet</div>';});});
I.get('/v1/yields').then(function(y){
 I.curve($('y-curve'),y.nominal,y.nominal_year_ago);I.section('yields',!!y.nominal);
 if(y.nominal)$('y-upd').textContent='Curve as of '+I.date(y.nominal.date);
 var s=y.spreads||[];$('y-spreads').innerHTML=s.length?s.map(function(x){return I.card(x,{label:x.name+(x.value<0?' (inverted)':'')});}).join('')+
  '<div class="stat"><div class="stat-l">Reading spreads</div><div class="stat-s" style="line-height:1.6">A negative spread (inverted curve) has preceded past US recessions, but timing varies widely.</div></div>':'';
 if(!s.length)I.waiting($('y-spreads'));
 var nw=y.nominal,ag=y.nominal_year_ago,rl=y.real,h='';
 if(nw){nw.tenors.forEach(function(t,i){var a=ag?ag.values[i]:null,ri=rl?rl.tenors.indexOf(t):-1,r=ri>=0?rl.values[ri]:null,v=nw.values[i];
  h+='<tr><td>'+t.toUpperCase()+'</td><td class="r mono">'+v.toFixed(2)+'%</td><td class="r mono">'+(a!=null?a.toFixed(2)+'%':'—')+'</td><td class="r mono '+(a==null?'':(v-a>=0?'up':'dn'))+'">'+(a!=null?((v-a)>=0?'+':'−')+Math.abs(Math.round((v-a)*100))+' bps':'—')+'</td><td class="r mono">'+(r!=null?r.toFixed(2)+'%':'—')+'</td></tr>';});
  $('y-foot').textContent='Source: Federal Reserve H.15 via FRED. Nominal '+I.date(nw.date)+(ag?'; a year earlier '+I.date(ag.date):'')+(rl?'; real yields '+I.date(rl.date):'')+'. Each column is one date.';}
 $('y-tbl').innerHTML=h||'<tr><td colspan="5" class="empty">Not available yet.</td></tr>';
}).catch(function(){I.curve($('y-curve'),null);I.section('yields',false);I.waiting($('y-spreads'));$('y-tbl').innerHTML='<tr><td colspan="5" class="empty">Not available yet.</td></tr>';});
sw($('l-hist'),[['fed_assets','Fed assets','Federal Reserve H.4.1 via FRED'],['tga','TGA','Federal Reserve H.4.1 via FRED'],['on_rrp','Reverse repo','Federal Reserve Bank of New York via FRED'],['bank_reserves','Bank reserves','Federal Reserve H.4.1 via FRED'],['m2','M2','Federal Reserve H.6 via FRED']],'fed_assets','liquidity-history');
sw($('y-hist'),[['y_10y','10Y','Federal Reserve H.15 via FRED'],['y_2y','2Y','Federal Reserve H.15 via FRED'],['y_30y','30Y','Federal Reserve H.15 via FRED'],['spread_10y2y','10Y − 2Y','Federal Reserve Bank of St. Louis (FRED)'],['spread_10y3m','10Y − 3M','Federal Reserve Bank of St. Louis (FRED)'],['r_10y','10Y real','Federal Reserve H.15 via FRED']],'y_10y','yields-history');
})();</script>''')

# ── US economy (macro) ────────────────────────────────────
add('economy.html', 'US Economy Dashboard — Inflation, Jobs & Growth, Official Data | InvestorMind94',
    'US inflation (CPI, PCE, breakevens), jobs (unemployment, payrolls, jobless claims, job openings) and growth '
    '(real GDP, retail sales, industrial production, housing starts) from official releases, with dates and sources.',
    page_hd('Research', 'US <em>economy</em>',
            'The numbers that move the Fed and the markets: inflation, jobs and growth, straight from the BLS, BEA, Census Bureau and Federal Reserve via FRED.',
            'US economy') +
    sec(hd2('Inflation', 'Prices &amp; <em>expectations</em>') + f'<div class="grid4" id="m-infl">{LOADING}</div>'
        f'<div class="grid2" id="m-exp" style="margin-top:16px">{LOADING}</div>'
        '<p class="note">Year-on-year changes are our calculation from the official index, comparing the same month a year apart. '
        'Breakevens are the market-implied inflation rate from Treasury and TIPS yields.</p>', 'inflation', ' style="padding-top:18px"') +
    sec(hd2('Jobs', 'The labour <em>market</em>') + f'<div class="grid4" id="m-jobs">{LOADING}</div>', 'jobs') +
    sec(hd2('Growth', 'Output &amp; <em>activity</em>') + f'<div class="grid4" id="m-grow">{LOADING}</div>', 'growth') +
    sec(hd2('History', 'The economy <em>over time</em>') + '<div class="panel"><div class="panel-body" id="m-hist"></div></div>', 'economy-history') +
    sec('<p class="method" id="m-foot"></p>'),
    scripts='<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};' + SWITCH_JS + r'''
function sgn(v,dp){return (v>=0?'+':'−')+Math.abs(v).toFixed(dp);}
function k(v){return Math.round(v).toLocaleString('en-US');}
I.get('/v1/macro').then(function(d){
 var inf=d.inflation||[],ex=d.expectations||[],jb=d.jobs||[],gr=d.growth||[];
 $('m-infl').innerHTML=I.card(inf[0],{label:'CPI inflation, y/y',dateLabel:'For'})+I.card(inf[1],{label:'Core CPI, y/y',dateLabel:'For'})+
  I.card(inf[2],{label:'PCE inflation, y/y',dateLabel:'For'})+I.card(inf[3],{label:'Core PCE, y/y (Fed target 2%)',dateLabel:'For'});
 $('m-exp').innerHTML=I.card(ex[0],{label:'5-year breakeven'})+I.card(ex[1],{label:'10-year breakeven'});
 $('m-jobs').innerHTML=I.card(jb[0],{label:'Unemployment rate',dateLabel:'For',fmt:function(v){return v.toFixed(1)+'%';}})+
  I.card(jb[1],{label:'Payrolls added',dateLabel:'For',fmt:function(v){return (v>=0?'+':'−')+k(Math.abs(v));}})+
  I.card(jb[2],{label:'Initial jobless claims',dateLabel:'Week ending',fmt:k})+I.card(jb[3],{label:'Job openings',dateLabel:'For',fmt:function(v){return (v/1e6).toFixed(2)+'M';}});
 $('m-grow').innerHTML=I.card(gr[0],{label:'Real GDP growth (annualised)',dateLabel:'For'})+
  I.card(gr[1],{label:'Retail sales, m/m',dateLabel:'For',fmt:function(v){return sgn(v,1)+'%';}})+
  I.card(gr[2],{label:'Industrial production, y/y',dateLabel:'For',fmt:function(v){return sgn(v,1)+'%';}})+
  I.card(gr[3],{label:'Housing starts (annual rate)',dateLabel:'For',fmt:function(v){return (v/1e6).toFixed(2)+'M';}});
 I.section('inflation',I.has(inf.concat(ex)));I.section('jobs',I.has(jb));I.section('growth',I.has(gr));
 I.footer($('m-foot'),d);
}).catch(function(){['m-infl','m-jobs','m-grow'].forEach(function(id){I.waiting($(id));});$('m-exp').innerHTML='';
 ['inflation','jobs','growth'].forEach(function(id){I.section(id,false);});});
sw($('m-hist'),[['unemployment','Unemployment','US Bureau of Labor Statistics via FRED'],['jobless_claims','Jobless claims','US Department of Labor via FRED'],
 ['gdp_growth','Real GDP growth','US Bureau of Economic Analysis via FRED'],['breakeven_10y','10Y breakeven','Federal Reserve Bank of St. Louis (FRED)'],
 ['housing_starts','Housing starts','US Census Bureau via FRED']],'unemployment','economy-history');
})();</script>''')
