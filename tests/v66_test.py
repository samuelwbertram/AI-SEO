"""v6.6 test: empty columns are not sent to the model, and brand names inside product cells are caught.
    python tests/v66_test.py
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
        r = await pg.evaluate("""() => { loadStudy3(); const P = S.val.products; if (!S.val.headers.includes('Resolution')) S.val.headers.push('Resolution'); P.forEach(p => delete p.display['Resolution']);
          P[0].display['Brand and model'] = 'Kobo Libra Colour'; P[1].display['Brand and model'] = 'Kindle Paperwhite 2024'; P[0].display['Stylus support'] = 'With Kobo Stylus 2'; P[1].display['Screen type'] = '7" Paperwhite display';
          showTab('products'); renderVal(); const rp = E.rankingPrompt(P, showHeaders());
          return { undef: rp.includes('undefined'), leaks: brandLeaks().map(x => x.p + ':' + x.word), banner: $('valTable').innerText.includes('Brand names the model would see (2)'), brandSent: /Kobo Libra|Kindle Paperwhite 2024/.test(rp) }; }""")
        print(r)
        check(not r['undef'], 'A column with no values is not sent ("Resolution: undefined" gone)')
        check(sorted(r['leaks']) == sorted([r['leaks'][0], r['leaks'][1]]) and len(r['leaks']) == 2 and r['banner'], 'Brand words inside product cells are listed on page 2')
        check(not r['brandSent'], 'The Brand and model column itself is never sent')
        r = await pg.evaluate("async () => { S.models = []; addModel('sim', 'sim-11', 'Sim'); await launchStudy(); return $('runLog').textContent.includes('Launch stopped: fix the brand names'); }")
        check(r, 'Launch warns and stops (if you say no) when brand names would be shown')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
