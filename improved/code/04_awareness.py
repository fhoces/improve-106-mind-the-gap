"""Awareness adjustment (Appendix A.2.1, NBER text lines 1878 to 1887).

In the 2026 wave, respondents were randomly assigned to two question orders: Group 1 (asked first whether they had
heard of generative AI) and Group 2 (asked first whether they used it). Within each country, Group 1 weights are
raked so that Group 1 matches Group 2's weighted shares across gender, age, education and use (at work and at
home); Group 2 weights are unchanged. Default cells: each demographic interacted with the four use combinations
(use4: none, work only, home only, both), following "demographic-usage cells" (text line 1883); --plain-margins
rakes on the five plain margins instead. Education is the two quota groups (educ2) by default, --educ6 for the six.
The 2025 wave (all respondents in the Group 1 order, text line 1885) gets, by default, the 2026 adjustment factor
of its country in the full cell sex x age5 x education x use4; --no-2025 leaves 2025 unadjusted.

Usage: python3 code/04_awareness.py out/survey_raked.csv out/survey_weighted.csv [--plain-margins] [--educ6] [--no-2025]
"""
import argparse
import numpy as np
import pandas as pd
from common import rake, cell_column


def main():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("dst")
    a.add_argument("--plain-margins", action="store_true")
    a.add_argument("--educ6", action="store_true")
    a.add_argument("--no-2025", action="store_true")
    o = a.parse_args()
    d = pd.read_csv(o.src)
    ed = "educ6" if o.educ6 else "educ2"
    margins = (["sex", "age5", ed, "use_work", "use_home"] if o.plain_margins
               else [f"sex x use4", f"age5 x use4", f"{ed} x use4"])
    full = f"sex x age5 x {ed} x use4"
    d["w_final"] = d.w_rake
    for c, g in d[d.wave == 2026].groupby("country"):
        g1, g2 = g[g.group == 1], g[g.group == 2]
        targets = {m: g2.w_rake.groupby(cell_column(g2, m)).sum() for m in margins}
        w1, it, gap, missing = rake(g1, g1.w_rake, margins, targets)
        d.loc[g1.index, "w_final"] = w1
        print(f"{c} 2026: Group 1 n {len(g1)}, Group 2 n {len(g2)}, {it} iterations, largest gap {gap:.2e} points, "
              f"Group 2 cells with no Group 1 respondent {len(missing)}")
        if not o.no_2025:
            cell1 = cell_column(g1, full)
            fac = w1.groupby(cell1).sum() / g1.w_rake.groupby(cell1).sum()
            m25 = (d.country == c) & (d.wave == 2025)
            f25 = cell_column(d[m25], full).map(fac)
            print(f"   2025: {f25.isna().sum()} of {m25.sum()} respondents in a cell absent from 2026 Group 1 (factor 1)")
            d.loc[m25, "w_final"] = d.loc[m25, "w_rake"] * f25.fillna(1.0).to_numpy()
    d.to_csv(o.dst, index=False)


if __name__ == "__main__":
    main()
