"""v6.7 test: each OPP ranking lists the products in its own seeded random order (Study 2 legacy keeps the fixed order),
the order is saved and exported, and the validation / storefront labels are clear.
    python tests/v67_test.py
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
        r = await pg.evaluate("""() => { loadStudy3(); S.tasks.ranking = true; const names = i => rankPage(i).map(p => p.name).join(',');
          const orders = Array.from({ length: 20 }, (_, i) => names(i + 1)); const firsts = new Set(Array.from({ length: 100 }, (_, i) => rankPage(i + 1)[0].name));
          const same = names(5) === names(5); showTab('preview'); renderPrompts(); const pv = $('pvAll').innerText;
          S.study.legacyRank = true; const legacy = names(3) === S.val.products.map(p => p.name).join(','); S.study.legacyRank = false;
          return { distinct: new Set(orders).size, firsts: firsts.size, n: S.val.products.length, same, pvLabel: /reshuffles each ranking/i.test(pv), legacy }; }""")
        print(r)
        check(r['distinct'] == 20, 'Every OPP ranking gets its own product order')
        check(r['firsts'] == r['n'], 'Over 100 rankings, every product is listed first at least once')
        check(r['same'], 'The order is fixed by the seed (same ranking number = same order)')
        check(r['pvLabel'], 'Preview says the OPP order reshuffles each ranking')
        check(r['legacy'], 'Study 2 legacy mode keeps the old fixed order')
        r = await pg.evaluate("""async () => { S.models = []; addModel('sim', 'sim-11', 'Sim'); S.settings.runSize = 'pilot'; S.settings.pilotPairs = 40; S.settings.pilotRanks = 6; S.settings.pilotTrials = 4; S.tasks.store = false;
          S.design = E.pairDesign(S.study.attrs, 40, +S.study.seed); showTab('run'); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300));
          const R = Object.values(S.results)[0]; const rk = Object.values(R.ranking);
          const ok = rk.every(x => x.order && x.ranking.length === S.val.products.length);
          showTab('results'); $('analyseAll').click(); await new Promise(r => setTimeout(r, 500)); const t = document.body.innerText;
          return { n: rk.length, ok, distinctOrders: new Set(rk.map(x => x.order)).size, label: /Side check: OPP/.test(t) && !/OPP validation: predicted rank/.test(t) }; }""")
        print(r)
        check(r['n'] > 0 and r['ok'], 'Each ranking saves the order the model was shown')
        check(r['distinctOrders'] == r['n'], 'Rankings in a run were shown different orders')
        check(r['label'], 'Summary headline is the storefront; OPP is labelled as a side check (v6.15)')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
