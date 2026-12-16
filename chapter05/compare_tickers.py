from main import run_once

results = []
for ticker in ["AAPL", "MSFT", "NVDA"]:
    state = run_once(ticker)
    results.append((ticker, state.market_regime, state.selected_analysts))

print("=" * 60)
for ticker, regime, analysts in results:
    print(ticker, regime, analysts)
