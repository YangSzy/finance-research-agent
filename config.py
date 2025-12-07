"""Configuration settings for the Financial Research Agent."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
GMAIL_EMAIL = os.getenv("GMAIL_EMAIL", "")
GMAIL_PASSWORD = os.getenv("GMAIL_PASSWORD", "")

# Normalize common env vars to avoid accidental whitespace or quotes
if DEEPSEEK_API_KEY:
    DEEPSEEK_API_KEY = DEEPSEEK_API_KEY.strip().strip('"').strip("'")
if GMAIL_EMAIL:
    GMAIL_EMAIL = GMAIL_EMAIL.strip().strip('"').strip("'")
if GMAIL_PASSWORD:
    GMAIL_PASSWORD = GMAIL_PASSWORD.strip().strip('"').strip("'")

# Default Configuration
DEFAULT_RECIPIENT_EMAIL = "yangshen325@gmail.com"

# Model Configuration
MODEL_NAME = "deepseek-chat"
TEMPERATURE = 0.1  # Lower temperature reduces hallucination and improves fact adherence
MAX_TOKENS = 8000

# Report Configuration
MIN_REPORT_LENGTH = 800
MAX_REPORT_LENGTH = 5000
REPORT_SECTIONS = [
    "EXECUTIVE SUMMARY",
    "COMPANY/SECTOR OVERVIEW",
    "FINANCIAL ANALYSIS",
    "MARKET DYNAMICS & TRENDS",
    "RISKS & CHALLENGES",
    "CONCLUSION & OUTLOOK"
]

# Fact-Checking & Reliability Configuration
MIN_FACT_CHECK_CONFIDENCE = 0.6  # Minimum confidence threshold for facts (0-1)
ENABLE_SECONDARY_FACT_CHECK = True  # Enable second-pass fact verification
ENABLE_CONSISTENCY_CHECK = True  # Check report consistency with source data
MIN_REPORT_RELIABILITY_SCORE = 0.65  # Minimum acceptable reliability (0-1); below this triggers report improvement
ENABLE_REPORT_IMPROVEMENT = True  # Enable automatic report improvement for low reliability scores
MIN_FACT_COVERAGE = 0.60  # Minimum % of verified facts that must be referenced in report (0-1)
MAX_IMPROVEMENT_ITERATIONS = 3  # Maximum number of improvement iterations before accepting report

# API Endpoints
YAHOO_FINANCE_API = "https://query1.finance.yahoo.com/v8/finance/chart"

# Data Provider Configuration
# Options: 'yahoo' (Yahoo Finance HTTP API), 'yfinance' (yfinance library)
DATA_PROVIDER = os.getenv("DATA_PROVIDER", "yahoo")
# If True and provider fails, fall back to the other provider; if False, fail immediately
FALLBACK_TO_YAHOO = os.getenv("FALLBACK_TO_YAHOO", "true").lower() in ("true", "1", "yes")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
