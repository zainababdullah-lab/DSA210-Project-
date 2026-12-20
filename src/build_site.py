"""Builds docs/index.html (interactive page for GitHub Pages) from the raw exports.
Only aggregated counts are embedded: no message text, no names."""
import sys, json
import numpy as np, pandas as pd
from load_data import load_all

WA = sys.argv[1] if len(sys.argv) > 1 else "data/raw/_chat.txt"
IG = sys.argv[2] if len(sys.argv) > 2 else None
df = load_all(WA, IG, "Zainab Abdullah")
d = df[df.ts >= "2025-12-01"].copy()
start = pd.Timestamp("2025-12-01"); n = (d.ts.max().normalize() - start).days + 1
idx = (d.ts.dt.normalize() - start).dt.days
cnt = lambda m: np.bincount(idx[m], minlength=n).tolist()
late = d[d.ts.dt.hour < 5]
nidx = ((late.ts - pd.Timedelta(hours=5)).dt.normalize() - start).dt.days
hc = {p: {w: np.zeros((7, 24), int).tolist() for w in ("Me", "Friend")} for p in ("WhatsApp", "Instagram")}
for (p, w, dw, h), c in d.groupby(["platform", "who", d.ts.dt.dayofweek, d.ts.dt.hour]).size().items(): hc[p][w][dw][h] = int(c)
conv = (d.ts.diff() >= pd.Timedelta(hours=6)) | d.ts.diff().isna()
st = d[conv].who.value_counts()
vs = (d.groupby(["platform", "who"]).voice.mean() * 100).round(1)
data = dict(start=str(start.date()), wa=cnt(d.platform == "WhatsApp"), ig=cnt(d.platform == "Instagram"),
            night=np.bincount(nidx[nidx >= 0], minlength=n).tolist(), hc=hc,
            starters=dict(Me=int(st.get("Me", 0)), Friend=int(st.get("Friend", 0))),
            voice={p: {w: float(vs[(p, w)]) for w in ("Me", "Friend")} for p in ("WhatsApp", "Instagram")}, total=len(d))

TEMPLATE = r'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>After Midnight: a year of texting, in data</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
:root{--bg:#fff;--fg:#1d2129;--card:#f4f2fc;--mut:#667085;--p:#7b3fe4;--o:#f2a33a;--g:#cfd0dc}
@media(prefers-color-scheme:dark){:root{--bg:#0f1117;--fg:#e8eaf0;--card:#1a1d27;--mut:#9aa3b2;--g:#3a3f4e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:880px;margin:auto;padding:0 18px 60px}header{text-align:center;padding:56px 0 24px}
h1{font-size:clamp(2.2rem,7vw,3.6rem);margin:0}h2{margin:44px 0 4px;font-size:1.5rem}.sub{color:var(--mut);margin:0 0 14px}
.hero{font-size:1.2rem;margin:10px 0 22px}.hero b{color:var(--p)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kpi,.card{background:var(--card);border-radius:14px;padding:14px 16px}.kpi b{display:block;font-size:1.7rem;color:var(--p)}.kpi span{color:var(--mut);font-size:.85rem}
.card{margin-top:12px}.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.chips button{border:1px solid var(--g);background:none;color:var(--fg);border-radius:99px;padding:4px 12px;cursor:pointer;font:inherit;font-size:.85rem}
.chips button.on{background:var(--p);border-color:var(--p);color:#fff}.lbl{color:var(--mut);font-size:.8rem;margin-right:4px;align-self:center}
input[type=range]{width:100%;accent-color:var(--p)}.big{font-size:1.1rem}.big b{color:var(--p)}.cv{position:relative;height:280px}
#cal{display:grid;grid-auto-flow:column;grid-template-rows:repeat(7,1fr);gap:2px;overflow-x:auto;padding:4px 0}#cal i{width:12px;height:12px;border-radius:2px;display:block}
.bar{height:12px;border-radius:6px;background:var(--g);overflow:hidden;display:flex;margin:4px 0 10px}.bar div{height:100%}
footer{margin-top:50px;color:var(--mut);font-size:.85rem}a{color:var(--p)}</style></head><body><main>
<header><h1>After Midnight 🌙</h1><p class="hero">10 nights produced <b>half</b> of everything we texted after midnight.</p>
<p class="sub">A year of my own WhatsApp + Instagram chats with one close contact (Dec 2025 – Dec 2026).</p>
<div class="kpis" id="kpis"></div></header>

<h2>1. The marathon nights</h2><p class="sub">Is late-night texting a steady habit, or a few huge nights? Drag the slider to define a “marathon”.</p>
<div class="card"><label>A marathon night = <b id="tv">50</b>+ messages between 00:00 and 05:00</label>
<input type="range" id="thr" min="10" max="150" value="50"><p class="big" id="mstat"></p><div class="cv"><canvas id="nc"></canvas></div></div>

<h2>2. A day in our life</h2><p class="sub">Filter by app, person and type of day. The bars update instantly.</p>
<div class="card"><div class="chips" id="f1"></div><div class="chips" id="f2"></div><div class="chips" id="f3"></div>
<p class="big" id="hstat"></p><div class="cv"><canvas id="hc"></canvas></div></div>

<h2>3. Our year, day by day</h2><p class="sub">Each square is a day; darker means more messages. Hover for the date.</p>
<div class="card"><div class="chips" id="f4"></div><div id="cal"></div></div>

<h2>4. Who does what</h2><div class="card"><div id="roles"></div></div>
<footer><p>Built with Python (pandas, SciPy, scikit-learn) and Chart.js. Only aggregated counts are embedded here: no messages, no names. Full statistics (box plots, CLT, bootstrap, six hypothesis tests, regression, clustering) are in the <a href="https://github.com/zainababdullah-lab/DSA210-Project-">repository README</a>.</p></footer></main>
<script>
const D=/*DATA*/;const $=s=>document.querySelector(s);const cs=getComputedStyle(document.documentElement);const V=k=>cs.getPropertyValue(k).trim();
Chart.defaults.color=V('--mut');Chart.defaults.font.family='system-ui,sans-serif';
const S=new Date(D.start+'T00:00:00'),dayStr=i=>{const x=new Date(S);x.setDate(x.getDate()+i);return x.toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'})};
const sum=a=>a.reduce((x,y)=>x+y,0),fmt=n=>n.toLocaleString('en-US'),tot=D.wa.map((v,i)=>v+D.ig[i]);
const share=(a,k)=>sum([...a].sort((x,y)=>y-x).slice(0,k))/sum(a)*100;
$('#kpis').innerHTML=[[fmt(D.total),'messages'],[fmt(sum(D.night)),'sent after midnight'],[D.night.filter(x=>x>0).length,'nights with late texts'],[D.night.filter(x=>x>=50).length,'marathon nights (50+)']].map(([a,b])=>`<div class="kpi"><b>${a}</b><span>${b}</span></div>`).join('');
function chips(id,label,opts,cb){const el=$(id);el.innerHTML=`<span class="lbl">${label}</span>`;opts.forEach((o,i)=>{const b=document.createElement('button');b.textContent=o;if(!i)b.className='on';b.onclick=()=>{[...el.querySelectorAll('button')].forEach(x=>x.className='');b.className='on';cb(o)};el.append(b)})}
// 1 marathon nights
const nc=new Chart($('#nc'),{type:'bar',data:{labels:D.night.map((_,i)=>dayStr(i)),datasets:[{data:D.night,backgroundColor:V('--g'),barPercentage:1,categoryPercentage:1}]},
options:{maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{callbacks:{title:c=>'Night of '+c[0].label,label:c=>c.parsed.y+' messages after midnight'}}},scales:{x:{ticks:{maxTicksLimit:8,maxRotation:0},grid:{display:false}},y:{title:{display:true,text:'Messages 00:00–05:00'}}}}});
function upd(){const T=+$('#thr').value;$('#tv').textContent=T;const k=D.night.filter(x=>x>=T).length,s=sum(D.night.filter(x=>x>=T))/sum(D.night)*100;
$('#mstat').innerHTML=`<b>${k}</b> marathon night${k==1?'':'s'} hold <b>${s.toFixed(0)}%</b> of all ${fmt(sum(D.night))} after-midnight messages. The 10 busiest nights hold <b>${share(D.night,10).toFixed(0)}%</b>, but the 10 busiest days hold only <b>${share(tot,10).toFixed(0)}%</b> of all messages.`;
nc.data.datasets[0].backgroundColor=D.night.map(x=>x>=T?V('--p'):V('--g'));nc.update()}$('#thr').oninput=upd;upd();
// 2 hours
const F={p:'All',w:'Both',d:'All'},hch=new Chart($('#hc'),{type:'bar',data:{labels:[...Array(24).keys()].map(h=>String(h).padStart(2,'0')+':00'),datasets:[{data:[],backgroundColor:V('--p')}]},options:{maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{grid:{display:false},ticks:{maxTicksLimit:12}},y:{title:{display:true,text:'Messages'}}}}});
function hupd(){const a=Array(24).fill(0);for(const p of ['WhatsApp','Instagram'])if(F.p=='All'||F.p==p)for(const w of ['Me','Friend'])if(F.w=='Both'||F.w==w)D.hc[p][w].forEach((row,dw)=>{if(F.d=='All'||(F.d=='Weekdays'&&dw<5)||(F.d=='Weekend'&&dw>=5))row.forEach((v,h)=>a[h]+=v)});
const pk=a.indexOf(Math.max(...a));hch.data.datasets[0].data=a;hch.data.datasets[0].backgroundColor=a.map((_,h)=>h<5?V('--o'):V('--p'));hch.update();
$('#hstat').innerHTML=`Peak hour: <b>${String(pk).padStart(2,'0')}:00</b> · after-midnight share: <b>${(sum(a.slice(0,5))/sum(a)*100).toFixed(1)}%</b> <span class="sub">(orange bars)</span>`}
chips('#f1','App',['All','WhatsApp','Instagram'],v=>{F.p=v;hupd()});chips('#f2','Person',['Both','Me','Friend'],v=>{F.w=v;hupd()});chips('#f3','Days',['All','Weekdays','Weekend'],v=>{F.d=v;hupd()});hupd();
// 3 calendar
const cal=$('#cal');function cupd(m){const a=D.wa.map((v,i)=>m=='WhatsApp'?v:m=='Instagram'?D.ig[i]:v+D.ig[i]),mx=Math.max(...a)*.85;
cal.innerHTML=a.map((v,i)=>`<i title="${dayStr(i)}: ${v} messages" style="background:${v?`color-mix(in srgb,${V('--p')} ${Math.min(100,18+v/mx*82)}%,transparent)`:V('--card')}"></i>`).join('')}
chips('#f4','App',['All','WhatsApp','Instagram'],cupd);cupd('All');
// 4 roles
const stN=D.starters.Me+D.starters.Friend,pc=D.starters.Friend/stN*100;
const row=(t,m,f)=>`<p style="margin:10px 0 0"><b>${t}</b></p><div class="bar"><div style="width:${m}%;background:var(--p)"></div><div style="width:${f}%;background:var(--o)"></div></div>`;
$('#roles').innerHTML=`<p class="sub">Purple = me, orange = my friend.</p>`+row(`Who starts the conversation? (${stN} conversations)`,100-pc,pc)+`<p class="sub">Me ${(100-pc).toFixed(0)}% · Friend ${pc.toFixed(0)}%</p>`+
['WhatsApp','Instagram'].map(p=>`<p style="margin:10px 0 0"><b>Voice notes on ${p}</b> (share of each person’s messages)</p><div class="bar"><div style="width:${D.voice[p].Me}%;background:var(--p)"></div></div><div class="bar"><div style="width:${D.voice[p].Friend}%;background:var(--o)"></div></div><p class="sub">Me ${D.voice[p].Me.toFixed(1)}% · Friend ${D.voice[p].Friend.toFixed(1)}%</p>`).join('');
</script></body></html>'''
open("docs/index.html", "w", encoding="utf-8").write(TEMPLATE.replace("/*DATA*/", json.dumps(data, separators=(",", ":"))))
print("docs/index.html written,", round(len(TEMPLATE) / 1024, 1), "KB template; days:", n, "| starters:", data["starters"], "| voice:", data["voice"])
