"""Shared pieces: age bins, the US education map of Table A.2, and the raking routine (Deming and Stephan 1940)."""
import numpy as np
import pandas as pd

# Five age bins of Appendix A.2 (NBER text line 1686); the last bin ends at 63 in France, 67 elsewhere.
AGE_EDGES = [17, 27, 37, 47, 57, 67]
AGE_LABELS = ["18-27", "28-37", "38-47", "48-57", "58-67"]

# US education categories of Table A.2 (text lines 1735 to 1745): six categories used in the raking, and the
# two quota groups in parentheses (low or medium, high).
US_EDUC6 = {"Did not complete 12th grade": "1 no 12th grade", "High school graduate or the equivalent": "2 high school",
            "Some college but no degree": "3 some college", "Associate's degree": "4 associate",
            "Bachelor's degree": "5 bachelor", "Graduate degree": "6 graduate"}
EDUC2_OF_EDUC6 = {"1 no 12th grade": "low or medium", "2 high school": "low or medium",
                  "3 some college": "low or medium", "4 associate": "high", "5 bachelor": "high", "6 graduate": "high"}


def age5(age):
    return pd.cut(age, AGE_EDGES, labels=AGE_LABELS).astype(str)


def cell_column(df, margin):
    """Margin 'sex x age5' -> labels 'men x 18-27'; margin 'age5' -> the column itself."""
    cols = [c.strip() for c in margin.split(" x ")]
    return df[cols].astype(str).agg(" x ".join, axis=1)


def rake(df, w0, margins, targets, tol=1e-8, max_iter=2000):
    """Iterative proportional fitting.

    df: respondents; w0: starting weights (Series); margins: list of margin names;
    targets: dict margin -> Series (cell -> share, any scale; normalised here).
    Returns (weights scaled to the starting total, iterations, max abs share gap in points, missing cells).
    """
    w = w0.astype(float).copy()
    total = w.sum()
    cells = {m: cell_column(df, m) for m in margins}
    tg = {}
    missing = []
    for m in margins:
        t = targets[m].astype(float)
        t = t / t.sum()
        present = set(cells[m].unique())
        miss = [c for c in t.index if c not in present and t[c] > 0]
        missing += [(m, c) for c in miss]
        t = t[[c for c in t.index if c in present]]
        tg[m] = t / t.sum()
        extra = present - set(t.index)
        if extra:
            raise ValueError(f"margin {m}: sample cells with no target: {sorted(extra)}")
    gap = np.inf
    for it in range(1, max_iter + 1):
        for m in margins:
            cur = w.groupby(cells[m]).sum() / w.sum()
            f = (tg[m] / cur).reindex(cells[m]).to_numpy()
            w = w * f
        gap = max(float((w.groupby(cells[m]).sum() / w.sum() - tg[m]).abs().max()) for m in margins)
        if gap < tol:
            break
    w = w * total / w.sum()
    return w, it, 100 * gap, missing
