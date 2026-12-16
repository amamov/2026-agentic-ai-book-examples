from __future__ import annotations

from crewai.tools import tool
import yfinance as yf

SP500_INDEX_TICKER = "^GSPC"  # yfinance에서 사용하는 S&P 500 지수 코드


@tool("get_market_index")
def get_market_index(days: int = 30) -> dict:
    """S&P 500 지수의 최근 추세를 조회한다.
    시장 국면 판정의 입력으로 사용한다.
    데이터 조회에 실패하거나 결과가 비어 있으면
    0으로 채운 기본값을 반환한다.

    Args:
        days: 조회 기간을 선택하는 기준값(기본 30).
            31 이하면 "1mo", 92 이하면 "3mo",
            그보다 크면 "6mo"로 매핑한다.

    Returns:
        dict 키:
          - latest_close (float): 가장 최근 거래일의 종가
          - first_close (float): 조회 구간 첫 거래일의 종가
          - change_pct (float): 조회 구간의 등락률
          - days_observed (int): 실제로 조회된 거래일 수
    """
    try:
        t = yf.Ticker(SP500_INDEX_TICKER)
        period = "1mo" if days <= 31 else "3mo" if days <= 92 else "6mo"
        hist = t.history(period=period)
        # 최근 거래일 행의 종가가 아직 비어(NaN) 오는 경우가 있어 해당 행을 뺀다.
        hist = hist.dropna(subset=["Close"])
    except Exception:
        return {"latest_close": 0.0, "first_close": 0.0,
                "change_pct": 0.0, "days_observed": 0}

    if hist.empty:
        return {"latest_close": 0.0, "first_close": 0.0,
                "change_pct": 0.0, "days_observed": 0}

    latest_close = float(hist["Close"].iloc[-1])
    first_close = float(hist["Close"].iloc[0])
    change_pct = round((latest_close - first_close) / first_close * 100, 2)
    return {
        "latest_close": latest_close,
        "first_close": first_close,
        "change_pct": change_pct,
        "days_observed": len(hist),
    }


@tool("get_stock_ohlcv")
def get_stock_ohlcv(ticker: str, days: int = 60) -> dict:
    """미국 상장 종목의 가격과 거래량 요약을 조회한다.

    Args:
        ticker: yfinance 기준 영문 ticker(예: 'AAPL', 'MSFT', 'NVDA').
        days: 조회 기간을 선택하는 기준값(기본 60).

    Returns:
        dict 키:
          - ticker, name, currency
          - latest_close, first_close, change_pct, avg_volume, days_observed
        조회 실패 시 days_observed=0으로 모든 수치 0 반환.
    """
    try:
        t = yf.Ticker(ticker)
        period = "1mo" if days <= 31 else "3mo" if days <= 92 else "6mo"
        hist = t.history(period=period)
        # 최근 거래일 행의 종가가 아직 비어(NaN) 오는 경우가 있어 해당 행을 뺀다.
        hist = hist.dropna(subset=["Close"])
    except Exception:
        return {"ticker": ticker, "name": "", "currency": "",
                "latest_close": 0.0, "first_close": 0.0,
                "change_pct": 0.0, "avg_volume": 0.0, "days_observed": 0}

    name, currency = "", ""
    try:
        info = t.info or {}
        name = info.get("longName") or info.get("shortName") or ""
        currency = info.get("currency") or ""
    except Exception:
        pass

    if hist.empty:
        return {"ticker": ticker, "name": name, "currency": currency,
                "latest_close": 0.0, "first_close": 0.0,
                "change_pct": 0.0, "avg_volume": 0.0, "days_observed": 0}

    latest_close = float(hist["Close"].iloc[-1])
    first_close = float(hist["Close"].iloc[0])
    change_pct = round((latest_close - first_close) / first_close * 100, 2)
    avg_volume = round(float(hist["Volume"].mean()), 0)
    return {
        "ticker": ticker, "name": name, "currency": currency,
        "latest_close": latest_close, "first_close": first_close,
        "change_pct": change_pct, "avg_volume": avg_volume,
        "days_observed": len(hist),
    }


@tool("get_stock_fundamental")
def get_stock_fundamental(ticker: str) -> dict:
    """미국 상장 종목의 재무, 밸류에이션 및 배당 지표를 조회한다.
    yfinance의 .info 결과 중 분석에 쓰는 키만 골라 정리한 dict를 반환한다.

    Args:
        ticker: yfinance 기준 영문 ticker.

    Returns:
        dict 키:
          - ticker, name, currency
          - per (trailingPE), pbr (priceToBook)
          - eps (trailingEps), bps (bookValue)
          - div (dividendYield, %), dps (dividendRate, 통화 단위)
          - available (bool): info 조회 결과 존재 여부
    """
    try:
        t = yf.Ticker(ticker)
        info = t.info or {}
    except Exception:
        return {"ticker": ticker, "name": "", "currency": "",
                "per": 0.0, "pbr": 0.0, "eps": 0.0,
                "bps": 0.0, "div": 0.0, "dps": 0.0, "available": False}

    # 없는 종목 코드도 info가 {'trailingPegRatio': None}처럼 비어 있지 않게 올 수 있어
    # 종목 이름이 있는지로 조회 성공 여부를 판단한다.
    if not info or not (info.get("longName") or info.get("shortName")):
        return {"ticker": ticker, "name": "", "currency": "",
                "per": 0.0, "pbr": 0.0, "eps": 0.0,
                "bps": 0.0, "div": 0.0, "dps": 0.0, "available": False}

    def _f(key: str) -> float:
        v = info.get(key)
        try:
            return float(v) if v is not None else 0.0
        except (TypeError, ValueError):
            return 0.0

    return {
        "ticker": ticker,
        "name": info.get("longName") or info.get("shortName") or "",
        "currency": info.get("currency") or "",
        "per": round(_f("trailingPE"), 2),
        "pbr": round(_f("priceToBook"), 2),
        "eps": round(_f("trailingEps"), 2),
        "bps": round(_f("bookValue"), 2),
        "div": round(_f("dividendYield"), 2),
        "dps": round(_f("dividendRate"), 2),
        "available": True,
    }
