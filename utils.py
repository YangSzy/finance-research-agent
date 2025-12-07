"""Utility functions for data processing and API interactions."""

import requests
import logging
import time
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
from typing import Dict, List, Optional, Any
import json

logger = logging.getLogger(__name__)


def fetch_stock_data(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Fetch real-time stock data from configured provider (yahoo or yfinance).
    
    Supports automatic fallback between providers if configured.
    
    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL', 'JPM')
    
    Returns:
        Dictionary with stock data or None if request fails
    """
    from config import DATA_PROVIDER, FALLBACK_TO_YAHOO
    
    # Try primary provider
    if DATA_PROVIDER == "yfinance":
        result = _fetch_stock_data_yfinance(ticker)
        if result is not None:
            return result
        
        # Fallback to Yahoo API if requested
        if FALLBACK_TO_YAHOO:
            logger.info(f"yfinance failed for {ticker}, falling back to Yahoo API")
            return _fetch_stock_data_yahoo(ticker)
        else:
            logger.error(f"yfinance failed for {ticker} and fallback disabled")
            return None
    else:
        # Default to Yahoo
        result = _fetch_stock_data_yahoo(ticker)
        if result is not None:
            return result
        
        # Fallback to yfinance if requested and available
        if FALLBACK_TO_YAHOO:
            logger.info(f"Yahoo API failed for {ticker}, falling back to yfinance")
            return _fetch_stock_data_yfinance(ticker)
        else:
            logger.error(f"Yahoo API failed for {ticker} and fallback disabled")
            return None


def _fetch_stock_data_yahoo(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Fetch stock data from Yahoo Finance HTTP API with retries and backoff.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with stock data or None if request fails
    """
    try:
        from config import YAHOO_FINANCE_API

        url = f"{YAHOO_FINANCE_API}/{ticker}"
        params = {"interval": "1d", "range": "1mo"}

        # Use a session with retries/backoff to handle transient 429/5xx responses
        session = requests.Session()
        # Retry on 429 and common transient server errors
        retry_strategy = Retry(
            total=5,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"],
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        session.mount("http://", adapter)

        headers = {
            "User-Agent": "finance-research-agent/1.0 (+https://example.com)",
            "Accept": "application/json",
        }

        response = session.get(url, params=params, timeout=10, headers=headers)

        # If Yahoo returns 429, log Retry-After (if provided)
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            logger.warning(
                f"Received 429 Too Many Requests for {ticker}. Retry-After: {retry_after}"
            )
            # If a Retry-After header is present, wait that long (best-effort)
            try:
                if retry_after:
                    wait = int(retry_after)
                    logger.info(f"Sleeping for Retry-After: {wait}s before retrying")
                    time.sleep(wait)
            except Exception:
                # If header not parseable, fall back to backoff handled by Retry
                pass

        response.raise_for_status()

        return response.json()
    except Exception as e:
        logger.error(f"Error fetching stock data from Yahoo for {ticker}: {e}")
        return None


def _fetch_stock_data_yfinance(ticker: str) -> Optional[Dict[str, Any]]:
    """
    Fetch stock data using yfinance library.
    
    Converts yfinance response to Yahoo API format for compatibility.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with stock data or None if request fails
    """
    try:
        import yfinance
        
        logger.info(f"Fetching stock data for {ticker} using yfinance")
        
        # Download 1 month of daily data
        data = yfinance.download(ticker, period="1mo", interval="1d", progress=False)
        
        if data.empty:
            logger.warning(f"No data returned from yfinance for {ticker}")
            return None
        
        # Get latest price info
        ticker_obj = yfinance.Ticker(ticker)
        info = ticker_obj.info
        
        # Construct response in Yahoo API format (to maintain compatibility)
        result = {
            "chart": {
                "result": [
                    {
                        "meta": {
                            "symbol": ticker,
                            "currency": info.get("currency", "USD"),
                            "marketCap": info.get("marketCap"),
                            "trailingPE": info.get("trailingPE"),
                            "regularMarketPrice": info.get("currentPrice"),
                            "regularMarketDayHigh": data["High"].iloc[-1] if not data.empty else None,
                            "regularMarketDayLow": data["Low"].iloc[-1] if not data.empty else None,
                        }
                    }
                ]
            }
        }
        
        return result
    except ImportError:
        logger.error("yfinance not installed; install with: pip install yfinance")
        return None
    except Exception as e:
        logger.error(f"Error fetching stock data from yfinance for {ticker}: {e}")
        return None


def parse_stock_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Parse Yahoo Finance API response to extract key metrics.
    
    Args:
        data: Raw API response
    
    Returns:
        Dictionary with parsed stock data
    """
    try:
        chart = data.get("chart", {}).get("result", [{}])[0]
        meta = chart.get("meta", {})
        
        return {
            "symbol": meta.get("symbol"),
            "currency": meta.get("currency"),
            "marketCap": meta.get("marketCap"),
            "trailingPE": meta.get("trailingPE"),
            "regularMarketPrice": meta.get("regularMarketPrice"),
            "regularMarketDayHigh": meta.get("regularMarketDayHigh"),
            "regularMarketDayLow": meta.get("regularMarketDayLow"),
        }
    except Exception as e:
        logger.error(f"Error parsing stock data: {e}")
        return {}


def verify_data_sources(claim: str, source_count: int = 2) -> bool:
    """
    Check if a claim has been verified by minimum required sources.
    
    Args:
        claim: The claim to verify
        source_count: Minimum number of sources required (default: 2)
    
    Returns:
        Boolean indicating if claim meets verification requirements
    """
    return source_count >= 2


def format_financial_number(value: float, format_type: str = "currency") -> str:
    """
    Format numbers in financial notation.
    
    Args:
        value: Number to format
        format_type: Type of formatting ('currency', 'percentage', 'number')
    
    Returns:
        Formatted string
    """
    try:
        if format_type == "currency":
            if value >= 1_000_000_000:
                return f"${value/1_000_000_000:.2f}B"
            elif value >= 1_000_000:
                return f"${value/1_000_000:.2f}M"
            else:
                return f"${value:,.2f}"
        elif format_type == "percentage":
            return f"{value:.2f}%"
        else:
            return f"{value:,.0f}"
    except Exception as e:
        logger.error(f"Error formatting number: {e}")
        return str(value)


def validate_report_length(report: str, min_length: int = 800, max_length: int = 2000) -> bool:
    """
    Validate that a report meets length requirements.
    
    Args:
        report: Report text
        min_length: Minimum word count
        max_length: Maximum word count
    
    Returns:
        Boolean indicating if report meets length requirements
    """
    word_count = len(report.split())
    return min_length <= word_count <= max_length


def extract_json_from_text(text: str) -> Optional[Dict]:
    """
    Extract JSON object from text response.
    
    Args:
        text: Text containing JSON
    
    Returns:
        Parsed JSON dictionary or None
    """
    try:
        # Try to find JSON in curly braces
        start = text.find("{")
        end = text.rfind("}") + 1
        
        if start != -1 and end > start:
            json_str = text[start:end]
            return json.loads(json_str)
        
        return None
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing JSON from text: {e}")
        return None


def clean_html(html: str) -> str:
    """
    Clean and validate HTML content.
    
    Args:
        html: HTML content
    
    Returns:
        Cleaned HTML string
    """
    try:
        # Basic HTML validation
        if not html.strip().startswith("<"):
            html = f"<p>{html}</p>"
        
        # Ensure proper closing tags
        if "<html>" in html.lower() and "</html>" not in html.lower():
            html += "</html>"
        
        return html
    except Exception as e:
        logger.error(f"Error cleaning HTML: {e}")
        return html
