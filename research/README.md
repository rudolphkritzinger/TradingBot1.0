# research/

Exploratory Python work: checking whether a price pattern exists at all
before it becomes a strategy (roadmap step 4).

- `notebooks/` for Jupyter notebooks.
- Keep helper code that several scripts share in `research/lib/` once there is any.

Setup on Windows (one time), from this folder in a terminal:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

`vpin/`: how one-sided Bitcoin trading is (VPIN), from free Binance candles. `vpin_lib.py` downloads and calculates,
`feasibility.py` checks data, clocks and costs, `signal_count.py` counts signals without any profit or loss.
