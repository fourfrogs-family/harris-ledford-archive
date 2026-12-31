#!/usr/bin/env node
/* Journey maps framed on their own story (Halley, 31 Dec 2026, on Down the Great Wagon Road: "this doesn't need to have the
   atlantic in it?").   node tools/journey_frame_31dec.js [--check], then tools/version_tags.py.
   Writes journey-local-<page>.js (the tight frame, state lines, rivers, old roads and place names; land and rivers from Natural
   Earth, public domain, kept in tools/journey_local_31dec.json) and loads it on the page before journeys.js (engine v1.9.4).
   One far-off start no longer shrinks everything else: it comes in from the map's edge with a small mark. The crossing itself
   is told on Across the ocean, which the card links to. The old roads are drawn through the towns they ran by, roughly. */
'use strict';
const fs = require('fs'), path = require('path'), root = path.resolve(__dirname, '..'), check = process.argv.includes('--check');
const GEO = JSON.parse(fs.readFileSync(path.join(__dirname, 'journey_local_31dec.json'), 'utf8'));
const CFG = {
  'wagon-road': { frame: [-85.1, -75.7, 34.75, 38.35], box: [-93, -71, 31.5, 42],
    states_at: [['VIRGINIA', 37.75, -78.3], ['NORTH CAROLINA', 35.72, -78.1], ['TENNESSEE', 35.75, -84.3], ['KENTUCKY', 37.95, -84.1]],
    towns: [['Surry County', 'Surry County, Virginia', 37.12, -76.89, 'l'], ['Moore County', 'Moore County, North Carolina', 35.31, -79.49, 'r'], ['Wilkes County', 'Wilkes County, North Carolina', 36.21, -81.17, 'r'],
      ['Hawkins County', 'Hawkins County, Tennessee', 36.44, -82.95, 'b'], ['Scott County', 'Scott County, Virginia', 36.72, -82.6, 'r'], ['Owsley County', 'Owsley County, Kentucky', 37.41, -83.69, 'r'], ['Clay County', 'Clay County, Kentucky', 37.16, -83.71, 'l']],
    far: { 'mv-m29': { label: 'From Ulster, 1741', say: 'Across the ocean', href: 'across.html?j=M29' } },
    key: '<li><svg width="26" height="10" aria-hidden="true"><path d="M2 5h22" stroke="#e9e2c8" stroke-width="5" stroke-linecap="round"/><path d="M2 5h22" stroke="#7a5230" stroke-width="1.6" stroke-linecap="round"/></svg>The old wagon roads, roughly</li>' },
  'stensons': { frame: [-120.5, -75.5, 38, 50], box: [-135, -62, 30, 60],
    states_at: [['MONTANA', 45.6, -107.6], ['NEBRASKA', 41.2, -99.6], ['CANADA', 50.2, -100]],
    towns: [['Niagara Falls, New York', 'Niagara Falls, New York', 43.1, -79.017, 'b'], ['Milan Township, Illinois', 'Milan Township, Illinois', 41.845, -88.877, 'b'], ['Fairfield, Washington', 'Fairfield, Washington', 47.385, -117.175, 'b']],
    far: { 'mv-m11': { label: 'From Nottingham, 1850', say: 'Across the ocean', href: 'across.html?j=M11' } }, key: '' },
};
let bad = 0;
const put = (f, t) => { const p = path.join(root, f), was = fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : ''; if (was === t) return; if (check) { console.log('out of date: ' + f); bad++; } else { fs.writeFileSync(p, t); console.log('wrote ' + f); } };
for (const k in CFG) {
  const { key, ...c } = CFG[k], g = GEO[k];
  put('journey-local-' + k + '.js', '/* ' + k + '.html: its own local map. Written by tools/journey_frame_31dec.js; do not edit by hand. */\nwindow.JM_LOCAL = ' + JSON.stringify({ ...c, ...g }) + ';\n');
  let s = fs.readFileSync(path.join(root, k + '.html'), 'utf8');
  if (!s.includes('journey-local-' + k + '.js')) s = s.replace(/(<script src="\/assets\/engine\/v[\d.]+\/map-detail\.js"><\/script>)/, '<script src="journey-local-' + k + '.js"></script>\n$1');
  if (!s.includes('journey-local-' + k + '.js')) { console.error(k + ': no place to load the local map'); process.exit(1); }
  if (key && !s.includes(key)) s = s.replace(/(<ul class="j-key"[^>]*>[\s\S]*?)(<\/ul>)/, (m, a, b) => a + key + b);
  put(k + '.html', s);
}
if (check) console.log(bad ? 'run node tools/journey_frame_31dec.js' : 'ok'); process.exit(bad ? 1 : 0);
