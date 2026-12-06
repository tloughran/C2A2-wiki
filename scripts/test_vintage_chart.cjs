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
// Usage: node scripts/test_vintage_chart.cjs      (builds from prototypes/signals_grown.json)
const fs = require('fs'), os = require('os'), path = require('path');
const { execFileSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'vintage-')), 'l2.html');
execFileSync('python3', [path.join(ROOT, 'prototypes/build_prototype.py'),
  path.join(ROOT, 'prototypes/signals_grown.json'), out], { stdio: 'ignore' });
const html = fs.readFileSync(out, 'utf8');
const js = html.slice(html.lastIndexOf('<script>') + 8, html.lastIndexOf('</script>'));

function render(mutate) {   // run the page script against a stub DOM, with SIG swapped
  const els = {};
  const el = id => els[id] || (els[id] = { value: '', checked: false, innerHTML: '', textContent: '',
    setAttribute() {}, addEventListener() {}, querySelectorAll() { return []; } });
  const src = js.replace('const SIG = ', 'let SIG = ').replace('let selPair', 'SIG=MUT(SIG);let selPair') +
    ';return {svg:document.querySelector("#srcvintage").innerHTML,SIG};';
  return new Function('document', 'MUT', src)({ querySelector: el }, mutate);
}
let failed = 0;
function check(name, r, wantMode) {
  const bars = [...r.svg.matchAll(/<rect[^>]*width="([-\d.]+)"[^>]*>\s*<title>[^:]+: (\d+)/g)];
  const undrawable = bars.filter(b => +b[1] <= 0).length;
  const counted = bars.reduce((a, b) => a + +b[2], 0);
  const notShown = +((r.svg.match(/(\d+) year-only/) || [0, 0])[1]);
  const card = r.SIG.filter(s => s.source === 'card' && /^\d{4}/.test(s.source_date || '')).length;
  const mode = (r.svg.match(/by (year|month)/) || [])[1];
  const ok = bars.length > 0 && undrawable === 0 && counted + notShown === card && mode === wantMode;
  console.log((ok ? '  PASS  ' : '  FAIL  ') + name +
    ` (bars ${bars.length}, undrawable ${undrawable}, drawn ${counted} + declared-not-shown ${notShown} of ${card}, ${mode})`);
  if (!ok) failed++;
}
const d = s => s.source_date || '';
// A decades-wide span must fall back to yearly bins, and then nothing is left out.
check('wide span (a 1995 source among 2026 ones) draws, by year',
  render(S => S.concat([{ ...S.find(s => s.source === 'card'), source_date: '1995-10-01' }])), 'year');
// A short span stays monthly; year-only dates cannot be placed, so they are declared.
check('short span draws by month and declares year-only dates',
  render(S => S.filter(s => d(s) >= '2025').concat([{ ...S.find(s => s.source === 'card'), source_date: '2026 (approx)' }])), 'month');
process.exit(failed ? 1 : 0);
