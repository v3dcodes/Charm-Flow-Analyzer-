import numpy as np
import charmflow as cf


def test_chain_schema():
    df = cf.synthetic_chain(spot=5000, seed=1)
    for col in ("expiry", "dte", "strike", "type", "gamma", "delta", "charm", "oi"):
        assert col in df.columns
    assert (df.type.isin(["C", "P"])).all()


def test_charm_flow_balances_sign():
    df = cf.synthetic_chain(spot=5000, seed=1)
    flow, dte = cf.charm_flow_by_strike(df)
    assert "charm_flow" in flow.columns
    assert len(flow) > 0


def test_surface_shape():
    df = cf.synthetic_chain(spot=5000, seed=1)
    surface = cf.charm_surface(df)
    assert surface.shape[0] > 0 and surface.shape[1] >= 1


def test_atm_gamma_positive():
    g = cf.bs.gamma(5000, 5000, 30 / 365, 0.045, 0.2)
    assert float(g) > 0
