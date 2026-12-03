"""v6.2 headless-browser test (simulated models, no API cost): validation fill rules with notes, design label,
Results tabs (each tab shows only its own section), prompt comparison table + bars, Fundamentals rename.

    python tests/v62_test.py
"""
import asyncio, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright
HTML = (Path(__file__).resolve().parent.parent / 'index.html').as_uri()
def chrome():
    for c in ('google-chrome', 'chrome', 'chromium', 'chromium-browser'):
        if shutil.which(c): return shutil.which(c)
    return None
async def main():
    res = []
    def check(ok, what): res.append(bool(ok)); print(('PASS  ' if ok else 'FAIL  ') + what)
    async with async_playwright() as p:
        exe = chrome(); b = await p.chromium.launch(**({'executable_path': exe} if exe else {}), args=['--no-sandbox'])
        pg = await (await b.new_context(viewport={'width': 1300, 'height': 1000})).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(HTML); await pg.wait_for_timeout(1200); await pg.evaluate("() => tourEnd()")
        # design label
        r = await pg.evaluate("""async () => { loadStudy3(); showTab('study'); S.results = { x: { conjoint: { a: 1 } } }; const it = $('iterations'); it.value = 120; it.dispatchEvent(new Event('input'));
          $('genDesign').click(); const first = $('designInfo').innerText; $('genDesign').click(); const second = $('designInfo').innerText; S.results = {}; return { first, second }; }""")
        check('Click Generate design again' in r['first'] and '120 fixed pairs' in r['second'], 'Generate design: visible "click again" warning, then the label shows the new design')
        # validation fills
        r = await pg.evaluate("""() => { showTab('products'); const P = S.val.products, A = S.study.attrs; const cont = A.find(a => a.type === 'continuous'), cat = A.find(a => a.type === 'categorical' && a.levels.includes('No'));
          P[1].display[cont.name] = ''; P[2].display[cat.name] = ''; if (P[2].level) delete P[2].level[cat.name]; renderVal();
          const banner = $('valTable').innerText.includes('2 missing specs'); const sels = $('valTable').querySelectorAll('[data-fill]').length;
          const others = P.filter((q, i) => i !== 1).map(q => E.leadNum(q.display[cont.name])); const exp = others.reduce((s, v) => s + v, 0) / others.length;
          const s1 = $('valTable').querySelector(`[data-fill="1|${cont.name}"]`); s1.value = 'avg'; s1.dispatchEvent(new Event('change'));
          const s2 = $('valTable').querySelector(`[data-fill="2|${cat.name}"]`); s2.value = 'none'; s2.dispatchEvent(new Event('change'));
          return { banner, sels, cont: cont.name, cat: cat.name, got: E.leadNum(P[1].display[cont.name]), exp, catLevel: P[2].level[cat.name], catDisp: P[2].display[cat.name], note: $('valTable').innerText.includes('filled: average of the other products'), ok: $('valTable').innerText.includes('Every product has a value'), rows: partRows('valfills'), pred: productForPrediction(P[1])[cont.name].value }; }""")
        print({k: v for k, v in r.items() if k != 'rows'}, r['rows'])
        check(r['banner'] and r['sels'] == 2, 'Missing specs: banner counts them and each gets a "fill how?" choice')
        check(abs(r['got'] - r['exp']) < 0.06 and r['pred'] == r['got'], f"Average fill writes the others' mean into the product and the prediction uses it ({r['got']} vs {r['exp']:.2f})")
        check(r['catLevel'] and r['catLevel'].lower().startswith('no') and r['catDisp'] == r['catLevel'], f"\"Doesn't have it\" sets the 'no/none' level ({r['cat']}: {r['catLevel']})")
        check(r['note'] and r['ok'] and len(r['rows']) == 2, 'Each fill shows a note and is listed in the export (Validation fills)')
        # run with prompts, analyse, tabs
        await pg.evaluate("""() => { S.models = []; addModel('sim', 'sim-11', 'Simulated A'); addModel('sim', 'sim-22', 'Simulated B');
          Object.assign(S.settings, { runSize: 'pilot', pilotPairs: 300, pilotRanks: 10, pilotTrials: 40, validationTrials: 4, spendCap: 0 });
          S.conditions = [{ id: 'c1', label: 'Standard prompt', temperature: '' }]; save(); syncAll(); showTab('models'); $('pcOn').click();
          document.querySelector('[data-bt="Storage"]').click(); document.querySelector('[data-bt="Battery life"]').click(); }""")
        await pg.evaluate("async () => { showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300)); $('analyseAll').click(); showTab('results'); }")
        r = await pg.evaluate("""() => { const tabs = [...document.querySelectorAll('#resTabs button')].map(b => b.textContent); const out = {};
          for (const t of ['summary', 'one', 'models', 'prompts', 'within']) { document.querySelector(`[data-rt=${t}]`).click(); const h = $('resOut').innerHTML; out[t] = { promptTable: h.includes('class="promptcmp"'), help: h.includes('What this comparison shows'), coef: h.includes('Variables in the equation'), len: h.length }; }
          document.querySelector('[data-rt=prompts]').click(); const t = document.querySelector('.promptcmp'); return { tabs, out, head: t ? [...t.rows[0].cells].map(c => c.textContent.replace(/i$/, '')) : [], star: t ? t.rows[1].cells[0].textContent : '', bars: document.querySelectorAll('.pbar').length, up: document.querySelectorAll('.promptcmp td.chg.up').length }; }""")
        print(r)
        check(r['tabs'][:5] == ['Summary', 'One model', 'Compare models', 'Compare prompts', 'One model, all prompts'], 'Results tabs present')
        o = r['out']
        check(not o['summary']['promptTable'] and not o['models']['promptTable'] and o['prompts']['promptTable'], 'Each tab shows only its own section (prompt table only under Compare prompts)')
        check(o['models']['help'] and not o['summary']['help'], 'Compare models explains what each part shows')
        check(o['one']['coef'], 'One model shows the full conjoint tables directly')
        check(r['head'][:4] == ['Attribute', 'Standard', 'General', 'Prioritised'] and 'Change (Prioritised − General)' in r['head'][4] and r['star'].startswith('★'), 'Prompt table: Standard / General / Prioritised / Change vs General, asked-for attributes starred first')
        check(r['bars'] >= 9 and r['up'] >= 1, 'Bar view under the table, with green "up" changes highlighted')
        r = await pg.evaluate("() => { showTab('data'); return document.getElementById('expParts').innerText; }")
        check('Fundamentals analysis' in r and "Jeff's analysis" not in r, 'Export bundle renamed "Fundamentals analysis"')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
