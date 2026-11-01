# Product Requirements Document for the Gallium and Germanium Thesis

## 0. How to use this document

This file is the brief for Claude Code. Read it fully before doing anything. Work through the phases in order. At the end of each phase, stop, summarise what you did in a short message, list anything you were unsure about, and wait for my go-ahead before starting the next phase. Do not skip ahead.

I am a final-year undergraduate economics student at Tsinghua University (Phoenix Xu Wai Yan), supervised by Prof. Hong Ma. This project is my thesis. You are my research assistant and coder. I will read and understand everything you produce, so explain your choices in plain language.

## 1. Research question and scope

**Question.** Did China's August 2023 export controls on gallium and germanium raise prices and divert trade, and what does this imply for data-center hardware supply chains?

**Sample window.** January 2021 to November 2024 (47 months). The window ends before the December 2024 US ban and the February 2025 controls, so those do not contaminate the result.

**Event.** The controls were announced in July 2023 and took effect on 1 August 2023. The first post-treatment month is August 2023. Pre period is January 2021 to July 2023 (31 months). Post period is August 2023 to November 2024 (16 months). Expect an export rush in July 2023 before the controls bit. Treat it as a feature to show, not noise to hide.

**Three analyses.**
- **Analysis A (main).** Event study of China's HS8 exports, controlled metals against comparison metals. Outcomes are export value, quantity and unit value (a price proxy).
- **Analysis B (descriptive).** China's share of imports for the US, Japan, South Korea and Germany, before and after the controls.
- **Analysis C (descriptive).** An optical fibre check, linking the metals result to data-center hardware.

The proposal defense is done. The proposal text lives in `docs/` (I will place it there). If anything in this PRD conflicts with the proposal, the proposal wins, and you should tell me about the conflict.

## 2. Operating rules

1. **Never invent data, citations, HS code meanings or numbers.** If something is missing, write a clearly labelled TODO and ask me.
2. **Do not guess which HS8 codes are controlled.** Build the mapping table from official code descriptions I supply or from sources you cite, and flag every uncertain row for my review.
3. **Ask before changing the research design** (outcomes, sample window, treated or comparison groups, estimating equations). Say what will change and why, then wait for approval.
4. **Reproducibility.** Every table and figure in the thesis must come from a script in `src/`, run from one command (`make all` or `python run_all.py`). Fix random seeds. Never hand-edit an output.
5. **Raw data is read-only.** Never overwrite files in `data/raw/`. Write cleaned data to `data/processed/`.
6. **Log decisions.** Keep a running `docs/decisions.md` with the date, the decision, and the reason. Include every dropped row and why.
7. **Writing style for any prose you draft.** Plain, natural academic English. No em dashes. Use colons sparingly. Short sentences are fine. Avoid filler phrases that sound machine-written.
8. **Cite carefully.** Use APA 7. Only cite sources you can verify, and mark anything unverified.
9. **Be honest about weak results.** If a result is null, noisy or fragile, report it as it is. Do not tune specifications until something is significant.

## 3. Repository layout

```
thesis/
  PRD.md                  (this file)
  README.md               how to run everything
  Makefile or run_all.py
  requirements.txt
  data/
    raw/                  my original files, untouched
    processed/            cleaned panels (parquet or csv)
  src/
    00_config.py          paths, dates, code lists, constants
    01_audit.py           data audit
    02_clean.py           build analysis panels
    03_mapping.py         HS code to metal to treated/comparison
    04_analysis_a.py
    05_analysis_b.py
    06_analysis_c.py
    07_robustness.py
    08_make_tables_figures.py
  output/
    tables/               csv and LaTeX/markdown
    figures/              png and pdf
    logs/
  docs/
    proposal/
    decisions.md
    results_notes.md
  tests/
```

Use Python 3.11 or later. Suggested packages are pandas, numpy, pyarrow, matplotlib, statsmodels, and pyfixest (for fixed effects with clustered errors). If a package will not install, tell me and propose an alternative.

## 4. Data inventory

Copy these files into `data/raw/`.

| File | Content | Notes |
|---|---|---|
| `export_control_metals_2021_202608.csv` | China's exports by HS8 code, month and destination | Columns `hs8, year, month, country, value, quantity, iso3`. Only 8 HS8 codes. Runs to Aug 2026, trim to Nov 2024. A `.dta` copy exists. |
| `comtrade_811292_imports_2021_2026.csv` | Importers' imports of unwrought Ga, Ge, In, Nb, V (HS 8112.92) | Mixes metals. Treat as "treated bundle". |
| `comtrade_811299_imports_2021_2026.csv` | Importers' imports of other articles of the same metals (HS 8112.99) | Same caution. |
| `comtrade_810411_imports_2021_2026.csv` | Importers' imports of unwrought magnesium (HS 8104.11) | Candidate comparison metal. |
| `comtrade_854470_imports_2021_2026_slim.csv` | Insulated conductors and optical fibre cables (HS 8544.70) | Slim file has the columns needed. |
| `comtrade_900110_imports_2021_2026_slim.csv` | Optical fibres and bundles (HS 9001.10) | Classification shows H5 in 2021 and H6 later. Check for HS revision breaks. |

Comtrade files cover four reporters (DEU, JPN, KOR, USA), monthly, 2021 to mid 2026. Key columns in the slim files are `refYear, refMonth, reporterISO, partnerISO, partnerDesc, cmdCode, classificationCode, netWgt, isNetWgtEstimated, primaryValue, isReported`. Partner `W00` is the world total. Values are in US dollars and weights in kilograms, but verify this.

**Known issues you must check, not assume.**
- South Korea has 60 months where the others have 67. List every missing month and tell me which analyses are affected.
- Check that the `W00` row equals the sum of partner rows for each reporter, product and month. Report any gaps.
- Check for duplicate rows (the files were built from several downloads).
- Many weights are flagged as estimated. Report how many, and run results with and without them.
- Check for HS revisions that change code definitions inside the window.
- Zero or missing months in China's export data. Count them by product.
- Check units of `quantity` in China's data by HS8 code. Do not compute unit values until the units are confirmed.

## 5. Phases

### Phase 0. Setup
- Create the layout above, a virtual environment, `requirements.txt`, `README.md`, and an empty `docs/decisions.md`.
- Put all raw files in `data/raw/`.
- **Done when** `python src/00_config.py` runs and prints the sample window, the event date and the file list.

### Phase 1. Data audit
- Write `src/01_audit.py`. Produce `output/logs/audit_report.md` covering the issues in section 4, with counts and tables.
- Plot monthly total exports by HS8 code for the full period as a quick visual sanity check.
- **Done when** I have read the audit and approved how each issue will be handled.

### Phase 2. Cleaning and panels
- Trim everything to January 2021 through November 2024.
- Build three tidy panels in `data/processed/`.
  1. China exports, product by month (summed over destinations).
  2. China exports, product by destination by month.
  3. Importer imports, reporter by product by partner by month, with a China indicator and a world total.
- Create variables for log value, log quantity and unit value (value divided by quantity), `post` (1 from August 2023), and event time `k` (months since August 2023, so August 2023 is k = 0).
- Handle zeros explicitly and document the rule. Default is to keep log of positive values for the main specification and to use PPML on levels as a robustness check. Ask me before choosing something else.
- **Done when** panels pass the tests in `tests/` (no duplicate keys, correct date range, totals reconcile with raw files).

### Phase 3. Treated and comparison mapping
- Build `output/tables/code_mapping.csv` with `hs8`, description, metal, group (treated, comparison or exclude), and a reason and source for each row.
- Do not guess. Mark every uncertain row `NEEDS_REVIEW`. Magnesium (81041100) is the likely comparison metal. Several `8112` codes cover indium, niobium and vanadium, which may serve as comparison products if China did not control them. Confirm with me.
- Write a short list of questions for my professor. Include a request for more comparison metals, since 8 codes is a thin group.
- **Done when** I approve the mapping.

### Phase 4. Analysis A (main)
Estimate on the product by month panel.

1. **Baseline difference-in-differences.** `ln Y_pt = β (Treated_p × Post_t) + α_p + γ_t + ε_pt`, with product and month fixed effects. Run for value, quantity and unit value.
2. **Event study (dynamic version).** `ln Y_pt = Σ_k β_k (Treated_p × Month_k) + α_p + γ_t + ε_pt`. Pick a reference month before the July 2023 rush (suggest June 2023, confirm with me). Plot coefficients with 95% intervals. Use this to check pre-trends and show the July rush.
3. **Destination version (my professor asked for more controls).** Use product by destination by month units with `α_pd` and `γ_dt`. This controls for destination-specific demand shifts.
4. **Optional controls to discuss with me before running.** Product-specific linear trends, and event indicators for other policy dates. Do not control for anything affected by the treatment.

Inference needs care because there are very few products. Report standard errors clustered by product, but also report **randomization inference** (permute the treated label across products) and a **wild cluster bootstrap** if feasible. State plainly that few clusters make conventional p-values unreliable.

- **Outputs.** Table of baseline and destination-version results, event-study figure for each outcome, and a short `docs/results_notes.md` entry in plain language.
- **Done when** I understand the result and approve the specification.

### Phase 5. Analysis B (China share of imports)
- For each importer (DEU, JPN, KOR, USA) and each treated or comparison product, compute China's share of imports in value and weight, monthly.
- Plot shares over time with the event month marked. Add a 3-month moving average and mark the July 2023 rush.
- Report pre and post average shares and the change, with a simple table. Also show the top five partners before and after, to see where trade moved.
- Keep it descriptive. Note that 811292 bundles several metals.
- Optional stretch goal. Compare importers' reported imports from China against China's reported exports to that destination as a mirror-data check.
- **Done when** figures and the table are produced and reviewed.

### Phase 6. Analysis C (optical fibre)
- Repeat the share and unit value analysis for 900110 and 854470, by importer.
- Look for any change in China's share, import volumes or unit values after August 2023.
- The proposal mentions a germanium share of fibre cost. **Leave this as a labelled placeholder until I supply a sourced figure.** Do not use an unverified number.
- Keep it descriptive and avoid causal language.
- **Done when** figures and a short interpretation note are produced.

### Phase 7. Robustness checks
These were removed from the proposal for length and go back into the thesis.
- Randomization inference (if not already done in Phase 4).
- Alternative zero handling (log of one plus x, PPML).
- Excluding the July 2023 rush months.
- Treating July 2023 as the event date instead of August (anticipation).
- Dropping one product at a time.
- Excluding estimated-weight observations.
- Fibre placebo, using an unrelated product group.
- Staggered timing note. Confirm all treated products start in the same month, and say so.
- **Done when** a robustness table shows whether the main result moves.

### Phase 8. Tables, figures and write-up support
- `src/08_make_tables_figures.py` regenerates every table and figure in `output/`.
- Figures need clear titles, labelled axes, units, event-date markers, and readable fonts at thesis size. Use a consistent style.
- Draft plain-language results paragraphs in `docs/results_notes.md` for me to rewrite in my own voice. Mark every number in the notes with the script and table it came from.
- Include a section on what the results imply for data-center hardware supply chains, tied to Analysis C, with careful wording that matches what the data can support.

### Phase 9. Final checks
- Run everything from a clean environment with one command. Confirm outputs match.
- Re-verify that every number quoted in the text matches the tables.
- Write `README.md` so someone else could rerun the project.
- List all limitations I should state honestly (few treated products, bundled HS codes, mirror data issues, estimated weights, Korea gaps, destination coverage).

## 6. Schedule

Today is 1 November 2026. Thesis submission is about 6 December 2026 (to be confirmed with the department).

| Dates | Phases |
|---|---|
| 1 to 7 Nov | 0, 1, 2, 3 |
| 8 to 14 Nov | 4 |
| 15 to 21 Nov | 5, 6 |
| 22 to 28 Nov | 7, 8 |
| 29 Nov to 5 Dec | 9, my writing and revision |

If a phase is running late, tell me early and propose what to cut. Analyses A and the main figures come first.

## 7. Open questions

Ask me or my professor, do not assume.
1. Which HS8 codes are controlled, and which can serve as comparison metals? Can the professor supply more comparison codes?
2. What did the professor mean by "more controls" in Analysis A?
3. The exact submission date and the word limit that applies to the final thesis. The proposal report limit was 2,000 to 3,000 words.
4. A sourced figure for germanium's share of optical fibre cost.
5. The reference month for the event study.

## 8. Out of scope

- Data after November 2024 in any main result. It may be shown only as a clearly labelled extension if I ask.
- New data collection beyond what the professor provides or I approve.
- Writing the final thesis text for me to submit. Drafts are for me to rewrite in my own words.

## 9. Definition of done

- All tables and figures regenerate from one command.
- Every analysis has a plain-language note I understand.
- The code mapping and all specification choices are approved by me and logged.
- All limitations and uncertainties are written down.
- Nothing in the outputs is invented or unverified.
