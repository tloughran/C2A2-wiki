#!/usr/bin/env python3
"""Build a self-contained Level-2 cross-tradition signal-stream prototype.
Reads signals.json (from extract_signals.py), inlines it, emits one HTML file.
No external dependencies (vanilla JS + inline SVG) so it loads offline from file://.
"""
import json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "signals_grown.json")
sig = json.load(open(src))
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "level2_signal_stream.html")

# participants:begin signal-palette (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
PALETTE = {
 "Levin":"#C45B5B",
 "Friston":"#5A8EAF",
 "Hoffman":"#C08B3E",
 "Kastrup":"#8B5DAB",
 "McGilchrist":"#3D9E89",
 "Hawkins":"#B87D3E",
 "Wolfram":"#4A5E6D",
 "Carroll":"#4E8A5E",
 "Arkani-Hamed":"#A85D3A",
 "Fredrickson":"#C47A9A",
 "Stump":"#A8923A",
 "Rohr":"#9A7A5A",
 "Wright":"#5A72A8",
 "Loughran":"#4A8A7A",
 "MacIntyre":"#7A6B8A",
 "Fields":"#7C8F3E",
}
# participants:end signal-palette

data_json = json.dumps(sig, separators=(",",":"))
palette_json = json.dumps(PALETTE)
n_pairs = len(set((s["a"],s["b"]) for s in sig))
span = (sig[0]["date"], sig[-1]["date"])
n_card = sum(1 for s in sig if s["card"])

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Level 2 — Searchers Becoming Mutually Informed</title>
<style>
  :root{ --bg:#0a0a0f; --panel:#13131c; --panel2:#191923; --ink:#e8e6ef; --dim:#9a98a8;
         --line:#2a2a38; --accent:#C9A84C; }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);
       font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
  header{padding:18px 22px 10px}
  .eyebrow{color:#6a604e;font-size:11px;letter-spacing:2px;text-transform:uppercase;margin-bottom:9px}
  h1{margin:0 0 8px;font-family:Georgia,"Times New Roman",serif;color:var(--accent);font-size:24px;font-weight:700}
  .sub{color:var(--dim);font-size:14.5px;max-width:900px;margin:4px 0 0}
  .stats{margin-top:8px;color:var(--dim);font-size:12.5px}
  .stats b{color:var(--accent);font-weight:600}
  .wrap{display:grid;grid-template-columns:minmax(440px,1.45fr) minmax(360px,1fr);
        grid-template-areas:"m t" "m r";grid-template-rows:auto 1fr;
        gap:16px;padding:8px 22px 26px;align-items:stretch}
  #pm{grid-area:m} #pt{grid-area:t}
  #pr{grid-area:r;display:flex;flex-direction:column}
  #pr > .qbtn{position:absolute;top:12px;right:14px;float:none}
  /* Narrow (the Community Interactions embed is ~1000px): the curve drops under the matrix,
     so the left column is not left half empty beside a much taller right column. */
  @media (max-width:1150px){.wrap{grid-template-columns:1fr 1fr;grid-template-areas:"m r" "t r";grid-template-rows:auto auto}}
  .stickbar{grid-column:1/-1;position:sticky;top:0;z-index:4;display:flex;justify-content:space-between;align-items:center;gap:12px;
            background:#1d1d29;border:1px solid var(--line);border-radius:8px;padding:5px 12px;font-size:12.5px;color:var(--dim)}
  .stickbar a{color:var(--accent);text-decoration:none;cursor:pointer;white-space:nowrap}
  .stickbar a:hover{text-decoration:underline}
  .panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
  .panel h2{margin:0 0 4px;font-size:13px;font-weight:600;letter-spacing:.4px;text-transform:uppercase;color:var(--dim)}
  .panel .note{color:var(--dim);font-size:12px;margin:0 0 10px}
  #pm > h2, #pm > h2 + .note, #pt > h2, #pt > h2 + .note, #pr > h2, #pr > h2 + .note{text-align:center}
  #pr > h2{padding:0 26px}
  .controls{display:flex;gap:14px;flex-wrap:wrap;align-items:center;padding:2px 22px 4px;color:var(--dim);font-size:12.5px}
  .controls label{cursor:pointer;user-select:none}
  .controls select{background:var(--panel2);color:var(--ink);border:1px solid var(--line);
                   border-radius:6px;padding:3px 7px;font:inherit}
  svg{display:block;width:100%;height:auto;overflow:visible}
  .cell{cursor:pointer;stroke:var(--bg);stroke-width:1}
  .cell:hover{stroke:var(--accent);stroke-width:1.5}
  .cell.sel{stroke:#fff;stroke-width:2}
  .axlab{font-size:11px;fill:var(--dim)}
  .axlab.row{text-anchor:end}
  .cellnum{font-size:9.5px;fill:#0a0a0f;font-weight:600;pointer-events:none}
  .tl-area{opacity:.85}
  .tl-line{fill:none;stroke:var(--accent);stroke-width:2}
  .tl-axis{stroke:var(--line)}
  .tl-tick{font-size:10px;fill:var(--dim)}
  #detail{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:9px;align-items:start}
  #detail .sigcard{margin-bottom:0}
  #detail .empty{grid-column:1/-1}
  .sigcard{border:1px solid var(--line);border-radius:8px;padding:9px 11px;margin-bottom:9px;background:var(--panel2)}
  .sigcard .top{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:4px}
  .pill{font-size:10.5px;padding:1px 7px;border-radius:20px;border:1px solid var(--line);color:var(--dim)}
  .pill.date{color:var(--accent);border-color:#4a4326}
  .pill.High{color:#e7c95a;border-color:#5a4f1e}
  .pill.Strong{color:#bfe0a8;border-color:#3a5226}
  .pill.Moderate{color:#9ab8d6;border-color:#2a3e52}
  .pill.Speculative{color:#b79ad6;border-color:#3e2a52}
  .pill.src{font-style:italic}
  .sigcard .txt{font-size:12.5px;color:var(--ink);opacity:.92}
  .sigcard .meta{font-size:11px;color:var(--dim);margin-top:5px}
  .dyad{font-weight:600}
  .empty{color:var(--dim);font-size:12.5px;padding:20px 4px}
  .subfig{border:1px solid var(--line);border-radius:8px;background:var(--panel2);padding:10px 12px 8px;margin-top:14px}
  .subfig h3{margin:0 0 2px;font-size:12.5px;font-weight:600;color:var(--ink)}
  .subfig .note{margin:0 0 8px}
  .subfig .cap{color:var(--dim);font-size:11.5px;margin:6px 0 0;border-top:1px solid var(--line);padding-top:5px}
  .implication{font-size:12.5px;color:var(--ink);margin:6px 0 0}
  .implication b{color:var(--accent);font-weight:600}
  .qbtn{float:right;width:20px;height:20px;border-radius:50%;border:1px solid var(--line);background:var(--panel2);
        color:var(--accent);font:600 12px/18px inherit;cursor:pointer;padding:0;text-align:center}
  .qbtn:hover{border-color:var(--accent)}
  .qcard{position:absolute;z-index:5;top:38px;right:12px;left:12px;background:#1d1d29;border:1px solid var(--accent);
         border-radius:10px;padding:12px 14px;font-size:12.5px;box-shadow:0 8px 28px rgba(0,0,0,.6)}
  .qcard h3{margin:0 0 6px;font-size:13px;color:var(--accent)}
  .qcard dt{font-weight:600;margin-top:7px}
  .qcard dd{margin:1px 0 0;color:var(--dim)}
  .qcard dl{margin:0}
  .legend{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:var(--dim);margin-top:8px}
  .legend i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:4px;vertical-align:-1px}
  .foot{padding:0 22px 30px;color:var(--dim);font-size:11.5px;max-width:900px}
  .foot code{background:var(--panel2);padding:1px 5px;border-radius:4px}
</style></head>
<body>
<header>
  <div class="eyebrow">C2A2 &middot; Cross-Tradition Signal Stream</div>
  <h1>Level 2 &mdash; Searchers Becoming Mutually Informed</h1>
  <div class="sub">Cross-tradition <b style="color:var(--accent)">signals</b>: each is a dated event in which one tradition&rsquo;s agent, reading another lineage&rsquo;s material, registered a connection. Not the static similarity geometry of the connectome &mdash; the <em>event stream of formation</em> as builders become mutually informed.</div>
  <div class="stats">__STATS__</div>
</header>

<div class="controls">
  <label>Strength
    <select id="fStrength">
      <option value="">all</option><option>High</option><option>Strong</option>
      <option>Moderate</option><option>Speculative</option>
    </select></label>
  <label>Source layer
    <select id="fSource">
      <option value="">all</option>
      <option value="finding">pattern-detector findings</option>
      <option value="index">cross-program index</option>
      <option value="card">per-card resonances</option>
    </select></label>
  <label><input type="checkbox" id="fCard"> only signals with a source card</label>
</div>

<div class="wrap">
  <div class="panel" id="pm">
    <h2>Where formation is happening</h2>
    <p class="note">Tradition &times; tradition. Cell darkness = number of signals on that seam. Click a cell to read its signals.</p>
    <svg id="matrix"></svg>
  </div>
    <div class="panel" id="pt">
      <h2>Interactions accumulating over time</h2>
      <p class="note"><b style="color:var(--accent)">Formation activity</b> &mdash; cumulative signals dated by <em>when the agent registered the connection</em> (proposal date). The slope is the proof of life.</p>
      <svg id="timeline" viewBox="0 0 520 180"></svg>
      <div class="legend" id="tllegend"></div>
    </div>
    <div class="panel" id="pr" style="position:relative">
      <button class="qbtn" type="button" title="What am I looking at?" aria-label="Explain these charts" onclick="var c=document.getElementById('vhelp');c.hidden=!c.hidden">?</button>
      <h2>Reach and pace &mdash; the sources behind the signals</h2>
      <p class="note" style="margin-bottom:0">The curve above runs on the <em>formation</em> clock: when a connection was registered. These two charts run on the <em>source</em> clock: when the talk or paper behind it was published.</p>
      <p class="implication" id="implication"></p>
      <div class="qcard" id="vhelp" hidden>
        <button class="qbtn" type="button" aria-label="Close" onclick="document.getElementById('vhelp').hidden=true">&times;</button>
        <h3>Reading these two charts</h3>
        <dl>
          <dt>Signal</dt><dd>One dated note that an idea in one tradition bears on another. Every bar counts signals.</dd>
          <dt>Card, and &ldquo;card-backed&rdquo;</dt><dd>A card is an agent&rsquo;s write-up of one source (a talk, paper or podcast episode) for one tradition. A card-backed signal is one drawn from a card, so it has a single source with a publication date. Pattern-detector findings and cross-index entries have no single source, so they are left out of these two charts.</dd>
          <dt>Two dates per signal</dt><dd>The <em>proposal date</em> is when the agent registered the connection. The <em>source date</em> is when the underlying talk or paper was published.</dd>
          <dt>Reach chart</dt><dd>Each blue bar is the number of signals whose source was published in that month, for the most recent two years. The gold &ldquo;earlier&rdquo; bar gathers every older source into one count. A source dated only by year cannot be placed in a month; those are counted in the line under the chart.</dd>
          <dt>Pace chart</dt><dd>For each signal, the time from the source date to the proposal date. Each bar&rsquo;s label is an upper bound: &ldquo;&le;1 mo&rdquo; means more than a week and up to a month. It needs a full day-level date at both ends; the rest are counted in the line under the chart.</dd>
          <dt>Red &ldquo;after signal&rdquo; bar</dt><dd>Signals whose source is dated later than the signal itself. That cannot be right as recorded, so they are shown separately for checking, not mixed into the freshest bar.</dd>
          <dt>Filters</dt><dd>The filters at the top of the page apply to both charts and to the sentence above them.</dd>
        </dl>
      </div>
      <div class="subfig">
        <h3>Reach &mdash; when the sources were published</h3>
        <p class="note">Signals by the month their source appeared. Gold bar: everything older than the two-year window. Card-backed signals only.</p>
        <svg id="srcvintage" viewBox="0 0 520 96"></svg>
        <p class="cap" id="vintagenote"></p>
      </div>
      <div class="subfig">
        <h3>Pace &mdash; how old each source was when it was engaged</h3>
        <p class="note">Time from a source&rsquo;s publication to the signal drawn from it. Card-backed signals only.</p>
        <svg id="srcage" viewBox="0 0 520 96"></svg>
        <p class="cap" id="agenote"></p>
      </div>
    </div>
  <div class="stickbar" id="stickbar"><span id="stickpair">Click a matrix cell (a tradition pair) to read its signals below.</span><a onclick="window.scrollTo({top:0,behavior:'smooth'})">&uarr; back to the matrix</a></div>
  <div class="panel" id="sigpanel" style="grid-column:1/-1">
    <h2 id="dethead">Signals</h2>
    <div id="detail"><div class="empty">Click a matrix cell (a tradition pair) to read the actual dated signals on that seam.</div></div>
  </div>
</div>

<div class="foot">
  Prototype built from the live review-card layer: <code>pattern_detector_findings.md</code>,
  <code>cross_program_index.md</code>, and the <code>cross_signals</code> batches. Multi-tradition
  index items are expanded to all pairs. This is distinct from the narrative-connectome cross-edges,
  which are computed PRS-similarity (static, undated). Data is inlined; regenerate with
  <code>extract_signals.py</code> + <code>build_prototype.py</code>.
</div>

<script>
const SIG = __DATA__;
const PAL = __PAL__;
let selPair = null;

const $ = s => document.querySelector(s);
function filtered(){
  const st=$('#fStrength').value, sr=$('#fSource').value, oc=$('#fCard').checked;
  return SIG.filter(s =>
    (!st || s.strength===st) && (!sr || s.source===sr) && (!oc || s.card));
}

// ---- matrix ----
function traditions(rows){
  const tot={};
  rows.forEach(s=>{tot[s.a]=(tot[s.a]||0)+1;tot[s.b]=(tot[s.b]||0)+1;});
  return Object.keys(tot).sort((x,y)=>tot[y]-tot[x]);
}
function drawMatrix(){
  const rows=filtered();
  const T=traditions(rows);
  const counts={};
  rows.forEach(s=>{const k=s.a<s.b?s.a+'|'+s.b:s.b+'|'+s.a; counts[k]=(counts[k]||0)+1;});
  const max=Math.max(1,...Object.values(counts));
  const n=T.length, cell=Math.min(34, Math.max(20, Math.floor(520/Math.max(n,8))));
  const m={l:96,t:96};
  const W=m.l+n*cell+8, H=m.t+n*cell+8;
  const svg=$('#matrix'); svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  let h='';
  // labels
  T.forEach((t,i)=>{
    h+=`<text class="axlab row" x="${m.l-6}" y="${m.t+i*cell+cell/2+3}" fill="${PAL[t]||'#9a98a8'}">${t}</text>`;
    h+=`<text class="axlab" transform="translate(${m.l+i*cell+cell/2},${m.t-6}) rotate(-55)" fill="${PAL[t]||'#9a98a8'}">${t}</text>`;
  });
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    if(i===j){h+=`<rect x="${m.l+j*cell}" y="${m.t+i*cell}" width="${cell}" height="${cell}" fill="#101019" stroke="var(--bg)"/>`;continue;}
    const a=T[i],b=T[j], k=a<b?a+'|'+b:b+'|'+a, c=counts[k]||0;
    const o = c? (0.18+0.82*Math.pow(c/max,0.6)) : 0;
    const sel = selPair && ((selPair[0]===a&&selPair[1]===b)||(selPair[0]===b&&selPair[1]===a));
    h+=`<rect class="cell${sel?' sel':''}" data-a="${a}" data-b="${b}" x="${m.l+j*cell}" y="${m.t+i*cell}" width="${cell}" height="${cell}" `+
       `fill="${c?`rgba(201,168,76,${o.toFixed(3)})`:'#0e0e16'}"><title>${a} × ${b}: ${c} signal${c!==1?'s':''}</title></rect>`;
    if(c && cell>=22) h+=`<text class="cellnum" x="${m.l+j*cell+cell/2}" y="${m.t+i*cell+cell/2+3.5}" text-anchor="middle" fill="${o>0.5?'#0a0a0f':'#8a7a3a'}">${c}</text>`;
  }
  svg.innerHTML=h;
  svg.querySelectorAll('.cell').forEach(r=>r.onclick=()=>{
    selPair=[r.dataset.a,r.dataset.b]; drawMatrix(); showPair();
    const sp=$('#stickbar'); if(sp&&sp.scrollIntoView) sp.scrollIntoView({behavior:'smooth',block:'start'});
  });
}

// ---- timeline ----
function drawTimeline(){
  const rows=filtered().slice().sort((a,b)=>a.date<b.date?-1:1);
  const svg=$('#timeline'); const H=180,W=fitW(svg,H),m={l:34,r:10,t:10,b:24};
  if(!rows.length){svg.innerHTML='';return;}
  const t0=+new Date(rows[0].date), t1=+new Date(rows[rows.length-1].date);
  const span=Math.max(1,t1-t0);
  const x=d=>m.l+(W-m.l-m.r)*((+new Date(d))-t0)/span;
  const N=rows.length, y=i=>H-m.b-(H-m.t-m.b)*i/N;
  let d=`M ${m.l} ${H-m.b}`;
  rows.forEach((s,i)=>{d+=` L ${x(s.date).toFixed(1)} ${y(i+1).toFixed(1)}`;});
  let area=d+` L ${x(rows[rows.length-1].date).toFixed(1)} ${H-m.b} Z`;
  // month ticks
  let ticks='';
  const seen=new Set();
  // label every month only while the labels fit; a narrow chart labels every 2nd or 3rd
  const nMo=new Set(rows.map(s=>s.date.slice(0,7))).size, every=Math.max(1,Math.ceil(nMo*46/(W-m.l-m.r)));
  rows.forEach(s=>{const mo=s.date.slice(0,7); if(!seen.has(mo)){seen.add(mo);
    const xx=x(s.date); ticks+=`<line class="tl-axis" x1="${xx}" y1="${m.t}" x2="${xx}" y2="${H-m.b}" stroke-dasharray="2 3" opacity=".4"/>`+
      ((seen.size-1)%every===0 && xx<=W-m.r-40? `<text class="tl-tick" x="${xx+2}" y="${H-m.b+13}">${mo}</text>` : '');}});
  // y labels
  let yl='';[0,Math.round(N/2),N].forEach(v=>{const yy=y(v);yl+=`<text class="tl-tick" x="2" y="${yy+3}">${v}</text>`;});
  svg.innerHTML=`<line class="tl-axis" x1="${m.l}" y1="${H-m.b}" x2="${W-m.r}" y2="${H-m.b}"/>`+
    `<line class="tl-axis" x1="${m.l}" y1="${m.t}" x2="${m.l}" y2="${H-m.b}"/>`+ticks+
    `<path class="tl-area" d="${area}" fill="rgba(201,168,76,0.14)"/>`+
    `<path class="tl-line" d="${d}"/>`+yl;
  // legend by source
  const c={}; filtered().forEach(s=>c[s.source]=(c[s.source]||0)+1);
  const names={finding:'findings',index:'cross-index',card:'card resonances'};
  $('#tllegend').innerHTML=Object.keys(names).map(k=>`<span><i style="background:rgba(201,168,76,.5)"></i>${names[k]}: <b style="color:var(--ink)">${c[k]||0}</b></span>`).join('');
}

// ---- detail ----
function esc(s){return (s||'').replace(/[&<>]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]));}
function showPair(){
  if(!selPair){return;}
  const [a,b]=selPair;
  const rows=filtered().filter(s=>(s.a===a&&s.b===b)||(s.a===b&&s.b===a))
    .sort((x,y)=>x.date<y.date?1:-1);
  $('#stickpair').innerHTML = `<span class="dyad" style="color:${PAL[a]}">${a}</span> &times; <span class="dyad" style="color:${PAL[b]}">${b}</span> &mdash; ${rows.length} signals`;
  $('#dethead').innerHTML = `<span class="dyad" style="color:${PAL[a]}">${a}</span> &times; <span class="dyad" style="color:${PAL[b]}">${b}</span> &mdash; ${rows.length} signals`;
  if(!rows.length){$('#detail').innerHTML='<div class="empty">No signals match the current filters on this seam.</div>';return;}
  $('#detail').innerHTML = rows.map(s=>{
    const card = s.card? `<span class="pill src">${esc(s.card)}</span>`:'';
    const nat = s.nature? `<span class="pill">${esc(s.nature)}</span>`:'';
    return `<div class="sigcard"><div class="top">`+
      `<span class="pill date">${esc(s.date)}</span>`+
      `<span class="pill ${s.strength}">${s.strength}</span>`+nat+card+
      `<span class="pill src">${({finding:'pattern-detector',index:'cross-index',card:'card'})[s.source]}</span>`+
      `</div><div class="txt">${esc(s.text)||'<em style=opacity:.6>(no text)</em>'}</div>`+
      (s.action?`<div class="meta">&rarr; ${esc(s.action)}</div>`:'')+`</div>`;
  }).join('');
}

// Charts are drawn one unit per pixel at the width they actually have. A fixed 520-unit
// viewBox scaled the 10px labels down to ~7px inside the Community Interactions embed,
// where the right-hand column is under 400px wide.
function fitW(svg,H){const w=Math.max(300,Math.round(svg.clientWidth||520)); svg.setAttribute('viewBox',`0 0 ${w} ${H}`); return w;}

// ---- source-material vintage (dual encoding: different clock) ----
const VINTAGE_MONTHS=24;
let CH=96;   // height of the two source charts; drawCharts() raises it to use spare room in their card
let REACH=null;   // {early,oldest,startKey} from drawVintage, read by drawAge for the joint sentence
function vintageCards(){return filtered().filter(s=>s.source==='card' && s.source_date && /^\d{4}/.test(s.source_date));}
function drawVintage(){
  // Monthly bars for the most recent VINTAGE_MONTHS of source dates, plus ONE
  // "earlier" bar for everything older.
  // Why: one 1995 paper (2026-10-15) stretched the monthly axis to 374 bins, each
  // 1.27px wide; minus the 1.5px gap that is a negative width, which SVG will not
  // draw -- every bar vanished. Yearly bins (2026-12-06) drew again but spent 25
  // empty years of axis on five signals and squeezed 2026 into a single bar. A
  // fixed window keeps the detail where the data is; the old tail is counted, not
  // plotted. Year-only dates ("2025", "2020 (Society...)") cannot be placed in a
  // month: older than the window they join "earlier", otherwise they are declared.
  const card=vintageCards(); REACH=null;
  const svg=$('#srcvintage'), note=$('#vintagenote'); const H=CH,W=fitW(svg,H),m={l:34,r:10,t:12,b:22};
  if(!card.length){svg.innerHTML='<text class="tl-tick" x="34" y="40">no card-backed signals in filter</text>';note.textContent='';drawAge();return;}
  const hasMonth=s=>/^\d{4}-\d{2}/.test(s.source_date);
  const ym=card.filter(hasMonth).map(s=>s.source_date.slice(0,7)).sort();
  if(!ym.length){svg.innerHTML='';note.textContent=`${card.length} year-only dates not shown`;drawAge();return;}
  const idx=k=>(+k.slice(0,4))*12+(+k.slice(5,7))-1;
  const key=n=>`${Math.floor(n/12)}-${String(n%12+1).padStart(2,'0')}`;
  const end=idx(ym[ym.length-1]);
  const start=Math.max(end-(VINTAGE_MONTHS-1), idx(ym[0]));   // a short span is not padded with empty months
  const startKey=key(start), startYear=Math.floor(start/12);
  const bins={}, slots=[]; let dropped=0, early=0, oldest=null;
  for(let n=start;n<=end;n++) slots.push(key(n));
  card.forEach(s=>{
    const y=+s.source_date.slice(0,4), k=hasMonth(s)? s.source_date.slice(0,7) : null;
    if(k? k<startKey : y<startYear){early++; if(oldest===null||y<oldest) oldest=y;}
    else if(k) bins[k]=(bins[k]||0)+1;
    else dropped++;
  });
  const max=Math.max(early, 1, ...Object.values(bins));
  const ew=early? 26:0, x0=m.l+(early? ew+12:0);
  const bw=(W-x0-m.r)/slots.length, gap=Math.min(1.5,bw*0.2);
  const yOf=v=>Math.max((H-m.t-m.b)*v/max,1);
  let h=`<line class="tl-axis" x1="${m.l}" y1="${H-m.b}" x2="${W-m.r}" y2="${H-m.b}"/>`;
  if(early){
    const bh=yOf(early);
    h+=`<rect x="${m.l+2}" y="${(H-m.b-bh).toFixed(1)}" width="${ew}" height="${bh.toFixed(1)}" fill="rgba(201,168,76,0.55)"><title>before ${startKey} (oldest ${oldest}): ${early}</title></rect>`+
       `<text class="tl-tick" x="${m.l+2}" y="${(H-m.b-bh-2).toFixed(1)}">${early}</text>`+
       `<text class="tl-tick" x="${m.l}" y="${H-m.b+12}">earlier</text>`;
  }
  slots.forEach((k,i)=>{
    const v=bins[k]||0, bh=yOf(v), x=x0+i*bw;
    if(v) h+=`<rect x="${(x+gap/2).toFixed(1)}" y="${(H-m.b-bh).toFixed(1)}" width="${(bw-gap).toFixed(1)}" height="${bh.toFixed(1)}" fill="rgba(90,142,175,0.55)"><title>${k}: ${v}</title></rect>`;
    const mo=k.slice(5,7);
    if(mo==='01') h+=`<text class="tl-tick" x="${x.toFixed(1)}" y="${H-m.b+12}">${k.slice(0,4)}</text>`;
    else if(mo==='07') h+=`<text class="tl-tick" x="${x.toFixed(1)}" y="${H-m.b+12}">Jul</text>`;
  });
  [0,max].forEach(v=>{const yy=H-m.b-(H-m.t-m.b)*v/max; h+=`<text class="tl-tick" x="2" y="${yy+3}">${v}</text>`;});
  svg.innerHTML=h;
  REACH={early,oldest,startKey};
  note.textContent=`Months ${startKey} to ${key(end)}`+
    (early?` · earlier: ${early} signals, oldest source ${oldest}`:'')+
    (dropped?` · ${dropped} year-only dates not shown`:'');
  drawAge();
}

// ---- age of the source when engaged (publication -> signal) ----
function drawAge(){
  // The claim under the vintage chart is "old ideas can be freshly engaged"; this
  // counts it. Needs a full date on both ends; the rest are declared, not guessed.
  // A source dated AFTER its signal is impossible as stated, so it gets its own
  // bar instead of hiding inside the freshest bin.
  const card=vintageCards();
  const svg=$('#srcage'), note=$('#agenote'), imp=$('#implication'); const H=CH,W=fitW(svg,H),m={l:34,r:10,t:14,b:22};
  imp.innerHTML='';
  const B=[['≤1 wk',7],['≤1 mo',31],['≤3 mo',92],['≤1 yr',366],['≤3 yr',1096],['>3 yr',Infinity],['after signal',null]];
  const n=B.map(()=>0); let undated=0, used=0;
  const full=/^\d{4}-\d{2}-\d{2}/;
  card.forEach(s=>{
    const d=(full.test(s.source_date)&&full.test(s.date||''))? (Date.parse(s.date.slice(0,10))-Date.parse(s.source_date.slice(0,10)))/864e5 : NaN;
    if(isNaN(d)){undated++;return;}
    used++;
    if(d<0){n[B.length-1]++;return;}
    n[B.findIndex(b=>b[1]!==null && d<=b[1])]++;
  });
  if(!used){svg.innerHTML='<text class="tl-tick" x="34" y="40">no card-backed signals with full dates in filter</text>';note.textContent=undated?`${undated} without a full date not shown`:'';return;}
  const max=Math.max(...n), bw=(W-m.l-m.r)/B.length;
  let h=`<line class="tl-axis" x1="${m.l}" y1="${H-m.b}" x2="${W-m.r}" y2="${H-m.b}"/>`;
  B.forEach((b,i)=>{
    const v=n[i], bh=Math.max((H-m.t-m.b)*v/max,1), x=m.l+i*bw+bw*0.2, late=b[1]===null;
    if(v) h+=`<rect x="${x.toFixed(1)}" y="${(H-m.b-bh).toFixed(1)}" width="${(bw*0.6).toFixed(1)}" height="${bh.toFixed(1)}" fill="${late?'rgba(196,91,91,0.7)':'rgba(90,142,175,0.55)'}"><title>${b[0]}: ${v}</title></rect>`+
      `<text class="tl-tick" x="${x.toFixed(1)}" y="${(H-m.b-bh-2).toFixed(1)}">${v}</text>`;
    h+= late? `<text class="tl-tick" text-anchor="end" x="${(x+bw*0.6).toFixed(1)}" y="${H-m.b+12}">${b[0]}</text>`
           : `<text class="tl-tick" x="${x.toFixed(1)}" y="${H-m.b+12}">${b[0]}</text>`;
  });
  svg.innerHTML=h;
  const late=n[B.length-1];
  note.textContent=`${used} signals with full dates`+
    (undated?` · ${undated} without a full date not shown`:'')+
    (late?` · ${late} cite a source dated after the signal (to be checked)`:'');
  // The joint reading. Every number is computed from the current filter, so the
  // sentence cannot drift from the bars beside it.
  const month=n[0]+n[1], trad=new Set(); card.forEach(s=>{trad.add(s.a);trad.add(s.b);});
  const reach=(REACH&&REACH.early)? `<b>Reach:</b> ${REACH.early} signals rest on sources published before ${REACH.startKey}, the oldest from ${REACH.oldest} &mdash; older ideas are brought back into consideration. ` : '';
  imp.innerHTML=reach+`<b>Pace:</b> ${Math.round(100*month/used)}% of dated signals (${month} of ${used}) were registered within a month of their source appearing, ${n[0]} of them within a week &mdash; the system keeps up with new work across ${trad.size} traditions at a rate no unaided reader could.`;
}

['#fStrength','#fSource','#fCard'].forEach(id=>$(id).addEventListener('change',()=>{drawMatrix();drawTimeline();drawVintage();if(selPair)showPair();}));
// The Reach-and-Pace card is stretched to end level with the column beside it. Any spare
// height goes into the two charts (taller bars) instead of sitting as empty space.
function drawCharts(){
  CH=96; drawVintage();
  if(typeof window==='undefined') return;
  const pr=$('#pr'), subs=pr.querySelectorAll('.subfig'); if(!subs.length) return;
  const slack=pr.getBoundingClientRect().bottom-parseFloat(getComputedStyle(pr).paddingBottom)-subs[subs.length-1].getBoundingClientRect().bottom;
  if(slack>8){ CH=96+Math.min(124,Math.floor(slack/2)); drawVintage(); }
}
drawMatrix(); drawTimeline(); drawCharts();
if(typeof window!=='undefined' && window.addEventListener){let rt; window.addEventListener('resize',()=>{clearTimeout(rt); rt=setTimeout(()=>{drawTimeline();drawCharts();},120);});}
</script>
</body></html>"""

stats = ('<b>%d</b> signals across <b>%d</b> tradition pairs &middot; '
         '<b>%s</b> &rarr; <b>%s</b> &middot; <b>%d</b> trace to a source card'
         ) % (len(sig), n_pairs, span[0], span[1], n_card)

HTML = (HTML.replace("__DATA__", data_json)
            .replace("__PAL__", palette_json)
            .replace("__STATS__", stats))
open(out, "w").write(HTML)
print("wrote", out, "(%d bytes)" % os.path.getsize(out))
