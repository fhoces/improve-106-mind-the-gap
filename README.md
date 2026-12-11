# Improvement of "Mind the Gap: AI Adoption in Europe and the U.S." (Bick, Blandin, Deming, Fuchs-Schündeln and Jessen)

NBER Working Paper 34995, 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our results, and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code and no data for this paper | (nothing of the authors' to copy) |
| `improved/` | Python code for the paper's US chain (survey cleaning, raking to labour force targets, the awareness adjustment, the Figure 2 share), the US raking targets computed from public CPS data, their check against the paper's Figure A.1, a test on made-up files, and the list of choices | the census project |

## How to get the data

- The US targets: the Current Population Survey basic monthly file for April 2025 and its record layout, public from
  the Census Bureau (addresses and sha256 in `improved/inputs/SOURCES.tsv`). Put both in `improved/inputs/`.
- The survey answers behind Figure 2: the authors' own, not public. The code would run on them if the authors share them.
- The European targets: EU-LFS and UK-LFS microdata, by application to Eurostat and the UK Data Service. Not obtained.

## Running

Python 3 with pandas and numpy (Pillow for reading the figure). The commands are in `improved/README.md`. The census
project ran the target scripts and the check again from this repository's copy: the four output files came out byte for
byte the same, and the test on made-up files passed.
