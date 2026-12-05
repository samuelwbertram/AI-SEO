"""v6.13 test: storefront statistics use only trials after the locked prediction; the storefront export has the trial
time, lock time, after-lock flag, row and column; the lock payload records the product text the model saw; the brand
check catches e-reader brand and product-line words even when they are not in the product names.
    pip install playwright
    python tests/v613_test.py
"""
import asyncio, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright
HTML = (Path(__file__).resolve().parent.parent / 'index.html').as_uri()
async def main():
    res = []
    def check(ok, what): res.append(bool(ok)); print(('PASS  ' if ok else 'FAIL  ') + what)
    async with async_playwright() as p:
        exe = next((shutil.which(c) for c in ('google-chrome', 'chromium', 'chromium-browser') if shutil.which(c)), None)
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}), args=['--no-sandbox']); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
        await pg.goto(HTML); await pg.wait_for_timeout(1200); await pg.evaluate("() => tourEnd()")
        await pg.evaluate("""async () => { loadStudy3(); S.models = []; addModel('sim', 'sim-11', 'Sim A');
          S.settings.runSize = 'pilot'; S.settings.pilotPairs = 60; S.settings.pilotRanks = 3; S.settings.pilotTrials = 6; S.tasks.store = true; S.tasks.storeMode = 'text';
          S.design = E.pairDesign(S.study.attrs, 60, +S.study.seed); showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300)); }""")
        r = await pg.evaluate("""() => { const u = units()[0], R = resOf(u); return { lock: !!R.lock, n: Object.keys(R.store).length,
            payload: JSON.parse(R.lock.payload), rows: partRows('store') }; }""")
        check(r['lock'] and r['n'] >= 1, 'Run made a locked prediction and storefront trials')
        check('products' in r['payload'] and r['payload']['products'] and 'shown' in r['payload']['products'][0], 'Lock payload records the product text the model saw')
        row = r['rows'][0]
        check(all(k in row for k in ('At', 'LockedAt', 'AfterLock', 'Row', 'Col')) and row['Row'] in (1, 2) and 1 <= row['Col'] <= 5, 'Storefront export has At, LockedAt, AfterLock, Row and Col')
        # make two trials pre-lock: analysis must leave them out
        a = await pg.evaluate("""() => { const u = units()[0], R = resOf(u), ids = Object.keys(R.store); const before = analyseUnit(u).nStore;
            ids.slice(0, 2).forEach(i => R.store[i].at = '2000-01-01T00:00:00.000Z'); const after = analyseUnit(u); return { before, after: after.nStore, pre: after.nStorePreLock }; }""")
        check(a['after'] == a['before'] - 2 and a['pre'] == 2, f"Storefront stats drop pre-lock trials ({a['before']} -> {a['after']}, {a['pre']} left out)")
        # relock does not move the lock once storefront trials exist
        k = await pg.evaluate("""async () => { const u = units()[0], R = resOf(u), at = R.lock.at; R.lock.n = -1; await lockPrediction(u); return R.lock.n === -1 && R.lock.at === at; }""")
        check(k, 'An existing lock is kept once storefront trials exist')
        # brand check catches product-line words not in the product names
        L = await pg.evaluate("""() => { const p = S.val.products[0], h = showHeaders().find(x => x !== 'Name'); const old = p.display[h]; p.display[h] = '7" Paperwhite display'; const n = brandLeaks().length; p.display[h] = old; return n; }""")
        check(L >= 1, 'Brand check catches "Paperwhite" in a spec cell')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs[:3])))
        await b.close()
    print(f"\n{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
asyncio.run(main())
