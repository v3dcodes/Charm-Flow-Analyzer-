# Charm Flow Analyzer

Maps intraday **charm** — the drift in an option's delta caused purely by the
passage of time — across the SPX strike space, and weights it by open interest
to estimate **dealer charm flow**: the delta dealers must re-hedge each day just
from decay. Where that flow concentrates, it creates steady directional pressure
into the close and into expiry.

![stack](https://img.shields.io/badge/stack-Python%20·%20NumPy%20·%20Black--Scholes%20·%20Pandas-64ffda)

![Charm Flow Analyzer heatmap](docs/charm.png)

## Stack

```
charmflow/          installable Python package
  bs.py             Black-Scholes Greeks incl. closed-form charm (NumPy)
  marketdata.py     options-chain layer (synthetic by default; data hook)
  charm.py          charm flow per strike, strike x DTE surface, hot zones
  cli.py            command-line entry point (Pandas + matplotlib)
tests/              pytest suite
pyproject.toml      packaging + `charm-flow` console script
```

## Install & run

```bash
pip install -e .
charm-flow --spot 5500 --out charm.png --csv surface.csv
```

Example output:

```
Hottest decay-pressure strikes:
 strike  charm_flow  call_oi  put_oi
  5,550    -133,590    10809   12522
  5,450     111,209    11669   10278
  ...
Net charm flow: -203,872  ->  decay implies downward hedging drift
```

plus a `strike × days-to-expiry` heatmap (green = upward drift, red = downward),
with spot marked as a dashed line.

## Use as a library

```python
import charmflow as cf
df = cf.get_chain(spot=5500)
flow, dte = cf.charm_flow_by_strike(df)
surface  = cf.charm_surface(df)      # DataFrame: strike x dte
print(cf.hot_zones(flow))
```

## Tests

```bash
pip install pytest
pytest -q
```

No API keys required — it builds a realistic synthetic chain. To analyze a real
chain, implement the hook in `charmflow/marketdata.py`.

## Notes

Educational tool, not trading advice.
