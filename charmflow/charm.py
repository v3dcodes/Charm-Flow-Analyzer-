"""Charm flow.

Charm = d(Delta)/d(time): how an option's delta drifts purely from the passage
of time. Dealer *charm flow* = charm weighted by open interest, i.e. the delta
that dealers must re-hedge each day just from decay. Concentrations of charm
flow create steady directional pressure into the close / expiry.
"""
import numpy as np
import pandas as pd

CONTRACT = 100


def charm_flow_by_strike(df, dte=None):
    """Net charm flow per strike (sum of charm*OI*100 over calls+puts).

    If `dte` is given, restrict to that expiry; otherwise use the nearest one.
    """
    if dte is None:
        dte = int(df.dte.min())
    sub = df[df.dte == dte].copy()
    sub["flow"] = sub.charm * sub.oi * CONTRACT
    out = (sub.groupby("strike")
              .agg(charm_flow=("flow", "sum"),
                   call_oi=("oi", lambda s: s[sub.loc[s.index, "type"] == "C"].sum()),
                   put_oi=("oi", lambda s: s[sub.loc[s.index, "type"] == "P"].sum()))
              .reset_index().sort_values("strike"))
    return out, dte


def charm_surface(df):
    """2D table of net charm flow: rows = strike, cols = dte."""
    df = df.copy()
    df["flow"] = df.charm * df.oi * CONTRACT
    grid = df.pivot_table(index="strike", columns="dte", values="flow",
                          aggfunc="sum", fill_value=0.0)
    return grid.sort_index()


def hot_zones(flow_table, n=5):
    """Strikes with the largest |charm flow| — where decay pressure concentrates."""
    t = flow_table.copy()
    t["abs"] = t.charm_flow.abs()
    return t.sort_values("abs", ascending=False).head(n).drop(columns="abs")
