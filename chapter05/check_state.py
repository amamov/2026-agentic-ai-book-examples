from main import run_once

state = run_once("AAPL")
print("=" * 60)
print("market_regime:", state.market_regime)
print("selected_analysts:", state.selected_analysts)
print("trend_report:", state.trend_report[:120])
print("safety_report:", state.safety_report)
