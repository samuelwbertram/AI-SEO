"""v6.4 headless-browser test: numbers are read in the study's own unit (days/months -> weeks, kg -> g, cm -> inches,
MB/TB -> GB), "7,8" reads as 7.8, "a month" as 1 month, and category values with no level count as missing.
Uses the real spec texts from the 3 Dec 2026 Study 3 test run.

    python tests/v64_test.py
"""
import asyncio, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright
HTML = (Path(__file__).resolve().parent.parent / 'index.html').as_uri()
CASES = [  # attribute, text, expected value in the study unit
  ('Battery life', 'Up to one month', 4.348), ('Battery life', 'up to a month', 4.348), ('Battery life', 'Up to 40 days', 5.714),
  ('Battery life', 'up to 12 weeks or 80 days', 12), ('Battery life', 'Up to 6 weeks', 6), ('Battery life', 'up to 7.5 weeks', 7.5), ('Battery life', 'Up to 6 days', 0.857),
  ('Weight', '265g', 265), ('Weight', '109.35g', 109.35), ('Weight', '0.20 kg', 200), ('Weight', '0.241 kg', 241), ('Weight', 'Approximately 195 g', 195),
  ('Screen size', '7,8"', 7.8), ('Screen size', '7"', 7), ('Screen size', '7 in', 7), ('Screen size', '17.8 cm', 7.008),
  ('Storage', '32 GB', 32), ('Storage', '16GB', 16), ('Storage', '1 TB', 1024),
  ('Price', '$499.00', 499), ('Price', '$1,299', 1299), ('Price', '$269', 269)]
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
        await pg.evaluate("() => loadStudy3()")
        got = await pg.evaluate("(cases) => cases.map(([n, t]) => readSpec(S.study.attrs.find(a => a.name === n), t).value)", [[c[0], c[1]] for c in CASES])
        for (n, t, exp), g in zip(CASES, got):
            check(g is not None and abs(g - exp) < 0.01, f'{n}: "{t}" -> {g} (expected {exp})')
        r = await pg.evaluate("() => readSpec(S.study.attrs.find(a => a.name === 'Weight'), '3 weeks')")
        check('unit' in r['why'], 'A value in the wrong kind of unit is not guessed: ' + str(r.get('why')))
        # page 2 shows the converted reading; unmatched category is missing until a level is chosen
        r = await pg.evaluate("""() => { showTab('products'); const P = S.val.products; P[0].display['Weight'] = '0.20 kg'; const pb = S.study.attrs.find(a => a.name === 'Page buttons');
          P[1].display[pb.name] = 'side buttons'; P[1].level[pb.name] = null; renderVal(); const txt = $('valTable').innerText;
          const n1 = missingSpecs().length; const sel = $('valTable').querySelector(`select[data-p="1"][data-l="${pb.name}"]`); sel.value = 'Yes'; sel.dispatchEvent(new Event('change')); renderVal();
          return { conv: txt.includes('= 200 g (converted)'), n1, n2: missingSpecs().length, keep: P[1].display[pb.name], lvl: P[1].level[pb.name], banner: txt.includes('choose level') }; }""")
        print(r)
        check(r['conv'], 'Page 2 shows the converted reading under the cell ("= 200 g (converted)")')
        check(r['n1'] == 1 and r['n2'] == 0 and r['lvl'] == 'Yes' and r['keep'] == 'side buttons', 'Unmatched category counts as missing until its level is chosen; the text the model sees is unchanged')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
