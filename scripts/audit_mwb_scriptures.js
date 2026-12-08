// Audit scripture citations in MWB details: which are recognised by formatScriptureHtml, which verses are missing from
// bible_cited_verses.json, and which "N:N" references are NOT recognised (alias missing).
const fs = require('fs');
const { execSync } = require('child_process');
const appLogic = fs.readFileSync('app_logic.js', 'utf8');
const cited = JSON.parse(fs.readFileSync('bible_cited_verses.json', 'utf8'));
global.BIBLE_CITED_VERSES = cited;
global.escapeHtml = s => String(s || '');
global.escapeAttr = s => String(s || '');
const i1 = appLogic.indexOf('var cachedBibleCitationRegex = null;');
const i2 = appLogic.indexOf('var SCRIPTURE_STD_LANGS = [');
eval(appLogic.slice(i1, i2));

const programs = JSON.parse(execSync('python -c "import json,jeonju_mwb_data as m;print(json.dumps(m.JEONJU_MWB_PROGRAMS,ensure_ascii=False))"', { maxBuffer: 1 << 28 }).toString());
const clean = s => String(s || '').replace(/[\u200b\u200c\u200d\u2060\ufeff]/g, '');
const refs = new Map(), unmatched = new Map(), missing = new Map();
programs.forEach(w => (w.items || []).forEach(it => ['details_vi', 'details_ko'].forEach(k => (it[k] || []).forEach(p => {
  const t = clean(p);
  const html = formatScriptureHtml(t);
  const found = [...html.matchAll(/data-scripture-ref="([^"]+)"/g)].map(m => m[1]);
  found.forEach(r => {
    refs.set(r, (refs.get(r) || 0) + 1);
    const pr = parseScriptureRef(r);
    if (!pr) { unmatched.set('PARSE:' + r, 1); return; }
    pr.verses.forEach(v => { const key = pr.book + ':' + pr.chapter + ':' + v; if (!cited.verses[key] || !cited.verses[key].vi || !cited.verses[key].ko) missing.set(key, r); });
  });
  // numbers like "Êxê 3:8" that were not turned into a badge
  const stripped = html.replace(/<span class="scripture-badge"[^>]*>[^<]*<\/span>/g, '');
  [...stripped.matchAll(/([^\s(;—]*[^\s\d(;—:][^\s\d:]*)\s+\d+\s*:\s*\d+/g)].forEach(m => unmatched.set(m[0], (unmatched.get(m[0]) || 0) + 1));
}))));
console.log('recognised refs:', refs.size);
if (process.argv.includes('--list')) console.log([...refs.keys()].sort().join(' | '));
console.log('missing verses (' + missing.size + '):', JSON.stringify([...missing.keys()]));
console.log('UNRECOGNISED (' + unmatched.size + '):');
[...unmatched.keys()].sort().forEach(x => console.log('  ' + x));
fs.writeFileSync('scripts/_mwb_missing_verses.json', JSON.stringify([...missing.keys()].map(k => k.split(':').map(Number))));
