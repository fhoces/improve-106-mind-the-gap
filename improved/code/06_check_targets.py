"""Compare the CPS targets computed by 01_cps_targets.py with the CPS markers read off Figure A.1 (a) by
00_read_figA1_ticks.py. Rule (plan, improve/plans/106.md): each of the 20 cells within 1.5 percentage points.
A second target file (another universe) can be given as a diagnostic.

Usage: python3 code/06_check_targets.py [--targets out/targets_us_cps2025.csv]
       [--alt out/targets_us_cps2025_employed.csv] [--ticks out/figA1_us_ticks.csv] [--out out/checks.txt]
"""
import argparse
import pandas as pd

TOL = 1.5


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--targets", default="out/targets_us_cps2025.csv")
    a.add_argument("--alt", default="out/targets_us_cps2025_employed.csv")
    a.add_argument("--ticks", default="out/figA1_us_ticks.csv")
    a.add_argument("--out", default="out/checks.txt")
    o = a.parse_args()
    t = pd.read_csv(o.targets)
    f = pd.read_csv(o.ticks)
    m = f.merge(t, on=["margin", "cell"], how="left")
    if o.alt:
        alt = pd.read_csv(o.alt).rename(columns={"share": "share_alt"})
        m = m.merge(alt, on=["margin", "cell"], how="left")
    m["diff"] = m.share - m.fig_share
    m["verdict"] = (m["diff"].abs() <= TOL).map({True: "within", False: "OUTSIDE"})
    lines = [
        "Checks of row 106 (Mind the Gap), walk of 2026-12-10",
        "",
        "Check 1. US raking targets: CPS April 2025 basic monthly public file, employed at work (PEMLR 1), age 18 to 67,",
        "final weight PWSSWGT (out/targets_us_cps2025.csv), against the CPS markers of Figure A.1 panel (a), PDF page 50,",
        "read off the raster image by pixel (out/figA1_us_ticks.csv; scale calibrated on the six gridlines, one",
        f"percentage point is about 5.7 pixels). Rule: each cell within {TOL} percentage points.",
        "",
        f"{'margin':8} {'cell':20} {'ours':>7} {'figure':>7} {'diff':>6}  verdict   (all employed, diagnostic)",
    ]
    for r in m.itertuples():
        lines.append(f"{r.margin:8} {r.cell:20} {r.share:7.2f} {r.fig_share:7.2f} {r.diff:6.2f}  {r.verdict:8}  "
                     f"({r.share_alt:.2f})")
    n_in = (m.verdict == "within").sum()
    lines += ["",
              f"Result: {n_in} of {len(m)} cells within {TOL} points; largest absolute difference "
              f"{m['diff'].abs().max():.2f} points; mean absolute difference {m['diff'].abs().mean():.2f}.",
              f"Diagnostic: with all employed (at work and absent) the mean absolute difference is "
              f"{(m.share_alt - m.fig_share).abs().mean():.2f}.",
              "",
              "Check 2. Survey layout against Table A.1 (NBER text lines 1642 to 1673): not run, the survey data are",
              "unpublished. The code checks the US 2026 count (3,001) and the total (20,916) when given the data",
              "(code/02_quality.py --expect-table-a1).",
              "",
              "Main output (Figure 2, US bar 43.0): not checked, no data. Match rule if the data arrive: rounds to 43,",
              "or within 4 percent in levels (41.3 to 44.7); the rounding rule decides."]
    open(o.out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
