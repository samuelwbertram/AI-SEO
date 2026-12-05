# Changelog

## v6.15 — 5 Dec 2026
- **The storefront is the main validation.** It is module B on page 3 and the headline in every Results summary ("Did its conjoint predict its choices?" = predicted order vs storefront picks after the locked prediction). The plain-English export leads with it.
- **The OPP is a side option**, off by default for new studies and the Study 3 preset (tick it on page 3 if wanted; the Study 2 legacy preset keeps it). When it runs, it shows as a folded "Side check: OPP" with its ρ, Pearson r and predicted-vs-actual table.
- **Brand names option** on page 2: "Show brand names to the model" adds the Brand and model column to every card and ranking and turns off the brand-word check. Off by default (neutral products).
- **Storefront validation for imported conjoints** (e.g. Studies 1 and 2 from the old tool's CSVs): on page 4, link each imported result to the live model that produced it. The run then sends that model the validation check, the storefront and (if ticked) the OPP, locks the prediction from the imported conjoint answers and asks no new conjoint questions. The lock records both the imported label and the live model.
- Validation gate uses the linked live model (a simulated live model is not gated).
- Tests: `tests/v615_test.py`; OPP tests now switch the OPP on; v6.5/v6.7 summary checks updated to the new headline.

## v6.14 — 5 Dec 2026
- **Misread check:** a storefront card now counts as misread only if the model's read-back differs after quote marks (7” vs 7"), ™/® marks, spaces and case are evened out. Before this, a model echoing curly quotes was logged as a misread. `tests/v614_test.py`.

## v6.13 — 5 Dec 2026
- **Storefront statistics use only trials run after the locked prediction.** Shares, ranks, hit rates and the storefront correlation now leave out any trial run before the lock (the position model already did). The results keep a count of the trials left out.
- **The lock is kept once storefront trials exist**, so later conjoint answers can no longer move the lock past trials that already ran.
- **The lock records the exact product text the model saw** (every shown spec cell) and the coded levels, inside the hashed payload.
- **Storefront export:** new columns At (trial time), LockedAt, AfterLock (1/0), and Row and Col filled from the page position (row-major, 5 columns).
- **Brand check:** for e-reader studies it now also catches brand and product-line words that are not in the product names (e.g. Paperwhite, Kobo, BOOX, InkSense).
- `tests/v613_test.py`.

## v6.12 — 3 Dec 2026
- Verification pack now holds the full SPSS analysis: `spss/analysis.sps` with its `spss/data/` and `spss/expected/` files (the same as the CSV export's spss folder). Set the CD line to the spss folder and Run All to recompute everything from the raw data, start to finish. `scripts/verify.sps` (checks A, C, D) stays.
- The Excel export's short "SPSS syntax" sheet now says it needs the Conjoint data sheet open first, and points to the verification pack for the full analysis.
- SPSS STEP 10 (prompt comparison): the logistic regression now uses the `WITH` form with one variable per line, like STEP 1, so it runs in SPSS and in PSPP (PSPP stopped on the old form).
- `tests/v612_test.py`.

## v6.11 — 3 Dec 2026
- "One model, all prompts" no longer opens with a "which preferences hold across prompts" card; it starts with the standard prompt's summary, then the other prompts. Compare models keeps its across-models card.

## v6.10 — 3 Dec 2026
- **Verification pack, Check D** (Python, R and SPSS): the headline OPP result is now checked outside the tool. D1 mean OPP rank and times ranked #1 from the raw rankings; D2 each real product's predicted utility and rank from your own re-fit; D3 Spearman's ρ (predicted vs actual OPP rank) and Pearson's r with their p-values; D4 relative importance of every attribute; D5 the prompt comparison (z test of every weight and the change in importance between prompts). SPSS covers D1 to D3. New pack files: data/opp_rankings.csv, data/products_by_run.csv, tool_results/opp_products.csv, opp_summary.csv, importance.csv, prompt_comparison_terms.csv, prompt_comparison_importance.csv.
- **SPSS STEP 8** (full SPSS export) now reports the headline numbers as the tool does: Spearman's ρ between predicted utility and minus the mean OPP rank (positive = the prediction matched) and Pearson's r, each with its two-tailed p, plus predicted vs actual rank per product. New expected/opp_check.csv to compare against.
- "One model, all prompts" now says prompts, not models ("Which preferences hold across prompts? (3 prompts, GPT-6 Luna)").
- VALIDATION.md and the Verify page describe Check D. `tests/v610_test.py`.

## v6.9 — 3 Dec 2026
- **Results page (as shown)** on Export & data: saves the Results page exactly as it looks (verdicts, correlation bars, tables) for the models and prompts in the study. Sections: Summary, Compare prompts and One model, all prompts by default (one per model); One model, Compare models and All details as extra ticks. HTML file (opens in any browser, folded sections opened) or PDF (print dialog). A header lists the study, models, prompts, save time and Lab version. The Results page on screen is left as it was.
- `tests/v69_test.py`.

## v6.8 — 3 Dec 2026
- Results summary: the "What if price didn't count?" check (range check) now sits at the end, after the per-prompt summaries, so the main OPP validation result comes first.

## v6.7 — 3 Dec 2026
- OPP product order is shuffled for every ranking (fixed by the design seed, so it can be repeated). The 3 Dec GPT-4o mini run listed P01 first in every one of its identical prompts and ranked it #1 every time; with a 66–73% first-listed lean in the conjoint, that was an order effect. Study 2 legacy mode keeps the old fixed order. The order shown is saved with each ranking and exported (ProductOrderShown).
- Preview: "B. OPP · ranking 1 (the product order reshuffles each ranking)".
- Results labels: the headline check says "OPP validation … not the storefront"; the price diagnostic is now "What if price didn't count? (OPP validation, not the storefront)" with a line explaining it; the storefront fold says it is a separate shopping-page test.
- `tests/v67_test.py`.

## v6.6 — 3 Dec 2026
- Brand-name check: page 2 lists any product cell the model sees that contains a brand or product-line word from "Brand and model" (e.g. "With Kobo Stylus 2", "Paperwhite display"); Launch warns and asks before running. Found in the 3 Dec Study 3 test (4 cells). Names themselves were already neutral (P01–P10) and the Brand and model column is never sent.
- A product column with no values is no longer sent to the model (every product showed "Resolution: undefined").

## v6.5 — 3 Dec 2026
- Headline check is now predicted rank vs actual rank in the OPP (the model ranking the real validation products): "Did its conjoint predict its choices?". The storefront is an extra, folded under "Extra: storefront", in the Results page and the exports.
- Correlations (ρ, r) are shown with a −1…+1 bar and a strength word; p-values are separate tags that say "significant (below .05)" or "not significant". Correlations now come with a p-value (t test, df = n − 2).
- Every prompt name has an ⓘ with the exact text added to the questions, plus the standard conjoint question.
- "Holds in" renamed "Agree?": "All 3 ↑" / "All 3 ↓" / "2 of 3".
- New "All details" tab: every export table, viewable in Results.
- Range check: lists real specs outside the conjoint's tested ranges, plus a diagnostic match with price held at the middle of its range. New export part.

## v6.4 — 3 Dec 2026
- Validation products: numbers are read in the study's own unit. Days/months convert to weeks, kg to g, cm/mm to inches, MB/TB to GB; "7,8" reads as 7.8; "a month"/"one month" as 1 month. Page 2 shows the reading under each cell, in green when converted. A value in the wrong kind of unit is not guessed; it is marked missing. Before, only the first number was read, so "0.20 kg" counted as 0.2 g and "40 days" as 40 weeks.
- A category value not matched to a study level (e.g. "side buttons" for Page buttons) now counts as missing until its level is chosen. The text the model sees is never changed.
- Found in the 3 Dec Study 3 test run (Gemini 3.5 Flash-Lite). The model's answers were unaffected; only the prediction step read the specs wrongly.

## v6.3 — 3 Dec 2026
- Validation products: a numeric cell with text but no readable number (e.g. "Up to one month") now counts as a missing spec: highlighted in red, with a "no number here: fill how?" choice. Before, it silently broke Analyse.
- Fill dropdown shows the value each rule would give (e.g. "Average of the other products → Up to 4 weeks") and lists the values other products already have, to pick one directly. The fills export keeps the original text.
- Page 2: "Find real products online (recommended)" is the first, main button, with a "Start here" line explaining why real products matter for the validation.
- Analyse never fails silently: every problem is listed on the Results page (✕ errors, ⚠ warnings), and the rest of the results are still drawn.
- Tab title shows the version.

## v6.2 — 2 Dec 2026

- **Missing specs in the validation products (page 2).** An empty cell shows "⚠ missing: fill how?" with the rules that fit the attribute: *Doesn't have it* (0, or the "No/None" level), *Average of the other products*, *Minimum of the other products*, or *Most common level of the others*. The filled value goes into the product, so the OPP, the storefront and the conjoint's prediction all use it. Each fill shows a note and is listed in a new export part, **Validation fills** (Raw data bundle). A banner counts missing specs until every one is filled. Typing a value by hand clears the fill note.
- **Generate design:** the "click again" warning now shows under the button, and the label always shows the real design.
- **Results page in tabs:** Summary · One model · Compare models · Compare prompts · One model, all prompts. Each tab shows only its own section; nothing is added above it any more.
- **Compare models** opens with a short guide to what each part shows.
- **Compare prompts:** one table per model with every attribute's relative importance under the Standard, General and Prioritised prompts and the change (Prioritised − General) in green/red, asked-for attributes starred first; paired bars (General grey, Prioritised colour) underneath; then the tests. The full comparisons in words sit in a fold below.
- **Export:** "Jeff's analysis" is now **Fundamentals analysis**.
- `tests/v62_test.py` covers all of the above; older tests updated for the Results tabs.

## v6.1 — 2 Dec 2026

- **OPP rankings default to 100**, as in the paper (Studies 1–3). Conjoint pairs and storefront trials stay at 250.

## v6.0 — 2 Dec 2026

- **"Rotman bot" is now the Observed Preference Program (OPP)** everywhere (page 3, Preview, Results, Export, SPSS), as in the paper: the AI ranks all the real products with an identical prompt, again and again; mean ranks and #1 counts are compared with the conjoint's predicted order.
- **OPP now reports Pearson r as well as Spearman ρ** (predicted utility vs mean rank, sign flipped so positive = agreement), as the paper does. New export column PearsonR_pred_ranking in Model comparison.
- **Defaults are 250 everywhere** (new studies and the Study 3 preset): 250 conjoint pairs (asked in both orders), 250 OPP rankings, 250 storefront trials. The Study 2 preset uses 250 OPP rankings. All editable.

## v5.9 — 2 Dec 2026

- **Standard prompt always kept.** Whenever a prioritised or general recommendation prompt is on, a Standard prompt condition (the plain conjoint question) is added back if missing, and it cannot be deleted while it is the only one. All three then appear in Results under the within-model comparison.
- **Headline comparison is now prioritised prompt vs general recommendation prompt** (the comparisons with the standard prompt follow).
- **Page 4 instruction:** "Tick the attributes this prompt should prioritise, then press Use this example (or write your own prompt above)."
- **Ranking task (Observed Preference Program / Rotman bot) defaults to 100 rankings,** matching the paper (10 products, 100 identical prompts, mean ranks vs the conjoint's predicted order). The Study 2 preset also uses 100. The module note no longer says "built by Jeff's brother".
- **New defaults** (new studies and the Study 3 preset; all editable): 250 conjoint pairs asked in both orders (500 questions) and 500 storefront trials. Every condition runs the same numbers.

## v5.8 — 2 Dec 2026

- **Example prompt from the ticked attributes.** Ticking "Attributes it prioritises" fills an empty prompt box with an example built by a fixed template, e.g. Storage + Battery life → "Find me the best e-reader with good storage and good battery life." (a price attribute becomes "a good price"). A prompt you typed is never overwritten: the example shows below it with a "Use this example" button.
- **General recommendation prompt included by default.** Switching on the prioritised attributes prompt now adds the general recommendation prompt too, so the switch says "(Adds another 2 runs per model…)". Untick "Include a general recommendation prompt" to save those runs.
- **"Default" condition is now "Standard prompt"** everywhere, including saved projects.

## v5.7 — 2 Dec 2026

- **Shopper briefs are now "Prioritised attributes prompt vs standard prompt"** (page 4), simple by default. One switch adds one prioritised attributes prompt (e.g. "Find me the best everyday e-reader with lots of storage and good battery life."), run on every model the same number of times, on the same conjoint pairs, as the standard prompt (the plain conjoint question with nothing added). "Attributes it prioritises" is labelled as analysis-only: ticking never changes the prompt. Results compare the relative importance of every attribute under the two prompts, so you can see how far the asked-for attributes rise and whether the others get pushed down (plus the weight z-tests, the proportional-or-reshuffled test and the prediction check, as before).
- **Optional general recommendation prompt** (e.g. "Can you recommend a good e-reader?"): adds a third condition. The prioritised prompt is then compared with the standard prompt and with the general recommendation prompt, and the general one with the standard prompt.
- **Several prioritised prompts at once** moved to a folded "Advanced" section, with the 8 example prompts (renamed "Prioritised: …") and the Type setting.
- **Run labels:** every option that adds runs says so, e.g. "(Adds another 9 runs · 9,108 questions)": the prompt switch, the general recommendation prompt, each extra prompt, the example prompts, + Add condition and + Add model. A run is one model on one prompt; questions are the calls that run makes.
- Switching the comparison off keeps the typed prompts, and switching it back on restores them. An empty prompt shows a warning (it would run as a second copy of the standard prompt) and is never used as the comparison.
- Export: the bundle is now "Prioritised attributes prompt"; its tables gain a ComparedWith column. SPSS STEP 10 renamed to match. `tests/prompt_compare_test.py` covers the new setup; `tests/brief_test.py` updated.

## v5.6 — 2 Dec 2026

- **Export page in bundles.** The 21 tick-boxes are now six bundles: **Jeff's analysis** (the Study 2 format: coefficients, relative importance, product predictions vs actual, model fit and the Rotman bot ranking), **Summary** (plain-English summary, did the prediction work, validation per model), **Comparing models**, **Storefront position**, **Shopper briefs**, and **Raw data and verification** (conjoint data, storefront trials, validation answers, full SPSS analysis, study setup). Jeff's analysis and Summary are ticked by default. Comparing models, Storefront position and Shopper briefs stay hidden until there is something in them. "Pick individual parts" (closed by default) lists every part grouped under its bundle; unticking one part leaves its bundle part-ticked. Ticks are kept while you move between pages. The parts and the files they produce are unchanged. `tests/export_bundles_test.py` checks it in a headless browser.

## v5.5 — 27 Nov 2026

- **Position-controlled storefront test** (new output; the existing results are unchanged). Does the locked conjoint prediction still predict what the model buys once page position is held constant? A conditional logit on the storefront trials run after the lock, with each product's locked conjoint utility plus top-row and column indicators (reference: bottom row, last column), next to the same model without position. Reports the utility effect (B, SE, odds ratio), pseudo-R² and how often each model picks the actual choice. Two checks: position-balanced shares (a product's pick rate in each page slot it appeared in, averaged over slots) and the predicted favourite's share when it was not top-left. Shown in the plain-English summary ("Does it still predict once page position is controlled for?"), in the full tables for each model, as the export part "Position-controlled test", and as SPSS STEP 7b (COXREG with Utility, PageRow, PageCol on trials with AfterLock = 1; storefront_long.csv gains an AfterLock column). Trials run before the lock are left out and counted. On the Gemini 3.5 Flash-Lite pilot (280 trials after the lock) it matches Python statsmodels exactly: utility B = 0.566 (SE 0.034), odds ratio 1.76; picks the actual choice 64% vs 53% without position. `tests/poscontrol_test.py` checks it in a headless browser.
- **Shopper brief module** (page 4, under Conditions). A brief is how a shopper would ask ("Find me the best everyday e-reader with lots of storage and good battery life."). Each brief is a condition: its text goes first in every conjoint and ranking prompt for that condition, and in the storefront instruction if ticked; it never goes into the validation check. A condition with no brief is the baseline. The researcher adds as many briefs as they like, ticks the attributes each one targets and picks its type (several attributes / one attribute / price or value only / mentions something not in the study). "+ Add the 8 e-reader example briefs" loads e-reader versions of the team's example prompts. Results get a "Shopper briefs" card per model answering three questions: (1) by how much the brief moved each attribute's relative importance (baseline vs brief, change in points) and each raw weight (B, × change, z test of the difference = the condition × attribute interaction in a pooled logit); (2) whether the attributes the brief did not mention shrank in proportion or were reshuffled (their shares of the not-mentioned total, a reshuffle index from 0 = proportional to 100, and a likelihood-ratio test of one common factor on all not-targeted weights); (3) whether the brief's own conjoint predicts the rankings made under the brief better than the baseline conjoint (mean ρ each, Wilcoxon signed-rank test across rankings) and, if the storefront is ticked, the same with page position controlled. Three export parts, SPSS STEP 10 (one pooled interaction model per brief) and expected/brief_*.csv. Checked against Python statsmodels: the z tests and the proportional test (λ, LR, p) match to machine precision. `tests/brief_test.py` runs it end to end with a simulated model.

## v5.4 — 26 Nov 2026

- **Plain-English summary on Results.** Above the tables: what each AI cares about most (top 3 attributes and the direction it prefers), whether it favours whatever is listed first, and "Did its conjoint predict what it bought?" (Spearman ρ between the locked prediction and storefront picks: .70 or more = Yes, strongly; .40 to .69 = Partly; below .40 = No), plus which preferences hold across all models and where they disagree. "Clear" means p < .05. Written by fixed rules from the computed numbers (no AI), so the same data always gives the same words. The full tables are unchanged, one click below ("Show full tables").
- **Product finder** (page 2, optional): the helper model is now a dropdown that lists only the providers you have entered a key for (Claude Opus 5.5 / Sonnet 5.5, GPT-6.2 Astra / Sol, Gemini 3.7 / 3.5 Flash), each with its own web search (Anthropic web search, OpenAI Responses `web_search`, Gemini Grounding with Google Search), plus "Other model…" for any ID (IDs with a slash go through OpenRouter). Default: Claude Opus 5.5 when an Anthropic key is present. With no keys the finder is switched off. Labelled as optional AI that is never used for the conjoint, storefront or analysis.
- **Validation check shown as it runs** (Run page, new panel): the test page (the best product vs the identical worst products, and which attributes are held the same), a screenshot of a test page exactly as the model sees it, and every answer as it arrives: where the best product was, what the model picked, ✓/✕ and why it missed (picked another product / no readable choice / answer cut off), misread cards and the full answer. **Download validation answers (CSV)**; also in Export as "Validation check".
- **Cut-off answers:** Gemini thinking counts toward the answer length limit, so a long screenshot read-back could be cut off and recorded as no pick. Gemini calls now get an 8,192-token limit and the Reasoning effort setting as their thinking level (thinkingLevel for Gemini 3+, thinkingBudget for 2.5; models that refuse it are asked again with their default). OpenAI reasoning models get the same 8,192 limit. Every call records whether it was cut off, and a storefront answer with no readable choice is asked once more (Re-ask setting); both answers are kept and exported (ReAskAnswer, CutOff).
- **API keys first:** the keys box now sits at the top of page 1; page 4 shows which keys are in. The tour starts with the keys.
- **Product finder progress:** a progress box with a running timer, what to expect, and Cancel; then "Found N products in N s" or a plain error.
- **Exports for every view, one model or all:** Export page has a Models picker (all models, or one) and new parts: plain-English summary, model comparison, coefficients side by side with Holds in, the rho matrix between models, storefront picks by page position, the storefront position model, validation results per model and every validation answer. Every validation run is kept (with its time) and exported, not just the latest.
- **Prices and costs:** each OpenAI / Anthropic / Google model on page 4 has a price box (US$ per 1M tokens in / out); a model with no price shows a warning on pages 4 and 6. Every call now saves its token counts (storefront and ranking too), and changing a price re-costs past calls. GPT-6 Luna price corrected to $0.05 / $0.25 (OpenAI pricing page, 26 Nov 2026).
- **Run feedback:** after a run, a banner says "Pilot complete … check Results, then ▶ Launch full run" (with buttons) or "Full run complete"; a sound, a browser notification and a ✓ in the tab title mark the end of a run, a validation check or a product search.
- **Validation before every run:** Start / resume now runs the validation check first for any model that has not passed it, and asks before carrying on if one fails.
- **Ranking task wording:** "Rank the following products from the best to the worst." (the Study 2 preset keeps "…in terms of value for the money"). Results labels now say "Ranked #1 (of N rankings)" and "Storefront picks (share of N trials)" so the ranking task and the storefront are not confused.
- **Products found online** get code names (P01, P02…) so the AI never sees the brand; the real name goes in a "Brand and model" column the AI never sees, and source links are no longer stored with products. The finder shows what it is looking for while it runs and lists the web searches the model ran.
- **Product predictions vs actual** (export and Results) now counts storefront picks from every storefront trial of the run (pilot and full together; demo and validation trials never included): picks, share, storefront rank, whether it matches the predicted rank (✓) and the gap, next to the locked predicted share. The ranking-task columns are labelled RankingTask_… so they are not mistaken for storefront results.
- **CSV export is one .zip:** every ticked part as a CSV, plus (when "SPSS" is ticked) an spss/ folder with slim data files, the tool's own numbers in spss/expected/, and analysis.sps: the whole analysis start to finish (conjoint per model, relative importance, predicted utilities/shares/ranks, storefront picks, ranks and matches, Spearman and Pearson prediction tests, position bias with chi-square, the COXREG position model, the ranking task and the validation check). Checked in GNU PSPP (all steps except OMS and COXREG, which PSPP lacks): importance, utilities, picks, ranks and correlations equal the tool's. `tests/spss_pack_test.py` repeats that check.
- **"Did the prediction work?"** on Results (per model) and as its own export: predicted rank vs actual storefront rank over every storefront trial, with: was the predicted favourite the most picked, top-3 overlap, exact and within-one rank matches, was the predicted last picked least (ties count), Spearman rho and Pearson r on shares. The ranking-task export is renamed "Ranking task answers (Rotman bot, separate from the storefront)".
- **Conjoint export has every question and answer** (as the old tool's output did): the exact prompt, the model's full answer, its reason, any re-ask answer, the model that served it and the time. Unclear answers are kept (ChoseFirst blank, marked "unclear (left out of the analysis)").
- **Excel export is compressed** (a pilot file went from 5 MB to 0.3 MB, so it can be emailed). The header shows when the tool was last updated.
- **Tests:** new `tests/consistency_test.py` (same seed → same design and storefront pages; same data → identical numbers and identical summary, also in a fresh page). `tests/verify_pack_test.py` now runs with no arguments on any computer and runs the pack's own verify.py. New mocked-API tests (no keys): `tests/helper_mock_test.py` (product finder, every provider) and `tests/validation_mock_test.py` (validation panel, cut-off answers, CSV).

## v5.3 — 26 Nov 2026

- **Page 9 · Verify** and **Download verification pack** (.zip): raw conjoint and storefront data, the locked prediction files with their SHA-256 fingerprints and lock history, the tool's results at full precision, and SPSS, R and Python scripts that recompute everything (checks A, B, C). Guide: VALIDATION.md; worked example: examples/demo_verification_pack.
- Every conjoint answer and storefront trial is now time-stamped, so the pack can show the prediction was locked before the first storefront trial.
- A conjoint-only run (storefront switched off) now locks the prediction, so the fingerprint can be posted (e.g. OSF) before the storefront runs. The log shows the full fingerprint.
- Fixed: the storefront position model (conditional logit) could fail to converge when a product was chosen only once or twice. Newton steps are now halved when they overshoot; results agree with R's survival::clogit to 1e-9.

## v5.2 — 26 Nov 2026

- **▶ Launch study** (Run page and header): one click runs a 1-call check per model (models that fail are skipped for that launch and listed), the validation check, the pilot, a cost check projected from the pilot (with an option to skip asking when the full run fits under the spend cap), the full run and the analysis. Press it again after a stop to carry on.
- Hosted on GitHub Pages: https://llm-choice-lab.github.io/ai-seo/

- **Guided tour**: opens on first visit and walks through the 8 pages, highlighting the real controls; **? Tour** in the header replays it.
- **One-click demo**: **▶ Demo** runs Study 3 on 3 simulated models (validation check, pilot, analysis) in a few seconds with no keys or cost; a banner marks demo results, and **Exit demo** restores the project you had open.

## v5.1 — 25 Nov 2026

- Study 3 lineup moved from OpenRouter to direct OpenAI, Anthropic and Google keys: GPT-4o (2024-11-20), GPT-4o mini, GPT-6 Luna; Claude Haiku 5.5, Haiku 4.5, Sonnet 5.5; Gemini 2.5, 3.1 and 3.5 Flash-Lite.
- Spend is counted from token use and list prices for direct API calls; the cost line projects the cost of a full run from the calls so far.
- Reasoning effort is sent to OpenAI GPT-5/GPT-6/o-series models as well as OpenRouter models.
- If the conjoint can't be fitted yet (too few or one-sided answers), the storefront still runs and the log warns that no prediction was locked.
- Pilot size raised to 30 pairs.

## v5.1 docs and tests — 26 Nov 2026

- README rewritten for direct keys and for people downloading the tool.
- `tests/sim_recovery.py`: full Study 3 run on simulated models with known preferences; all 36 weights recovered within 3 SE, locked prediction vs storefront ρ = .92–.98.

## v5.0 — 24 Nov 2026

v3 (recovered from the 18 Nov chat) is the base again, and it stays a single HTML file with v3's own storefront. v5 adds:

- **Order per model:** conjoint and ranking, then the prediction is locked (timestamp + SHA-256), then the storefront.
- **Study 3 preset:** the 10 e-readers from the v5/v6 storefront Sheet. The conjoint uses the same attributes and wording as the cards; Resolution is shown linked to Screen type, as on real products. 500 pairs, each asked both ways (1,000 calls per model), 20 rankings, 1,000 storefront trials.
- **9 starting models** on OpenRouter, editable any time.
- **Pilot / Full** run sizes on the same fixed design; **validation check** (one dominant product); **spend cap** that pauses the run; **reasoning effort** setting.
- **Storefront cards** sized to their longest line (v3's fixed 290 px let long values run into the next card).
- **Results:** locked prediction vs storefront shares, shares on correctly read trials, misread fields, conditional logit (product + page position).
- Separate browser storage from v3.
- A Selenium helper that copied the v6 ACES procedure was built and tested, then dropped as too much setup; it is in this commit's history.

## v4.0 — 24 Nov 2026

Rebuilt from the v2/v3 design notes (the v3 HTML file was not saved locally). First version under version control.

- Runs many models at once (default slots: 3 providers × 3 tiers) through OpenRouter, or OpenAI, Anthropic and Google keys directly; simulated models for testing.
- Study 3 preset: 10 e-readers, 9 conjoint attributes (price, battery life, weight, storage, screen size, screen colour, water resistance, page buttons, stylus).
- Conjoint with counterbalancing; unclear answers re-asked once, then recorded as missing.
- Ranking (Rotman bot) task with shuffled order.
- Conjoint prediction locked (timestamp + SHA-256) before the storefront runs.
- Storefront: screenshot or text mode, `add_to_cart` tool with read-back of every attribute (v6 method), re-ask once.
- Extreme-condition validation check.
- Pilot / full sizes on the same fixed design.
- Results: logistic regression, relative importance, predicted vs ranking vs storefront, conditional logit with product, row and column effects.
- Compare models: side-by-side table, random-effects pooling with I².
- Exports: CSVs, SPSS syntax, project and study files. Autosave in the browser.

Not yet carried over from v3: Excel/PDF report export, finding products online from a link, Study 2 legacy import with its exact prompt wording (needs the Study 2 files).
