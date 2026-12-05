"""Export page in bundles (v5.6): headless-browser test with a simulated model (no API calls, no cost).

Checks: before any run only Fundamentals analysis, Summary and Raw data show, with Fundamentals analysis and Summary ticked;
after a run with a brief, the Storefront position, Shopper briefs and Comparing models bundles appear;
ticking a bundle ticks its parts, unticking one part leaves the bundle part-ticked; ticks survive leaving the page;
the default CSV export holds exactly the Fundamentals analysis and Summary parts.

    python tests/export_bundles_test.py
"""
import asyncio, io, shutil, sys, zipfile
from pathlib import Path
from playwright.async_api import async_playwright

HTML = (Path(__file__).resolve().parent.parent / 'index.html').as_uri()

def chrome():
    for c in ('google-chrome', 'chrome', 'chromium', 'chromium-browser'):
        if shutil.which(c): return shutil.which(c)
    return None

STATE = """() => ({ bundles: [...document.querySelectorAll('#expParts [data-bundle]')].map(c => ({ id: c.dataset.bundle, on: c.checked, part: c.indeterminate })),
  ticked: [...document.querySelectorAll('#expParts [data-part]:checked')].map(c => c.dataset.part).sort() })"""

async def main():
    res = []
    def check(ok, what): res.append(bool(ok)); print(('PASS  ' if ok else 'FAIL  ') + what)
    async with async_playwright() as p:
        exe = chrome(); b = await p.chromium.launch(**({'executable_path': exe} if exe else {}), args=['--no-sandbox'])
        pg = await (await b.new_context(accept_downloads=True)).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(HTML); await pg.wait_for_timeout(1200); await pg.evaluate("() => tourEnd()")
        await pg.evaluate("""() => { S.models = []; loadStudy3(); S.tasks.ranking = true; S.models = []; addModel('sim', 'sim-11', 'Simulated A');
          Object.assign(S.settings, { runSize: 'pilot', pilotPairs: 300, pilotRanks: 8, pilotTrials: 40, validationTrials: 4, spendCap: 0 });
          S.conditions = [{ id: 'c1', label: 'Default', temperature: '' }]; save(); syncAll(); showTab('models'); document.getElementById('pcOn').click(); document.getElementById('addBriefEx').click();
          S.conditions = [S.conditions[0], S.conditions.find(c => c.label === 'Prioritised: storage and battery')]; save(); renderConds(); showTab('data'); }""")
        s = await pg.evaluate(STATE)
        ids = [x['id'] for x in s['bundles']]
        check(ids == ['jeff', 'sum', 'raw'], f'Before a run only Fundamentals analysis, Summary and Raw data show {ids}')
        check([x['on'] for x in s['bundles']] == [True, True, False], 'Fundamentals analysis and Summary are ticked by default')
        check(s['ticked'] == sorted(['coefs', 'importance', 'predictions', 'summary', 'ranking', 'plain', 'predcheck', 'valsummary']), 'Default parts = Fundamentals analysis + Summary (incl. Rotman bot ranking)')
        await pg.evaluate("async () => { showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300)); $('analyseAll').click(); showTab('data'); }")
        s = await pg.evaluate(STATE); ids = [x['id'] for x in s['bundles']]
        check(ids == ['jeff', 'sum', 'compare', 'position', 'briefs', 'raw'], f'After a run with a brief all six bundles show {ids}')
        check([x['on'] for x in s['bundles']] == [True, True, False, False, False, False], 'New bundles appear unticked')
        s = await pg.evaluate("() => { const c = document.querySelector('[data-bundle=briefs]'); c.click(); return (" + STATE + ")(); }")
        check(all(k in s['ticked'] for k in ['briefsum', 'briefs', 'briefw']), 'Ticking the prioritised prompt bundle ticks its three parts')
        s = await pg.evaluate("() => { document.querySelector('[data-part=briefw]').click(); return (" + STATE + ")(); }")
        br = next(x for x in s['bundles'] if x['id'] == 'briefs')
        check(br['part'] and not br['on'], 'Unticking one part leaves the bundle part-ticked')
        s = await pg.evaluate("() => { showTab('results'); showTab('data'); return (" + STATE + ")(); }")
        check('briefsum' in s['ticked'] and 'briefw' not in s['ticked'], 'Ticks survive leaving the page and coming back')
        await pg.evaluate("() => { ['briefsum', 'briefs'].forEach(k => document.querySelector(`[data-part=${k}]`).click()); }")
        n = await pg.evaluate("() => document.querySelectorAll('#expDetails [data-part]').length")
        check(n == 22, f'Pick individual parts lists all 22 parts once every bundle shows ({n})')
        await pg.evaluate("() => { document.getElementById('expFmt').value = 'csv'; }")
        async with pg.expect_download() as dl: await pg.evaluate("() => $('expGo').click()")
        z = zipfile.ZipFile(io.BytesIO(Path(await (await dl.value).path()).read_bytes()))
        names = sorted(n.split('/', 1)[1] for n in z.namelist())
        print(names)
        check(len(names) == 8 and not any(n.startswith('spss/') for n in names), f'Default CSV export has the 8 default parts and nothing else ({len(names)} files)')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)

asyncio.run(main())
