"""Phase A intelligence pages. Data comes only from the separate intel service (official sources).
These pages are built ONLY when INTEL_PAGES=1 (staging) until the owner approves production."""
import os
from build import page_hd

INTEL_API = os.environ.get('INTEL_API', '')          # e.g. https://<intel-service>.up.railway.app
ENABLED = os.environ.get('INTEL_PAGES') == '1'
import build as _b
HEAD = (f'<meta name="intel-api" content="{INTEL_API}">' if INTEL_API else '') + \
       f'<meta name="intel-mode" content="{"staging" if _b.STAGING else "production"}">' + \
       '<link rel="stylesheet" href="assets/intel.css?v=3">'
JS = '<script src="assets/intel.js?v=3"></script>'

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
    page_hd('Intelligence', 'US debt &amp; <em>fiscal</em>',
            'Official figures from the US Treasury and FRED. Every number shows its date, its source and whether it is official, calculated or estimated.',
            'US debt &amp; fiscal') +
    sec(hd2('Debt to the Penny', 'Total public debt <em>outstanding</em>', '<span class="mono muted" id="d-upd" style="font-size:11px"></span>') +
        f'<div class="grid3" id="d-official">{LOADING}</div>'
        '<div class="dc-hero" style="margin-top:16px"><div id="d-clock"></div>'
        '<div class="share-row"><button class="btn btn-gold" type="button" id="d-share">Share debt snapshot</button>'
        '<a class="btn btn-line" href="debt-clock.html">Open the live debt clock</a><span class="share-links"></span></div></div>'
        '<p class="note">The <b>official</b> total is published by the Treasury for the previous business day. The <b>live estimate</b> is our '
        'projection between releases and is never shown as an official figure.</p>',
        'debt', ' style="padding-top:18px"') +
    sec(hd2('History', 'Total debt <em>over time</em>') + '<div class="panel"><div class="panel-body" id="d-hist"></div></div>', 'history') +
    sec(hd2('Change', 'How fast the debt is <em>growing</em>') + f'<div class="chg-grid" id="d-chg">{LOADING}</div>'
        '<p class="note">Official total on the latest date against the last official total on or before the same date 1 month, 1 year and 5 years earlier.</p>', 'change') +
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
        '<p class="note" id="a-note"></p><p class="note">Source: US Treasury Fiscal Data — auctions query and upcoming auctions. <span id="a-src"></span></p>', 'auctions') +
    sec('<p class="method" id="d-foot"></p>'),
    scripts='''<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};
function rows(tb,html,n){tb.innerHTML=html||'<tr><td colspan="'+n+'" class="empty">Not available yet.</td></tr>';}
I.get('/v1/debt').then(function(d){
 var o=d.official||[];
 $('d-official').innerHTML=I.card(o[0],{label:'Total public debt',short:false})+I.card(o[1],{label:'Held by the public'})+I.card(o[2],{label:'Intragovernmental holdings'});
 if(o[0]&&o[0].date)$('d-upd').textContent='Official data as of '+I.date(o[0].date);
 I.section('debt',I.has(o));
 var r=d.ratios||[];if(r[1]&&!r[1].date&&r[1].debt_date)r[1].date=r[1].debt_date;
 $('d-ratios').innerHTML=I.card(r[0],{label:'Debt-to-GDP (official, quarterly)'})+
  I.card(r[1],{label:'Debt-to-GDP (latest debt ÷ latest GDP)',dateLabel:'Debt as of',fmt:function(v){return v.toFixed(1)+'%';},note:r[1]&&r[1].gdp_quarter?'GDP: '+IM.esc(I.date(r[1].gdp_quarter,'quarterly')):''})+
  I.card(r[2],{label:'Debt per person',short:false,note:r[2]&&r[2].population_date?'Population '+IM.esc((r[2].population/1e6).toFixed(1))+'M ('+IM.esc(I.date(r[2].population_date,'monthly'))+') · <a class="src" href="'+IM.esc(r[2].population_source)+'" target="_blank" rel="noopener">BEA via FRED</a>':''});
 var ch=d.changes||[];$('d-chg').innerHTML=ch.map(function(x){
  if(x.status==='unavailable')return '<div class="stat"><div class="stat-l">'+x.period+'</div><div class="stat-v muted">—</div><div class="stat-s">'+I.badge('unavailable')+' Not enough history</div></div>';
  return '<div class="stat"><div class="stat-l">Past '+({'1M':'month','1Y':'year','5Y':'5 years'})[x.period]+'</div><div class="stat-v up">+'+IM.big(x.change_usd)+'</div>'+
   '<div class="stat-s">'+I.badge(x.status)+' '+(x.change_pct>=0?'+':'')+x.change_pct.toFixed(2)+'% · '+IM.esc(I.date(x.from_date))+' → '+IM.esc(I.date(x.to_date))+'</div></div>';}).join('');
 I.section('change',ch.some(function(x){return x.status!=='unavailable';}));
 I.section('ratios',I.has(r));
 var f=d.fiscal_month||[];
 $('f-month').innerHTML=I.card(f[0],{label:'Receipts (month)'})+I.card(f[1],{label:'Outlays (month)'})+
  I.card(f[2],{label:'Deficit (month)',note:'Positive = deficit'})+I.card(f[3],{label:'Interest on debt held by the public (month)'});
 I.section('fiscal',I.has(f));
 I.section('auctions',(d.auctions_recent||[]).length+(d.auctions_upcoming||[]).length>0);
 var ar=d.auctions_recent||[];if(ar.some(function(a){return a.source==='treasurydirect';}))$('a-src').innerHTML='Some results from TreasuryDirect (checked against Fiscal Data on every auction both report).';
 if(ar.length){var age=(Date.now()-Date.parse(ar[0].date+'T00:00:00Z'))/864e5;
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
var latest=null;I.debtClock($('d-clock'),{onData:function(d){latest=d;}});
I.shareButton($('d-share'),function(){if(!latest)return null;var o=(latest.official||[])[0]||{},c=latest.counter||{},ch=(latest.changes||[]).filter(function(x){return x.period==='1Y'&&x.change_usd;})[0];
 var est=c.status==='estimated'?c.anchor_value+c.usd_per_second*(Date.now()/1000-c.anchor_ts):null;
 return {slug:'us-debt',title:'US National Debt',text:'US national debt: '+IM.big(o.value)+' (official, '+I.date(o.date)+').',
  rows:[['Official total, '+I.date(o.date),'$'+Math.round(o.value).toLocaleString('en-US'),'official','US Treasury, Debt to the Penny'],
   ['Live estimate (not official)',est?'$'+Math.round(est).toLocaleString('en-US'):'—','estimate','Latest official + 90-day average change'],
   ['Growth per day (90-day avg)',c.usd_per_second?'+'+IM.big(c.usd_per_second*86400):'—','estimate',''],
   ['Past year',ch?'+'+IM.big(ch.change_usd)+' ('+ch.change_pct.toFixed(1)+'%)':'—','official',ch?I.date(ch.from_date)+' → '+I.date(ch.to_date):'']]};});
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
    page_hd('Intelligence', 'Fed liquidity &amp; <em>yields</em>',
            'How much money the Federal Reserve is putting into — or taking out of — the system, and what bond markets are pricing. Official Federal Reserve and Treasury data via FRED.',
            'Fed liquidity &amp; yields') +
    sec(hd2('Policy rate', 'Fed funds <em>target range</em>') + f'<div class="grid2" id="l-policy">{LOADING}</div>', 'policy', ' style="padding-top:18px"') +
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
 $('l-policy').innerHTML=rng+I.card(p.effr,{label:'Effective fed funds rate'});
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
add('macro.html', 'Macro Dashboard — US Inflation, Jobs & Growth, Official Data | InvestorMind94',
    'US inflation (CPI, PCE, breakevens), jobs (unemployment, payrolls, jobless claims, job openings) and growth '
    '(real GDP, retail sales, industrial production, housing starts) from official releases, with dates and sources.',
    page_hd('Intelligence', 'Macro <em>dashboard</em>',
            'The numbers that move the Fed and the markets: inflation, jobs and growth, straight from the BLS, BEA, Census Bureau and Federal Reserve via FRED.',
            'Macro dashboard') +
    sec(hd2('Inflation', 'Prices &amp; <em>expectations</em>') + f'<div class="grid4" id="m-infl">{LOADING}</div>'
        f'<div class="grid4" id="m-mom" style="margin-top:16px">{LOADING}</div>'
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
 var lat=function(x){return x&&x.latest_index_date?'Latest available. The '+IM.esc(I.date(x.latest_index_date,'monthly'))+' index is published, but the source has no index for the same month a year earlier, so no year-on-year figure is shown for it.':'';};
 $('m-infl').innerHTML=I.card(inf[0],{label:'CPI inflation, y/y',dateLabel:'For',note:lat(inf[0])})+I.card(inf[1],{label:'Core CPI, y/y',dateLabel:'For',note:lat(inf[1])})+
  I.card(inf[2],{label:'PCE inflation, y/y',dateLabel:'For'})+I.card(inf[3],{label:'Core PCE, y/y (Fed target 2%)',dateLabel:'For'});
 var mm=d.inflation_mom||[],pm=function(v){return (v>=0?'+':'−')+Math.abs(v).toFixed(2)+'%';};
 $('m-mom').innerHTML=mm.map(function(x){return I.card(x,{label:x.name,dateLabel:'For',fmt:pm});}).join('');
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


# ── Live US debt clock (shareable) ────────────────────────
add('debt-clock.html', 'US National Debt Clock — Live Estimate from Official Treasury Data | InvestorMind94',
    'A live estimate of the US national debt, ticking every second from the latest official Treasury total and its '
    '90-day average growth, with the official figure, method and source shown alongside.',
    '<section class="sec" style="padding-top:26px"><div class="wrap">'
    '<div class="crumbs"><a href="index.html">Home</a> / <a href="intelligence.html">Intelligence</a> / US debt clock</div>'
    '<div class="eyebrow" style="margin-top:10px">US national debt clock</div>'
    '<h1 class="h1" style="font:700 clamp(30px,4.6vw,52px)/1.08 var(--serif);margin:6px 0 18px">The US national debt, <em style="color:var(--gold)">right now</em></h1>'
    '<div class="dc-hero"><div id="c-clock"></div>'
    '<div class="share-row"><button class="btn btn-gold" type="button" id="c-share">Share snapshot</button>'
    '<button class="btn btn-line" type="button" id="c-copy">Copy link</button><a class="btn btn-line" href="debt.html">Full debt &amp; fiscal dashboard</a>'
    '<span class="share-links"></span></div></div>'
    f'<div class="grid3" id="c-official" style="margin-top:16px">{LOADING}</div>'
    '<div class="panel" style="margin-top:16px"><div class="panel-body prose" style="max-width:none">'
    '<h2 style="margin-top:0">How the live estimate works</h2>'
    '<p>The US Treasury publishes the official total public debt once a day, for the previous business day (Debt to the Penny). '
    'Between releases we project it forward: the latest official total plus the average change per second over the previous 90 days, '
    'counted from the official record date. The clock runs in your browser from a fixed reference time, so refreshing the page does not reset it.</p>'
    '<p>When Treasury publishes a new figure the clock re-anchors to it automatically. If the official data is out of date, or the debt is not '
    'rising on the 90-day trend (for example during a debt-limit period), the clock pauses and shows the official total instead.</p>'
    '<p><b>The live number is an estimate, not an official real-time figure.</b></p></div></div>'
    '<p class="method" id="c-foot" style="margin-top:14px"></p></div></section>',
    scripts=r"""<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);},latest=null;
I.debtClock($('c-clock'),{onData:function(d){latest=d;var o=d.official||[];
 $('c-official').innerHTML=I.card(o[0],{label:'Official total public debt',short:false})+I.card(o[1],{label:'Held by the public'})+I.card(o[2],{label:'Intragovernmental holdings'});
 I.footer($('c-foot'),d);}}).catch(function(){I.waiting($('c-official'));});
I.shareButton($('c-share'),function(){if(!latest)return null;var o=(latest.official||[])[0]||{},c=latest.counter||{};
 var est=c.status==='estimated'?c.anchor_value+c.usd_per_second*(Date.now()/1000-c.anchor_ts):null;
 return {slug:'debt-clock',title:'US National Debt Clock',text:'US national debt live estimate: '+(est?'$'+Math.round(est).toLocaleString('en-US'):'n/a')+'.',
  rows:[['Live estimate (not official)',est?'$'+Math.round(est).toLocaleString('en-US'):'—','estimate','Latest official + 90-day average change'],
   ['Official total, '+I.date(o.date),'$'+Math.round(o.value).toLocaleString('en-US'),'official','US Treasury, Debt to the Penny'],
   ['Per second',c.usd_per_second?'+$'+Math.round(c.usd_per_second).toLocaleString('en-US'):'—','estimate',''],
   ['Per day',c.usd_per_second?'+'+IM.big(c.usd_per_second*86400):'—','estimate','']]};});
$('c-copy').addEventListener('click',function(){var u=location.href.split('#')[0];(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){$('c-copy').textContent='Link copied';},function(){prompt('Copy this link',u);});});
})();</script>""")

# ── Intelligence dashboard ────────────────────────────────
add('intelligence.html', 'Intelligence Dashboard — US Debt, Fed Liquidity, Yields & Macro at a Glance | InvestorMind94',
    'One page with the live US debt estimate, Fed liquidity, Treasury yields, inflation, jobs and the dollar, all from '
    'official sources with dates and labels.',
    page_hd('Intelligence', 'Intelligence <em>dashboard</em>',
            'The key official numbers behind markets on one page. Each block links to its full dashboard.', 'Intelligence dashboard') +
    sec('<div class="grid2"><div class="dc-hero" id="i-clockbox"><div id="i-clock"></div>'
        '<div class="share-row"><a class="btn btn-line" href="debt-clock.html">Open debt clock</a><a class="btn btn-line" href="debt.html">Debt &amp; fiscal</a></div></div>'
        f'<div class="grid2" id="i-rates">{LOADING}</div></div>', 'i-top', ' style="padding-top:18px"') +
    sec(hd2('Fed &amp; liquidity', 'Money in the <em>system</em>', '<a class="src mono" style="font-size:12px" href="liquidity.html">Full dashboard →</a>') +
        f'<div class="grid4" id="i-liq">{LOADING}</div>', 'i-liquidity', ' class="tight"') +
    sec(hd2('Macro', 'Inflation, jobs &amp; <em>growth</em>', '<a class="src mono" style="font-size:12px" href="macro.html">Full dashboard →</a>') +
        f'<div class="grid4" id="i-mac">{LOADING}</div>', 'i-macro') +
    sec(hd2('Dollar', 'The dollar &amp; <em>FX</em>', '<a class="src mono" style="font-size:12px" href="markets.html#fx">Overview &amp; FX →</a>') +
        f'<div class="grid4" id="i-fx">{LOADING}</div>', 'i-dollar') +
    sec(hd2('Dashboards', 'Go <em>deeper</em>') + '<div class="ilinks">'
        '<a href="debt.html">US debt &amp; fiscal<small>Debt to the Penny, deficit, interest, auctions</small></a>'
        '<a href="liquidity.html">Fed liquidity &amp; yields<small>Balance sheet, net liquidity, yield curve</small></a>'
        '<a href="macro.html">Macro dashboard<small>Inflation, jobs, growth</small></a>'
        '<a href="heatmaps.html">Heatmaps &amp; sectors<small>Rates heatmap, stock &amp; crypto maps</small></a>'
        '<a href="markets.html">Overview &amp; FX<small>Markets and official exchange rates</small></a>'
        '<a href="sources.html">Data sources<small>Where every number comes from</small></a></div>') +
    sec('<p class="method" id="i-foot"></p>'),
    scripts=r"""<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};
I.debtClock($('i-clock'),{compact:true}).catch(function(){});
I.get('/v1/yields').then(function(y){var n=y.nominal,s=y.spreads||[];if(!n)throw 0;var v={};n.tenors.forEach(function(t,i){v[t]=n.values[i];});
 function c(lbl,val,note){return '<div class="stat"><div class="stat-l">'+lbl+'</div><div class="stat-v">'+val+'</div><div class="stat-s">'+I.badge(y.status)+' '+IM.esc(I.date(n.date))+(note?' · '+note:'')+'</div></div>';}
 $('i-rates').innerHTML=c('2-year yield',v['2y'].toFixed(2)+'%')+c('10-year yield',v['10y'].toFixed(2)+'%')+c('30-year yield',v['30y'].toFixed(2)+'%')+
  (s[0]?c('10Y − 2Y',(s[0].value>=0?'+':'')+s[0].value.toFixed(2)+' pts',s[0].value<0?'inverted':''):'');
}).catch(function(){I.waiting($('i-rates'));I.section('i-top',false);});
I.get('/v1/liquidity').then(function(d){var b=d.balance_sheet||[],p=d.policy||{},m=d.money||[];
 var rng=p.target_low&&p.target_high&&p.target_low.value!=null?{name:'Fed funds target',value:null,status:p.target_low.status,date:p.target_low.date,source_url:p.target_low.source_url}:null;
 $('i-liq').innerHTML=(rng?'<div class="stat"><div class="stat-l">Fed funds target</div><div class="stat-v">'+p.target_low.value.toFixed(2)+'–'+p.target_high.value.toFixed(2)+'%</div><div class="stat-s">'+I.badge(p.target_low.status)+' '+IM.esc(I.date(p.target_low.date))+'</div></div>':I.card(null,{label:'Fed funds target'}))+
  I.card(b[0],{label:'Fed total assets'})+
  (d.net_liquidity&&d.net_liquidity.status!=='unavailable'?I.card(d.net_liquidity,{label:'Net liquidity proxy',dateLabel:'Week of'}):I.card(null,{label:'Net liquidity proxy'}))+
  I.card(m[1],{label:'M2, y/y',dateLabel:'For'});
 I.section('i-liquidity',I.has(b));I.footer($('i-foot'),d);
}).catch(function(){I.waiting($('i-liq'));I.section('i-liquidity',false);});
I.get('/v1/macro').then(function(d){var inf=d.inflation||[],jb=d.jobs||[],gr=d.growth||[];
 $('i-mac').innerHTML=I.card(inf[3],{label:'Core PCE, y/y',dateLabel:'For'})+I.card(inf[1],{label:'Core CPI, y/y',dateLabel:'For',note:inf[1]&&inf[1].latest_index_date?'Latest available month':''})+
  I.card(jb[0],{label:'Unemployment',dateLabel:'For',fmt:function(v){return v.toFixed(1)+'%';}})+I.card(gr[0],{label:'Real GDP growth',dateLabel:'For'});
 I.section('i-macro',I.has([inf[3],inf[1],jb[0],gr[0]]));
}).catch(function(){I.waiting($('i-mac'));I.section('i-macro',false);});
I.get('/v1/fx').then(function(d){var r=(d.rates||[]).filter(function(x){return x.status!=='unavailable';}).slice(0,4);
 $('i-fx').innerHTML=r.map(function(x){return I.card(x,{label:x.name.replace(' (H.10)',''),fmt:function(v){return x.unit==='index'?v.toFixed(2):v.toFixed(4);},note:x.change_1y_pct!=null?(x.change_1y_pct>=0?'+':'')+x.change_1y_pct.toFixed(1)+'% vs a year earlier':''});}).join('');
 I.section('i-dollar',r.length>0);
}).catch(function(){I.waiting($('i-fx'));I.section('i-dollar',false);});
})();</script>""")

# ── Data sources & attribution ────────────────────────────
add('sources.html', 'Data Sources & Attribution | InvestorMind94',
    'Where every number on InvestorMind94 comes from, its licence status and the attribution each provider requires.',
    page_hd('About', 'Data sources &amp; <em>attribution</em>',
            'Every figure on our intelligence pages comes from a named source. A provider’s data is shown only when its terms allow it; the status below is generated from our licensing register.',
            'Data sources') +
    sec('<div class="panel"><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Provider</th><th>Conditions</th><th>Status</th><th>Attribution / terms</th></tr></thead>'
        '<tbody id="s-reg"><tr><td colspan="4" class="empty">Loading…</td></tr></tbody></table></div></div>'
        '<div class="prose" style="margin-top:22px"><h2>Labels you will see</h2><ul>'
        '<li><b>Official</b>: published by the source exactly as shown.</li>'
        '<li><b>Calculated</b>: our arithmetic on official figures (for example year-on-year changes); the method is shown.</li>'
        '<li><b>Estimate</b>: a projection, such as the live debt clock. Never presented as an official figure.</li>'
        '<li><b>Stale</b>: the source has not published a newer figure within its normal schedule.</li>'
        '<li><b>Unavailable</b>: we could not verify the data, so nothing is shown.</li></ul>'
        '<h2>Market prices elsewhere on the site</h2><p>Live crypto prices come from Binance (USDT pairs) and CoinGecko; other market prices from Yahoo Finance and may be delayed. Charts and heatmaps are provided by TradingView.</p>'
        '<p id="s-fred"></p></div>', 'sources', ' style="padding-top:18px"'),
    scripts=r"""<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};
var LBL={verified:'Permitted',pending:'Pending permission',blocked:'Not permitted'};
I.get('/v1/sources').then(function(d){var p=d.providers||[];if(!Array.isArray(p))p=Object.keys(p).map(function(k){return Object.assign({id:k},p[k]);});
 $('s-reg').innerHTML=p.map(function(x){var st=x.status||'pending';
  return '<tr><td><b>'+IM.esc(x.name||x.id)+'</b></td><td>'+IM.esc(x.conditions||'')+'</td><td><span class="dstat dstat-'+(st==='verified'?'actual':st==='blocked'?'unavailable':'stale')+'">'+(LBL[st]||st)+'</span></td><td>'+
   IM.esc(x.attribution||'')+(x.terms_url?' <a class="src" href="'+IM.esc(x.terms_url)+'" target="_blank" rel="noopener">Terms</a>':'')+'</td></tr>';}).join('');
 $('s-fred').innerHTML='This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis. <a class="src" href="https://fred.stlouisfed.org/docs/api/terms_of_use.html" target="_blank" rel="noopener">FRED terms</a>.';
}).catch(function(){$('s-reg').innerHTML='<tr><td colspan="4" class="empty">The register could not be loaded right now.</td></tr>';});
})();</script>""")

# ── Editorial standards & corrections ─────────────────────
add('editorial.html', 'Editorial Standards & Corrections | InvestorMind94',
    'How InvestorMind94 selects, verifies, labels and corrects market news and data.',
    page_hd('About', 'Editorial standards &amp; <em>corrections</em>', 'How we choose what to publish, how we check it, and how we fix mistakes.', 'Editorial standards') +
    sec('<div class="prose">'
        '<h2>What we publish</h2><p>InvestorMind94 publishes market-moving news and data on macro, crypto, gold, US stocks, Pakistan and the UAE. '
        'Every news post names its original source and links to it. We do not publish rumours as facts.</p>'
        '<h2>How we verify</h2><ul><li>Official releases (central banks, statistics agencies, regulators) are published from the official source.</li>'
        '<li>Stories from general news outlets need a second, independent outlet before they are posted.</li>'
        '<li>"Breaking" and "Just in" labels are used only for stories that meet our materiality rules, never for opinion or speculation.</li>'
        '<li>Price alerts state the price level and time; data pages show each figure’s date, source and whether it is official, calculated or an estimate.</li></ul>'
        '<h2>Automation</h2><p>Headlines are collected and filtered automatically, with rules for freshness, duplicates and source confirmation. '
        'The rules are reviewed regularly; automation is never a reason to leave a mistake uncorrected.</p>'
        '<h2>Corrections</h2><p>If we publish something wrong, we remove or correct it on X, Telegram and this website, and we post a clearly marked '
        '<b>CORRECTION</b> when the error was material. Every correction is logged with the date, what changed and why.</p>'
        '<p>To report an error, message <a class="src" href="https://x.com/InvestorMind94" target="_blank" rel="noopener">@InvestorMind94 on X</a> or our '
        '<a class="src" href="https://t.me/investormind_94" target="_blank" rel="noopener">Telegram channel</a>.</p>'
        '<h2>Not financial advice</h2><p>Nothing on InvestorMind94 is investment advice. See our <a class="src" href="disclaimer.html">financial disclaimer</a>.</p>'
        '</div>', 'editorial', ' style="padding-top:18px"'))

# ── Heatmaps & sectors (keeps the existing TradingView maps, adds an official rates heatmap) ──
def _existing(path):
    import pages
    for p in pages.ALL:
        if p['path'] == path:
            return p
    return None

_hm = _existing('heatmaps.html')
if _hm:
    add('heatmaps.html', 'Heatmaps & Sectors — Treasury Rates, US Stocks & Crypto | InvestorMind94',
        'An official Treasury yield heatmap by maturity and period, plus US stock-sector and crypto heatmaps.',
        page_hd('Intelligence', 'Heatmaps &amp; <em>sectors</em>', 'Where moves are concentrated: Treasury yields by maturity from official data, then stock sectors and crypto.', 'Heatmaps &amp; sectors') +
        sec(hd2('Rates heatmap', 'Treasury yields: change by <em>maturity</em>', '<span class="mono muted" id="h-upd" style="font-size:12px"></span>') +
            '<div class="panel"><div class="panel-body" style="overflow-x:auto"><table class="hm" id="h-rates"><tr><td class="l">Loading…</td></tr></table></div>'
            '<div class="panel-foot"><span>Change in percentage points against the full curve on the date shown. Source: Federal Reserve H.15 via FRED.</span></div></div>',
            'rates-heatmap', ' style="padding-top:18px"') +
        sec(hd2('Currencies', 'The dollar against major <em>currencies</em>', '<span class="mono muted" id="h-fx-upd" style="font-size:12px"></span>') +
            '<div class="panel"><div class="panel-body"><div class="hm-tiles" id="h-fx"></div></div>'
            '<div class="panel-foot"><span>Change in each currency\u2019s value against the US dollar over one year, each on its own latest H.10 date. Source: Federal Reserve H.10 via FRED.</span></div></div>', 'fx-heatmap') +
        sec(hd2('Central banks', 'Balance sheet <em>changes</em>') +
            '<div class="panel"><div class="panel-body" style="overflow-x:auto"><table class="hm" id="h-cb"></table></div>'
            '<div class="panel-foot"><span>Percent change in each item, in its own currency. Sources: Federal Reserve, ECB statistics, Bank of England (OGL v3).</span></div></div>', 'cb-heatmap') +
        sec(hd2('Economy', 'US indicators vs a <em>year earlier</em>') +
            '<div class="panel"><div class="panel-body"><div class="hm-tiles" id="h-mac"></div></div>'
            '<div class="panel-foot"><span>Year-on-year change, each for its own latest month. Source: BLS, BEA and the Federal Reserve via FRED.</span></div></div>', 'macro-heatmap') +
        '<div id="tv-maps" hidden>' + _hm['body'].split('</section>', 1)[1] + '</div>' +
        sec('<p class="note" id="tv-note"></p>', 'tv-status'),
        scripts=_hm.get('scripts', '') + r"""<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};
function col(pp){var a=Math.min(Math.abs(pp)/0.6,1),c=pp>=0?'201,73,73':'64,168,104';return 'background:rgba('+c+','+(0.15+a*0.7).toFixed(2)+')';}
I.get('/v1/yields').then(function(y){var n=y.nominal,ch=y.changes||{},ks=['1W','1M','3M','1Y'].filter(function(k){return ch[k];});if(!n||!ks.length)throw 0;
 var h='<tr><th>Maturity</th><th>Yield</th>'+ks.map(function(k){return '<th>'+k+'<br><small class="muted">'+IM.esc(I.date(ch[k].date))+'</small></th>';}).join('')+'</tr>';
 n.tenors.forEach(function(t,i){h+='<tr><td class="l mono">'+t.toUpperCase()+'</td><td class="l mono">'+n.values[i].toFixed(2)+'%</td>'+
  ks.map(function(k){var v=ch[k].pp[i];return '<td style="'+col(v)+'">'+(v>=0?'+':'−')+Math.abs(Math.round(v*100))+' bp</td>';}).join('')+'</tr>';});
 $('h-rates').innerHTML=h;$('h-upd').textContent='Curve as of '+I.date(n.date)+' · red = yields up, green = yields down';
}).catch(function(){I.section('rates-heatmap',false);});
function tile(lbl,pct,sub,k){return '<div class="hm-tile" style="'+col(k===undefined?-pct/2.5:pct*k)+'"><b>'+IM.esc(lbl)+'</b><span>'+(pct>=0?'+':'−')+Math.abs(pct).toFixed(1)+'%</span><small>'+IM.esc(sub)+'</small></div>';}
I.get('/v1/fx').then(function(d){var r=(d.rates||[]).filter(function(x){return x.change_1y_pct!=null&&x.unit==='fx';});if(!r.length)throw 0;
 $('h-fx').innerHTML=r.map(function(x){var inv=/per US dollar/.test(x.name),p=inv?(1/(1+x.change_1y_pct/100)-1)*100:x.change_1y_pct;
  var cur=x.name.replace(/US dollars? per |\s*per US dollar|\s*\(H\.10\)/g,'');return tile(cur,p,I.date(x.date));}).join('');
 $('h-fx-upd').textContent='Green = currency stronger against the dollar';
}).catch(function(){I.section('fx-heatmap',false);});
I.get('/v1/centralbanks').then(function(d){var rows=[];(d.banks||[]).forEach(function(b){(b.items||[]).forEach(function(x){if(x.status!=='unavailable'&&x.changes)rows.push([b.bank,x]);});});
 if(!rows.length)throw 0;
 $('h-cb').innerHTML='<tr><th>Item</th><th>1 week</th><th>1 month</th><th>1 year</th></tr>'+rows.map(function(r){var x=r[1];
  return '<tr><td class="l">'+IM.esc(x.name.replace(/ \(.*\)$/,''))+'<br><small class="muted mono">'+IM.esc(I.date(x.date))+'</small></td>'+x.changes.map(function(c){
   return c.status==='unavailable'?'<td class="l muted">—</td>':'<td style="'+col(-c.change_pct/5)+'">'+(c.change_pct>=0?'+':'−')+Math.abs(c.change_pct).toFixed(1)+'%</td>';}).join('')+'</tr>';}).join('');
}).catch(function(){I.section('cb-heatmap',false);});
I.get('/v1/macro').then(function(d){var L=[].concat(d.inflation||[],(d.growth||[]).slice(2,3)).filter(function(x){return x&&x.status!=='unavailable'&&x.value!=null;});if(!L.length)throw 0;
 $('h-mac').innerHTML=L.map(function(x){return tile(x.name.replace(', y/y',''),x.value,I.date(x.date,'monthly'),0.12);}).join('');
}).catch(function(){I.section('macro-heatmap',false);});
/* TradingView maps appear only when the licensing register says permitted (staging shows them, marked) */
I.get('/v1/sources').then(function(d){var tv=(d.providers||[]).filter(function(p){return p.id==='tradingview';})[0];
 var ok=tv&&tv.status==='verified',box=$('tv-maps');
 if(ok||I.STAGING){box.hidden=false;if(window.IM&&IM.lazyTV)IM.lazyTV();}
 $('tv-note').textContent=ok?'Stock and crypto heatmaps by TradingView.':(I.STAGING?'Staging only: the TradingView heatmaps above are hidden on the live site until TradingView confirms commercial use in writing.':'');
 if(!ok&&!I.STAGING)I.section('tv-status',false);
}).catch(function(){I.section('tv-status',false);});
})();</script>""")

# ── Overview & FX (existing overview + official exchange rates); forex.html and screener.html redirect ──
_mk = _existing('markets.html')
if _mk:
    add('markets.html', 'Markets Overview & FX — Global Markets and Official Exchange Rates | InvestorMind94',
        'Global markets at a glance plus official Federal Reserve exchange rates and the Nominal Broad Dollar Index.',
        _mk['body'].replace('</main>', '') +
        sec(hd2('Foreign exchange', 'The dollar &amp; <em>exchange rates</em>', '<span class="mono muted" id="fx-upd" style="font-size:12px"></span>') +
            f'<div class="grid4" id="fx-cards">{LOADING}</div>'
            '<div class="panel" style="margin-top:16px"><div class="panel-body" id="fx-hist"></div></div>'
            '<p class="note" id="fx-note">Official noon buying rates in New York (Federal Reserve H.10, weekly release). The dollar index is the Federal Reserve’s Nominal Broad U.S. Dollar Index, not the ICE DXY.</p>', 'fx'),
        scripts=_mk.get('scripts', '') + '<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};' + SWITCH_JS + r"""
I.get('/v1/fx').then(function(d){var r=(d.rates||[]).filter(function(x){return x.status!=='unavailable';});if(!r.length)throw 0;
 $('fx-cards').innerHTML=r.map(function(x){return I.card(x,{label:x.name.replace(' (H.10)',''),fmt:function(v){return x.unit==='index'?v.toFixed(2):v.toFixed(4);},
  note:x.change_1y_pct!=null?(x.change_1y_pct>=0?'+':'')+x.change_1y_pct.toFixed(2)+'% vs '+IM.esc(I.date(x.year_ago_date)):''});}).join('')+
  (d.aed_peg?'<div class="stat"><div class="stat-l">UAE dirham per US dollar</div><div class="stat-v">3.6725</div><div class="stat-s">'+I.badge('actual')+' Fixed peg · Central Bank of the UAE</div></div>':'');
}).catch(function(){I.waiting($('fx-cards'));I.section('fx',false);});
sw($('fx-hist'),[['dollar_broad','Broad dollar index','Federal Reserve H.10 via FRED'],['usd_per_eur','EUR','Federal Reserve H.10 via FRED'],['jpy_per_usd','JPY','Federal Reserve H.10 via FRED'],['usd_per_gbp','GBP','Federal Reserve H.10 via FRED'],['cny_per_usd','CNY','Federal Reserve H.10 via FRED'],['inr_per_usd','INR','Federal Reserve H.10 via FRED']],'dollar_broad','fx');
})();</script>""")

REDIRECT = ('<section class="sec"><div class="wrap"><p>This page has moved to <a class="src" href="{0}">{1}</a>.</p></div></section>'
            '<script>location.replace("{0}"+location.hash);</script>')
for _old, _new, _name in (('forex.html', 'markets.html#fx', 'Overview &amp; FX'), ('screener.html', 'heatmaps.html', 'Heatmaps &amp; sectors')):
    ALL.append({'path': _old, 'title': 'Moved | InvestorMind94', 'description': 'This page has moved.',
                'body': REDIRECT.format(_new, _name), 'head': f'<meta http-equiv="refresh" content="0; url={_new}"><meta name="robots" content="noindex">',
                'scripts': ''})


# ── Homepage: compact live debt clock (staging build only) ──
HOME_BLOCK = ('<section class="sec tight" id="home-debt"><div class="wrap"><div class="dc-hero" style="display:grid;grid-template-columns:minmax(0,1fr) auto;gap:16px;align-items:center">'
              '<div id="home-clock"></div><div class="share-row" style="margin:0"><a class="btn btn-gold" href="debt-clock.html">Live debt clock</a>'
              '<a class="btn btn-line" href="intelligence.html">Intelligence</a></div></div></div></section>'
              '<style>@media(max-width:760px){#home-debt .dc-hero{grid-template-columns:1fr!important}}</style>')
HOME_JS = JS + "<script>IM.intel.debtClock(document.getElementById('home-clock'),{compact:true}).catch(function(){document.getElementById('home-debt').hidden=true;});</script>"


def patch_home(entry):
    """Adds the compact debt clock under the homepage hero; everything else on the homepage is unchanged."""
    body = entry['body']
    i = body.find('</section>') + len('</section>')
    return {**entry, 'body': body[:i] + HOME_BLOCK + body[i:], 'head': entry.get('head', '') + HEAD,
            'scripts': entry.get('scripts', '') + HOME_JS}


# ── Staging self-test (never part of a production build) ──
if _b.STAGING:
    add('selftest.html', 'Staging self-test | InvestorMind94', 'Checks every Phase A dashboard against the live data service.',
        page_hd('Staging', 'Live data <em>self-test</em>', 'Runs in your browser against the live intel API. Read-only; nothing is sent anywhere. Takes about two minutes.', 'Self-test') +
        sec('<div class="dc-hero"><div id="st-clock"></div></div>'
            '<div class="share-row"><b class="mono" id="st-sum">Starting…</b><button class="btn btn-gold" type="button" id="st-copy">Copy results</button></div>'
            '<div class="panel" style="margin-top:14px"><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Area</th><th>Check</th><th>Result</th><th>Detail</th></tr></thead>'
            '<tbody id="st-rows"></tbody></table></div></div>', 'selftest', ' style="padding-top:18px"'),
        scripts='<script src="assets/selftest.js?v=1"></script>')


# ── Central bank liquidity ────────────────────────────────
SOON = ('<div class="stat soon-card"><div class="stat-l">{0}</div><div class="stat-s"><span class="soon">Coming soon</span> {1}</div></div>')
add('central-banks.html', 'Central Bank Liquidity — Fed, ECB and Bank of England Balance Sheets | InvestorMind94',
    'Federal Reserve, Eurosystem and Bank of England balance sheets from the central banks themselves: weekly, monthly '
    'and yearly changes, US dollar conversions and source dates.',
    page_hd('Intelligence', 'Central bank <em>liquidity</em>',
            'How much the major central banks hold, and how fast it is changing. Each figure comes from the bank itself, with its own date; dollar conversions are our calculation.',
            'Central bank liquidity') +
    sec(hd2('Combined', 'Fed + Eurosystem <em>total assets</em>', '<span class="mono muted" id="cb-upd" style="font-size:12px"></span>') +
        '<div class="grid2"><div class="stat" id="cb-comb"><div class="stat-s">Loading official data…</div></div>'
        '<div class="stat"><div class="stat-l">What this is</div><div class="stat-s" id="cb-method" style="line-height:1.6"></div></div></div>',
        'cb-combined', ' style="padding-top:18px"') +
    sec(hd2('By central bank', 'Balance sheets &amp; <em>changes</em>') + f'<div id="cb-banks">{LOADING}</div>', 'cb-banks-sec') +
    sec(hd2('History', 'Balance sheets <em>over time</em>') + '<div class="panel"><div class="panel-body" id="cb-hist"></div></div>', 'cb-history') +
    sec('<p class="method" id="cb-foot"></p>'),
    scripts='<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};' + SWITCH_JS + r"""
var CUR={usd:'$',eur:'€',gbp:'£'};
function money(v,u){if(v==null)return '—';var a=Math.abs(v),s=CUR[u]||'';return (v<0?'−':'')+s+(a>=1e12?(a/1e12).toFixed(2)+'T':a>=1e9?(a/1e9).toFixed(1)+'B':(a/1e6).toFixed(0)+'M');}
function chg(c,u){if(!c||c.status==='unavailable')return '<td class="r muted">—</td>';var up=c.change>=0;
 return '<td class="r mono '+(up?'up':'dn')+'" title="vs '+IM.esc(I.date(c.from_date))+'">'+(up?'+':'')+money(c.change,u)+'<br><small>'+(up?'+':'')+c.change_pct.toFixed(2)+'%</small></td>';}
I.get('/v1/centralbanks').then(function(d){
 var cmb=d.combined;
 if(cmb&&cmb.status!=='unavailable'){var c=cmb.components;
  $('cb-comb').innerHTML='<div class="stat-l">Fed + Eurosystem total assets '+I.badge('derived')+'</div><div class="stat-v">'+money(cmb.value,'usd')+'</div>'+
   '<div class="stat-s">Fed '+money(c.fed.usd,'usd')+' ('+IM.esc(I.date(c.fed.date))+') + Eurosystem '+money(c.ecb.eur,'eur')+' = '+money(c.ecb.usd,'usd')+' ('+IM.esc(I.date(c.ecb.date))+', at $'+c.ecb.fx.toFixed(4)+' per euro on '+IM.esc(I.date(c.ecb.fx_date))+')</div>';
  $('cb-method').textContent=cmb.method;$('cb-upd').textContent='Not a measure of global liquidity';
 }else I.section('cb-combined',false);
 var h='';(d.banks||[]).forEach(function(b){
  if(b.status==='coming_soon'){h+='<div class="cb-row">'+SOONH(b.bank,b.reason)+'</div>';return;}
  var rows=(b.items||[]).filter(function(x){return x.status!=='unavailable';});
  if(!rows.length){h+='<div class="cb-row"><div class="stat"><div class="stat-l">'+IM.esc(b.bank)+'</div><div class="stat-s">'+I.badge('unavailable')+' Temporarily unavailable</div></div></div>';return;}
  h+='<div class="panel cb-row"><div class="panel-hd"><div class="panel-title">'+IM.esc(b.bank)+'</div><span class="mono muted" style="font-size:12px">'+IM.esc(b.source_note)+'</span></div><div class="tbl-wrap"><table class="tbl">'+
   '<thead><tr><th>Item</th><th class="r">Latest</th><th class="r">In US dollars</th><th class="r">1 week</th><th class="r">1 month</th><th class="r">1 year</th><th>Status</th></tr></thead><tbody>'+
   rows.map(function(x){return '<tr><td>'+IM.esc(x.name)+'<br><small class="muted mono">'+IM.esc(I.date(x.date))+' · <a class="src" href="'+IM.esc(x.source_url)+'" target="_blank" rel="noopener">Source</a></small></td>'+
    '<td class="r mono">'+money(x.value,x.unit)+'</td><td class="r mono">'+(x.usd?money(x.usd.usd,'usd')+(x.usd.fx?'<br><small class="muted">at '+x.usd.fx.toFixed(4)+', '+IM.esc(I.date(x.usd.fx_date))+'</small>':''):'—')+'</td>'+
    chg(x.changes[0],x.unit)+chg(x.changes[1],x.unit)+chg(x.changes[2],x.unit)+'<td>'+I.badge(x.status)+'</td></tr>';}).join('')+'</tbody></table></div></div>';});
 $('cb-banks').innerHTML=h;I.footer($('cb-foot'),d);
}).catch(function(){I.waiting($('cb-banks'));I.section('cb-combined',false);});
function SOONH(n,r){return '<div class="stat soon-card"><div class="stat-l">'+IM.esc(n)+'</div><div class="stat-s"><span class="soon">Coming soon</span> '+IM.esc(r)+'</div></div>';}
sw($('cb-hist'),[['fed_assets','Fed total assets','Federal Reserve H.4.1 via FRED'],['ecb_total_assets','Eurosystem total assets','ECB statistics'],['boe_reserves','BoE reserve balances','Bank of England'],['boe_apf_loan','BoE APF loan','Bank of England']],'fed_assets','cb-history');
})();</script>""")
