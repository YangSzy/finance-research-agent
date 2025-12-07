"""Report Writer Agent - Creates professional financial reports."""

import logging
from typing import Dict, Any
from utils import validate_report_length, extract_json_from_text

logger = logging.getLogger(__name__)


class ReportWriterAgent:
    """Handles creation of professional financial reports."""
    
    REPORT_TEMPLATE = """EXECUTIVE SUMMARY
{executive_summary}

COMPANY/SECTOR OVERVIEW
{overview}

FINANCIAL ANALYSIS
{financial_analysis}

MARKET DYNAMICS & TRENDS
{market_dynamics}

RISKS & CHALLENGES
{risks}

CONCLUSION & OUTLOOK
{conclusion}"""

    def __init__(self, llm_client):
        """
        Initialize Report Writer Agent.
        
        Args:
            llm_client: Language model client (DeepSeek)
        """
        self.llm_client = llm_client
        self.system_prompt = """You are a professional financial analyst who writes industry-standard research reports with strict fact grounding.

CRITICAL RULES (follow exactly):
1. EVERY numeric claim (prices, percentages, dates, amounts) MUST be from the provided verified facts or stock data.
   - If a number is NOT in the verified facts, do NOT invent it. Mark it as [REQUIRES_VERIFICATION: description].
2. CITE every major claim with inline citations: [fact_1], [fact_2], [Yahoo Finance], [verified_fact], etc.
3. Use ONLY verified facts provided. Do not hallucinate or extrapolate beyond what's given.
4. If a claim cannot be verified from provided data, explicitly note it requires external verification.

Your task:
1. Write a comprehensive financial report based ONLY on verified facts (800-1,000 words)
2. Follow standard financial industry report structure with REQUIRED inline citations:

   EXECUTIVE SUMMARY (100-150 words)
   - Investment thesis or key takeaway [cite_relevant_fact]
   - Major findings in 3-4 bullet points, each with [citation]
   
   COMPANY/SECTOR OVERVIEW (150-200 words)
   - Business model and operations [fact_N]
   - Market position and competitive advantages [fact_N]
   - Recent developments [fact_N]
   
   FINANCIAL ANALYSIS (250-300 words)
   - Revenue and earnings trends [fact_N or Yahoo_Finance]
   - Key financial metrics and ratios [fact_N]
   - Profitability and margins [fact_N]
   - Balance sheet strength [fact_N]
   - Cash flow analysis [fact_N]
   
   MARKET DYNAMICS & TRENDS (150-200 words)
   - Industry trends and growth drivers [fact_N]
   - Competitive landscape [fact_N]
   - Market opportunities [fact_N]
   
   RISKS & CHALLENGES (100-150 words)
   - Key risk factors [fact_N]
   - Regulatory concerns [fact_N]
   - Market headwinds [fact_N]
   
   CONCLUSION & OUTLOOK (100-150 words)
   - Summary of key points [cite all sources]
   - Forward-looking perspective [based on cited facts]
   - Final assessment

3. Use professional financial language and terminology
4. ONLY include numbers that appear in verified facts or stock data
5. Maintain objectivity and analytical rigor
6. Every section must cite at least 2-3 verified facts

SOURCES USED SECTION (end of report):
List all sources cited: e.g., Yahoo Finance, verified_fact_1, verified_fact_2, etc.

Return the report as plain text with clear section headings and inline citations."""

    def write_report(self, verified_facts: str, research_topic: str = "", sources: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Write a professional financial report.
        
        Args:
            verified_facts: Verified research findings
            research_topic: Original research topic
            sources: Source data (stock data, etc.) to include in report
        
        Returns:
            Dictionary with report content
        """
        try:
            logger.info("Starting report writing")
            
            # Build source attribution if available
            source_attribution = ""
            if sources and isinstance(sources, dict):
                if sources.get("symbol"):
                    source_attribution = f"\nSource Data: {sources.get('symbol')} ({sources.get('exchange', 'UNKNOWN')})"
                    if sources.get("last_updated"):
                        source_attribution += f"\nData Date: {sources.get('last_updated')}"
            
            # Build report prompt
            report_prompt = f"""Write a professional financial industry report based on these verified facts:

{verified_facts}{source_attribution}

Topic: {research_topic}

The report must be 800-1,000 words and follow the standard financial industry format with proper sections.
Include specific data points and cite sources where appropriate."""
            
            response = self.llm_client.invoke(report_prompt)
            
            # Clean and validate response
            report_text = response.strip()
            
            # Validate length
            is_valid_length = validate_report_length(report_text)
            if not is_valid_length:
                word_count = len(report_text.split())
                logger.warning(f"Report word count ({word_count}) outside recommended range")
            
            logger.info("Report writing completed successfully")
            
            return {
                "report": report_text,
                "word_count": len(report_text.split()),
                "valid_length": is_valid_length
            }
            
        except Exception as e:
            logger.error(f"Error during report writing: {e}")
            return {
                "report": f"Error generating report: {str(e)}",
                "word_count": 0,
                "valid_length": False,
                "error": str(e)
            }
    
    def format_report_sections(self, report: str) -> Dict[str, str]:
        """
        Parse report into individual sections.
        
        Args:
            report: Full report text
        
        Returns:
            Dictionary with individual sections
        """
        sections = {
            "EXECUTIVE SUMMARY": "",
            "COMPANY/SECTOR OVERVIEW": "",
            "FINANCIAL ANALYSIS": "",
            "MARKET DYNAMICS & TRENDS": "",
            "RISKS & CHALLENGES": "",
            "CONCLUSION & OUTLOOK": ""
        }
        
        current_section = None
        lines = report.split("\n")
        
        for line in lines:
            line_upper = line.upper().strip()
            
            # Check if this is a section header
            for section in sections.keys():
                if line_upper.startswith(section):
                    current_section = section
                    break
            
            # Add content to current section
            if current_section and line.strip() and not any(
                line.strip().upper().startswith(s) for s in sections.keys()
            ):
                sections[current_section] += line + "\n"
        
        return {k: v.strip() for k, v in sections.items()}
