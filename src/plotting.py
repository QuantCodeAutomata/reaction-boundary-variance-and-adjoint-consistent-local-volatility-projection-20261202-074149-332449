"""Static surface and contour plots for the projected local-volatility surfaces.

Uses matplotlib exclusively (static .png output), as required for the
reaction-boundary volatility surfaces of Section 9 of the paper.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (enables projection="3d")


def plot_surface_and_contour(
    m_grid: np.ndarray,
    T_grid: np.ndarray,
    sigma: np.ndarray,
    title: str,
    out_path: Path,
) -> None:
    """Save a side-by-side 3D surface and contour plot of sigma_loc(m, T).

    ``sigma`` must have shape (len(T_grid), len(m_grid)), matching the
    ``np.meshgrid(m_grid, T_grid)`` convention used throughout ``exp/``.
    """
    M, TT = np.meshgrid(m_grid, T_grid)
    fig = plt.figure(figsize=(12, 5))

    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    ax1.plot_surface(M, TT, sigma, cmap="viridis", edgecolor="none")
    ax1.set_xlabel("log-moneyness m")
    ax1.set_ylabel("maturity T (years)")
    ax1.set_zlabel(r"$\sigma_{loc}(m,T)$")
    ax1.set_title(f"{title} — surface")

    ax2 = fig.add_subplot(1, 2, 2)
    contour = ax2.contourf(M, TT, sigma, levels=20, cmap="viridis")
    ax2.set_xlabel("log-moneyness m")
    ax2.set_ylabel("maturity T (years)")
    ax2.set_title(f"{title} — contour")
    fig.colorbar(contour, ax=ax2, label=r"$\sigma_{loc}(m,T)$")

    fig.suptitle(title)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_response_function(
    z_grid: np.ndarray,
    F_numeric: dict[float, np.ndarray],
    F_low_values: dict[float, float],
    F_high_values: dict[float, np.ndarray],
    out_path: Path,
) -> None:
    """Log-log plot of F_gamma(z) with the two asymptotic limits overlaid, exp_1."""
    fig, ax = plt.subplots(figsize=(7, 6))
    colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(F_numeric)))
    for color, (gamma, F_num) in zip(colors, F_numeric.items()):
        ax.loglog(z_grid, F_num, "o-", color=color, label=f"$F_\\gamma(z)$, $\\gamma$={gamma}")
        ax.axhline(F_low_values[gamma], color=color, linestyle=":", alpha=0.6)
        ax.loglog(z_grid, F_high_values[gamma], color=color, linestyle="--", alpha=0.6)
    ax.set_xlabel("z = " + r"$\nu\Delta$")
    ax.set_ylabel(r"$F_\gamma(z)$")
    ax.set_title("Dimensionless response function and its asymptotic limits (Eq. 21-22)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
