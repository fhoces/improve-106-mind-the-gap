"""Quality filters of Appendix A.1 (NBER text lines 1637 to 1640) and the cell labels used by the raking.

Drops: under 120 seconds; screener answer other than "I will provide my best answers" (code 1); captcha failed;
responses the panel provider flagged as suspicious (no stated rule: taken as the flag column bilendi_flag).
Adds: age5 from age; for US rows, educ6 and educ2 from the Table A.2 category (column educ_cat).

Usage: python3 code/02_quality.py survey_raw.csv out/survey_clean.csv [--expect-table-a1]
"""
import sys
import pandas as pd
from common import age5, US_EDUC6, EDUC2_OF_EDUC6

# Table A.1 (text lines 1642 to 1673): observations after the quality filters
TABLE_A1 = {("United States", 2025): 4720, ("Germany", 2025): 4885, ("United Kingdom", 2025): 4929,
            ("France", 2025): 4907, ("Italy", 2025): 5203, ("Netherlands", 2025): 4954, ("Sweden", 2025): 4901,
            ("United States", 2026): 3001, ("Germany", 2026): 3077, ("United Kingdom", 2026): 2922,
            ("France", 2026): 3082, ("Italy", 2026): 3061, ("Netherlands", 2026): 2703, ("Sweden", 2026): 3070}


def main(src, dst, expect):
    d = pd.read_csv(src, comment="#")
    n0 = d.groupby(["country", "wave"]).size()
    keep = (d.seconds >= 120) & (d.best_answers == 1) & (d.captcha_ok == 1) & (d.bilendi_flag == 0)
    d = d[keep].copy()
    d["age5"] = age5(d.age)
    us = d.country == "United States"
    d.loc[us, "educ6"] = d.loc[us, "educ_cat"].map(US_EDUC6)
    d.loc[us, "educ2"] = d.loc[us, "educ6"].map(EDUC2_OF_EDUC6)
    if d.loc[us, "educ6"].isna().any():
        raise ValueError("US education category not in Table A.2")
    d["use4"] = d.use_work.astype(int).astype(str) + "w" + d.use_home.astype(int).astype(str) + "h"
    n1 = d.groupby(["country", "wave"]).size()
    print(pd.DataFrame({"before": n0, "after": n1}).to_string())
    if expect:
        bad = [(k, v, int(n1.get(k, 0))) for k, v in TABLE_A1.items() if int(n1.get(k, 0)) != v]
        print("Table A.1 counts:", "all equal" if not bad else f"differ: {bad}")
        print("total 2026:", int(n1.xs(2026, level="wave").sum()), "(Table A.1: 20,916)")
    d.to_csv(dst, index=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--expect-table-a1" in sys.argv)
