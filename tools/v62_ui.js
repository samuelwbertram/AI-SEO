// ================= v6.2: validation-spec fill rules, design label fix, Results tabs, prompt comparison table =================

// ---------- 1. Generate design: the label always shows the real state; the "click again" warning is visible ----------
(function () { const btn = $('genDesign'); if (!btn) return; const orig = btn.onclick;
  btn.onclick = e => { const before = S.design; orig(e); if (S.design === before && /click again/i.test(btn.textContent)) { $('designInfo').innerHTML = '<div class="msg err">A new design clears the conjoint answers already collected. Click <b>Generate design</b> again to confirm.</div>'; return; } renderDesignInfo(); };
  const _st = showTab; showTab = function (t) { _st(t); if (t === 'study') renderDesignInfo(); };
  renderDesignInfo(); })();

// ---------- 2. Validation products: missing specs get a fill rule, and every fill is recorded ----------
// A product's spec is "missing" when its cell is empty. The researcher picks a rule; the Lab writes the filled value
// into the product (so prompts and predictions use it) and keeps a note of what was done for the export.
const FILL_RULES = [['none', "Doesn't have it"], ['avg', 'Average of the other products'], ['min', 'Minimum of the other products'], ['mode', 'Most common level of the others']];
const isBlank = v => v == null || String(v).trim() === '';
const specMissing = (p, a) => isBlank(p.display[a.name]) && !(a.type === 'categorical' && p.level?.[a.name]);
function fillValue(a, p, rule) { const others = S.val.products.filter(q => q !== p && !isBlank(q.display[a.name]) && !(q.fills && q.fills[a.name]));
  if (a.type === 'continuous') { const nums = others.map(q => E.leadNum(q.display[a.name])).filter(v => !isNaN(v)); if (!nums.length && rule !== 'none') return null;
    const dec = Math.max(0, ...others.map(q => ((String(E.leadNum(q.display[a.name])).split('.')[1]) || '').length));
    const v = rule === 'none' ? 0 : rule === 'min' ? Math.min(...nums) : +(nums.reduce((s, x) => s + x, 0) / nums.length).toFixed(Math.min(dec, 2));
    const sample = others.find(q => !isNaN(E.leadNum(q.display[a.name])))?.display[a.name];
    return { display: sample ? String(sample).replace(/-?\d+(?:[.,]\d+)?/, String(v)) : String(v) }; }
  const lv = a.levels; let L;
  if (rule === 'none') L = lv.find(l => /^(no|none|not|without)\b/i.test(l)) || lv[0];
  else if (rule === 'min') L = lv[0];
  else { const cnt = {}; others.forEach(q => { const x = q.level?.[a.name]; if (x) cnt[x] = (cnt[x] || 0) + 1; }); L = Object.entries(cnt).sort((x, y) => y[1] - x[1])[0]?.[0] || lv[0]; }
  return { display: L, level: L }; }
function applyFill(p, a, rule) { const f = fillValue(a, p, rule); if (!f) return false; p.display[a.name] = f.display; if (a.type === 'categorical') { p.level = p.level || {}; p.level[a.name] = f.level; }
  p.fills = p.fills || {}; p.fills[a.name] = { rule, label: (FILL_RULES.find(r => r[0] === rule) || [, rule])[1], value: f.display }; save(); return true; }
function clearFill(p, a) { if (p.fills) delete p.fills[a.name]; p.display[a.name] = ''; if (p.level) delete p.level[a.name]; save(); }
function missingSpecs() { const out = []; S.val.products.forEach(p => S.study.attrs.forEach(a => { if (specMissing(p, a)) out.push({ p, a }); })); return out; }
function fillRows() { const o = []; S.val.products.forEach(p => Object.entries(p.fills || {}).forEach(([attr, f]) => o.push({ Product: p.name, Attribute: attr, Rule: f.label, FilledValue: f.value }))); return o; }
(function () { const _rv = renderVal; renderVal = function () { _rv(); const box = $('valTable'); if (!box || !S.val.products.length) return;
    const A = S.study.attrs;
    box.querySelectorAll('input[data-a]').forEach(inp => { const p = S.val.products[+inp.dataset.p], a = A.find(x => x.name === inp.dataset.a); if (!p || !a) return; const f = p.fills?.[a.name];
      inp.addEventListener('change', () => { if (p.fills) delete p.fills[a.name]; save(); });   // typed by hand: no longer a fill
      if (f) { inp.insertAdjacentHTML('afterend', `<div class="fillnote">filled: ${esc(f.label.toLowerCase())} <button class="x" data-unfill="${inp.dataset.p}|${esc(a.name)}" title="Clear this fill">✕</button></div>`); return; }
      if (!specMissing(p, a)) return;
      const hasNone = a.type !== 'categorical' || a.levels.some(l => /^(no|none|not|without)\b/i.test(l));
      const rules = FILL_RULES.filter(([r]) => (a.type === 'categorical' ? r !== 'avg' : r !== 'mode') && (r !== 'none' || hasNone));
      inp.insertAdjacentHTML('afterend', `<div><select data-fill="${inp.dataset.p}|${esc(a.name)}" class="fillsel"><option value="">⚠ missing: fill how?</option>${rules.map(([v, l]) => `<option value="${v}">${esc(l)}</option>`).join('')}</select></div>`); });
    box.querySelectorAll('[data-fill]').forEach(sel => sel.onchange = () => { const [i, n] = sel.dataset.fill.split('|'); const p = S.val.products[+i], a = A.find(x => x.name === n); if (sel.value && !applyFill(p, a, sel.value)) alertMsg(`No other product has a value for ${a.name}, so that rule can't be used.`); renderVal(); });
    box.querySelectorAll('[data-unfill]').forEach(b => b.onclick = () => { const [i, n] = b.dataset.unfill.split('|'); clearFill(S.val.products[+i], A.find(x => x.name === n)); renderVal(); });
    const miss = missingSpecs().length, filled = fillRows().length;
    box.insertAdjacentHTML('afterbegin', `<div class="msg ${miss ? 'err' : 'ok'}" style="margin:6px 0">${miss ? `<b>${miss} missing spec${miss === 1 ? '' : 's'}.</b> Choose how to fill each one (⚠ in the table) before you run: the conjoint predicts these products, and the OPP and storefront show them to the model.` : 'Every product has a value for every attribute.'}${filled ? ` ${filled} value${filled === 1 ? ' was' : 's were'} filled by a rule; each fill is listed in the export (Raw data → Validation fills).` : ''}</div>`); };
  function alertMsg(t) { if (typeof msg === 'function' && $('findOut')) msg('findOut', t, false); }
  const st = document.createElement('style'); st.textContent = '.fillsel{font-size:11px;padding:2px;max-width:160px;border-color:#c0392b}.fillnote{font-size:11px;color:#8a5a00}.fillnote .x{font-size:10px;padding:0 4px}'; document.head.appendChild(st); })();
PARTS.push(['valfills', 'Validation fills: missing specs and how each was filled']);
(function () { const _pr = partRows; partRows = function (k) { return k === 'valfills' ? fillRows() : _pr(k); };
  const raw = EXPORT_BUNDLES.find(b => b.id === 'raw'); if (raw && !raw.parts.includes('valfills')) raw.parts.push('valfills'); })();

// ---------- 3. Export: "Jeff's analysis" is now "Fundamentals analysis" ----------
(function () { const b = EXPORT_BUNDLES.find(x => x.id === 'jeff'); if (b) b.title = 'Fundamentals analysis'; })();

// ---------- 4. Results page: tabs, each showing only its own section ----------
const RES_TABS = [['summary', 'Summary'], ['one', 'One model'], ['models', 'Compare models'], ['prompts', 'Compare prompts'], ['within', 'One model, all prompts']];
let resTab = 'summary';
const stdCond = () => S.conditions.find(c => !hasBrief(c) && !c.briefOn && !isGeneral(c)) || S.conditions[0];
const hasPromptConds = () => S.conditions.some(c => hasBrief(c) || isGeneral(c));
const MODEL_PARTS_HELP = `<div class="card"><h3 style="margin-top:0">What this comparison shows</h3><ul class="hint" style="margin:0">
  <li><b>Summary cards:</b> for each model, which attributes clearly push its choices and whether its conjoint predicted its OPP rankings and storefront picks.</li>
  <li><b>Coefficients side by side:</b> each attribute's effect (B) in each model; bold = clear effect (p &lt; .05). "Holds in" counts the models where the effect points the same way and is clear.</li>
  <li><b>Relative importance:</b> each attribute's share of the model's decision (%), so models can be compared on the same scale.</li>
  <li><b>Do runs share preferences?</b> Spearman ρ between two models' predicted orders of the real products; near 1 = they would rank the products the same way.</li></ul></div>`;
function impOf(u) { const f = u && S.fits[u.key]?.fit; return f ? Object.fromEntries(f.importance.map(x => [x.attr, x.pct])) : null; }
function promptTableHTML(m) { const U = units().filter(u => u.m === m), std = U.find(u => !hasBrief(u.c) && !u.c.briefOn && !isGeneral(u.c)), gen = U.find(u => isGeneral(u.c)), pris = U.filter(u => hasBrief(u.c) && !isGeneral(u.c));
  if (!pris.length && !gen) return '';
  return pris.concat(pris.length ? [] : [gen]).map(pu => { const I = { std: impOf(std), gen: impOf(gen), pri: impOf(pu) }; if (!I.pri && !I.gen) return `<div class="card"><h3>${esc(m.label)}</h3><p class="hint">Not analysed yet.</p></div>`;
    const targets = new Set(briefTargets(pu.c)), base = I.gen ? 'gen' : 'std', baseName2 = I.gen ? 'General' : 'Standard';
    const attrs = S.study.attrs.map(a => a.name).sort((x, y) => (targets.has(y) - targets.has(x)) || ((I.pri?.[y] ?? 0) - (I.pri?.[x] ?? 0)));
    const cell = v => v == null ? '—' : v.toFixed(1) + '%';
    const chg = (a) => { const d = (I.pri?.[a] ?? NaN) - (I[base]?.[a] ?? NaN); if (isNaN(d)) return '<td class="num">—</td>'; const c = Math.abs(d) < 1 ? '' : d > 0 ? 'up' : 'down'; return `<td class="num chg ${c}">${d > 0 ? '+' : ''}${d.toFixed(1)} pts</td>`; };
    const mx = Math.max(1, ...attrs.flatMap(a => [I.pri?.[a] ?? 0, I[base]?.[a] ?? 0]));
    const bars = attrs.map(a => `<div class="pbar"><div class="pbl">${targets.has(a) ? '★ ' : ''}${esc(a)}</div><div><div class="pb g" style="width:${100 * (I[base]?.[a] ?? 0) / mx}%"></div><div class="pb p" style="width:${100 * (I.pri?.[a] ?? 0) / mx}%"></div></div></div>`).join('');
    const ba = briefAnalysis().find(b => b.modelKey === mkey(m) && b.brief === pu.c.label && b.baseRole === (I.gen ? 'general' : 'standard'));
    return `<div class="card"><h3 style="margin-top:0">${esc(m.label)} · ${esc(pu.c.label)} vs ${baseName2} prompt</h3><p class="hint">“${esc(pu.c.brief || '')}” · ★ = attribute the prompt asks for · relative importance of every attribute</p>
      <table class="promptcmp"><tr><th>Attribute</th><th class="num">Standard</th><th class="num">General</th><th class="num">Prioritised</th><th class="num">Change (Prioritised − ${baseName2})</th></tr>${attrs.map(a => `<tr class="${targets.has(a) ? 'tgt' : ''}"><td>${targets.has(a) ? '★ ' : ''}${esc(a)}</td><td class="num">${cell(I.std?.[a])}</td><td class="num">${cell(I.gen?.[a])}</td><td class="num">${cell(I.pri?.[a])}</td>${chg(a)}</tr>`).join('')}</table>
      <h3>${baseName2} (grey) vs Prioritised (colour)</h3><div class="pbars">${bars}</div>
      ${ba && !ba.error ? `<h3>Tests</h3>${briefSentences(ba)}` : ''}</div>`; }).join(''); }
function promptsTabHTML() { if (!hasPromptConds()) return '<div class="card"><p class="hint">No prioritised or general recommendation prompt in this study. Turn it on at page 4 (Models &amp; conditions), run, then analyse.</p></div>';
  return S.models.filter(m => m.provider !== 'import' && !m.skip).map(promptTableHTML).join('') + `<details class="fulltables"><summary>Show every comparison in words (prioritised vs general, each vs standard)</summary>${briefsHTML()}</details>`; }
(function () { const sel = $('viewSel'); const bar = document.createElement('div'); bar.id = 'resTabs'; bar.className = 'restabs'; sel.closest('.row').insertAdjacentElement('afterend', bar);
  const sub = document.createElement('div'); sub.className = 'row'; sub.id = 'resSubRow'; sub.innerHTML = '<label id="resSubLbl"><span></span> <select id="resSub"></select></label>'; bar.insertAdjacentElement('afterend', sub);
  sel.closest('label').style.display = 'none';
  const st = document.createElement('style'); st.textContent = `.restabs{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}.restabs button{border:1px solid #d8d5ce;background:#fafaf7;border-radius:99px;padding:6px 14px;cursor:pointer;font-weight:600}.restabs button.on{background:#2f5d50;color:#fff;border-color:#2f5d50}.restabs button:disabled{opacity:.4;cursor:default}
    .promptcmp td.chg.up{background:#e3f4e8;color:#1e6b3a;font-weight:700}.promptcmp td.chg.down{background:#fbe6e4;color:#a5281b;font-weight:700}.promptcmp tr.tgt td:first-child{font-weight:700}
    .pbars{display:grid;gap:6px}.pbar{display:grid;grid-template-columns:170px 1fr;gap:8px;align-items:center}.pbl{font-size:.9em}.pb{height:9px;border-radius:4px;margin:2px 0}.pb.g{background:#b9b6ae}.pb.p{background:#2f5d50}`; document.head.appendChild(st); })();
renderResults = function () { const U = units(), fitted = Object.keys(S.fits || {}).length;
  const tabs = RES_TABS.filter(([k]) => k !== 'prompts' || hasPromptConds()).filter(([k]) => k !== 'within' || S.conditions.length > 1);
  if (!tabs.some(([k]) => k === resTab)) resTab = 'summary';
  $('resTabs').innerHTML = tabs.map(([k, l]) => `<button data-rt="${k}" class="${k === resTab ? 'on' : ''}"${fitted ? '' : ' disabled'}>${l}</button>`).join('');
  $('resTabs').querySelectorAll('[data-rt]').forEach(b => b.onclick = () => { resTab = b.dataset.rt; renderResults(); });
  const subSel = $('resSub'), subRow = $('resSubRow'), cur = subSel.value; let opts = [], lbl = '';
  if (resTab === 'one') { opts = U.map(u => [u.key, u.label]); lbl = 'Model'; }
  if (resTab === 'models') { opts = S.conditions.map(c => [c.id, c.label]); lbl = 'Prompt'; }
  if (resTab === 'within') { opts = S.models.filter(m => m.provider !== 'import' && !m.skip).map(m => [mkey(m), m.label]); lbl = 'Model'; }
  subRow.style.display = opts.length > 1 ? '' : 'none'; $('resSubLbl').firstElementChild.textContent = lbl;
  subSel.innerHTML = opts.map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join(''); if (opts.some(o => o[0] === cur)) subSel.value = cur;
  else if (resTab === 'models') subSel.value = stdCond()?.id || ''; subSel.onchange = renderResults;
  if (!fitted) { $('resOut').innerHTML = `<div class="card"><p class="hint">Press Analyse after a run. Then pick a tab: Summary (all models, standard prompt), One model (every table for one model), Compare models, Compare prompts (prioritised vs general vs standard), or One model across all prompts.</p></div>`; return; }
  const v = subSel.value || opts[0]?.[0];
  if (resTab === 'summary') { const c = stdCond(), list = U.filter(u => u.c.id === c?.id || u.c.id === 'import').map(u => S.fits[u.key]).filter(Boolean); $('resOut').innerHTML = summaryHTML(list, 'Summary · ' + (c?.label || '')) || '<p class="hint">No analysis for the standard prompt yet.</p>'; return; }
  if (resTab === 'one') { const a = S.fits[v]; $('resOut').innerHTML = a ? summaryHTML([a], 'Summary · ' + a.label) + renderOne(a) : '<p class="hint">Not analysed yet.</p>'; return; }
  if (resTab === 'models') { const list = U.filter(u => u.c.id === v || u.c.id === 'import').map(u => S.fits[u.key]).filter(Boolean); $('resOut').innerHTML = MODEL_PARTS_HELP + summaryHTML(list, 'Summary') + renderCompare(list, 'Model comparison'); return; }
  if (resTab === 'within') { const list = U.filter(u => mkey(u.m) === v).map(u => ({ ...S.fits[u.key], label: u.c.label })).filter(a => a && (a.fit || a.avgRank || a.share)); $('resOut').innerHTML = summaryHTML(list, 'Summary across prompts') + renderCompare(list, 'One model across prompts'); return; }
  if (resTab === 'prompts') { $('resOut').innerHTML = promptsTabHTML(); } };
