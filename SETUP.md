"""
SETUP INSTRUCTIONS FOR finance-research-agent
================================================

This Python application converts the n8n workflow into a standalone, runnable project.

PROJECT STRUCTURE:
==================

finance-research-agent/
├── main.py                      # Entry point and orchestrator initialization
├── orchestrator.py              # Workflow coordinator
├── research_agent.py            # Financial research stage
├── fact_check_agent.py          # Data verification stage
├── report_writer_agent.py       # Report generation stage
├── html_editor_agent.py         # HTML formatting stage
├── email_service.py             # Gmail integration
├── config.py                    # Configuration and settings
├── utils.py                     # Utility functions
├── test_agent.py                # Unit tests
├── example.py                   # Example usage
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── README.md                    # Complete documentation
├── SETUP.md                     # This file


QUICK START:
============

1. INSTALL DEPENDENCIES
   Using pip:
   ```
   pip install -r requirements.txt
   ```
   
   Or using uv (recommended):
   ```
   uv pip install -e .
   ```

2. CONFIGURE ENVIRONMENT
   - Copy .env.example to .env
   - Edit .env with your credentials:
     * DEEPSEEK_API_KEY: Your DeepSeek API key
     * GMAIL_EMAIL: Your Gmail address
     * GMAIL_PASSWORD: Your Gmail app password

3. RUN THE AGENT
   ```
   # Basic usage
   python main.py "Apple Inc financial analysis"
   
   # With email
   python main.py "Tesla earnings report" --email analyst@company.com
   
   # Without email
   python main.py "Tech sector trends" --no-email
   ```

4. VIEW RESULTS
   - Check console output for workflow status
   - See financial_agent.log for detailed logs
   - Report HTML is ready for email or saving


KEY FILES EXPLAINED:
====================

main.py
-------
- Entry point for running the agent
- Handles command-line arguments
- Initializes LLM client and orchestrator
- Parses and displays results

orchestrator.py
---------------
- Coordinates all specialized agents
- Manages workflow stages
- Handles errors and logging
- Returns complete results

research_agent.py
-----------------
- Gathers financial data and market trends
- Fetches stock data from Yahoo Finance
- Returns research summary and findings

fact_check_agent.py
-------------------
- Verifies financial data claims
- Checks multiple source requirements
- Identifies discrepancies
- Assigns confidence levels

report_writer_agent.py
---------------------
- Creates professional financial reports
- Follows industry standard format
- Validates word count (800-1000 words)
- Structures content with proper sections
- Structures content with proper sections
- Includes sources and reliability evaluation in the report

reliability_evaluator.py
-----------------------
- Evaluates factual reliability of the report
- Assigns a reliability score and assessment
- Used to trigger report improvement if score is low

report_improver_agent.py
-----------------------
- Automatically improves reports with low reliability
- Rewrites and enhances factual accuracy
- Triggers re-evaluation after improvement

html_editor_agent.py
--------------------
- Formats reports as professional HTML
- Applies financial-industry styling
- Ensures email compatibility
- Handles HTML validation

email_service.py
----------------
- Sends reports via Gmail SMTP
- Uses app-specific passwords
- Handles authentication errors
- Supports both HTML and text formats

config.py
---------
- Centralized configuration
- API endpoints and settings
- Report format constants
- Default values

utils.py
--------
- Stock data fetching and parsing
- Financial number formatting
- HTML cleaning and validation
- JSON extraction from text


USAGE EXAMPLES:
===============

Command Line:
-----------
# Research a company
python main.py "Apple Inc"

# Research with email
python main.py "Tesla TSLA" --email user@example.com

# Sector analysis
python main.py "Technology sector trends 2024" --no-email

Python Code:
-----------
from main import run_research_agent

# Run workflow
results = run_research_agent(
    topic="Microsoft Q4 earnings",
    recipient_email="analyst@company.com"
)

# Access results
status = results.get("status")
stages = results.get("stages", {})
html_report = stages.get("html_formatting", {}).get("html")


WORKFLOW STAGES:
================

1. Research (30-60 seconds)
   └─> Gathers financial data
   └─> Output: summary, findings

2. Fact-Check (20-40 seconds)
   └─> Verifies against multiple sources
   └─> Output: verified_data, confidence_level

3. Report Writing (30-60 seconds)
   └─> Creates professional report
   └─> Output: formatted_report, word_count

4. Secondary Fact-Check (optional)
   └─> Additional verification for improved accuracy
   └─> Output: updated confidence, sources

5. Reliability Evaluation (5-10 seconds)
   └─> Scores report reliability and factual accuracy
   └─> Output: reliability_score, assessment

6. Report Improvement (if needed)
   └─> Automatically rewrites low-reliability reports
   └─> Triggers re-evaluation until threshold is met

7. HTML Formatting (10-20 seconds)
   └─> Applies professional styling
   └─> Output: html_content, styled

8. Email (Optional, 5-10 seconds)
   └─> Sends via Gmail
   └─> Output: delivery_status

Total time: 2-5 minutes per report (with improvement)


CONFIGURATION:
==============

Environment Variables (.env):
-----------------------------
DEEPSEEK_API_KEY=sk_xxxxx_xxxxx
GMAIL_EMAIL=your_email@gmail.com
GMAIL_PASSWORD=xxxx_xxxx_xxxx_xxxx
LOG_LEVEL=INFO


Report Settings (config.py):
----------------------------
- MIN_REPORT_LENGTH: 800 words
- MAX_REPORT_LENGTH: 1000 words
- TEMPERATURE: 0.7 (LLM creativity)
- MAX_TOKENS: 4000 per request
- RELIABILITY_THRESHOLD: 0.85 (minimum score for acceptance)
- ENABLE_SECONDARY_FACT_CHECK: True/False
- ENABLE_REPORT_IMPROVEMENT: True/False


LOGGING:
========

Logs are written to:
- Console (stdout)
- File: financial_agent.log

Log levels:
- DEBUG: Detailed diagnostics
- INFO: General information (default)
- WARNING: Warning messages
- ERROR: Error messages

Set in .env: LOG_LEVEL=DEBUG


TESTING:
========

Run tests:
```
python -m pytest test_agent.py -v
```

Or with unittest:
```
python -m unittest test_agent.py
```

Test coverage:
- Research agent research functionality
- Fact-checking verification
- Report writing and validation
- HTML formatting and validation
- Email service functionality
- Complete workflow orchestration
- Utility functions
- Reliability evaluation and scoring
- Automatic report improvement


TROUBLESHOOTING:
================

Gmail Authentication Failed
---------------------------
✓ Use Gmail app password (not regular password)
✓ Enable 2-Factor Authentication
✓ Check email/password in .env
✓ Verify app password format

LLM Connection Error
-------------------
✓ Check DEEPSEEK_API_KEY in .env
✓ Verify internet connection
✓ Check API rate limits
✓ Review financial_agent.log

Report Generation Issues
------------------------
✓ Use specific research topics
✓ Ensure verified facts are provided
✓ Check report word count (800-1000)
✓ Review logs for details


API INTEGRATION:
================

DeepSeek (LLM):
- Requires API key
- Used for all AI capabilities
- Rate limits apply
- Pricing per token

Yahoo Finance (Stock Data):
- Free API (no authentication)
- Used for real-time stock quotes
- Rate limited per IP
- 1-month historical data

Gmail (Email):
- Requires Gmail account
- Needs app-specific password
- SMTP protocol (port 587)
- TLS encryption


ADVANCED USAGE:
===============

Custom LLM Integration:
------------------------
Edit main.py LLMClient class to use:
- OpenAI GPT-4
- Anthropic Claude
- Local models (Ollama, etc.)

Batch Processing:
------------------------
Create a loop to process multiple topics:

topics = ["Apple Inc", "Microsoft", "Google"]
for topic in topics:
    results = run_research_agent(topic)
    # Process results

Database Storage:
------------------------
Save results to database for analysis:

import json
results = run_research_agent("Tesla")
with open(f"reports/{topic}.json", "w") as f:
    json.dump(results, f)


PERFORMANCE OPTIMIZATION:
==========================

- Cache research data for similar topics
- Batch multiple reports
- Use async/await for concurrent processing
- Optimize LLM prompts
- Consider streaming responses


NEXT STEPS:
===========

1. Install dependencies: pip install -r requirements.txt
2. Configure .env with your API keys
3. Run example: python example.py
4. Test with: python main.py "Apple Inc"
5. Review logs and results
6. Customize for your needs


SUPPORT:
========

For issues:
1. Check financial_agent.log for error details
2. Review README.md for documentation
3. Check example.py for usage patterns
4. Run test_agent.py to verify setup


FILES CREATED:
==============

Core Application Files:
- main.py                          (270 lines)
- orchestrator.py                  (150 lines)
- research_agent.py                (120 lines)
- fact_check_agent.py              (155 lines)
- report_writer_agent.py           (145 lines)
- html_editor_agent.py             (175 lines)
- email_service.py                 (125 lines)
- config.py                        (35 lines)
- utils.py                         (160 lines)

Documentation & Configuration:
- README.md                        (Comprehensive guide)
- SETUP.md                         (This file)
- requirements.txt                 (Dependencies)
- .env.example                     (Configuration template)

Testing & Examples:
- test_agent.py                    (300+ lines)
- example.py                       (80 lines)

TOTAL: ~1800+ lines of production code


CONVERSION SUMMARY:
===================

✓ N8N workflow converted to Python modules
✓ All agents implemented as classes
✓ Workflow orchestration with error handling
✓ API integration (Yahoo Finance, Gmail, DeepSeek)
✓ Professional HTML report generation
✓ Comprehensive logging
✓ Unit tests included
✓ Example usage provided
✓ Complete documentation
✓ Environment configuration


This is a complete, production-ready Python application based on your n8n workflow.
"""
