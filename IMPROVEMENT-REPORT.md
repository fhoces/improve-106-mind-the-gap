# Improvement report: Mind the Gap: AI Adoption in Europe and the U.S.

| | |
|---|---|
| Study | Mind the Gap: AI Adoption in Europe and the U.S. |
| Authors | Alexander Bick, Adam Blandin, David J. Deming, Nicola Fuchs-Schündeln and Jonas Jessen, 2026 |
| Version used | NBER Working Paper 34995, 2026 |
| Census score before | 3 of 6 since 24 December 2026: the authors' post at the Federal Reserve Bank of St. Louis lets readers download the numbers behind its main chart; no code published. It was 2 of 6 when this work was done |
| Census score after | 3 of 6, the same as before: code written by the census project, not run on the authors' data; mark "our code" (the US raking targets computed from public CPS data) |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 5.37 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper's main output, Figure 2, reports that 43.0 percent of US workers used generative AI for their job in January
and February 2026, from the authors' own survey, weighted to match the US workforce. The authors published neither the
survey answers nor code. This repository adds code, written from the paper, for the whole US chain from the cleaned
survey to the Figure 2 share, and computes the US weighting targets from the public Current Population Survey. Those
targets match the CPS markers the paper draws in its Figure A.1 in 20 of 20 cells. Code now exists,
though it cannot be run on the survey until the authors share it.

**The score does not move.** When this work was done, the study stood at 2 of 6, and the code raised it to 3. On 24 December
2026 the census project raised the published score to 3, because the authors' post at the Federal Reserve Bank of St. Louis
lets readers download the numbers behind its main chart. Code that cannot be run on the authors' data gives no more than 4,
so the improvement no longer raises the score. The code did not change.

## 2. What the authors published
The paper only. See `original/README.md`.

## 3. What was improved
Seven scripts: the US targets from the CPS (age, gender, education, income, region, race and ethnicity, partner and
children, as the paper lists them), the survey cleaning filters of the appendix, raking to the targets, the awareness
adjustment the appendix describes, and the Figure 2 share; plus a reading of the paper's Figure A.1 markers and a check
of our targets against them.

## 4. How it was checked
- Our US targets (CPS April 2025, employed at work, age 18 to 67, final weight) against the CPS markers of Figure A.1,
  panel (a), read by pixel with the scale calibrated on the gridlines: 20 of 20 cells within 1.5 points, mean gap 0.12
  points, largest 0.37 (income under 50,000: 19.04 against 18.67).
- A test on made-up files with planted biases: 9 checks, all passed, and again with three other random seeds. One check
  failed in its first version, because two planted biases offset each other; it was narrowed to the group where only
  one acts, and the test file says so. No number from the made-up files is kept.
- Figure 2 itself was not checked: the survey answers are not public. If they arrive, the match rule is a share that
  rounds to 43 or falls within 4 percent (41.3 to 44.7).

## 5. What it does not do
It does not reproduce Figure 2 or any European number. The European targets need EU-LFS and UK-LFS microdata, which
are released by application.

## 6. Choices the paper does not state
All 18 in `improved/out/choices.tsv`, each with a switch. The main ones: CPS April 2025 with its final weight; four
Census regions, as Figure A.1 draws them; six education and three income groups; the awareness adjustment run after the
raking, reaching 2025 through each cell's 2026 factor. One difference inside the paper: its text says race and
ethnicity enter the weights, but Figure A.1's weighted Hispanic and white shares stay far from the CPS markers. The
default follows the text; the switch `--no-race` is closer to the figure.

## 7. How to get the data
The CPS file is public (`improved/inputs/SOURCES.tsv`). The survey answers are the authors'. The repository holds no
data.

## 8. How to run it
Python 3; the commands are in `improved/README.md`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: the US targets, the
figure markers as read, the checks and the choices. `improved/test/`: the test on made-up files.
