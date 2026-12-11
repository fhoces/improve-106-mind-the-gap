"""Execution test on MADE-UP files only. Writes test/RESULT.txt with "passed" or "failed" per check and nothing else.
No number computed from the made-up files is printed, logged or kept: outputs go to a temporary folder that is
deleted at the end, and the scripts' own output is captured and discarded.

Planted: a population with known use rates by education and age; a sample skewed toward young and highly educated
respondents; in the question order of Group 1, a share of users who report no use (the awareness effect); a few
responses that fail the quality filters.

Usage (from the working folder): python3 test/run_test.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), "code")
sys.path.insert(0, CODE)
from common import cell_column, AGE_LABELS  # noqa: E402

rng = np.random.default_rng(20261210)
EDUC = ["Did not complete 12th grade", "High school graduate or the equivalent", "Some college but no degree",
        "Associate's degree", "Bachelor's degree", "Graduate degree"]


def population(n):
    p = pd.DataFrame({
        "sex": rng.choice(["men", "women"], n),
        "age": rng.integers(18, 68, n),
        "educ_cat": rng.choice(EDUC, n, p=[.07, .26, .15, .11, .26, .15]),
        "inc3": rng.choice(["0-50,000", "50,000-100,000", "100,000+"], n, p=[.2, .3, .5]),
        "region4": rng.choice(["Northeast", "Midwest", "South", "West"], n, p=[.17, .21, .38, .24]),
        "race4": rng.choice(["Non-hispanic White", "Non-hispanic Black", "Hispanic", "Other"], n, p=[.57, .12, .21, .10]),
        "partner": rng.choice(["partner", "no partner"], n, p=[.6, .4]),
        "children": rng.choice(["children", "no children"], n, p=[.32, .68]),
    })
    hi = p.educ_cat.isin(EDUC[3:]).to_numpy()
    young = (p.age < 38).to_numpy()
    pw = 0.2 + 0.3 * hi + 0.1 * young
    p["use_work"] = (rng.random(n) < pw).astype(int)
    p["use_home"] = (rng.random(n) < 0.3 + 0.3 * p.use_work).astype(int)
    return p


def sample(p, n, wave):
    hi = p.educ_cat.isin(EDUC[3:]).to_numpy()
    young = (p.age < 38).to_numpy()
    pr = (1 + 1.5 * hi) * (1 + 1.0 * young)
    s = p.sample(n, weights=pr, random_state=int(rng.integers(1e9))).reset_index(drop=True).copy()
    s["wave"] = wave
    s["group"] = rng.choice([1, 2], n) if wave == 2026 else 1
    hide = (s.group == 1) & (s.use_work + s.use_home > 0) & (rng.random(n) < 0.3)
    s.loc[hide, ["use_work", "use_home"]] = 0
    s["seconds"] = rng.integers(200, 1500, n)
    s["best_answers"] = 1
    s["captcha_ok"] = 1
    s["bilendi_flag"] = 0
    return s


def main():
    results = []
    tmp = tempfile.mkdtemp()
    try:
        pop = population(200000)
        truth = pop.use_work.mean()
        s = pd.concat([sample(pop, 3000, 2026), sample(pop, 4700, 2025)], ignore_index=True)
        s["country"] = "United States"
        bad = rng.choice(len(s), 40, replace=False)
        s.loc[bad[:10], "seconds"] = 90
        s.loc[bad[10:20], "best_answers"] = 3
        s.loc[bad[20:30], "captcha_ok"] = 0
        s.loc[bad[30:], "bilendi_flag"] = 1
        s["id"] = range(len(s))
        raw = os.path.join(tmp, "survey_raw.csv")
        with open(raw, "w") as f:
            f.write("# MADE UP, FOR EXECUTION ONLY\n")
            s.to_csv(f, index=False)
        # made-up targets from the made-up population, in the layout of 01_cps_targets.py
        from common import age5, US_EDUC6
        q = pop.copy()
        q["age5"] = age5(q.age)
        q["educ6"] = q.educ_cat.map(US_EDUC6)
        rows = []
        for m in ["age5", "educ6", "inc3", "region4", "race4", "partner", "children"]:
            t = q.groupby(["sex", m]).size()
            t = 100 * t / t.sum()
            for (sx, c), v in t.items():
                rows.append(("sex x " + m, f"{sx} x {c}", v))
        tg = os.path.join(tmp, "targets.csv")
        with open(tg, "w") as f:
            f.write("# MADE UP, FOR EXECUTION ONLY\n")
            pd.DataFrame(rows, columns=["margin", "cell", "share"]).to_csv(f, index=False)

        def run(*args):
            r = subprocess.run([sys.executable, *args], cwd=tmp, capture_output=True, text=True)
            return r.returncode == 0
        ok = all([
            run(os.path.join(CODE, "02_quality.py"), raw, "clean.csv"),
            run(os.path.join(CODE, "03_rake.py"), "clean.csv", "raked.csv", "--us-targets", tg),
            run(os.path.join(CODE, "04_awareness.py"), "raked.csv", "weighted.csv"),
            run(os.path.join(CODE, "05_share.py"), "weighted.csv", "fig2.csv"),
            run(os.path.join(CODE, "03_rake.py"), "clean.csv", "raked_nr.csv", "--us-targets", tg, "--no-race",
                "--no-household"),
            run(os.path.join(CODE, "04_awareness.py"), "raked.csv", "weighted_pm.csv", "--plain-margins", "--educ6"),
        ])
        results.append(("1. every script and switch finishes", ok))
        d = pd.read_csv(os.path.join(tmp, "weighted.csv"))
        results.append(("2. the quality filters drop exactly the planted failing responses",
                        len(d) == len(s) - 40 and not d.id.isin(bad).any()))
        T = pd.read_csv(tg, comment="#").set_index(["margin", "cell"]).share
        gaps = []
        for wave, g in d.groupby("wave"):
            for m in T.index.get_level_values(0).unique():
                sh = 100 * g.w_rake.groupby(cell_column(g, m)).sum() / g.w_rake.sum()
                gaps.append((sh - T[m].reindex(sh.index)).abs().max())
        results.append(("3. raked weights meet every target margin in both waves (to 0.001 points)", max(gaps) < 1e-3))
        g26 = d[d.wave == 2026]
        g2 = g26[g26.group == 2]
        results.append(("4. Group 2 weights unchanged by the awareness adjustment",
                        np.allclose(g2.w_final, g2.w_rake)))
        g1 = g26[g26.group == 1]
        before = abs(np.average(g1.use_work, weights=g1.w_rake) - np.average(g2.use_work, weights=g2.w_rake))
        after = abs(np.average(g1.use_work, weights=g1.w_final) - np.average(g2.use_work, weights=g2.w_rake))
        results.append(("5. the planted Group 1 shortfall in use at work shrinks after the adjustment",
                        after < before / 5))
        est = np.average(g26.use_work, weights=g26.w_final)
        # Check 6 compares within Group 2, where only the planted sample skew acts. (A first version compared the
        # whole 2026 wave and failed: there the skew pushes the unweighted share up and the planted Group 1
        # shortfall pushes it down, so the unweighted share can land near the truth by offset.)
        e2r = np.average(g2.use_work, weights=g2.w_rake)
        results.append(("6. in Group 2, the raked share is closer to the planted population share than the unweighted one",
                        abs(e2r - truth) < abs(g2.use_work.mean() - truth)))
        results.append(("7. the final weighted share lies within 3 points of the planted population share",
                        abs(est - truth) < 0.03))
        g25 = d[d.wave == 2025]
        e25r = np.average(g25.use_work, weights=g25.w_rake)
        e25f = np.average(g25.use_work, weights=g25.w_final)
        results.append(("8. the 2025 wave, all in the Group 1 order, moves toward the planted share after the adjustment",
                        abs(e25f - truth) < abs(e25r - truth)))
        f2 = pd.read_csv(os.path.join(tmp, "fig2.csv"))
        results.append(("9. the Figure 2 table has one row per country with the 2026 count",
                        len(f2) == 1 and int(f2.n.iloc[0]) == len(g26)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    with open(os.path.join(HERE, "RESULT.txt"), "w") as f:
        f.write("Execution test on made-up files (MADE UP, FOR EXECUTION ONLY), run "
                + pd.Timestamp.now().strftime("%Y-%m-%d") + ". No number from them is kept.\n\n")
        for name, ok in results:
            f.write(f"{name}: {'passed' if ok else 'failed'}\n")
        f.write("\nNote: check 6 was narrowed to Group 2 after a first run in which the whole-wave version failed\n"
                "because two planted biases offset in the unweighted share; see the comment in test/run_test.py.\n")
        f.write(f"\nOverall: {'passed' if all(ok for _, ok in results) else 'failed'}\n")
    print(open(os.path.join(HERE, "RESULT.txt")).read())


if __name__ == "__main__":
    main()
