"""Phase A intelligence pages. Data comes only from the separate intel service (official sources).
These pages are built ONLY when INTEL_PAGES=1 (staging) until the owner approves production."""
import os
from build import page_hd

INTEL_API = os.environ.get('INTEL_API', '')          # e.g. https://<intel-service>.up.railway.app
ENABLED = os.environ.get('INTEL_PAGES') == '1'
HEAD = (f'<meta name="intel-api" content="{INTEL_API}">' if INTEL_API else '') + \
       '<link rel="stylesheet" href="assets/intel.css?v=1">'
JS = '<script src="assets/intel.js?v=1"></script>'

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
        '<p class="note">Source: US Treasury Fiscal Data — auctions query and upcoming auctions.</p>', 'auctions') +
    sec('<p class="method" id="d-foot"></p>'),
    scripts='''<script>(function(){var I=IM.intel,$=function(id){return document.getElementById(id);};
function rows(tb,html,n){tb.innerHTML=html||'<tr><td colspan="'+n+'" class="empty">Not available yet.</td></tr>';}
I.get('/v1/debt').then(function(d){
 var o=d.official||[];
 $('d-official').innerHTML=I.card(o[0],{label:'Total public debt',short:false})+I.card(o[1],{label:'Held by the public'})+I.card(o[2],{label:'Intragovernmental holdings'});
 I.counter($('d-counter'),d.counter,o[0]);
 var r=d.ratios||[];
 $('d-ratios').innerHTML=I.card(r[0],{label:'Debt-to-GDP (official, quarterly)'})+
  I.card(r[1],{label:'Debt-to-GDP (latest debt ÷ latest GDP)',fmt:function(v){return v.toFixed(1)+'%';},note:r[1]&&r[1].gdp_quarter?'GDP: '+IM.esc(I.date(r[1].gdp_quarter,'quarterly')):''})+
  I.card(r[2],{label:'Debt per person',short:false});
 var f=d.fiscal_month||[];
 $('f-month').innerHTML=I.card(f[0],{label:'Receipts (month)'})+I.card(f[1],{label:'Outlays (month)'})+
  I.card(f[2],{label:'Deficit (month)',note:'Positive = deficit'})+I.card(f[3],{label:'Interest on the debt (month)'});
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
 rows($('f-ytd'),'',4);rows($('a-recent'),'',5);rows($('a-next'),'',3);});
I.historyChart($('d-hist'),'debt_total',{label:'Total public debt',sourceName:'US Treasury, Debt to the Penny',start:'5Y'});
})();</script>''')
