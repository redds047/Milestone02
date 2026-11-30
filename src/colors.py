"""Find a flag's main colours and measure how distinguishable they are."""
from itertools import combinations

import numpy as np
from skimage.color import rgb2lab, deltaE_ciede2000

MIN_FRACTION = 0.02   # a colour must cover >= 2% of the flag to count as "main"
MERGE_DE = 6.0        # colours closer than this (CIEDE2000) are the same colour
CONFUSABLE_DE = 10.0  # two colours closer than this are hard to tell apart


def to_lab(rgb_uint8):
    """(N, 3) uint8 -> (N, 3) CIELAB."""
    arr = np.asarray(rgb_uint8, dtype=float).reshape(-1, 1, 3) / 255.0
    return rgb2lab(arr).reshape(-1, 3)


def delta_e(c1, c2):
    """CIEDE2000 between two uint8 RGB colours."""
    l1, l2 = to_lab([c1]), to_lab([c2])
    return float(deltaE_ciede2000(l1, l2)[0])


def main_colors(img, min_fraction=MIN_FRACTION, merge_de=MERGE_DE):
    """Return [(rgb tuple, fraction), ...] sorted by fraction (largest first).

    1. Count every exact RGB value in the image.
    2. Walk from the most common colour down; a colour joins an existing
       group when it is within `merge_de` of it (this absorbs the
       anti-aliased edge pixels), otherwise it starts a new group.
    3. Keep groups that cover at least `min_fraction` of the pixels.
    """
    px = img.reshape(-1, 3)
    colors, counts = np.unique(px, axis=0, return_counts=True)
    order = np.argsort(-counts)
    colors, counts = colors[order], counts[order]
    # only the 300 most common exact colours are worth grouping
    colors, counts = colors[:300], counts[:300]
    labs = to_lab(colors)

    groups = []  # [lab, rgb, count]
    for lab, rgb, n in zip(labs, colors, counts):
        if groups:
            g_labs = np.array([g[0] for g in groups])
            d = deltaE_ciede2000(np.repeat(lab[None], len(groups), 0), g_labs)
            j = int(np.argmin(d))
            if d[j] < merge_de:
                groups[j][2] += n
                continue
        groups.append([lab, rgb, int(n)])

    total = px.shape[0]
    out = [(tuple(int(v) for v in g[1]), g[2] / total) for g in groups]
    out = [c for c in out if c[1] >= min_fraction]
    return sorted(out, key=lambda c: -c[1])


def pair_distances(rgbs):
    """CIEDE2000 for every pair of colours. Returns {(i, j): dE}."""
    labs = to_lab(rgbs)
    return {
        (i, j): float(deltaE_ciede2000(labs[i:i + 1], labs[j:j + 1])[0])
        for i, j in combinations(range(len(rgbs)), 2)
    }


def color_histogram(img, bins=4):
    """Coarse RGB histogram (bins**3 values, sums to 1)."""
    px = img.reshape(-1, 3) // (256 // bins)
    idx = px[:, 0] * bins * bins + px[:, 1] * bins + px[:, 2]
    h = np.bincount(idx, minlength=bins ** 3).astype(float)
    return h / h.sum()


def hex_color(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)
