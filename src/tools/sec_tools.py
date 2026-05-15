import os
from typing import Any, Optional, Type, Dict
from pydantic import BaseModel, Field
from crewai_tools import RagTool
from sec_api import QueryApi  # pip install sec-api
from embedchain.models.data_type import DataType
import requests
import html2text
import re

# ---------- Schemas ----------
class FixedSEC10KToolSchema(BaseModel):
    search_query: str = Field(
        ...,
        description="Mandatory query you would like to search from the 10-K report",
    )

class SEC10KToolSchema(FixedSEC10KToolSchema):
    stock_name: str = Field(
        ..., description="Mandatory valid stock ticker you would like to search"
    )

class FixedSEC10QToolSchema(BaseModel):
    search_query: str = Field(
        ...,
        description="Mandatory query you would like to search from the 10-Q report",
    )

class SEC10QToolSchema(FixedSEC10QToolSchema):
    stock_name: str = Field(
        ..., description="Mandatory valid stock ticker you would like to search"
    )

# ---------- Helpers ----------
def _fetch_filing_txt(ticker: str, form_type: str) -> Optional[str]:
    """Fetches latest filing (10-K / 10-Q) as plain-ish text."""
    try:
        query_api = QueryApi(api_key=os.environ["SEC_API_API_KEY"])
        query = {
            "query": {"query_string": {"query": f'ticker:{ticker} AND formType:"{form_type}"'}},
            "from": "0",
            "size": "1",
            "sort": [{"filedAt": {"order": "desc"}}],
        }
        filings = query_api.get_filings(query)["filings"]
        if not filings:
            print(f"No filings found for {ticker} {form_type}.")
            return None

        url = filings[0]["linkToFilingDetails"]
        headers = {
            "User-Agent": "your-app-name contact@example.com",
            "Accept-Encoding": "gzip, deflate",
            "Host": "www.sec.gov",
        }
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        h = html2text.HTML2Text()
        h.ignore_links = False
        text = h.handle(resp.content.decode("utf-8"))
        text = re.sub(r"[^a-zA-Z$0-9\s\n]", "", text)
        return text
    except Exception as e:
        print(f"Error fetching {form_type} for {ticker}: {e}")
        return None

# ---------- Tools ----------
class SEC10KTool(RagTool):
    name: str = "Search in the specified 10-K form"
    description: str = "Semantic search a query from the latest 10-K for a specified company."
    args_schema: Type[BaseModel] = SEC10KToolSchema

    def __init__(self, config: Optional[Dict] = None, **kwargs):
        # No preload; pass config to RagTool to avoid OpenAI default
        super().__init__(config=config, **kwargs)
        self._loaded_tickers = set()

    def add(self, *args: Any, **kwargs: Any) -> None:
        kwargs["data_type"] = DataType.TEXT
        super().add(*args, **kwargs)

    def _ensure_loaded(self, ticker: str):
        if ticker in self._loaded_tickers:
            return
        content = _fetch_filing_txt(ticker, "10-K")
        if content:
            self.add(content)
            self._loaded_tickers.add(ticker)

    def _run(self, stock_name: str, search_query: str, **kwargs: Any) -> Any:
        self._ensure_loaded(stock_name)
        # Si quieres ajustar descripción dinámicamente:
        # self.description = f"Semantic search on {stock_name}'s latest 10-K"
        return super()._run(query=search_query, **kwargs)

class SEC10QTool(RagTool):
    name: str = "Search in the specified 10-Q form"
    description: str = "Semantic search a query from the latest 10-Q for a specified company."
    args_schema: Type[BaseModel] = SEC10QToolSchema

    def __init__(self, config: Optional[Dict] = None, **kwargs):
        # No preload; pass config to RagTool to avoid OpenAI default
        super().__init__(config=config, **kwargs)
        self._loaded_tickers = set()

    def add(self, *args: Any, **kwargs: Any) -> None:
        kwargs["data_type"] = DataType.TEXT
        super().add(*args, **kwargs)

    def _ensure_loaded(self, ticker: str):
        if ticker in self._loaded_tickers:
            return
        content = _fetch_filing_txt(ticker, "10-Q")
        if content:
            self.add(content)
            self._loaded_tickers.add(ticker)

    def _run(self, stock_name: str, search_query: str, **kwargs: Any) -> Any:
        self._ensure_loaded(stock_name)
        # self.description = f"Semantic search on {stock_name}'s latest 10-Q"
        return super()._run(query=search_query, **kwargs)
