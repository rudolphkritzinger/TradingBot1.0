# Strategy stress tester

A browser page with sliders for the US500 opening range breakout rules. Use it to push an
idea and see where it breaks. Live copy: https://claude.ai/artifact/XRbJcY3pAyxqaoQnyzAivd

- `index.html` is the page. It counts every setting you try, draws a heatmap across two rules,
  compares each result with 200 random-entry runs, and keeps 2026 locked behind a one-time test.
- `engine.js` holds the trading rules. It is the same logic as `backtests/us500_orb_backtest.py`,
  and the two give identical trades on all 24 planned settings.
- `build_data.py` turns the MT5 M1 export into the page's data files (`data/`, not in git):

```
python research/strategy-tester/build_data.py data/US500m_M1_202312140000_202612141141.csv research/strategy-tester/data
```

To open it locally, serve the folder (for example `python -m http.server` inside it) and go to
http://localhost:8000. Saving runs only works in the hosted copy; locally it saves in the browser.
