"""Prioritised attributes prompt vs standard prompt (v5.7): headless-browser test with a simulated model (no API calls, no cost).

Checks the simple setup on page 4: one switch adds one prioritised prompt condition; run-count labels show what each
option adds; the optional general recommendation prompt adds a third condition; results compare the prioritised prompt
with the standard prompt AND with the general recommendation prompt, covering every attribute; switching off and on
brings the typed prompt back.

    python tests/prompt_compare_test.py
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
        r = await pg.evaluate("""() => { S.models = []; loadStudy3(); S.models = []; addModel('sim', 'sim-11', 'Simulated A'); addModel('sim', 'sim-22', 'Simulated B');
          Object.assign(S.settings, { runSize: 'pilot', pilotPairs: 400, pilotRanks: 10, pilotTrials: 40, validationTrials: 4, spendCap: 0 });
          S.conditions = [{ id: 'c1', label: 'Default', temperature: '' }]; save(); syncAll(); showTab('models');
          const off = document.getElementById('briefEd').innerText; $('pcOn').click(); const n1 = S.conditions.length;
          return { off, n1, warn: document.getElementById('briefEd').innerText.includes('Type the prompt before you run'), cond: document.querySelector('#addCond + .addsRuns')?.innerText, model: document.querySelector('#addModelBtn + .addsRuns')?.innerText }; }""")
        print(r)
        check('Adds another 2 runs' in r['off'], 'Switch shows "(Adds another 2 runs · … questions)" for 2 models')
        check(r['n1'] == 2 and r['warn'], 'Switching on adds one prioritised prompt condition, with a warning until the prompt is typed')
        check(r['cond'] and 'Adds another 2 runs' in r['cond'] and r['model'] and 'Adds another 2 runs' in r['model'], 'Add condition / Add model buttons say how many runs they add')
        r = await pg.evaluate("""() => { const c = S.conditions[1]; c.brief = 'Find me the best everyday e-reader with lots of storage and good battery life.'; c.briefTargets = ['Storage', 'Battery life']; save(); renderConds();
          const genLbl = document.getElementById('briefEd').innerText.includes('Also run a general recommendation prompt (Adds another 2 runs'); $('pcGen').click();
          return { genLbl, n: S.conditions.length, gen: S.conditions.find(c => c.role === 'general')?.brief }; }""")
        check(r['genLbl'] and r['n'] == 3 and r['gen'] == 'Can you recommend a good e-reader?', f"General recommendation prompt is optional, labelled, and adds a third condition (“{r['gen']}”)")
        await pg.locator('#briefEd').screenshot(path='/tmp/page4_prompt.png')
        await pg.evaluate("async () => { showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300)); $('analyseAll').click(); showTab('results'); renderResults(); }")
        r = await pg.evaluate("""() => { const BA = briefAnalysis(); return { n: BA.length, errs: BA.filter(b => b.error).map(b => b.error), pairs: BA.map(b => b.model + ': ' + b.brief + ' vs ' + b.baseLabel),
          attrs: BA[0]?.imp?.length, nAttrs: S.study.attrs.length, html: $('resOut').innerHTML.includes('Prioritised attributes prompt vs standard prompt'), rows: partRows('briefs').length,
          vsGen: BA.find(b => b.baseRole === 'general' && b.role === 'prioritised') }; }""")
        print({k: v for k, v in r.items() if k != 'vsGen'})
        check(r['n'] == 6 and not r['errs'], 'Each model: prioritised vs standard, general vs standard, prioritised vs general (6 comparisons, no errors)')
        check(r['attrs'] == r['nAttrs'], f"Comparison covers every attribute ({r['attrs']} of {r['nAttrs']})")
        check(r['vsGen'] and next(x for x in r['vsGen']['imp'] if x['attr'] == 'Storage')['change'] > 5, 'Prioritised prompt raises storage importance vs the general recommendation prompt (simulation)')
        check(r['html'] and r['rows'] > 0, 'Results card and export rows present')
        r = await pg.evaluate("""() => { showTab('models'); $('pcOn').click(); const off = S.conditions.length; $('pcOn').click(); return { off, back: S.conditions.find(c => c.briefOn && c.role !== 'general')?.brief }; }""")
        check(r['off'] == 1 and r['back'] and r['back'].startswith('Find me the best'), 'Switching off removes the extra conditions; switching back on restores the typed prompt')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
