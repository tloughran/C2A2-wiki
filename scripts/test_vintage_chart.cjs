#!/usr/bin/env node
// test_vintage_chart.cjs -- the Level-2 "source-material vintage" chart must
// always DRAW, and must account for every card-backed signal.
//
// Why: on 2026-10-15 one 1995 paper stretched the monthly axis to 374 bins. Each
// bar came out 1.27px wide minus a 1.5px gap -- a negative width, which SVG does
// not draw -- so the chart showed an axis and no bars for seven weeks while the
// regen guards (which check the data, not the picture) stayed green. Separately,
// year-only source dates were dropped without a word.
//
// 2026-12-08: the first fix (yearly bins past 10 years) drew, but spent 25 empty
// years of axis on five signals and put all of 2026 in one bar -- drawable and
// useless. The chart is now a fixed recent window by month plus ONE "earlier"
// bar, with a second chart for the age of each source when it was engaged. So
// the checks are: every bar drawable, the axis bounded however old a source is,
// every card-backed signal either drawn or declared, and an impossible date
// (source after signal) shown as its own bar, never folded into "fresh".
//
// Usage: node scripts/test_vintage_chart.cjs      (builds from prototypes/signals_grown.json)
const fs = require('fs'), os = require('os'), path = require('path');
const { execFileSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'vintage-')), 'l2.html');
execFileSync('python3', [path.join(ROOT, 'prototypes/build_prototype.py'),
  path.join(ROOT, 'prototypes/signals_grown.json'), out], { stdio: 'ignore' });
const html = fs.readFileSync(out, 'utf8');
const js = html.slice(html.lastIndexOf('<script>') + 8, html.lastIndexOf('</script>'));
const MAX_BARS = 25;   // 24 months + the one "earlier" bar

function render(mutate) {   // run the page script against a stub DOM, with SIG swapped
  const els = {};
  const el = id => els[id] || (els[id] = { value: '', checked: false, innerHTML: '', textContent: '',
    setAttribute() {}, addEventListener() {}, querySelectorAll() { return []; } });
  const src = js.replace('const SIG = ', 'let SIG = ').replace('let selPair', 'SIG=MUT(SIG);let selPair') +
    ';const q=s=>document.querySelector(s);' +
    'return {vin:q("#srcvintage").innerHTML,vnote:q("#vintagenote").textContent,' +
    'age:q("#srcage").innerHTML,anote:q("#agenote").textContent,imp:q("#implication").innerHTML,SIG};';
  return new Function('document', 'MUT', src)({ querySelector: el }, mutate);
}
const barsOf = svg => [...svg.matchAll(/<rect[^>]*width="([-\d.]+)"[^>]*>\s*<title>([^:]+): (\d+)/g)]
  .map(b => ({ w: +b[1], label: b[2], n: +b[3] }));
const num = (txt, re) => +((txt.match(re) || [0, 0])[1]);
const cardCount = S => S.filter(s => s.source === 'card' && /^\d{4}/.test(s.source_date || '')).length;
const sum = bars => bars.reduce((a, b) => a + b.n, 0);
let failed = 0;
function report(name, ok, detail) {
  console.log((ok ? '  PASS  ' : '  FAIL  ') + name + ' (' + detail + ')');
  if (!ok) failed++;
}
const d = s => s.source_date || '';
const aCard = S => S.find(s => s.source === 'card' && /^\d{4}-\d{2}-\d{2}/.test(d(s)));

// 1. A decades-old source must not stretch the axis: it lands in "earlier".
{
  const r = render(S => S.concat([{ ...aCard(S), source_date: '1995-10-01' }]));
  const bars = barsOf(r.vin), early = bars.find(b => /^before /.test(b.label));
  const declared = num(r.vnote, /(\d+) year-only/), card = cardCount(r.SIG);
  report('a 1995 source is counted in one "earlier" bar and the axis stays bounded',
    bars.length > 0 && bars.length <= MAX_BARS && bars.every(b => b.w > 0) &&
    !!early && /oldest 1995/.test(early.label) && sum(bars) + declared === card &&
    // the summary sentence above the charts must quote the bar, not a typed number
    r.imp.includes(early.n + ' signals rest on sources published before') && /oldest from 1995/.test(r.imp),
    `bars ${bars.length}, earlier ${early ? early.n : 'MISSING'}, drawn ${sum(bars)} + declared ${declared} of ${card}`);
}
// 2. A short span has no "earlier" bar, and a year-only date inside it is declared.
{
  const r = render(S => S.filter(s => d(s) >= '2025-06').concat([{ ...aCard(S), source_date: '2026 (approx)' }]));
  const bars = barsOf(r.vin), early = bars.find(b => /^before /.test(b.label));
  const declared = num(r.vnote, /(\d+) year-only/), card = cardCount(r.SIG);
  report('a short span draws by month, no "earlier" bar, year-only dates declared',
    bars.length > 0 && bars.length <= MAX_BARS && bars.every(b => b.w > 0) &&
    !early && declared >= 1 && sum(bars) + declared === card,
    `bars ${bars.length}, drawn ${sum(bars)} + declared ${declared} of ${card}`);
}
// 3. The age chart accounts for every card-backed signal, and a source dated
//    after its signal gets its own bar.
{
  const after = r => (barsOf(r.age).find(b => b.label === 'after signal') || { n: 0 }).n;
  const base = render(S => S);
  const r = render(S => { const c = aCard(S); return S.concat([{ ...c, source_date: '2099-01-01' }]); });
  const bars = barsOf(r.age), undated = num(r.anote, /(\d+) without a full date/), card = cardCount(r.SIG);
  report('age chart: every signal drawn or declared; a future-dated source is flagged',
    bars.length > 0 && bars.every(b => b.w > 0) && sum(bars) + undated === card &&
    after(r) === after(base) + 1 && /after the signal/.test(r.anote) &&
    r.imp.includes('(' + (bars[0].n + bars[1].n) + ' of ' + sum(bars) + ')'),
    `bars ${bars.length}, drawn ${sum(bars)} + undated ${undated} of ${card}, after-signal ${after(base)} -> ${after(r)}`);
}
process.exit(failed ? 1 : 0);
