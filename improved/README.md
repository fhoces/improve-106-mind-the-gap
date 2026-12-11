# Row 106: Mind the Gap: AI Adoption in Europe and the US (Bick, Blandin, Deming, Fuchs-Schündeln and Jessen, 2026)

Code written from the paper (NBER Working Paper 34995, March 2026) for its main census output: Figure 2, the share
of workers who use generative AI for their job in January-February 2026 (US bar 43.0). The authors published no
code and no data. The survey microdata are their own and unpublished, so the chain cannot run to Figure 2. The US
raking targets are computed from public data (the Current Population Survey) and checked against the paper.

Improvement level: 4 of 7 (our code). Level as published: 3 of 7.

## Scripts (run from this folder, Python 3 with pandas and numpy; PyMuPDF only for script 00)

| script | what it does | input | output |
|---|---|---|---|
| code/00_read_figA1_ticks.py | reads the CPS markers of Figure A.1 panel (a) (PDF page 50) off the image by pixel | inputs/figA1_us_from_pdf_page50.png | out/figA1_us_ticks.csv |
| code/01_cps_targets.py | US raking targets: CPS April 2025, employed at work, age 18 to 67, shares by margin and by margin x gender | inputs/apr25pub.csv | out/targets_us_cps2025.csv |
| code/06_check_targets.py | compares the two above, 20 cells, rule 1.5 points | the two outputs | out/checks.txt |
| code/02_quality.py | quality filters of Appendix A.1, cell labels | survey file | cleaned survey |
| code/03_rake.py | raking (Deming and Stephan) per country and wave | cleaned survey, target file | w_rake |
| code/04_awareness.py | awareness adjustment of Appendix A.2.1 (Group 1 raked to Group 2), applied to 2025 | raked survey | w_final |
| code/05_share.py | Figure 2: weighted share using generative AI for the job, by country, 2026 | weighted survey | figure2.csv |
| code/common.py | age bins, the US education map of Table A.2, the raking routine | | |
| test/run_test.py | execution test on made-up files, verdicts only | | test/RESULT.txt |

## How to run

    python3 code/01_cps_targets.py                      # US targets (about 1 minute)
    python3 code/00_read_figA1_ticks.py                 # figure markers
    python3 code/01_cps_targets.py --universe employed --out out/targets_us_cps2025_employed.csv
    python3 code/06_check_targets.py                    # out/checks.txt
    # with the authors' survey file:
    python3 code/02_quality.py survey.csv out/survey_clean.csv --expect-table-a1
    python3 code/03_rake.py out/survey_clean.csv out/survey_raked.csv --us-targets out/targets_us_cps2025.csv [--targets europe.csv]
    python3 code/04_awareness.py out/survey_raked.csv out/survey_weighted.csv
    python3 code/05_share.py out/survey_weighted.csv out/figure2.csv
    python3 test/run_test.py                            # made-up test

## Switches (each a choice the paper does not settle; reasons in out/choices.tsv)

- 01: `--weight pwsswgt|pwcmpwgt`, `--universe atwork|employed`.
- 03: `--no-race`, `--no-household`, `--no-gender-interaction`.
- 04: `--plain-margins`, `--educ6`, `--no-2025`.
- 05: `--weight w_final|w_rake|none`.

## Inputs and how to get them

- inputs/apr25pub.csv and the 2025 record layout: public, US Census Bureau,
  https://www2.census.gov/programs-surveys/cps/datasets/2025/basic/ (addresses, date and sha256 in inputs/SOURCES.tsv).
- inputs/figA1_us_from_pdf_page50.png: the first image of page 50 of the NBER PDF (https://www.nber.org/papers/w34995),
  extracted with PyMuPDF.
- The survey microdata (International RPS, May-June 2025 and January-February 2026, fielded by Bilendi): the
  authors' own, unpublished; only the authors can grant access. Layout in out/layout.md.
- European targets: EU-LFS 2023 microdata (Eurostat, by application) and UK Labour Force Survey 2024 (UK Data
  Service, registration). Not built.

## Results

- out/checks.txt: the CPS targets against the CPS markers of Figure A.1 (a): 20 of 20 cells within 1.5 points,
  largest gap 0.37 points.
- test/RESULT.txt: every check passed on made-up files. No number from them is kept anywhere.
- Figure 2 is not reproduced: no data.

## Gate

gate/GATE.tsv lists every place searched for the authors' materials on 2026-12-10 (none found), with the pages and
the two other versions of the paper saved there (Brookings conference draft, IZA discussion paper; same text).
