"""Streamlit research dashboard."""

import streamlit as st

from future_flow.core.engine import FutureFlowEngine
from future_flow.data.synthetic import generate_snapshots
from future_flow.services.backtest import run_backtest

st.set_page_config(page_title="Future Flow Engine", page_icon="◈", layout="wide")
st.title("Future Flow Engine")
st.caption("Forward-looking pressure from positioning, forced flows and liquidity")

steps = st.sidebar.slider("Synthetic observations", 50, 1000, 300, 50)
seed = st.sidebar.number_input("Scenario seed", min_value=0, value=7)
snapshots = generate_snapshots(steps=steps, seed=int(seed))
engine = FutureFlowEngine()
forecast = engine.forecast(snapshots[-1], now=snapshots[-1].timestamp)
result = run_backtest(snapshots, engine)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Decision", forecast.decision)
c2.metric("Pressure", f"{forecast.pressure:+.3f}")
c3.metric("Data quality", f"{forecast.features.data_quality:.1%}")
c4.metric("Uncertainty", f"{forecast.uncertainty:.1%}")

st.progress(forecast.probability_up, text=f"Bullish probability {forecast.probability_up:.1%}")
st.progress(forecast.probability_down, text=f"Bearish probability {forecast.probability_down:.1%}")
st.info(forecast.reason)

left, right = st.columns(2)
with left:
    st.subheader("Price scenario")
    st.line_chart({"BTCUSDT": [item.mid_price for item in snapshots]})
with right:
    st.subheader("Baseline backtest")
    st.json(result.__dict__)

st.warning("Synthetic research mode. Live execution is disabled.")
