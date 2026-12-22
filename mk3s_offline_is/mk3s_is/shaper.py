"""Input Shaping impulse definitions and multi-axis delay alignment.

Shaper formulas referenced from Klipper klippy/extras/shaper_defs.py (GPL v3).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

import numpy as np

from .config import ShaperConfig


@dataclass(frozen=True)
class ShaperKernel:
    name: str
    freq_hz: float
    zeta: float
    amps: Tuple[float, ...]   # normalized so sum(amps) == 1.0
    times: Tuple[float, ...]  # seconds, non-negative, sorted

    @property
    def duration_s(self) -> float:
        return self.times[-1] if self.times else 0.0

    @property
    def centroid_s(self) -> float:
        return sum(a * t for a, t in zip(self.amps, self.times))


def _normalize(amps: List[float], times: List[float], name: str, freq_hz: float, zeta: float) -> ShaperKernel:
    s = sum(amps)
    return ShaperKernel(
        name=name,
        freq_hz=freq_hz,
        zeta=zeta,
        amps=tuple(a / s for a in amps),
        times=tuple(times),
    )


def get_zv_shaper(freq_hz: float, zeta: float) -> ShaperKernel:
    """ZV two-impulse shaper (Spec §4 & Klipper shaper_defs.py:L22-L28, GPL v3)."""
    df = math.sqrt(1.0 - zeta * zeta)
    k = math.exp(-zeta * math.pi / df)
    t_d = 1.0 / (freq_hz * df)
    return _normalize([1.0, k], [0.0, 0.5 * t_d], "zv", freq_hz, zeta)


def get_mzv_shaper(freq_hz: float, zeta: float) -> ShaperKernel:
    """MZV three-impulse shaper (Klipper shaper_defs.py:L38-L83, t=0.75, n=3, GPL v3)."""
    df = math.sqrt(1.0 - zeta * zeta)
    t_d = 1.0 / (freq_hz * df)
    k = math.exp(-0.75 * zeta * math.pi / df)
    a1 = 1.0 - 1.0 / math.sqrt(2.0)
    a2 = (math.sqrt(2.0) - 1.0) * k
    a3 = a1 * k * k
    return _normalize([a1, a2, a3], [0.0, 0.375 * t_d, 0.75 * t_d], "mzv", freq_hz, zeta)


def get_ei_shaper(freq_hz: float, zeta: float, v_tol: float = 0.05) -> ShaperKernel:
    """EI three-impulse shaper (Klipper shaper_defs.py:L85-L103, GPL v3)."""
    df = math.sqrt(1.0 - zeta * zeta)
    t_d = 1.0 / (freq_hz * df)
    dr = zeta
    a1 = (0.24968 + 0.24961 * v_tol) + (
        (0.80008 + 1.23328 * v_tol) + (0.49599 + 3.17316 * v_tol) * dr
    ) * dr
    a3 = (0.25149 + 0.21474 * v_tol) + (
        (-0.83249 + 1.41498 * v_tol) + (0.85181 - 4.90094 * v_tol) * dr
    ) * dr
    a2 = 1.0 - a1 - a3
    t2 = 0.4999 + (
        ((0.46159 + 8.57843 * v_tol) * v_tol)
        + (((4.26169 - 108.644 * v_tol) * v_tol) + ((1.75601 + 336.989 * v_tol) * v_tol) * dr) * dr
    ) * dr
    return _normalize([a1, a2, a3], [0.0, t2 * t_d, t_d], "ei", freq_hz, zeta)


def get_shaper(name: str, freq_hz: float, zeta: float) -> ShaperKernel:
    """Build a normalized ShaperKernel by name ('none', 'zv', 'mzv', 'ei')."""
    key = name.lower()
    if key == "none":
        return ShaperKernel(name="none", freq_hz=0.0, zeta=0.0, amps=(1.0,), times=(0.0,))
    if freq_hz <= 0.0:
        raise ValueError(f"shaper freq_hz must be > 0, got {freq_hz}")
    if not (0.0 <= zeta < 1.0):
        raise ValueError(f"shaper zeta must be in [0, 1), got {zeta}")
    if key == "zv":
        return get_zv_shaper(freq_hz, zeta)
    if key == "mzv":
        return get_mzv_shaper(freq_hz, zeta)
    if key == "ei":
        return get_ei_shaper(freq_hz, zeta)
    raise ValueError(f"Unknown shaper name: {name!r}")


def shift_kernel(kernel: ShaperKernel, extra_delay_s: float) -> ShaperKernel:
    """Shift all impulse times forward by extra_delay_s (must be >= 0)."""
    if extra_delay_s < -1e-12:
        raise ValueError(f"extra_delay_s must be >= 0, got {extra_delay_s}")
    delay = max(0.0, extra_delay_s)
    return ShaperKernel(
        name=kernel.name,
        freq_hz=kernel.freq_hz,
        zeta=kernel.zeta,
        amps=kernel.amps,
        times=tuple(t + delay for t in kernel.times),
    )


@dataclass(frozen=True)
class AlignedShapers:
    """Per-axis shaped kernels aligned to common reference centroid t_ref."""

    kernels: Tuple[ShaperKernel, ShaperKernel, ShaperKernel, ShaperKernel]  # X, Y, Z, E
    t_ref_s: float
    t_cx_s: float
    t_cy_s: float
    max_tail_s: float  # max(kernel.duration_s) across all 4 axes


def build_aligned_shapers(cfg: ShaperConfig) -> AlignedShapers:
    """Build X, Y, Z, E shaper kernels aligned to t_ref = max(t_cx, t_cy)."""
    kx = get_shaper(cfg.type_x, cfg.freq_x, cfg.zeta_x)
    ky = get_shaper(cfg.type_y, cfg.freq_y, cfg.zeta_y)
    t_cx = kx.centroid_s
    t_cy = ky.centroid_s
    t_ref = max(t_cx, t_cy)

    kx_al = shift_kernel(kx, t_ref - t_cx)
    ky_al = shift_kernel(ky, t_ref - t_cy)
    kz_al = ShaperKernel(name="none", freq_hz=0.0, zeta=0.0, amps=(1.0,), times=(t_ref,))

    if cfg.e_align_mode == "centroid":
        ke_al = ShaperKernel(name="none", freq_hz=0.0, zeta=0.0, amps=(1.0,), times=(t_ref,))
    elif cfg.e_align_mode == "none":
        ke_al = ShaperKernel(name="none", freq_hz=0.0, zeta=0.0, amps=(1.0,), times=(0.0,))
    elif cfg.e_align_mode == "same_shaper":
        # Use whichever XY kernel has the larger centroid delay (already aligned to t_ref)
        dom = kx_al if t_cx >= t_cy else ky_al
        ke_al = dom
    else:
        raise ValueError(f"Unknown e_align_mode: {cfg.e_align_mode}")

    kernels = (kx_al, ky_al, kz_al, ke_al)
    max_tail = max(k.duration_s for k in kernels)
    return AlignedShapers(
        kernels=kernels,
        t_ref_s=t_ref,
        t_cx_s=t_cx,
        t_cy_s=t_cy,
        max_tail_s=max_tail,
    )


def apply_shaper_1d_analytical(
    kernel: ShaperKernel,
    t_query: np.ndarray,
    eval_fn,
) -> np.ndarray:
    """Evaluate sum_i A_i * eval_fn(t_query - t_i)."""
    out = np.zeros_like(t_query, dtype=np.float64)
    for amp, delay in zip(kernel.amps, kernel.times):
        out += amp * eval_fn(t_query - delay)
    return out


def theoretical_residual_vibration(kernel: ShaperKernel, freq_hz: float, zeta: float) -> float:
    """Analytical percentage residual vibration V(f, zeta) as a fraction (0.0 = 100% cancelled)."""
    wn = 2.0 * math.pi * freq_hz
    wd = wn * math.sqrt(1.0 - zeta * zeta)
    t_end = kernel.times[-1]
    c = 0.0
    s = 0.0
    for amp, ti in zip(kernel.amps, kernel.times):
        decay = math.exp(-zeta * wn * (t_end - ti))
        c += amp * decay * math.cos(wd * ti)
        s += amp * decay * math.sin(wd * ti)
    return math.sqrt(c * c + s * s)
