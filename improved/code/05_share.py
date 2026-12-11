"""Figure 2: the weighted share of workers who use generative AI for their job, by country, January-February 2026
(NBER text lines 436 to 438 and 469 to 474; the US bar is the main output of the census row, 43.0).

Usage: python3 code/05_share.py out/survey_weighted.csv out/figure2.csv [--weight w_final|w_rake|none]
"""
import argparse
import numpy as np
import pandas as pd


def main():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("dst")
    a.add_argument("--weight", default="w_final")
    o = a.parse_args()
    d = pd.read_csv(o.src)
    d = d[d.wave == 2026]
    w = pd.Series(1.0, index=d.index) if o.weight == "none" else d[o.weight]
    rows = []
    for c, g in d.groupby("country"):
        ww = w.loc[g.index]
        rows.append(dict(country=c, share_use_work=round(100 * np.average(g.use_work, weights=ww), 1), n=len(g)))
    t = pd.DataFrame(rows).sort_values("share_use_work", ascending=False)
    t.to_csv(o.dst, index=False)
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
