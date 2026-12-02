// ---------- v5.6: Export page in six bundles instead of 21 tick-boxes ----------
// The parts themselves (and every file they produce) are unchanged: a bundle only ticks a group of parts.
// Jeff's analysis and Summary are ticked by default. Bundles with nothing in them yet are hidden
// (Jeff's analysis, Summary and Raw data always show). "Pick individual parts" opens the parts, grouped by bundle.
const EXPORT_BUNDLES = [
  { id: 'jeff', title: "Jeff's analysis", def: true, always: true,
    desc: 'The Study 2 format: coefficients, relative importance, product predictions vs actual, model fit and the Rotman bot ranking.',
    parts: ['coefs', 'importance', 'predictions', 'summary', 'ranking'] },
  { id: 'sum', title: 'Summary', def: true, always: true,
    desc: 'Plain-English summary, whether the prediction worked, and the validation check per model.',
    parts: ['plain', 'predcheck', 'valsummary'] },
  { id: 'compare', title: 'Comparing models',
    desc: 'Which coefficients hold in every run, and whether models share preferences (rho matrix). Shows with two or more analysed runs.',
    parts: ['holds', 'similarity'], show: () => expUnits().filter(u => S.fits[u.key]?.fit).length >= 2 },
  { id: 'position', title: 'Storefront position',
    desc: 'Picks by page position, the position model and the position-controlled test.',
    parts: ['positions', 'clogit', 'posctl'], show: () => bundleHasRows(['positions', 'clogit', 'posctl']) },
  { id: 'briefs', title: 'Prioritised attributes prompt',
    desc: 'Relative importance of every attribute and the weights under the prioritised prompt, compared with the standard prompt (and the general recommendation prompt, if run).',
    parts: ['briefsum', 'briefs', 'briefw'], show: () => bundleHasRows(['briefsum']) },
  { id: 'raw', title: 'Raw data and verification', always: true,
    desc: 'Every conjoint answer, storefront trial and validation answer, the full SPSS analysis and the study setup.',
    parts: ['conjoint', 'store', 'validation', 'spss', 'study'] } ];
PARTS.forEach(p => { p[1] = p[1].replace('Shopper briefs: summary per brief', 'Prioritised prompt: summary per prompt').replace('Shopper briefs: importance shift per attribute', 'Prioritised prompt: relative importance of every attribute vs the comparison prompt').replace('Shopper briefs: weights (B) baseline vs brief', 'Prioritised prompt: weights (B) vs the comparison prompt'); });
const partLabel = k => (PARTS.find(p => p[0] === k) || [, k])[1];
function bundleHasRows(keys) { return keys.some(k => { try { return partRows(k).length > 0; } catch (e) { return false; } }); }
let expTicked = null;   // remembers the ticks while you move between pages
function visibleBundles() { return EXPORT_BUNDLES.filter(b => b.always || (() => { try { return b.show(); } catch (e) { return false; } })()); }

renderExportParts = function () {
  const host = $('expParts'); if (!host) return;
  const vis = visibleBundles(), open = $('expDetails')?.open;
  if (!expTicked) expTicked = new Set(EXPORT_BUNDLES.filter(b => b.def).flatMap(b => b.parts));
  const box = (k) => `<label style="flex-direction:row;align-items:center;gap:6px;font-weight:500"><input type="checkbox" data-part="${k}" ${expTicked.has(k) ? 'checked' : ''}> ${esc(partLabel(k))}</label>`;
  host.style.display = 'block';
  host.innerHTML = `<div class="expBundles">${vis.map(b => `<label class="expBundle"><input type="checkbox" data-bundle="${b.id}"> <span><b>${esc(b.title)}</b>${b.def ? ' <span class="pill">default</span>' : ''}<br><span class="hint">${esc(b.desc)}</span></span></label>`).join('')}</div>
    ${vis.length < EXPORT_BUNDLES.length ? `<p class="hint" style="margin:6px 0 0">Hidden until there is something in them: ${EXPORT_BUNDLES.filter(b => !vis.includes(b)).map(b => esc(b.title)).join(', ')}.</p>` : ''}
    <details id="expDetails" style="margin-top:10px"${open ? ' open' : ''}><summary style="cursor:pointer">Pick individual parts</summary>
      ${vis.map(b => `<div style="margin:8px 0 0"><b>${esc(b.title)}</b><div class="row" style="margin-top:4px">${b.parts.map(box).join('')}</div></div>`).join('')}</details>`;
  host.querySelectorAll('[data-bundle]').forEach(c => c.onchange = () => { const b = EXPORT_BUNDLES.find(x => x.id === c.dataset.bundle);
    b.parts.forEach(k => { const p = host.querySelector(`[data-part="${k}"]`); if (p) p.checked = c.checked; }); syncExpTicks(); });
  host.querySelectorAll('[data-part]').forEach(c => c.onchange = syncExpTicks);
  syncExpTicks(); };
function syncExpTicks() { const host = $('expParts'); if (!host) return;
  expTicked = new Set([...host.querySelectorAll('[data-part]:checked')].map(c => c.dataset.part));
  host.querySelectorAll('[data-bundle]').forEach(c => { const b = EXPORT_BUNDLES.find(x => x.id === c.dataset.bundle), n = b.parts.filter(k => expTicked.has(k)).length;
    c.checked = n === b.parts.length; c.indeterminate = n > 0 && n < b.parts.length; }); }
$('expAll').textContent = 'Tick every bundle';
$('expAll').onclick = () => { document.querySelectorAll('#expParts [data-part]').forEach(c => c.checked = true); syncExpTicks(); };
function initExportBundles() { const sel = $('expModel'); if (sel && !sel.dataset.bundles) { sel.dataset.bundles = '1'; sel.addEventListener('change', () => renderExportParts()); }
  const st = document.createElement('style'); st.textContent = `.expBundles{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:8px}.expBundle{display:flex!important;flex-direction:row!important;align-items:flex-start;gap:8px;border:1px solid #d8d5ce;border-radius:10px;padding:10px 12px;background:#fafaf7;cursor:pointer;font-weight:400}.expBundle input{margin-top:3px}.expBundle .pill{font-size:11px;background:#e7efe9;color:#2f5d50;border-radius:99px;padding:1px 7px;font-weight:600}`; document.head.appendChild(st);
  renderExportParts(); }
