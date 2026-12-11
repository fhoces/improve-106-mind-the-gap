"""Demographic raking weights per country and wave (Appendix A.2, NBER text lines 1690 to 1700).

Targets: a CSV with columns country, margin, cell, share (percent within margin), for example the US file written
by 01_cps_targets.py with a column country added (done here when --us-targets is given).
Margins (default, the US): each characteristic interacted with gender: sex x age5, sex x educ6, sex x inc3,
sex x region4, sex x race4, sex x partner, sex x children. Switches drop race and ethnicity (--no-race), drop the
household cells (--no-household), or use plain margins without the gender interaction (--no-gender-interaction).

Usage: python3 code/03_rake.py out/survey_clean.csv out/survey_raked.csv --us-targets out/targets_us_cps2025.csv
       [--targets other_countries.csv] [--no-race] [--no-household] [--no-gender-interaction]
"""
import argparse
import pandas as pd
from common import rake


def margins_for(o):
    base = ["age5", "educ6", "inc3", "region4"]
    if not o.no_race:
        base.append("race4")
    if not o.no_household:
        base += ["partner", "children"]
    return (["sex x " + m for m in base] if not o.no_gender_interaction else ["sex"] + base)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("dst")
    a.add_argument("--us-targets"); a.add_argument("--targets")
    a.add_argument("--no-race", action="store_true")
    a.add_argument("--no-household", action="store_true")
    a.add_argument("--no-gender-interaction", action="store_true")
    o = a.parse_args()
    d = pd.read_csv(o.src)
    parts = []
    if o.us_targets:
        t = pd.read_csv(o.us_targets, comment="#"); t["country"] = "United States"; parts.append(t)
    if o.targets:
        parts.append(pd.read_csv(o.targets, comment="#"))
    T = pd.concat(parts)
    margins = margins_for(o)
    d["w_rake"] = float("nan")
    for (c, wave), g in d.groupby(["country", "wave"]):
        tc = T[T.country == c]
        if tc.empty:
            print(f"{c} {wave}: no targets, skipped"); continue
        targets = {m: tc[tc.margin == m].set_index("cell").share for m in margins}
        w, it, gap, missing = rake(g, pd.Series(1.0, index=g.index), margins, targets)
        d.loc[g.index, "w_rake"] = w / w.mean()
        print(f"{c} {wave}: n {len(g)}, {it} iterations, largest gap {gap:.2e} points, "
              f"target cells with no respondent {len(missing)}")
    d.to_csv(o.dst, index=False)


if __name__ == "__main__":
    main()
