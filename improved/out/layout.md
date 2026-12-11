# Input layout (row 106, Mind the Gap)

Line numbers refer to the text of NBER Working Paper 34995 (census file database/text/106/2.txt).

## Survey file (one row per completed response, CSV; lines starting with # are skipped)

| column | type | meaning | paper |
|---|---|---|---|
| id | int | respondent id | |
| country | text | United States, Germany, United Kingdom, France, Italy, Netherlands, Sweden | Table A.1, lines 1642 to 1673 |
| wave | int | 2025 (May-June) or 2026 (January-February) | lines 241 to 243 |
| group | int | question order in 2026: 1 = asked first whether heard of generative AI, 2 = asked first whether used; 1 for every 2025 response | lines 1862 to 1877 |
| seconds | int | time taken | line 1637 |
| best_answers | int | screener: 1 best answers, 2 not, 3 cannot promise | line 1637 and footnote 2 |
| captcha_ok | 0/1 | captcha passed | line 1639 |
| bilendi_flag | 0/1 | dropped by the panel provider as suspicious (no stated rule) | lines 1639 to 1640 |
| sex | text | men, women | line 1686 |
| age | int | age in years, 18 to 67 (63 in France) | lines 1631 to 1632 |
| educ_cat | text | US: one of the six Table A.2 categories, as written in common.py (US_EDUC6) | Table A.2 |
| educ6 / educ2 | text | other countries: the raking category and the quota group, given directly | Table A.2 |
| inc3 | text | 0-50,000; 50,000-100,000; 100,000+ (US family income; Europe: the three quota groups of personal net income) | Table A.2 notes, line 1854 |
| region4 | text | US: Northeast, Midwest, South, West | Figure A.1 (a) |
| race4 | text | US: Non-hispanic White, Non-hispanic Black, Hispanic, Other (Europe: country of birth in three groups) | lines 1693 to 1696 |
| partner | text | partner, no partner | lines 1698 to 1699 |
| children | text | children, no children | lines 1698 to 1699 |
| use_work | 0/1 | "Do you use Generative AI for your job? (No/Yes)" | line 296 |
| use_home | 0/1 | use outside work | lines 1880 to 1882 |

Expected counts after the filters: Table A.1 (US 2026: 3,001; all countries 2026: 20,916). `02_quality.py --expect-table-a1` checks them.

## Target file (CSV)

Columns: country, margin, cell, share (percent within the margin). Margin names are survey columns joined by " x ",
for example `sex x age5` with cells `men x 18-27`. The US file comes from `01_cps_targets.py` (the country column is
added by `03_rake.py --us-targets`). Other countries need EU-LFS 2023 or UK-LFS 2024 microdata.
