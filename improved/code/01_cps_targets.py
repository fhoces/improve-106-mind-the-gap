"""US raking targets from the public CPS basic monthly file (April 2025).

Population (paper, Appendix A.1 and A.2, NBER WP 34995 text lines 1629 to 1700): employed and at work last week,
age 18 to 67. Output: one row per (margin, cell) with the weighted share in percent, for the plain margins that
Figure A.1 (a) plots and for every margin interacted with gender (A.2: "All these characteristics are interacted
with gender").

Usage: python3 code/01_cps_targets.py [--cps inputs/apr25pub.csv] [--weight pwsswgt|pwcmpwgt]
       [--universe atwork|employed] [--out out/targets_us_cps2025.csv]
Codes are those of the 2025 record layout (inputs/2025_Basic_CPS_Public_Use_Record_Layout_plus_IO_Code_list.txt).
"""
import argparse
import pandas as pd
import numpy as np

COLS = ["hrintsta", "prpertyp", "pemlr", "prtage", "pesex", "peeduca", "hefaminc", "gereg",
        "ptdtrace", "pehspnon", "pemaritl", "pecohab", "prnmchld", "pwsswgt", "pwcmpwgt"]


def recode(d):
    out = pd.DataFrame(index=d.index)
    out["sex"] = d.pesex.map({1: "men", 2: "women"})
    out["age5"] = pd.cut(d.prtage, [17, 27, 37, 47, 57, 67],
                         labels=["18-27", "28-37", "38-47", "48-57", "58-67"]).astype(str)
    e = d.peeduca
    out["educ6"] = np.select(
        [e <= 38, e == 39, e == 40, e.isin([41, 42]), e == 43, e >= 44],
        ["1 no 12th grade", "2 high school", "3 some college", "4 associate", "5 bachelor", "6 graduate"],
        default="missing")
    out["educ2"] = np.where(e >= 41, "high", np.where(e >= 31, "low or medium", "missing"))
    f = d.hefaminc
    out["inc3"] = np.select([f.between(1, 11), f.between(12, 14), f.between(15, 16)],
                            ["0-50,000", "50,000-100,000", "100,000+"], default="missing")
    out["region4"] = d.gereg.map({1: "Northeast", 2: "Midwest", 3: "South", 4: "West"})
    hisp = d.pehspnon == 1
    out["race4"] = np.select([hisp, (d.ptdtrace == 1) & ~hisp, (d.ptdtrace == 2) & ~hisp],
                             ["Hispanic", "Non-hispanic White", "Non-hispanic Black"], default="Other")
    out["partner"] = np.where((d.pemaritl == 1) | (d.pecohab > 0), "partner", "no partner")
    out["children"] = np.where(d.prnmchld > 0, "children", "no children")
    return out


def shares(cells, w, margin, by_sex):
    keys = ["sex", margin] if by_sex else [margin]
    t = w.groupby([cells[k] for k in keys]).sum()
    t = 100 * t / t.sum()
    t = t.reset_index()
    t.columns = keys + ["share"]
    t["cell"] = t[keys].astype(str).agg(" x ".join, axis=1)
    t["margin"] = ("sex x " if by_sex else "") + margin
    return t[["margin", "cell", "share"]]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--cps", default="inputs/apr25pub.csv")
    a.add_argument("--weight", default="pwsswgt", choices=["pwsswgt", "pwcmpwgt"])
    a.add_argument("--universe", default="atwork", choices=["atwork", "employed"])
    a.add_argument("--out", default="out/targets_us_cps2025.csv")
    o = a.parse_args()
    d = pd.read_csv(o.cps, usecols=COLS)
    n_all = len(d)
    lfs = [1] if o.universe == "atwork" else [1, 2]
    d = d[(d.hrintsta == 1) & (d.prpertyp == 2) & d.pemlr.isin(lfs) & d.prtage.between(18, 67)]
    cells = recode(d)
    w = d[o.weight].astype(float)
    print(f"CPS rows {n_all}; kept {len(d)} ({o.universe}, age 18-67); weight {o.weight}")
    for m in ["educ6", "inc3"]:
        print(f"  missing {m}: {(cells[m] == 'missing').sum()}")
    parts = []
    for m in ["age5", "sex", "educ2", "educ6", "inc3", "region4", "race4", "partner", "children"]:
        parts.append(shares(cells, w, m, by_sex=False))
        if m != "sex":
            parts.append(shares(cells, w, m, by_sex=True))
    t = pd.concat(parts, ignore_index=True)
    t["share"] = t.share.round(3)
    t.to_csv(o.out, index=False)
    print(f"wrote {o.out}: {len(t)} rows")


if __name__ == "__main__":
    main()
