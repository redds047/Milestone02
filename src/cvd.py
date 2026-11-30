"""Colour-vision-deficiency (CVD) simulation.

Uses the full-severity matrices from Machado, Oliveira & Fernandes (2009),
"A Physiologically-based Model for Simulation of Color Vision Deficiency",
IEEE TVCG 15(6). The matrices work on *linear* RGB, so every image is
converted sRGB -> linear -> matrix -> sRGB.
"""
import numpy as np

MACHADO = {
    "protanopia": np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281, 0.099216],
        [-0.003882, -0.048116, 1.051998],
    ]),
    "deuteranopia": np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881],
    ]),
    "tritanopia": np.array([
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809, 0.147602],
        [0.004733, 0.691367, 0.303900],
    ]),
}
CVD_TYPES = list(MACHADO)


def srgb_to_linear(c):
    """c: float array in [0, 1]."""
    c = np.asarray(c, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.clip(np.asarray(c, dtype=float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb, cvd_type):
    """Simulate a CVD type.

    rgb: uint8 array (..., 3) or float array in [0, 1].
    Returns an array of the same dtype/range as the input.
    """
    rgb = np.asarray(rgb)
    is_uint8 = rgb.dtype == np.uint8
    x = rgb.astype(float) / 255.0 if is_uint8 else rgb.astype(float)
    lin = srgb_to_linear(x)
    out = linear_to_srgb(lin @ MACHADO[cvd_type].T)
    if is_uint8:
        return np.round(out * 255).astype(np.uint8)
    return out
