"""v6.14 test: the storefront misread check ignores quote-mark style, trademark marks, spaces and case.
    python tests/v614_test.py
"""
import asyncio, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright
HTML = (Path(__file__).resolve().parent.parent / 'index.html').as_uri()
async def main():
    async with async_playwright() as p:
        exe = next((shutil.which(c) for c in ('google-chrome', 'chromium', 'chromium-browser') if shutil.which(c)), None)
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}), args=['--no-sandbox']); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); await pg.goto(HTML); await pg.wait_for_timeout(1000)
        r = await pg.evaluate("""() => [sameCardText('7” E Ink display', '7" E Ink display'), sameCardText('E Ink Carta 1200', 'E Ink Carta™ 1200'), sameCardText('IPX8', 'ipx8 '), sameCardText('E Ink Carta 1000', 'E Ink Carta™ 1200'), sameCardText('211 g', '241 g')]""")
        ok = r == [True, True, True, False, False] and not errs
        print(('PASS' if ok else 'FAIL'), r, errs); await b.close(); sys.exit(0 if ok else 1)
asyncio.run(main())
