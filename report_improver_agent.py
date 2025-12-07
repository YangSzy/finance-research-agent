"""Report Improver Agent - Enhances low-reliability reports."""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ReportImproverAgent:
    """Improves reports with low reliability scores by enhancing structure and content."""

    def __init__(self, llm_client):
        """
        Initialize Report Improver Agent.

        Args:
            llm_client: Language model client (DeepSeek)
        """
        self.llm_client = llm_client

    def improve_report(
        self,
        original_report: str,
        reliability_score: float,
        research_topic: str,
        verified_facts: list,
        stock_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Improve a report with low reliability score.

        Args:
            original_report: The original report text
            reliability_score: Current reliability score (0-1)
            research_topic: Research topic
            verified_facts: List of verified facts
            stock_data: Stock/financial data

        Returns:
            Dictionary with improved report and improvement details
        """
        try:
            logger.info(
                f"Starting report improvement (current score: {reliability_score:.2f})"
            )

            # Extract key verified facts for reference
            key_facts = [f.get("fact", "") for f in verified_facts[:10] if f.get("fact")]

            # Build improvement prompt
            improvement_prompt = f"""You are a senior financial analyst. The following financial report has a reliability score of {reliability_score:.1%}.
This indicates the report needs improvement in:
- Consistency with verified facts
- Logical structure and flow
- Specific data points and metrics
- Sourcing and citations

ORIGINAL REPORT:
{original_report[:2000]}

KEY VERIFIED FACTS TO INCORPORATE:
{chr(10).join(f'- {fact}' for fact in key_facts)}

RESEARCH TOPIC: {research_topic}

TASK:
1. Rewrite the report to be more comprehensive and better structured
2. Incorporate more verified facts and specific metrics
3. Improve logical flow with better transitions
4. Add more specific numbers, percentages, and dates
5. Enhance the executive summary to be more impactful
6. Ensure each claim is backed by verified data
7. Maintain 800-1000 word count
8. Follow this structure:
   - EXECUTIVE SUMMARY (100-150 words) - Clear investment thesis
   - COMPANY/SECTOR OVERVIEW (150-200 words) - With specific metrics
   - FINANCIAL ANALYSIS (250-300 words) - Detailed metrics
   - MARKET DYNAMICS & TRENDS (150-200 words) - Industry context
   - RISKS & CHALLENGES (100-150 words) - Key concerns
   - CONCLUSION & OUTLOOK (100-150 words) - Forward view

Output ONLY the improved report text with section headings. Do not include explanations."""

            improved_report = self.llm_client.invoke(improvement_prompt)
            improved_report = improved_report.strip()

            logger.info(
                f"Report improvement completed. New length: {len(improved_report.split())} words"
            )

            return {
                "improved_report": improved_report,
                "original_length": len(original_report.split()),
                "improved_length": len(improved_report.split()),
                "improvement_type": self._get_improvement_type(reliability_score),
                "status": "improved",
            }

        except Exception as e:
            logger.error(f"Error improving report: {e}")
            return {
                "improved_report": original_report,
                "status": "improvement_failed",
                "error": str(e),
            }

    def _get_improvement_type(self, score: float) -> str:
        """Determine the type of improvement needed based on score."""
        if score < 0.50:
            return "MAJOR - Comprehensive rewrite with additional research"
        elif score < 0.65:
            return "MODERATE - Enhanced structure and more data"
        else:
            return "MINOR - Refinement and polishing"
