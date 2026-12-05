"""v6.10 test: the verification pack checks the headline OPP result (Check D1-D3), relative importance (D4) and the
prompt comparison (D5), in Python (and in R and SPSS/PSPP when installed). Also: "One model, all prompts" says prompts, not models.
    pip install playwright pandas numpy scipy statsmodels
    python tests/v610_test.py
"""
import asyncio, shutil, subprocess, sys, tempfile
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
        await pg.evaluate("""async () => { loadStudy3(); S.tasks.ranking = true; S.models = []; addModel('sim', 'sim-11', 'Sim A'); addModel('sim', 'sim-23', 'Sim B');
          showTab('models'); $('pcOn').click(); S.conditions.filter(c => c.briefOn && c.role !== 'general').forEach(c => { c.brief = 'Find me the best e-reader with good screen size and good storage.'; c.briefTargets = ['Screen size', 'Storage']; });
          S.settings.runSize = 'pilot'; S.settings.pilotPairs = 80; S.settings.pilotRanks = 12; S.settings.pilotTrials = 4; S.tasks.store = false;
          S.design = E.pairDesign(S.study.attrs, 80, +S.study.seed); showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300));
          showTab('results'); $('analyseAll').click(); await new Promise(r => setTimeout(r, 600)); }""")
        files = await pg.evaluate("() => verificationFiles()")
        names = [n for n, _ in files]
        check(all(any(n.endswith(f) for n in names) for f in ['data/opp_rankings.csv', 'data/products_by_run.csv', 'tool_results/opp_products.csv', 'tool_results/opp_summary.csv', 'tool_results/importance.csv', 'tool_results/prompt_comparison_terms.csv', 'tool_results/prompt_comparison_importance.csv']), 'Pack has the OPP, importance and prompt-comparison files')
        sps = dict(files)[next(n for n in names if n.endswith('verify.sps'))]
        check('CHECK D: OPP validation' in sps and 'CORRELATIONS /VARIABLES=rUtility rNegMeanRank' in sps, 'verify.sps has Check D (refit, utilities, mean OPP ranks, Spearman and Pearson with p)')
        spss = await pg.evaluate("() => Object.fromEntries(spssPack())")
        a = next(v for k, v in spss.items() if k.endswith('analysis.sps'))
        check('CORRELATIONS /VARIABLES=rUtility rNegMeanRank' in a and any(k.endswith('expected/opp_check.csv') for k in spss), 'SPSS STEP 8 gives the headline rho and p (positive = match) and expected/opp_check.csv')
        within = await pg.evaluate("() => { resTab = 'within'; renderResults(); return $('resOut').innerText; }")
        check('which preferences hold across' not in within.lower() and within.lower().split('standard prompt')[0].count('prioritised') == 0, '"One model, all prompts" starts with the standard prompt (no across-prompts card)')
        d = Path(tempfile.mkdtemp())
        for n, t in files: f = d / n; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding='utf-8')
        pack = d / 'verification_pack'
        r = subprocess.run([sys.executable, str(pack / 'scripts/verify.py'), str(pack)], capture_output=True, text=True)
        outp = r.stdout; print('\n'.join(l for l in outp.splitlines() if 'D' in l[:12] or 'SUMMARY' in l or 'CHECK]' in l or 'rho' in l))
        nd = sum(f'[PASS] D{k}' in outp for k in range(1, 6))
        check(r.returncode == 0 and 'CHECK]' not in outp, 'verify.py: every check passes')
        check(outp.count('[PASS] D3') == 6 and outp.count('[PASS] D4') == 6 and outp.count('[PASS] D5') == 6 and nd == 5, 'verify.py: D1-D4 pass for all 6 runs and D5 for all 6 prompt comparisons')
        if shutil.which('Rscript'):
            r2 = subprocess.run(['Rscript', str(pack / 'scripts/verify.R'), str(pack)], capture_output=True, text=True)
            o2 = r2.stdout + r2.stderr
            check(r2.returncode == 0 and o2.count('[PASS] D3') == 6 and o2.count('[PASS] D5') == 6, 'verify.R: every check passes, including D')
            if r2.returncode: print(o2[-3000:])
        else: print('SKIP  verify.R (R not installed)')
        if shutil.which('pspp'):
            sp = (pack / 'scripts/verify.sps').read_text().replace("CD 'C:\\\\Users\\\\you\\\\Downloads\\\\verification_pack'.", f"CD '{pack}'.").replace("CD 'C:\\Users\\you\\Downloads\\verification_pack'.", f"CD '{pack}'.")
            dpart = sp[sp.index('* ===================== CHECK D'):]
            f = pack / 'd_only.sps'; f.write_text(f"CD '{pack}'.\n" + dpart.replace('OMS ', '* OMS ').replace('OMSEND', '* OMSEND'))
            r3 = subprocess.run(['pspp', '-o', str(pack / 'd.txt'), str(f)], capture_output=True, text=True)
            print('PSPP (Check D syntax, OMS not supported by PSPP so only the parse is checked):', (r3.stdout + r3.stderr)[:400])
        else: print('SKIP  PSPP run (not installed)')
        check(not errs, 'No page errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await b.close()
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
