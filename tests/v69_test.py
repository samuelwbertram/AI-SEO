"""v6.9 test: Export & data can save the Results page as shown (HTML file or PDF), and the saved file matches the Results page.
    python tests/v69_test.py
"""
import asyncio, shutil, sys, tempfile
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
        await pg.evaluate("""async () => { loadStudy3(); S.models = []; addModel('sim', 'sim-11', 'Sim A'); addModel('sim', 'sim-23', 'Sim B');
          showTab('models'); $('pcOn').click(); S.conditions.filter(c => c.briefOn && c.role !== 'general').forEach(c => { c.brief = 'Find me the best e-reader with good screen size and good storage.'; c.briefTargets = ['Screen size', 'Storage']; });
          S.settings.runSize = 'pilot'; S.settings.pilotPairs = 60; S.settings.pilotRanks = 8; S.settings.pilotTrials = 4; S.tasks.store = false;
          S.design = E.pairDesign(S.study.attrs, 60, +S.study.seed); showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300));
          showTab('results'); $('analyseAll').click(); await new Promise(r => setTimeout(r, 600)); }""")
        r = await pg.evaluate("""() => { resTab = 'summary'; renderResults(); const shown = $('resOut').innerText; const tabBefore = resTab;
          const html = resultsPageHTML(['summary', 'prompts', 'within']); const d = new DOMParser().parseFromString(html, 'text/html');
          const t = d.body.textContent; const verdicts = [...$('resOut').querySelectorAll('.verdict')].map(x => x.textContent);
          return { len: html.length, hasSummary: t.includes('Did its conjoint predict its choices?'), verdictsMatch: verdicts.length > 0 && verdicts.every(v => t.includes(v)),
            sections: [...d.querySelectorAll('.rph')].map(x => x.textContent), allOpen: [...d.querySelectorAll('details')].every(x => x.hasAttribute('open')),
            stateKept: resTab === tabBefore && $('resOut').innerText === shown, header: d.querySelector('.rphead').textContent }; }""")
        print({k: v for k, v in r.items() if k != 'header'}); print(r['header'][:300])
        check(r['hasSummary'] and r['verdictsMatch'], 'Saved page has the Summary with the same verdicts as the Results page')
        check(r['sections'][:1] == ['Summary'] and any(s.startswith('Compare prompts') for s in r['sections']) and sum(s.startswith('One model, all prompts') for s in r['sections']) == 2, 'Default sections: Summary, Compare prompts, One model all prompts (one per model)')
        check(r['allOpen'], 'Folded sections (e.g. Extra: storefront) are opened in the saved page')
        check(r['stateKept'], 'The Results page on screen is left as it was')
        check('Sim A' in r['header'] and 'Prompts:' in r['header'] and 'LLM Conjoint Lab v6.' in r['header'], 'Header lists models, prompts and the Lab version')
        dl = await pg.evaluate("""() => { let got = null; const d0 = download; download = (n, data, t) => { got = { n, size: String(data).length, t }; }; showTab('data'); $('rpFmt').value = 'html'; $('rpGo').click(); download = d0; return { got, msg: $('rpMsg').innerText, ticks: [...document.querySelectorAll('[data-rp]')].filter(c => c.checked).map(c => c.dataset.rp) }; }""")
        print(dl)
        check(dl['got'] and dl['got']['n'].endswith('.html') and dl['got']['size'] > 5000 and dl['ticks'] == ['summary', 'prompts', 'within'], 'Export & data button saves an .html file, default ticks right')
        html = await pg.evaluate("() => resultsPageHTML(['summary','prompts','within','one','models','all'])")
        f = Path(tempfile.mkdtemp()) / 'results.html'; f.write_text(html, encoding='utf-8')
        p2 = await b.new_page(); e2 = []; p2.on('pageerror', lambda e: e2.append(str(e))); await p2.goto(f.as_uri()); await p2.wait_for_timeout(400)
        n2 = await p2.evaluate("() => document.querySelectorAll('.rph').length")
        check(n2 >= 6 and not e2, f'Saved file with every section opens on its own with no errors ({n2} sections)')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
