# finance-research-agent

A Python-based financial research agent that generates professional industry reports using AI. This application orchestrates specialized agents to research, verify, and format financial data into comprehensive reports.

## Features

- **Research Agent**: Gathers financial data, market trends, and industry insights
- **Fact-Check Agent**: Verifies financial data against multiple sources
- **Report Writer Agent**: Creates professional 800-1000 word financial reports
- **Report Improver Agent**: Automatically enhances low-reliability reports with better structure and data
- **Reliability Evaluator**: Assesses report quality across 4 dimensions (consistency, sourcing, coherence, specificity)
- **HTML Editor Agent**: Formats reports as professional HTML with styling
- **Email Service**: Sends reports via Gmail
- **Orchestrator**: Coordinates all agents in a seamless workflow with quality assurance

## Architecture

```
main.py
├── orchestrator.py (Workflow coordinator)
├── research_agent.py
├── fact_check_agent.py
├── report_writer_agent.py
├── report_improver_agent.py (NEW)
├── reliability_evaluator.py (NEW)
├── html_editor_agent.py
├── email_service.py
├── config.py
└── utils.py
```

## Installation

### Prerequisites
- Python 3.9+ (tested with Python 3.14.2)
- pip or uv package manager

### Setup

1. Clone or extract the project:
```bash
cd finance-research-agent
```

2. Install dependencies using pip:
```bash
pip install -r requirements.txt
```

Or using uv (recommended):
```bash
uv pip install -e .
```

3. Configure environment variables in `.env`:

Copy `.env.example` to `.env` and fill in your values:
```bash
cp .env.example .env
```

**DeepSeek API Setup** (required):
1. Create an account at [DeepSeek](https://www.deepseek.com)
2. Get your API key from [API Keys page](https://platform.deepseek.com/api_keys)
3. Add to `.env`:
```bash
DEEPSEEK_API_KEY=sk_your_api_key_here
```

**Gmail Setup** (optional, only if sending reports):
- Enable 2-Factor Authentication
- Generate an [App Password](https://support.google.com/accounts/answer/185833)
- Add to `.env`:
```bash
GMAIL_EMAIL=your_email@gmail.com
GMAIL_PASSWORD=your_app_password
```

**Optional Configuration**:
```bash
# Data provider (default: yahoo, alternative: yfinance)
DATA_PROVIDER=yahoo
FALLBACK_TO_YAHOO=true

# Logging level (default: INFO)
LOG_LEVEL=INFO
```

## Usage

### Command Line

Basic usage - generate report and send to default email:
```bash
python main.py "Apple Inc financial analysis"
```

Send to specific email:
```bash
python main.py "Tesla Q4 2024 earnings" --email recipient@example.com
```

Generate report without sending email:
```bash
python main.py "Cryptocurrency market trends" --no-email
```

### Python Code

```python
from main import run_research_agent

# Run the workflow
results = run_research_agent(
    topic="JPMorgan Chase financial performance",
    recipient_email="analyst@company.com"
)

# Check results
if results.get("status") == "completed":
    print("Report generated successfully!")
    html_report = results["stages"]["html_formatting"]["html"]
else:
    print(f"Error: {results.get('error')}")
```

## Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DEEPSEEK_API_KEY` | DeepSeek API key | `sk-...` |
| `GMAIL_EMAIL` | Gmail address | `user@gmail.com` |
| `GMAIL_PASSWORD` | Gmail app password | `xxxx xxxx xxxx xxxx` |
| `LOG_LEVEL` | Logging level | `INFO` or `DEBUG` |

### Report Format

The generated reports follow financial industry standards with sections:
1. **Executive Summary** (100-150 words)
2. **Company/Sector Overview** (150-200 words)
3. **Financial Analysis** (250-300 words)
4. **Market Dynamics & Trends** (150-200 words)
5. **Risks & Challenges** (100-150 words)
6. **Conclusion & Outlook** (100-150 words)

## Workflow

```
1. Research Agent
   └─> Gathers financial data and market trends
       └─> Outputs: summary, findings, stock_data

2. Fact-Check Agent
   └─> Verifies claims against multiple sources
       └─> Outputs: verified_data, unverified_data, confidence_level

3. Secondary Fact-Check Agent (Optional)
   └─> Cross-validates findings for consistency
       └─> Outputs: consistency_score, issues

4. Report Writer Agent
   └─> Creates professional 800-1000 word report
       └─> Outputs: formatted_report, word_count

5. Reliability Evaluator
   └─> Assesses report quality (consistency, sourcing, coherence, specificity)
       └─> Outputs: reliability_score (0-1), component_scores, assessment

6. Report Improver Agent (Conditional - if score < 0.65)
   └─> Rewrites report with better structure and more verified facts
       └─> Outputs: improved_report, improvement_type
       
7. Re-evaluation of Improved Report (if improvement occurred)
   └─> Re-assesses reliability after improvement
       └─> Outputs: new_reliability_score

8. HTML Editor Agent
   └─> Formats report as professional HTML with sources and reliability assessment
       └─> Outputs: html_content, styled, email-ready

9. Email Service (Optional)
   └─> Sends HTML report via Gmail with reliability score
       └─> Outputs: delivery_status, recipient
```

## Quality Assurance

### Automatic Report Improvement
If a generated report has a reliability score below the threshold (0.65), the system automatically:
1. **Identifies weaknesses** in consistency, sourcing, coherence, or specificity
2. **Rewrites the report** with:
   - Better logical structure and flow
   - More verified facts incorporated
   - Specific metrics and data points
   - Enhanced transitions and clarity
3. **Re-evaluates** the improved report
4. **Uses the improved version** if it scores higher

This ensures every report meets quality standards before delivery.

## Logging

Logs are written to:
- **Console**: Real-time output
- **File**: `financial_agent.log` in the project directory

### Log Levels
- `DEBUG`: Detailed diagnostic information
- `INFO`: General informational messages (default)
- `WARNING`: Warning messages
- `ERROR`: Error messages

## Report Reliability Assessment

Every generated report includes a reliability evaluation based on multiple factors:

### Reliability Verification Logic

The **ReliabilityEvaluator** assesses reports using 4 weighted components calculated as:

```
Final Score = (Consistency × 0.35) + (Sourcing × 0.35) + (Coherence × 0.15) + (Specificity × 0.15)
```

#### 1. Consistency Score (35% weight)
**Purpose:** Measures if verified facts are actually referenced in the report.

**How it works:**
- Extracts claim text from verified facts (tries multiple key names: `claim`, `fact`, `claim_text`, `statement`)
- Uses **fuzzy token overlap matching** to detect references:
  - Normalizes text (removes punctuation, converts to lowercase)
  - Compares tokens (words with length > 2)
  - If **≥35% of claim tokens appear in report** → fact is marked as referenced
  - **Also checks numeric matches:** if claim contains numbers, looks for exact match in report
- Weights each referenced fact by its confidence level
- **Result:** `weighted_referenced_facts / total_weighted_facts`

#### 2. Sourcing Score (35% weight)
**Purpose:** Evaluates quality/confidence of underlying verified facts.

**How it works:**
- Parses the `confidence` field from each verified fact
- Intelligent confidence mapping:
  - **Qualitative values:** "high" → 0.9 | "medium" → 0.6 | "low" → 0.3
  - **Numeric/percentage:** "80%" → 0.8 | "0.8" → 0.8 (normalizes 0-100 to 0-1)
  - **Default:** 0.0 if unparseable
- **Result:** Average confidence across all verified facts
- **Fallback:** 0.3 if no facts available

#### 3. Coherence Score (15% weight)
**Purpose:** Checks report structure and logical flow.

**Components:**
- **Section presence (40%):** Looks for key sections (EXECUTIVE SUMMARY, COMPANY, FINANCIAL, MARKET, RISK, CONCLUSION)
- **Paragraph structure (35%):** Counts multi-paragraph breaks; 10+ paragraphs = max score
- **Transition words (25%):** Detects logical connectors (therefore, however, moreover, etc.)

#### 4. Specificity Score (15% weight)
**Purpose:** Verifies report includes concrete financial data.

**Components:**
- **Numeric indicators (60%):** Counts `$`, `%`, "billion", "million", "thousand" occurrences
- **Date references (40%):** Counts years, quarters (2025, 2024, Q1-Q4)

### Reliability Score Components
- **Consistency Score (35%)**: How well the report aligns with verified facts (fuzzy token matching)
- **Sourcing Score (35%)**: Quality of fact-checking based on verified fact confidence
- **Coherence Score (15%)**: Logical structure and flow of the report
- **Specificity Score (15%)**: Use of concrete data (numbers, dates, percentages)

### Final Report Output

The reliability score is color-coded in the final report:

- 🟢 **Green (score ≥0.85)**: EXCELLENT - High confidence
  - Report is well-researched and fact-checked
  - Suitable for decision-making with standard due diligence
  
- 🟡 **Yellow (score 0.70-0.84)**: GOOD - Well-sourced with minor gaps
  - Report is acceptable but should be cross-referenced with primary sources for critical claims
  
- 🔴 **Red (score <0.70)**: FAIR/LOW - Recommend review
  - Additional fact-checking and source verification needed before using for critical decisions

## API Integration

### DeepSeek API
The agent uses DeepSeek for LLM capabilities. See [DeepSeek Documentation](https://platform.deepseek.com).

### Yahoo Finance API
Real-time stock data is fetched from Yahoo Finance:
```
https://query1.finance.yahoo.com/v8/finance/chart/{ticker}
```

## Example Output

The generated HTML reports include:
- Professional styling with financial color scheme
- Clear section hierarchy
- Formatted financial metrics
- Responsive design suitable for email clients
- Inline CSS for broad email client compatibility

## Troubleshooting

### Gmail Authentication Failed
- Verify Gmail credentials in `.env`
- Ensure app-specific password is used (not Gmail password)
- Check that 2-Factor Authentication is enabled

### LLM Connection Error
- Verify `DEEPSEEK_API_KEY` is valid
- Check internet connection
- Verify API rate limits haven't been exceeded

### Report Generation Issues
- Ensure research topic is specific enough
- Check that verified facts are provided
- Review logs for detailed error messages

## Performance

- **Research Stage**: 30-60 seconds
- **Fact-Check Stage**: 20-40 seconds
- **Report Writing**: 30-60 seconds
- **HTML Formatting**: 10-20 seconds
- **Email Delivery**: 5-10 seconds

Total workflow time: 2-4 minutes

## Future Enhancements

- [ ] Support for multiple LLM providers (OpenAI, Claude, etc.)
- [ ] Database storage of generated reports
- [ ] Report templates for different industries
- [ ] Real-time data source integration (Bloomberg, Reuters)
- [ ] Webhook support for automated workflows
- [ ] Report scheduling and automation
- [ ] Multi-language support
- [ ] PDF export functionality

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please check the logs or file an issue in the project repository.
