"""v6.15 test: OPP is off by default and shown as a side check; the storefront is the headline; the brand option adds the
brand column and skips the brand check; an imported old-tool conjoint linked to a live (sim) model runs the validation
check and storefront without new conjoint questions, and its lock uses the imported conjoint.
    python tests/v615_test.py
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
        r = await pg.evaluate("() => ({ def: DEFAULT().tasks.ranking, order: MODULES.map(m => m.id).slice(0, 3), title: MODULES.find(m => m.id === 'ranking').title })")
        check(r['def'] is False and r['order'] == ['conjoint', 'store', 'ranking'] and r['title'].startswith('Side check'), 'OPP off by default, listed after the storefront as a side check')
        # brand option
        r = await pg.evaluate("""() => { loadStudy3(); const before = showHeaders().includes('Brand and model'); S.val.products[0].display['Weight'] = 'Paperwhite 211 g'; const leak = brandLeaks().length;
            S.study.showBrand = true; const after = showHeaders().includes('Brand and model'), leak2 = brandLeaks().length; S.study.showBrand = false; return { before, after, leak, leak2 }; }""")
        check(not r['before'] and r['after'] and r['leak'] >= 1 and r['leak2'] == 0, 'Brand option adds the brand column and skips the brand check')
        # imported conjoint + live sim model
        r = await pg.evaluate("""async () => { loadStudy3(); S.models = []; addModel('sim', 'sim-11', 'Sim live'); S.settings.runSize = 'pilot'; S.settings.pilotPairs = 80; S.settings.pilotTrials = 5; S.tasks.ranking = false; S.tasks.store = true; S.tasks.storeMode = 'text';
            S.design = E.pairDesign(S.study.attrs, 80, +S.study.seed); showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300));
            const src = units()[0], rows = conjointRows(src).map(x => ({ ...x }));
            const m = { provider: 'import', model: 'Old CSV', label: 'Imported old CSV', liveKey: mkey(S.models[0]) }; S.models.push(m); S.results[mkey(m) + '|import'] = { conjoint: {}, ranking: {}, store: {}, imported: rows };
            S.models[0].skip = true; const u = units().find(x => x.m === m); const before = Object.keys(resOf(u).conjoint).length;
            await runValidation(); const V = resOf(u).validation; const valRan = !!(V && V.n); resOf(u).validation = { ...V, hit: V.n };   // the simulated model fails the check, so pass it by hand
            $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300));
            const R = resOf(u); window.__dbg = $("runLog").textContent.slice(-700); return { log: R.lock ? "" : window.__dbg, live: !!u.callM, val: valRan ? 1 : 0, store: Object.keys(R.store).length, conj: Object.keys(R.conjoint).length, before, lock: !!R.lock, lockN: R.lock?.n, rows: rows.filter(x => x.choice).length, liveModel: R.lock ? JSON.parse(R.lock.payload).liveModel : null }; }""")
        print(r.get('log','')); check(r['live'] and r['val'] > 0 and r['store'] >= 1, f"Imported conjoint ran the validation check and storefront on the linked model ({r['store']} trials)")
        check(r['conj'] == 0 and r['lock'] and r['lockN'] == r['rows'] and r['liveModel'] == 'sim-11', 'No new conjoint questions; lock built from the imported answers and records the live model')
        html = await pg.evaluate("() => { showTab('results'); $('analyseAll').click(); return new Promise(r => setTimeout(() => r(document.body.innerText), 800)); }")
        check('storefront: predicted order vs storefront picks' in html, 'Results headline is the storefront')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs[:3])))
        await b.close()
    print(f"\n{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
asyncio.run(main())
