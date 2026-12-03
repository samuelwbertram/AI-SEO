"""v6.5 headless-browser test (simulated models, no API cost): OPP is the headline check (storefront an extra),
correlations shown apart from p-values, prompt text in an i, "Agree?" column, All details tab, range check.

    python tests/v65_test.py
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
        r = await pg.evaluate("() => [rhoP(0.632, 10), rhoP(0.5, 10), rhoP(-0.08, 10), rhoP(0.9, 30)]")
        print('p values', r)
        check(abs(r[0] - 0.0499) < 0.002 and abs(r[1] - 0.141) < 0.003 and r[2] > 0.8 and r[3] < 1e-6, 'p for a correlation matches the t test (rho .632, n 10 -> p ~ .05)')
        await pg.evaluate("""() => { loadStudy3(); S.models = []; addModel('sim', 'sim-11', 'Simulated A'); addModel('sim', 'sim-22', 'Simulated B');
          Object.assign(S.settings, { runSize: 'pilot', pilotPairs: 200, pilotRanks: 10, pilotTrials: 40, validationTrials: 4, spendCap: 0 });
          S.val.products[0].display['Price'] = '$499'; S.conditions = [{ id: 'c1', label: 'Standard prompt', temperature: '' }]; save(); syncAll(); showTab('models'); $('pcOn').click();
          document.querySelector('[data-bt="Storage"]').click(); }""")
        await pg.evaluate("async () => { showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300)); showTab('results'); $('analyseAll').click(); }")
        r = await pg.evaluate("""() => { const h = $('resOut').innerHTML, t = $('resOut').innerText;
          return { opp: t.includes('Predicted rank vs actual rank (OPP'), q: t.includes('Did its conjoint predict its choices?'), extra: h.includes('Extra: storefront'), oldQ: t.includes('Did its conjoint predict what it bought?'),
            corr: (h.match(/class="corr"/g) || []).length, pv: (h.match(/class="pv /g) || []).length, info: /Standard prompt<\\/h3>|Standard prompt<span class="info"/.test(h) && h.includes('data-tip="Standard prompt'), range: h.includes('Range check') && t.includes('Price'), tabs: [...document.querySelectorAll('#resTabs button')].map(b => b.textContent), promptLine: $('promptLine')?.innerText || '' }; }""")
        print(r)
        check(r['opp'] and r['q'] and not r['oldQ'], 'Headline check is predicted rank vs actual OPP rank (old storefront question gone)')
        check(r['extra'], 'Storefront shown as an extra (folded)')
        check(r['corr'] >= 2 and r['pv'] >= 2, 'Correlations shown with a −1..+1 bar, p-values as separate significant/not tags')
        check(r['info'] and 'Standard prompt' in r['promptLine'], 'Prompt text available in an i next to the prompt name')
        check(r['range'], 'Range check card lists a spec outside the tested range ($499 price)')
        check('All details' in r['tabs'], 'All details tab present')
        r = await pg.evaluate("""() => { document.querySelector('[data-rt=models]').click(); const h = $('resOut').innerHTML; const agree = h.includes('Agree?') && !h.includes('Holds in') && /All \\d [↑↓]|\\d of \\d/.test($('resOut').innerText);
          document.querySelector('[data-rt=all]').click(); const n = document.querySelectorAll('#resOut details.fulltables').length, tables = document.querySelectorAll('#resOut details.fulltables table').length, errs = document.querySelectorAll('#resOut .msg.err').length;
          document.querySelector('[data-rt=prompts]').click(); const ph = $('resOut').innerHTML;
          return { agree, n, tables, errs, nParts: PARTS.filter(([k]) => k !== 'spss').length, promptInfo: (ph.match(/class="info"/g) || []).length, plain: partRows('plain').some(r => /actual OPP rank/.test(r.Question)), pc: partRows('predcheck').some(r => r.ActualOPPRank != null) }; }""")
        print(r)
        check(r['agree'], '"Holds in" renamed "Agree?" with All n ↑/↓ or "n of m" values')
        check(r['n'] == r['nParts'] and r['tables'] >= 10 and r['errs'] == 0, f"All details shows every export part ({r['n']} of {r['nParts']}), with tables, no errors")
        check(r['promptInfo'] >= 3, 'Compare prompts: i next to Standard / General / Prioritised')
        check(r['plain'] and r['pc'], 'Exports: plain summary and prediction check use the OPP actual rank')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
