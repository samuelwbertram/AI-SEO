"""v6.3 headless-browser test (simulated models, no API cost): text with no number counts as a missing spec,
fill dropdown shows each rule's value plus other products' values, Find real products is the main button,
and Analyse shows a clear error instead of failing silently.

    python tests/v63_test.py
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
        r = await pg.evaluate("""() => { loadStudy3(); showTab('products'); const row = document.querySelector('[data-ptab="find"]').parentElement;
          return { first: row.firstElementChild.dataset.ptab, cls: row.firstElementChild.className, hint: !!$('realHint'), title: document.title }; }""")
        check(r['first'] == 'find' and r['cls'] == 'b' and r['hint'], 'Page 2: "Find real products online" is the first, main button, with a "Start here" line')
        check('v6.3' in r['title'], 'Tab title shows v6.3')
        # Sam's bug: battery life written in words
        r = await pg.evaluate("""() => { const P = S.val.products, a = S.study.attrs.find(x => x.name === 'Battery life'); P[0].display[a.name] = 'Up to one month'; P[1].display[a.name] = 'up to a month'; renderVal();
          const sel = $('valTable').querySelector(`[data-fill="0|Battery life"]`); const opts = sel ? [...sel.options].map(o => o.textContent) : [];
          return { banner: $('valTable').innerText.includes('2 missing specs'), unreadNote: $('valTable').innerText.includes('no number the Lab can read'), opts, n: missingSpecs().length, red: !!$('valTable').querySelector('input.unread') }; }""")
        print(r)
        check(r['n'] == 2 and r['banner'] and r['unreadNote'] and r['red'], 'Text with no number ("Up to one month") counts as a missing spec, highlighted, with a note saying why')
        check(any('Average of the other products →' in o and 'week' in o for o in r['opts']) and any('Minimum of the other products →' in o for o in r['opts']), 'Fill dropdown shows the value each rule would give')
        check(any(o.startswith('Up to') and '→' not in o for o in r['opts'][3:]), 'Fill dropdown also lists values other products already have')
        # Analyse with the bad values still in: clear error, results still drawn
        await pg.evaluate("""() => { S.models = []; addModel('sim', 'sim-11', 'Simulated A'); Object.assign(S.settings, { runSize: 'pilot', pilotPairs: 200, pilotRanks: 10, pilotTrials: 40, validationTrials: 4, spendCap: 0 });
          S.conditions = [{ id: 'c1', label: 'Standard prompt', temperature: '' }]; save(); syncAll(); }""")
        await pg.evaluate("async () => { showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300)); showTab('results'); $('analyseAll').click(); }")
        r = await pg.evaluate("() => ({ msg: $('resMsg').innerText, tabs: [...document.querySelectorAll('#resTabs button')].filter(b => !b.disabled).length, out: $('resOut').innerText.length })")
        print(r['msg'][:400])
        check('✕' in r['msg'] and 'Battery life' in r['msg'] and 'Up to one month' in r['msg'], 'Analyse with an unreadable value: clear error naming the product and the text')
        check(r['tabs'] >= 1 and r['out'] > 200, 'Analyse still draws the rest of the results (tabs clickable)')
        # pick a value from another product, and the "Doesn't have it"/average path
        r = await pg.evaluate("""() => { showTab('products'); const s0 = $('valTable').querySelector('[data-fill="0|Battery life"]'); const pick = [...s0.options].find(o => o.value.startsWith('pick:')); s0.value = pick.value; s0.dispatchEvent(new Event('change'));
          const s1 = $('valTable').querySelector('[data-fill="1|Battery life"]'); s1.value = 'avg'; s1.dispatchEvent(new Event('change'));
          const rows = partRows('valfills'); return { v0: S.val.products[0].display['Battery life'], picked: pick.value.slice(5), rows, n: missingSpecs().length }; }""")
        print(r)
        check(r['v0'] == r['picked'] and r['n'] == 0, "Picking another product's value fills the cell")
        check(len(r['rows']) == 2 and r['rows'][0]['OriginalText'] == 'Up to one month' and r['rows'][0]['Rule'] == 'Same as another product', 'Fills export keeps the original text and the rule used')
        r = await pg.evaluate("() => { showTab('results'); $('analyseAll').click(); return { msg: $('resMsg').innerText, pred: Object.values(S.fits).every(a => a.pred && a.pred.every(isFinite)) }; }")
        check('✕' not in r['msg'] and 'Analysed 1 run' in r['msg'] and r['pred'], 'After fixing: Analyse runs cleanly and says what it analysed')
        # clearing a fill puts back the original text
        r = await pg.evaluate("() => { showTab('products'); clearFill(S.val.products[0], S.study.attrs.find(x => x.name === 'Battery life')); return S.val.products[0].display['Battery life']; }")
        check(r == 'Up to one month', 'Clearing a fill restores the original text')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
