"""v6.12 test: the verification pack holds the full SPSS analysis (spss/analysis.sps + spss/data + spss/expected) for a
Study 3-style run with all three prompts, and it runs in GNU PSPP with no errors apart from OMS/COXREG (real SPSS only).
    pip install playwright        # and GNU PSPP on the PATH (apt install pspp)
    python tests/v612_test.py
"""
import asyncio, csv, re, shutil, subprocess, sys, tempfile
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
          showTab('models'); $('pcOn').click(); S.conditions.filter(c => c.briefOn && c.role !== 'general').forEach(c => { c.brief = 'Find me the best e-reader with good screen size and good storage.'; c.briefTargets = ['Screen size', 'Storage']; });
          S.settings.runSize = 'pilot'; S.settings.pilotPairs = 80; S.settings.pilotRanks = 12; S.settings.pilotTrials = 4; S.tasks.store = false;
          S.design = E.pairDesign(S.study.attrs, 80, +S.study.seed); showTab('run'); await runValidation(); $('startAll').click(); await new Promise(r => setTimeout(r, 300)); while (run.active) await new Promise(r => setTimeout(r, 300));
          showTab('results'); $('analyseAll').click(); await new Promise(r => setTimeout(r, 600)); }""")
        files = await pg.evaluate("() => verificationFiles()")
        stub = await pg.evaluate("() => spssText()")
        await b.close()
    names = [n for n, _ in files]
    check(any(n == 'verification_pack/spss/analysis.sps' for n in names), 'Pack has spss/analysis.sps')
    check(any(n.startswith('verification_pack/spss/data/conjoint_long.csv') for n in names) and any(n.startswith('verification_pack/spss/expected/') for n in names), 'Pack has spss/data and spss/expected')
    check(any(n.endswith('scripts/verify.sps') for n in names), 'scripts/verify.sps still there')
    readme = dict(files)['verification_pack/READ_ME_FIRST.txt']; check('spss/analysis.sps' in readme, 'READ_ME_FIRST points to spss/analysis.sps')
    check('verification pack' in stub, 'Excel stub points to the verification pack')
    syn = dict(files)['verification_pack/spss/analysis.sps']
    check('STEP 10' in syn, 'analysis.sps includes STEP 10 (prompt comparison)')
    check(not errs, 'no page errors: ' + '; '.join(errs[:2]))
    if not shutil.which('pspp'): print('PSPP not installed: skipping the run'); return all(res)
    d = Path(tempfile.mkdtemp())
    for n, t in files: f = d / n; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding='utf-8')
    sp = d / 'verification_pack' / 'spss'
    co = list(csv.DictReader(open(sp / 'expected' / 'coefficients.csv', encoding='utf-8-sig')))
    ids = re.findall(r"SELECT IF \(RunID = '([^']+)'\)", syn); mk = ''
    for i, rid in enumerate(dict.fromkeys(ids), 1):   # PSPP has no OMS: make the coef_i.sav files OMS would write
        (sp / f'c{i}.csv').write_text('Var1,Var2,B\n' + ''.join(f"Step 1,{r['Variable']},{r['B']}\n" for r in co if r['RunID'] == rid))
        mk += f"GET DATA /TYPE=TXT /FILE='c{i}.csv' /DELIMITERS=',' /ARRANGEMENT=DELIMITED /FIRSTCASE=2 /VARIABLES= Var1 A20 Var2 A100 B F20.12.\nSAVE OUTFILE='coef_{i}.sav'.\n"
    (sp / 'mk.sps').write_text(mk); subprocess.run(['pspp', 'mk.sps'], cwd=sp, capture_output=True)
    (sp / 'run.sps').write_text(re.sub(r"^CD '.*'\.$", '', syn, flags=re.M))
    r = subprocess.run(['pspp', 'run.sps', '-o', 'out.txt'], cwd=sp, capture_output=True, text=True)
    bad = [l for l in (r.stdout + r.stderr).splitlines() if 'error' in l.lower() and not re.search(r'OMS|OMSEND|COXREG', l)]
    check(not bad, 'analysis.sps runs in PSPP with no errors apart from OMS/COXREG' + ('' if not bad else ': ' + ' | '.join(bad[:5])))
    print('RESULT:', 'PASS' if all(res) else 'FAIL'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
