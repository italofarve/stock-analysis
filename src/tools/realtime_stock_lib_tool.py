# tools/realtime_stock_lib_tool.py
from typing import Any, Type, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from datetime import datetime, timedelta, timezone
import yfinance as yf

class RealTimeStockLibSchema(BaseModel):
    # Usamos "stock_name" para ser consistente con tus otras tools
    stock_name: str = Field(..., description="Ticker symbol, e.g., ACN, AAPL, MSFT, ACC.NS, ANA.MC")
    minutes_ago: Optional[int] = Field(
        0,
        description="0 for latest available price; otherwise price from N minutes ago (nearest available bar)."
    )

class RealTimeStockLibTool(BaseTool):
    """
    Get near real-time (delayed) stock price using yfinance (Yahoo Finance backend).
    - Free, no API key.
    - Data can be delayed (hasta ~15 min según mercado).
    - Para acciones en España suele usarse sufijo .MC (p.ej., ANA.MC = Acciona).
      ACC (India) = ACC.NS (NSE) o ACC.BO (BSE). Accenture = ACN (NYSE).
    """
    name: str = "RealTimeStockLib"
    description: str = (
        "Return the latest stock quote (or from a few minutes ago) for a given ticker using yfinance."
    )
    args_schema: Type[BaseModel] = RealTimeStockLibSchema

    def _run(self, stock_name: str, minutes_ago: int = 0, **kwargs: Any) -> Any:
        symbol = stock_name.strip().upper()
        try:
            return self._quote(symbol, minutes_ago)
        except Exception as e:
            return {
                "ticker": symbol,
                "error": f"Failed to fetch price: {e}",
                "hint": "Check the ticker symbol (e.g., ANA.MC for Acciona, ACC.NS for ACC India).",
                "source": "yfinance (Yahoo Finance)"
            }

    # ---------- Internals ----------
    def _quote(self, symbol: str, minutes_ago: int) -> dict:
        """Try several intraday intervals; fall back to daily if needed."""
        t = yf.Ticker(symbol)

        # Basic metadata (best-effort; some fields may not exist)
        info = {}
        try:
            info = t.get_info()  # yfinance>=0.2.40
        except Exception:
            pass

        # Choose intervals descending in granularity
        intervals = ["1m", "5m", "15m", "30m", "60m", "1d"]
        ts_target_utc = datetime.now(timezone.utc) - timedelta(minutes=max(0, minutes_ago))

        # Try to fetch historical bars
        last_row = None
        used_interval = None
        for itv in intervals:
            try:
                # 1d period for intraday, 5d if empty; fallback to max for 1d interval
                if itv != "1d":
                    hist = t.history(period="1d", interval=itv, auto_adjust=False)
                    if hist.empty:
                        hist = t.history(period="5d", interval=itv, auto_adjust=False)
                else:
                    hist = t.history(period="5d", interval=itv, auto_adjust=False)

                if hist.empty:
                    continue

                # If asking for minutes_ago, pick the latest bar <= target time; else take the last bar
                if minutes_ago > 0:
                    # Index is tz-aware usually; enforce UTC comparison
                    idx_utc = hist.index.tz_convert("UTC") if hist.index.tz is not None else hist.index.tz_localize("UTC")
                    eligible = hist[(idx_utc <= ts_target_utc)]
                    if eligible.empty:
                        # if no older bar, take earliest available (closest)
                        last_row = hist.iloc[0]
                        used_interval = itv
                    else:
                        last_row = eligible.iloc[-1]
                        used_interval = itv
                else:
                    last_row = hist.iloc[-1]
                    used_interval = itv

                if last_row is not None:
                    # got something
                    break
            except Exception:
                continue

        if last_row is None:
            raise ValueError("No historical data available for the given symbol/intervals.")

        # Timestamp → ISO UTC
        idx = last_row.name
        if hasattr(idx, "tzinfo") and idx.tzinfo is not None:
            ts_iso = idx.astimezone(timezone.utc).isoformat()
        else:
            ts_iso = datetime.fromtimestamp(idx.timestamp(), tz=timezone.utc).isoformat()

        # Prefer 'Close' price for the bar; for daily it is official close; for intraday it's last bar's close
        price = float(last_row["Close"])

        out = {
            "ticker": symbol,
            "name": info.get("shortName") or info.get("longName"),
            "price": price,
            "currency": info.get("currency"),
            "exchange": info.get("fullExchangeName") or info.get("exchange"),
            "time": ts_iso,
            "interval_used": used_interval,
            "note": "Free data via Yahoo Finance/yfinance. Prices may be delayed or subject to exchange rules.",
            "source": "yfinance (Yahoo Finance)"
        }

        # Add previous close & change if we can infer it
        try:
            prev_close = info.get("previousClose")
            if prev_close:
                out["previousClose"] = float(prev_close)
                out["change"] = round(price - float(prev_close), 6)
                out["changePercent"] = round((price - float(prev_close)) / float(prev_close) * 100, 6)
        except Exception:
            pass

        return out
