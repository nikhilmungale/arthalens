#!/usr/bin/env python3
"""ArthaLens dashboard: one self-contained HTML file that opens offline in any browser.

Usage:
  python build_dashboard.py <dashboard_data.json> <output.html>
  python build_dashboard.py --from-workdir <workdir> <output.html>   # assemble from metrics/scenarios + findings.json

dashboard_data.json schema (every key optional except household and kpis):
{
  "household": "Sample household", "as_of": "2026-12-01", "period": "Apr 2025 - Mar 2026",
  "kpis": [{"label": "Savings rate", "value": "31%", "basis": "A", "note": "of money in", "status": "good|watch|risk"}],
  "monthly": [{"month": "2025-04", "money_in": 0, "spending": 0, "loan_payments": 0, "invested": 0}],
  "spend_mix": [{"group": "Essentials", "category": "Groceries", "amount": 0}],
  "allocation": {"Indian equity": 0, "Debt & deposits": 0},
  "holdings": [{"asset": "", "asset_class": "", "value": 0}],
  "recommendations": [{"item": "", "verdict": "VALIDATE|REFINE|REASSESS|INSUFFICIENT DATA", "reason": ""}],
  "health": [{"area": "Liquidity", "status": "good|watch|risk", "finding": ""}],
  "scenarios": [{"scenario": "", "kind": "base|stress|lever", "wealth_end": 0, "change_end": 0}],
  "opportunities": [{"title": "", "quadrant": "High impact / low effort", "impact": "", "tradeoff": ""}],
  "actions": [{"horizon": "0-3 months", "action": "", "why": "", "measure": ""}],
  "sources": ["..."]
}
No data leaves the file: no network requests, fonts, analytics or CDNs.
"""
import json, sys, html
from pathlib import Path

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ArthaLens dashboard — __TITLE__</title>
<style>
:root{--bg:#f7f6f2;--card:#fff;--ink:#1d2430;--muted:#5d6675;--line:#e3e1da;--grid:#eceae4;
--c1:#2f6db5;--c2:#d0832b;--c3:#3a9a6e;--c4:#8a5bb8;--c5:#c4475a;--c6:#4aa3b8;--c7:#9a8a3c;--c8:#7a7f89;
--good:#2e7d4f;--watch:#b7791f;--risk:#b3363f}
@media (prefers-color-scheme:dark){:root{--bg:#15181d;--card:#1e2229;--ink:#e8e9ec;--muted:#a3a9b4;--line:#2e333c;--grid:#2a2f37;
--c1:#6ea2e3;--c2:#e9a35a;--c3:#5cc08f;--c4:#b28ae0;--c5:#e6788a;--c6:#73c4d6;--c7:#c6b766;--c8:#9aa0aa;--good:#5cc08f;--watch:#e2b04a;--risk:#ef7d86}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{padding:28px 32px 8px}h1{margin:0;font-size:24px}header p{margin:4px 0;color:var(--muted)}
.banner{margin:12px 32px;padding:10px 14px;border:1px solid var(--line);border-left:4px solid var(--watch);background:var(--card);border-radius:8px;color:var(--muted);font-size:13px}
nav{display:flex;gap:6px;flex-wrap:wrap;padding:8px 32px;position:sticky;top:0;background:var(--bg);z-index:2;border-bottom:1px solid var(--line)}
nav a{color:var(--ink);text-decoration:none;padding:4px 10px;border:1px solid var(--line);border-radius:999px;font-size:13px;background:var(--card)}
main{padding:16px 32px 48px;display:grid;gap:20px}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px}
h2{margin:0 0 12px;font-size:17px}.sub{color:var(--muted);font-size:12px;margin:-8px 0 12px}
.kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}
.kpi{border:1px solid var(--line);border-radius:10px;padding:12px}.kpi .l{color:var(--muted);font-size:12px}.kpi .v{font-size:22px;font-weight:650;margin:2px 0}
.kpi .n{font-size:12px;color:var(--muted)}.tag{display:inline-block;font-size:11px;padding:0 6px;border-radius:4px;border:1px solid var(--line);color:var(--muted);margin-left:4px}
.st{display:inline-flex;align-items:center;gap:4px;font-size:12px;font-weight:600}.st.good{color:var(--good)}.st.watch{color:var(--watch)}.st.risk{color:var(--risk)}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:20px}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:600;font-size:12px}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--muted);margin:6px 0}.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
svg text{fill:var(--muted);font-size:11px}.tip{position:fixed;pointer-events:none;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:6px 9px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.15);display:none;z-index:9}
.badge{font-size:11px;font-weight:700;padding:2px 7px;border-radius:4px;color:#fff}.b-VALIDATE{background:var(--good)}.b-REFINE{background:var(--c1)}.b-REASSESS{background:var(--risk)}.b-INSUFFICIENT{background:var(--c8)}
.quad{display:grid;grid-template-columns:1fr 1fr;gap:10px}.q{border:1px solid var(--line);border-radius:10px;padding:10px}.q h3{margin:0 0 6px;font-size:13px}.q ul{margin:0;padding-left:18px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.col{border:1px solid var(--line);border-radius:10px;padding:10px}.col h3{margin:0 0 6px;font-size:13px}
.item{padding:6px 0;border-top:1px dashed var(--line)}.item:first-of-type{border-top:0}.item b{display:block}.item span{color:var(--muted);font-size:12px}
footer{padding:0 32px 40px;color:var(--muted);font-size:12px}button.tv{float:right;font-size:12px;background:none;border:1px solid var(--line);color:var(--ink);border-radius:6px;padding:2px 8px;cursor:pointer}
@media print{nav,.tip,button.tv{display:none}section{break-inside:avoid}}
</style></head><body>
<header><h1>ArthaLens — __TITLE__</h1><p id="meta"></p></header>
<div class="banner"><b>For study only — not financial advice.</b> Figures come from the household's own documents and labelled assumptions. Basis tags: A actual · U user-stated · E estimate · S assumption · P projection · O opinion. Discuss any change with a SEBI-registered adviser and a tax professional.</div>
<nav id="nav"></nav><main id="main"></main>
<footer id="foot"></footer><div class="tip" id="tip"></div>
<script id="data" type="application/json">__DATA__</script>
<script>
(function(){
const D=JSON.parse(document.getElementById('data').textContent);
const $=(t,a={},h='')=>{const e=document.createElement(t);for(const k in a)e.setAttribute(k,a[k]);if(h)e.innerHTML=h;return e};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const C=['--c1','--c2','--c3','--c4','--c5','--c6','--c7','--c8'].map(v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim());
const inr=v=>{v=+v||0;const a=Math.abs(v),s=v<0?'−':'';if(a>=1e7)return s+'₹'+(a/1e7).toFixed(2)+' Cr';if(a>=1e5)return s+'₹'+(a/1e5).toFixed(1)+' L';return s+'₹'+Math.round(a).toLocaleString('en-IN')};
const tip=document.getElementById('tip');const show=(e,h)=>{tip.innerHTML=h;tip.style.display='block';tip.style.left=Math.min(e.clientX+12,innerWidth-220)+'px';tip.style.top=(e.clientY+12)+'px'};const hide=()=>tip.style.display='none';
const NS='http://www.w3.org/2000/svg';const S=(t,a)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};
const stIcon={good:'✓',watch:'!',risk:'✕'};
document.getElementById('meta').textContent=[D.household,D.period&&('Period: '+D.period),D.as_of&&('Values as of '+D.as_of)].filter(Boolean).join(' · ');
const main=document.getElementById('main'),nav=document.getElementById('nav');
function sec(id,title,sub){const s=$('section',{id});s.append($('h2',{},esc(title)));if(sub)s.append($('p',{class:'sub'},esc(sub)));main.append(s);nav.append($('a',{href:'#'+id},esc(title)));return s}
function tableToggle(s,rows,cols){const b=$('button',{class:'tv'},'Table');const t=$('table',{style:'display:none;margin-top:10px'});t.innerHTML='<tr>'+cols.map(c=>`<th class="${c.n?'num':''}">${esc(c.h)}</th>`).join('')+'</tr>'+rows.map(r=>'<tr>'+cols.map(c=>`<td class="${c.n?'num':''}">${esc(c.f?c.f(r[c.k]):r[c.k])}</td>`).join('')+'</tr>').join('');b.onclick=()=>{t.style.display=t.style.display?'':'none'};s.querySelector('h2').append(b);s.append(t)}
function legend(items){return $('div',{class:'legend'},items.map(([n,c])=>`<span><i style="background:${c}"></i>${esc(n)}</span>`).join(''))}

// KPIs
if(D.kpis&&D.kpis.length){const s=sec('kpis','Headline figures');const g=$('div',{class:'kpis'});D.kpis.forEach(k=>{g.append($('div',{class:'kpi'},`<div class="l">${esc(k.label)}<span class="tag">${esc(k.basis||'')}</span></div><div class="v">${esc(k.value)}</div><div class="n">${k.status?`<span class="st ${k.status}">${stIcon[k.status]||''} ${k.status}</span> · `:''}${esc(k.note||'')}</div>`))});s.append(g)}

// Monthly grouped bars (money in vs spending + loans)
if(D.monthly&&D.monthly.length){const s=sec('monthly','Money in vs money out, by month','Spending and loan payments stack; money in sits beside them. Bonus months show as spikes.');
 const W=900,H=280,P={l:56,r:10,t:10,b:30},n=D.monthly.length,bw=(W-P.l-P.r)/n;const max=Math.max(...D.monthly.map(m=>Math.max(m.money_in,m.spending+m.loan_payments)))*1.08||1;
 const y=v=>H-P.b-(v/max)*(H-P.t-P.b);const svg=S('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Monthly money in and money out'});
 for(let i=0;i<=4;i++){const v=max*i/4;svg.append(S('line',{x1:P.l,x2:W-P.r,y1:y(v),y2:y(v),stroke:'var(--grid)'}));const t=S('text',{x:P.l-6,y:y(v)+4,'text-anchor':'end'});t.textContent=inr(v);svg.append(t)}
 D.monthly.forEach((m,i)=>{const x=P.l+i*bw,w=Math.max(3,bw/2-3);
  const a=S('rect',{x:x+2,y:y(m.money_in),width:w,height:Math.max(0,y(0)-y(m.money_in)),rx:3,fill:C[0]});
  const sp=S('rect',{x:x+w+4,y:y(m.spending),width:w,height:Math.max(0,y(0)-y(m.spending)),fill:C[1]});
  const lo=S('rect',{x:x+w+4,y:y(m.spending+m.loan_payments),width:w,height:Math.max(0,y(m.spending)-y(m.spending+m.loan_payments)-2),rx:3,fill:C[3]});
  [a,sp,lo].forEach(r=>{r.onmousemove=e=>show(e,`<b>${esc(m.month)}</b><br>Money in ${inr(m.money_in)}<br>Spending ${inr(m.spending)}<br>Loans ${inr(m.loan_payments)}<br>Invested ${inr(m.invested)}`);r.onmouseleave=hide;svg.append(r)});
  if(n<=24&&(i%Math.ceil(n/12)==0)){const t=S('text',{x:x+bw/2,y:H-10,'text-anchor':'middle'});t.textContent=m.month.slice(2);svg.append(t)}});
 s.append(legend([['Money in',C[0]],['Living spending',C[1]],['Loan payments',C[3]]]));s.append(svg);
 tableToggle(s,D.monthly,[{h:'Month',k:'month'},{h:'Money in',k:'money_in',n:1,f:inr},{h:'Spending',k:'spending',n:1,f:inr},{h:'Loans',k:'loan_payments',n:1,f:inr},{h:'Invested (net)',k:'invested',n:1,f:inr}])}

// Horizontal bar helper
function hbars(s,rows,label,val,colorOf){const max=Math.max(...rows.map(val))||1;const W=900,rh=26,H=rows.length*rh+6;const svg=S('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'});
 rows.forEach((r,i)=>{const w=Math.max(2,(val(r)/max)*(W-300));const yy=i*rh+4;const t=S('text',{x:180,y:yy+14,'text-anchor':'end'});t.textContent=String(label(r)).slice(0,28);svg.append(t);
  const b=S('rect',{x:186,y:yy+3,width:w,height:rh-9,rx:4,fill:colorOf(r,i)});b.onmousemove=e=>show(e,`<b>${esc(label(r))}</b><br>${inr(val(r))}`);b.onmouseleave=hide;svg.append(b);
  const v=S('text',{x:190+w,y:yy+14});v.textContent=inr(val(r));svg.append(v)});s.append(svg)}

// Spend mix + allocation
const two=$('div',{class:'two'});
if(D.spend_mix&&D.spend_mix.length){const groups=[...new Set(D.spend_mix.map(r=>r.group))];const s=sec('spend','Where the money went','Top categories, coloured by group.');
 const rows=[...D.spend_mix].sort((a,b)=>b.amount-a.amount).slice(0,12);s.append(legend(groups.slice(0,8).map((g,i)=>[g,C[i]])));hbars(s,rows,r=>r.category,r=>r.amount,r=>C[groups.indexOf(r.group)%8]);
 tableToggle(s,D.spend_mix,[{h:'Group',k:'group'},{h:'Category',k:'category'},{h:'Amount',k:'amount',n:1,f:inr}])}
if(D.allocation&&Object.keys(D.allocation).length){const s=sec('alloc','Asset allocation','Financial assets only; property and loans shown in headline figures.');
 const rows=Object.entries(D.allocation).map(([k,v])=>({k,v})).sort((a,b)=>b.v-a.v);const tot=rows.reduce((a,r)=>a+r.v,0)||1;
 const bar=$('div',{style:'display:flex;height:22px;border-radius:6px;overflow:hidden;gap:2px;margin:6px 0 10px'});rows.forEach((r,i)=>{const d=$('div',{style:`flex:${r.v};background:${C[i%8]}`});d.onmousemove=e=>show(e,`<b>${esc(r.k)}</b><br>${inr(r.v)} · ${(100*r.v/tot).toFixed(1)}%`);d.onmouseleave=hide;bar.append(d)});
 s.append(bar);s.append(legend(rows.map((r,i)=>[`${r.k} ${(100*r.v/tot).toFixed(0)}%`,C[i%8]])));
 if(D.holdings&&D.holdings.length){const t=$('table');t.innerHTML='<tr><th>Holding</th><th>Class</th><th class="num">Value</th></tr>'+[...D.holdings].sort((a,b)=>b.value-a.value).slice(0,15).map(h=>`<tr><td>${esc(h.asset)}</td><td>${esc(h.asset_class)}</td><td class="num">${inr(h.value)}</td></tr>`).join('');s.append(t)}}

// Recommendations
if(D.recommendations&&D.recommendations.length){const s=sec('recs','Advisor recommendations — independent verdicts');const t=$('table');
 t.innerHTML='<tr><th>Recommendation</th><th>Verdict</th><th>Main reason</th></tr>'+D.recommendations.map(r=>`<tr><td>${esc(r.item)}</td><td><span class="badge b-${esc(String(r.verdict).split(' ')[0])}">${esc(r.verdict)}</span></td><td>${esc(r.reason)}</td></tr>`).join('');s.append(t)}

// Health
if(D.health&&D.health.length){const s=sec('health','Financial health scorecard');const t=$('table');
 t.innerHTML='<tr><th>Area</th><th>Status</th><th>Finding</th></tr>'+D.health.map(h=>`<tr><td>${esc(h.area)}</td><td><span class="st ${esc(h.status)}">${stIcon[h.status]||''} ${esc(h.status)}</span></td><td>${esc(h.finding)}</td></tr>`).join('');s.append(t)}

// Scenarios: diverging bars of change vs base
if(D.scenarios&&D.scenarios.length){const s=sec('scen','Stress tests and small levers','Change in end-of-horizon wealth versus the base case, in today\'s money. Illustrative model, not a forecast.');
 const rows=D.scenarios.filter(r=>r.kind!=='base');const base=D.scenarios.find(r=>r.kind==='base');if(base)s.append($('p',{},`Base case: <b>${inr(base.wealth_end)}</b> (P)`));
 const negMax=Math.max(0,...rows.map(r=>-r.change_end)),posMax=Math.max(0,...rows.map(r=>r.change_end));const W=900,rh=26,H=rows.length*rh+10,L=330,R=W-80,pad=70;
 const span=(R-L-pad)||1,k=span/((negMax+posMax)||1),mid=L+(negMax?pad:0)+negMax*k;const svg=S('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'});
 svg.append(S('line',{x1:mid,x2:mid,y1:0,y2:H,stroke:'var(--line)'}));
 rows.forEach((r,i)=>{const yy=i*rh+5,w=Math.max(2,Math.abs(r.change_end)*k),neg=r.change_end<0;const t=S('text',{x:L-10,y:yy+15,'text-anchor':'end'});t.textContent=r.scenario.length>48?r.scenario.slice(0,46)+'…':r.scenario;svg.append(t);
  const x=neg?mid-w:mid;const b=S('rect',{x,y:yy+3,width:w,height:rh-10,rx:4,fill:neg?'var(--risk)':'var(--good)'});b.onmousemove=e=>show(e,`<b>${esc(r.scenario)}</b><br>End wealth ${inr(r.wealth_end)}<br>Change ${inr(r.change_end)}`);b.onmouseleave=hide;svg.append(b);
  const v=S('text',{x:neg?x-4:x+w+4,y:yy+15,'text-anchor':neg?'end':'start'});v.textContent=inr(r.change_end);svg.append(v)});
 s.append(svg);tableToggle(s,D.scenarios,[{h:'Scenario',k:'scenario'},{h:'Type',k:'kind'},{h:'End wealth',k:'wealth_end',n:1,f:inr},{h:'Change vs base',k:'change_end',n:1,f:inr}])}

// Opportunities
if(D.opportunities&&D.opportunities.length){const s=sec('opps','Opportunities by impact and effort');const Q=['High impact / low effort','High impact / high effort','Low impact / low effort','Low impact / high effort'];const g=$('div',{class:'quad'});
 Q.forEach(q=>{const items=D.opportunities.filter(o=>o.quadrant===q);g.append($('div',{class:'q'},`<h3>${esc(q)}</h3>`+(items.length?'<ul>'+items.map(o=>`<li><b>${esc(o.title)}</b>${o.impact?' — '+esc(o.impact):''}${o.tradeoff?`<br><span style="color:var(--muted);font-size:12px">Trade-off: ${esc(o.tradeoff)}</span>`:''}</li>`).join('')+'</ul>':'<span style="color:var(--muted)">—</span>')))});s.append(g)}

// Actions
if(D.actions&&D.actions.length){const s=sec('actions','Action plan for the adviser discussion');const H=[...new Set(D.actions.map(a=>a.horizon))];const g=$('div',{class:'cols'});
 H.forEach(h=>{const c=$('div',{class:'col'},`<h3>${esc(h)}</h3>`);D.actions.filter(a=>a.horizon===h).forEach(a=>c.append($('div',{class:'item'},`<b>${esc(a.action)}</b><span>${esc(a.why||'')}${a.measure?' · Measure: '+esc(a.measure):''}</span>`)));g.append(c)});s.append(g)}

const f=document.getElementById('foot');f.innerHTML='<p>Generated by ArthaLens, an open-source study skill for Claude. This page works offline and sends no data anywhere. It is not investment, tax or legal advice; Claude is not a SEBI-registered investment adviser.</p>'+(D.sources&&D.sources.length?'<p><b>Sources:</b> '+D.sources.map(esc).join(' · ')+'</p>':'');
})();
</script></body></html>"""


def from_workdir(wd: Path) -> dict:
    import csv
    M = json.loads((wd / "metrics.json").read_text())
    pct = lambda k: f"{M[k]['value']*100:.0f}%"
    inr = lambda v: f"₹{v/1e7:.2f} Cr" if abs(v) >= 1e7 else f"₹{v/1e5:.1f} L"
    d = {"household": "Household", "period": f"{M['period']['start']} to {M['period']['end']}",
         "kpis": [
             {"label": "Savings rate", "value": pct("savings_rate"), "basis": "A", "note": "share of money in"},
             {"label": "Net investment rate", "value": pct("investment_rate"), "basis": "A"},
             {"label": "Living spending / month", "value": inr(M["spend_month"]["value"]), "basis": "A"},
             {"label": "EMIs / salary", "value": pct("debt_to_income"), "basis": "A"},
             {"label": "Liquidity runway", "value": f"{M['runway_months']['value']:.1f} months", "basis": "E"},
             {"label": "Net worth", "value": inr(M["net_worth"]["value"]), "basis": "A/U"}],
         "allocation": M.get("allocation", {})}
    rd = lambda f: [dict(r) for r in csv.DictReader(open(wd / f))] if (wd / f).exists() else []
    d["monthly"] = [{k: (v if k == "month" else float(v)) for k, v in r.items()} for r in rd("monthly.csv")]
    d["spend_mix"] = [{**r, "amount": float(r["amount"])} for r in rd("spend_mix.csv")]
    if (wd / "scenarios.json").exists():
        d["scenarios"] = json.loads((wd / "scenarios.json").read_text())["rows"]
    if (wd / "findings.json").exists():  # written by Claude from Steps 3, 5, 6, 7
        d.update(json.loads((wd / "findings.json").read_text()))
    return d


def build(data: dict, out: Path):
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = TEMPLATE.replace("__DATA__", payload).replace("__TITLE__", html.escape(data.get("household", "Household")))
    out.write_text(page, encoding="utf-8")
    print(f"Dashboard written: {out} ({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "--from-workdir":
        build(from_workdir(Path(args[1])), Path(args[2]))
    elif len(args) == 2:
        build(json.loads(Path(args[0]).read_text()), Path(args[1]))
    else:
        sys.exit(__doc__)
