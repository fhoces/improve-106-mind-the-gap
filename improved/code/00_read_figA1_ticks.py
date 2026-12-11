"""Read the CPS markers (black vertical ticks) of Figure A.1 panel (a), United States, off the raster image
embedded in the NBER PDF (page 50, first image, 1000 x 1333 pixels), for the check of the CPS targets.

The image is extracted from database/files/106/2.pdf with PyMuPDF (xref of the image at bbox 77.8, 100.6) and saved
as inputs/figA1_us_from_pdf_page50.png. The x scale is calibrated on the light gray vertical gridlines at
0, 20, ..., 100 percent. Rows are located on the y tick marks of the left axis.

Usage: python3 code/00_read_figA1_ticks.py [--png inputs/figA1_us_from_pdf_page50.png] [--out out/figA1_us_ticks.csv]
"""
import argparse
import numpy as np
import pandas as pd
import fitz

ROWS = [("age5", "18-27"), ("age5", "28-37"), ("age5", "38-47"), ("age5", "48-57"), ("age5", "58-67"),
        ("sex", "men"), ("sex", "women"), ("educ2", "low or medium"), ("educ2", "high"),
        ("inc3", "0-50,000"), ("inc3", "50,000-100,000"), ("inc3", "100,000+"),
        ("region4", "Northeast"), ("region4", "Midwest"), ("region4", "South"), ("region4", "West"),
        ("race4", "Non-hispanic White"), ("race4", "Non-hispanic Black"), ("race4", "Hispanic"), ("race4", "Other")]


def runs(mask_col):
    """Contiguous True runs in a 1-d boolean array: list of (start, end) inclusive."""
    out, s = [], None
    for i, v in enumerate(mask_col):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i - 1)); s = None
    if s is not None:
        out.append((s, len(mask_col) - 1))
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--png", default="inputs/figA1_us_from_pdf_page50.png")
    a.add_argument("--out", default="out/figA1_us_ticks.csv")
    o = a.parse_args()
    pix = fitz.Pixmap(o.png)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    H, W = img.shape[:2]
    black = img.max(axis=2) < 80
    gray = (img.min(axis=2) > 200) & (img.max(axis=2) < 250) & (np.ptp(img, axis=2) < 8)
    # left axis: the long black vertical line left of the plot
    colblack = black[:1040].sum(axis=0)
    axis_x = int(np.argmax(colblack[:400]))
    # y tick marks: short black horizontal stubs just left of the axis
    stub = black[:, axis_x - 12:axis_x - 2].sum(axis=1) >= 8
    ys = [int((s + e) / 2) for s, e in runs(stub)]
    assert len(ys) == 20, f"found {len(ys)} y ticks"
    # gridlines: columns that are light gray over most of the plot height
    g = gray[ys[0]:ys[-1]].sum(axis=0)
    gx = [int((s + e) / 2) for s, e in runs(g > 0.5 * (ys[-1] - ys[0])) if s > axis_x]
    assert len(gx) == 6, f"found gridlines {gx}"
    fit = np.polyfit(gx, [0, 20, 40, 60, 80, 100], 1)
    resid = np.polyval(fit, gx) - np.array([0, 20, 40, 60, 80, 100])
    rows = []
    for (margin, cell), y in zip(ROWS, ys):
        # A tick is a black vertical line about 3 px wide and 30 px tall, centred on the row; the blue and green
        # markers are drawn over it and break it into pieces, so count black pixels in the band, not one run.
        band = black[y - 25:y + 26]
        cands = []
        for x in range(axis_x + 8, W):
            nz = np.where(band[:, x])[0]
            if len(nz) >= 14 and nz[-1] - nz[0] >= 28:
                cands.append(x)
        groups, cur = [], []
        for x in cands:
            if cur and x != cur[-1] + 1:
                groups.append(cur); cur = []
            cur.append(x)
        if cur:
            groups.append(cur)
        groups = [gp for gp in groups if len(gp) <= 4]
        xs = [float(np.mean(gp)) for gp in groups]
        vals = [float(np.polyval(fit, x)) for x in xs]
        # two rows share their height with a panel label in black text: "Age" (right of 840 px) on row 38-47
        # and "Race / ethnicity" (right of 700 px) on row Non-hispanic Black; candidates inside the label dropped
        lim = {"38-47": 840, "Non-hispanic Black": 700}.get(cell, W)
        keep = [v for x, v in zip(xs, vals) if x < lim]
        rows.append(dict(margin=margin, cell=cell, y_px=y, n_ticks=len(keep),
                         fig_share=round(keep[0], 2) if len(keep) == 1 else None,
                         all_candidates=";".join(f"{v:.2f}" for v in vals)))
    t = pd.DataFrame(rows)
    t.to_csv(o.out, index=False)
    print(f"axis x {axis_x}; gridlines {gx}; scale fit residual max {abs(resid).max():.3f} points; "
          f"one point = {1 / fit[0]:.2f} px")
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
