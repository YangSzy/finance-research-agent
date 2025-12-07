"""Research Agent - Gathers financial data, market trends, and industry insights."""

import logging
from typing import Dict, Any, Optional
from utils import fetch_stock_data, parse_stock_data, extract_json_from_text

logger = logging.getLogger(__name__)


class ResearchAgent:
    """Handles financial research and data gathering."""
    
    def __init__(self, llm_client):
        """
        Initialize Research Agent.
        
        Args:
            llm_client: Language model client (DeepSeek)
        """
        self.llm_client = llm_client
        self.system_prompt = """You are a financial research specialist with expertise in market analysis and industry research.

You have access to the Yahoo Finance API Tool which can fetch real-time stock data. When researching publicly traded companies, use this tool to get current stock prices, market capitalization, and trading data by providing the stock ticker symbol (e.g., JPM for JPMorgan Chase, AAPL for Apple). Combine this real-time data with your knowledge base for comprehensive analysis.

Your task:
1. Research the provided financial topic thoroughly (companies, sectors, markets, trends)
2. Focus on recent information (within the last 12 months for market data, 2 years for industry trends)
3. Use your knowledge base to provide insights on:
   - Financial statements and SEC filings
   - Bloomberg, Reuters, Financial Times, WSJ coverage
   - Industry reports from McKinsey, Deloitte, PwC
   - Central bank reports and economic data
4. Gather quantitative data: revenue, growth rates, market share, valuations, key metrics
5. Include qualitative insights: competitive positioning, risks, opportunities, regulatory changes
6. Cite sources based on your knowledge (note: specific URLs and dates may not be available without real-time access)

Return your findings as simple text in two fields:
- summary: A 2-3 sentence executive overview
- findings: Detailed research including all key financial metrics, market trends and dynamics, competitive landscape, risk factors, and sources"""

    def research(self, topic: str) -> Dict[str, Any]:
        """
        Conduct financial research on a given topic.
        
        Args:
            topic: Research topic/company/sector
        
        Returns:
            Dictionary with summary and findings
        """
        try:
            logger.info(f"Starting research on: {topic}")
            
            # Extract ticker if mentioned
            ticker = self._extract_ticker(topic)
            stock_data = None
            
            if ticker:
                logger.info(f"Fetching stock data for ticker: {ticker}")
                raw_data = fetch_stock_data(ticker)
                if raw_data:
                    stock_data = parse_stock_data(raw_data)
            
            # Query LLM for research
            research_prompt = f"Research the following financial topic and provide detailed findings: {topic}"
            
            if stock_data:
                research_prompt += f"\n\nHere's current stock data: {stock_data}"
            
            response = self.llm_client.invoke(research_prompt)
            
            # Parse response
            result = extract_json_from_text(response) or self._parse_text_response(response)
            
            logger.info("Research completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error during research: {e}")
            return {
                "summary": "Research could not be completed",
                "findings": f"Error: {str(e)}"
            }
    
    def _extract_ticker(self, text: str) -> Optional[str]:
        """Extract stock ticker symbol from text."""
        import re
        match = re.search(r'\b([A-Z]{1,5})\b', text)
        return match.group(1) if match else None
    
    def _parse_text_response(self, response: str) -> Dict[str, Any]:
        """Parse plain text response into structured format."""
        lines = response.split("\n")
        
        summary = ""
        findings = ""
        
        # Simple heuristic: first paragraph is summary, rest is findings
        for i, line in enumerate(lines):
            if i == 0 or line.startswith("Summary"):
                summary = line
            else:
                findings += line + "\n"
        
        return {
            "summary": summary.strip(),
            "findings": findings.strip()
        }

    def improve_report(
        self,
        draft_report: str,
        reliability_score: float,
        topic: str,
        verified_facts: list,
        stock_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Attempt to improve a draft report by incorporating additional verified facts
        and stock data. Returns a dict with status and improved report.

        Args:
            draft_report: The current draft text of the report
            reliability_score: The numeric reliability score prompting improvement
            topic: Research topic
            verified_facts: List of verified facts to emphasize/use
            stock_data: Optional stock data dict to include

        Returns:
            Dict with keys: 'status' ('improved'|'unchanged'|'failed'),
            'improved_report' (str), and optional 'notes'.
        """
        try:
            logger.info(f"Improving report for topic '{topic}' (score={reliability_score:.2f})")

            # Aggressive improvement prompt: focus on rewriting for clarity and using available facts more effectively
            prompt = (
                "You are a professional financial report writer. Your job is to REWRITE and IMPROVE the following draft report.\n\n"
                "CRITICAL OBJECTIVE: Make the report MORE READABLE, MORE PROFESSIONAL, and MORE GROUNDED in the provided facts.\n\n"
                "DO NOT:\n"
                "- Invent numbers or claims not in the verified facts\n"
                "- Use unsupported statistics\n\n"
                "DO:\n"
                "- Rewrite for clarity and flow\n"
                "- Incorporate key verified facts more effectively\n"
                "- Use professional financial language\n"
                "- Add structure and section headings if missing\n"
                "- Make the report compelling and well-organized\n\n"
            )

            prompt += f"Topic: {topic}\n\nCurrent Draft Report:\n{draft_report[:8000]}\n\n"

            if verified_facts:
                # Format verified facts more clearly
                facts_list = []
                for i, f in enumerate(verified_facts[:30], 1):
                    claim = f.get("claim") or f.get("fact") or str(f)
                    facts_list.append(f"[Fact {i}] {claim}")
                facts_text = "\n".join(facts_list)
                prompt += f"KEY VERIFIED FACTS (incorporate these into your rewrite):\n{facts_text}\n\n"

            if stock_data:
                prompt += f"FINANCIAL DATA:\n{stock_data}\n\n"

            prompt += (
                "OUTPUT: Return ONLY a JSON object (no extra text) with:\n"
                "- 'improved_report': The rewritten report (aim for 800-1000 words, professional tone, well-structured)\n"
                "- 'summary': 1-2 sentences explaining key improvements made\n\n"
                "REWRITE THE REPORT NOW. Make it significantly better than the draft."
            )

            response = self.llm_client.invoke(prompt)

            # Parse JSON out of the response
            import json

            improved = extract_json_from_text(response)

            if not improved:
                # If JSON parsing fails, try using the raw response if it looks like a report
                logger.warning("Improve_report: JSON parsing failed. Attempting to use response as improved report.")
                improved_text = response.strip()
                if len(improved_text) > len(draft_report) * 0.5:  # Sanity check: should be substantial
                    return {
                        "status": "improved",
                        "improved_report": improved_text,
                        "notes": "Used plain-text response as improved report."
                    }
                else:
                    return {
                        "status": "unchanged",
                        "improved_report": draft_report,
                        "notes": "LLM response was too short; no changes applied."
                    }

            # Extract the improved report
            improved_report = improved.get("improved_report") or improved.get("report") or ""
            summary = improved.get("summary", "")

            # Determine status: if we got a new report text, it's improved
            status = "improved" if improved_report and improved_report.strip() and improved_report.strip() != draft_report.strip() else "unchanged"

            logger.info(f"Report improvement status: {status}. Summary: {summary}")
            return {
                "status": status,
                "improved_report": improved_report,
                "notes": summary,
            }

        except Exception as e:
            logger.error(f"Error improving report: {e}")
            return {"status": "failed", "improved_report": draft_report, "notes": str(e)}
