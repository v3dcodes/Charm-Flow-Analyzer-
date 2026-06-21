"""Charm Flow Analyzer - CLI.

Builds an options chain, computes dealer charm flow across the strike space,
prints the hottest zones, and saves a strike x days-to-expiry heatmap.

Run:  python src/analyze.py --spot 5500 --out charm.png
"""
import argparse
import numpy as np
import pandas as pd

from . import marketdata
from . import charm

pd.set_option("display.width", 100)
pd.set_option("display.float_format", lambda v: f"{v:,.0f}")


def main():
    ap = argparse.ArgumentParser(description="Charm flow analyzer")
    ap.add_argument("--spot", type=float, default=5500.0)
    ap.add_argument("--dte", type=int, default=None, help="expiry to focus on (days)")
    ap.add_argument("--out", default="charm.png", help="heatmap output path")
    ap.add_argument("--csv", default=None, help="optional CSV of the surface")
    args = ap.parse_args()

    df = marketdata.get_chain(spot=args.spot)
    flow, dte = charm.charm_flow_by_strike(df, args.dte)
    surface = charm.charm_surface(df)

    print(f"\nCharm flow — spot {args.spot:.0f}, expiry +{dte}d\n")
    print("Hottest decay-pressure strikes:")
    print(charm.hot_zones(flow).to_string(index=False))

    total = flow.charm_flow.sum()
    bias = "upward" if total > 0 else "downward"
    print(f"\nNet charm flow: {total:,.0f}  ->  decay implies {bias} hedging drift\n")

    if args.csv:
        surface.to_csv(args.csv)
        print(f"surface written to {args.csv}")

    try:
        _heatmap(surface, args.spot, args.out)
        print(f"heatmap written to {args.out}")
    except Exception as e:  # matplotlib optional at runtime
        print(f"(skipped heatmap: {e})")


def _heatmap(surface, spot, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    z = surface.values
    vmax = np.abs(z).max() or 1.0
    fig, ax = plt.subplots(figsize=(8, 7), facecolor="#0a0e1a")
    ax.set_facecolor("#0a0e1a")
    im = ax.imshow(z, aspect="auto", cmap="RdYlGn", vmin=-vmax, vmax=vmax,
                   extent=[0, len(surface.columns), surface.index.min(), surface.index.max()],
                   origin="lower")
    ax.axhline(spot, color="#ccd6f6", lw=1, ls="--")
    ax.set_xticks(np.arange(len(surface.columns)) + 0.5)
    ax.set_xticklabels([f"+{c}d" for c in surface.columns], color="#8892b0")
    ax.set_ylabel("strike", color="#8892b0")
    ax.set_title("Dealer charm flow  (green = upward drift, red = downward)",
                 color="#ccd6f6")
    ax.tick_params(colors="#8892b0")
    cb = fig.colorbar(im, ax=ax); cb.ax.tick_params(colors="#8892b0")
    fig.tight_layout()
    fig.savefig(out, dpi=130, facecolor=fig.get_facecolor())


if __name__ == "__main__":
    main()
