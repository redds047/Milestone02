"""Build every processed file from data/raw.

    python src/build_dataset.py

Steps
1. Render each SVG flag to a 300x200 PNG on a white background.
2. Simulate protanopia, deuteranopia and tritanopia for every flag.
3. Find each flag's main colours and measure how far apart they are
   (CIEDE2000) before and after simulation.
4. Clean the UCI table and add the ISO code used to join it to the images.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import colors as C  # noqa: E402
import cvd  # noqa: E402
import uci  # noqa: E402

RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
W, H = 300, 200


def render_all():
    out_dir = PROC / "flags_png"
    out_dir.mkdir(parents=True, exist_ok=True)
    for svg in sorted((RAW / "flags_svg").glob("*.svg")):
        png = out_dir / (svg.stem + ".png")
        if not png.exists():
            subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H),
                            "-b", "white", "-o", str(png), str(svg)],
                           check=True)
    return sorted(out_dir.glob("*.png"))


def load_rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def simulate_all(pngs):
    for t in cvd.CVD_TYPES:
        d = PROC / "simulated" / t
        d.mkdir(parents=True, exist_ok=True)
        for p in pngs:
            out = d / p.name
            if not out.exists():
                Image.fromarray(cvd.simulate(load_rgb(p), t)).save(out)


def image_features(pngs):
    rows, color_rows = [], []
    for p in pngs:
        code = p.stem.upper()
        img = load_rgb(p)
        mains = C.main_colors(img)
        rgbs = [m[0] for m in mains]
        row = {"iso": code, "n_main_colors": len(mains),
               "main_color_coverage": sum(m[1] for m in mains)}
        lab = C.to_lab(img.reshape(-1, 3)[::7])  # every 7th pixel is plenty
        row.update(mean_L=lab[:, 0].mean(), mean_a=lab[:, 1].mean(),
                   mean_b=lab[:, 2].mean(), chroma=np.hypot(lab[:, 1], lab[:, 2]).mean())

        orig = C.pair_distances(rgbs) if len(rgbs) > 1 else {}
        row["min_dE_normal"] = min(orig.values()) if orig else np.nan
        for t in cvd.CVD_TYPES:
            sim = [tuple(cvd.simulate(np.array([c], dtype=np.uint8), t)[0]) for c in rgbs]
            d = C.pair_distances(sim) if len(sim) > 1 else {}
            row[f"min_dE_{t}"] = min(d.values()) if d else np.nan
            row[f"n_confused_{t}"] = sum(
                1 for k in d if d[k] < C.CONFUSABLE_DE and orig[k] >= C.CONFUSABLE_DE)
        rows.append(row)

        for rank, (rgb, frac) in enumerate(mains, 1):
            cr = {"iso": code, "rank": rank, "hex": C.hex_color(rgb),
                  "r": rgb[0], "g": rgb[1], "b": rgb[2], "fraction": round(frac, 4)}
            for t in cvd.CVD_TYPES:
                cr[f"hex_{t}"] = C.hex_color(cvd.simulate(np.array([rgb], dtype=np.uint8), t)[0])
            color_rows.append(cr)

    feats = pd.DataFrame(rows)
    main = pd.DataFrame(color_rows)
    return feats, main


def main():
    PROC.mkdir(parents=True, exist_ok=True)
    pngs = render_all()
    print(f"rendered {len(pngs)} flags")
    simulate_all(pngs)
    print("simulated 3 CVD types")

    feats, main_cols = image_features(pngs)
    names = json.load(open(RAW / "countries.json"))
    feats.insert(1, "country", feats["iso"].map(names))
    feats.to_csv(PROC / "flag_image_features.csv", index=False)
    main_cols.to_csv(PROC / "flag_main_colors.csv", index=False)

    raw = uci.load(RAW / "uci" / "flag.data")
    iso_names = {v.lower(): k for k, v in names.items()}
    # The UCI file lists Argentina twice ("Argentina" and "Argentine").
    # Only "Argentine" records the gold Sun of May, so keep that row.
    raw = raw[raw["name"] != "Argentina"].reset_index(drop=True)
    clean = uci.decode(raw)
    clean.insert(1, "iso", clean["name"].map(lambda n: uci.iso_code(n, iso_names)))
    clean.to_csv(PROC / "uci_flags_clean.csv", index=False)
    print(f"UCI rows: {len(clean)}, matched to an image: {clean.iso.isin(feats.iso).sum()}")


if __name__ == "__main__":
    main()
