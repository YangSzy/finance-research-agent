"""Reliability Evaluator for assessing report quality and consistency."""

import json
import logging
import re
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class ReliabilityEvaluator:
    """Evaluates the reliability and consistency of generated financial reports."""

    def __init__(self, llm_client):
        """
        Initialize the reliability evaluator.

        Args:
            llm_client: LLM client for generating reliability assessments
        """
        self.llm_client = llm_client

    def evaluate_report(
        self,
        topic: str,
        report: str,
        verified_facts: List[Dict[str, Any]],
        stock_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Evaluate the overall reliability and consistency of the report.

        Args:
            topic: Research topic
            report: Generated report text
            verified_facts: List of verified facts from fact-check stage
            stock_data: Stock/financial data used in research

        Returns:
            Dictionary with reliability scores and assessment details
        """
        logger.info("Starting report reliability evaluation")

        scores = {
            "consistency_score": self._evaluate_consistency(report, verified_facts),
            "sourcing_score": self._evaluate_sourcing(report, verified_facts),
            "coherence_score": self._evaluate_coherence(report),
            "specificity_score": self._evaluate_specificity(report, stock_data),
        }

        # Calculate overall reliability score (weighted average)
        overall_score = (
            scores["consistency_score"] * 0.35
            + scores["sourcing_score"] * 0.35
            + scores["coherence_score"] * 0.15
            + scores["specificity_score"] * 0.15
        )

        result = {
            "overall_reliability_score": round(overall_score, 2),
            "component_scores": scores,
            "assessment": self._get_reliability_assessment(overall_score),
            "verified_facts_count": len(verified_facts),
            "recommendation": self._get_recommendation(overall_score, verified_facts),
        }

        logger.info(
            f"Reliability evaluation complete: score={result['overall_reliability_score']}, "
            f"assessment={result['assessment']}"
        )
        return result

    def _evaluate_consistency(
        self, report: str, verified_facts: List[Dict[str, Any]]
    ) -> float:
        """
        Evaluate consistency between report claims and verified facts.

        Args:
            report: Report text
            verified_facts: List of verified facts

        Returns:
            Consistency score (0-1)
        """
        if not verified_facts:
            return 0.5  # Neutral if no facts to compare

        # Use fuzzy token overlap and allow multiple claim key names
        def _extract_claim_text(fact_item: Any) -> str:
            if isinstance(fact_item, dict):
                return (
                    fact_item.get("claim")
                    or fact_item.get("fact")
                    or fact_item.get("claim_text")
                    or fact_item.get("statement")
                    or ""
                )
            return str(fact_item)

        report_clean = report.lower()
        total_weight = 0.0
        weighted_referenced = 0.0

        for fact in verified_facts:
            claim = _extract_claim_text(fact) or ""
            claim_clean = claim.lower()
            # fallback simple check
            referenced = False
            if claim_clean and len(claim_clean) > 5:
                # token overlap
                claim_tokens = set([w for w in re.sub(r"[^a-z0-9 ]", " ", claim_clean).split() if len(w) > 2])
                report_tokens = set([w for w in re.sub(r"[^a-z0-9 ]", " ", report_clean).split() if len(w) > 2])
                overlap = claim_tokens.intersection(report_tokens)
                ratio = len(overlap) / max(len(claim_tokens), 1)
                if ratio >= 0.35:
                    referenced = True
            # numeric check
            nums = re.findall(r"\d[\d,\.]*", claim_clean)
            if not referenced and nums:
                for n in nums:
                    if n.replace(",", "") in report_clean:
                        referenced = True
                        break

            # Determine weight from confidence if available
            conf_val = 0.5
            try:
                conf_val = self._parse_confidence(fact.get("confidence", 0) if isinstance(fact, dict) else 0)
            except Exception:
                conf_val = 0.5

            total_weight += conf_val
            if referenced:
                weighted_referenced += conf_val

        consistency = (weighted_referenced / total_weight) if total_weight > 0 else 0.0
        return min(max(consistency, 0.0), 1.0)

    def _evaluate_sourcing(
        self, report: str, verified_facts: List[Dict[str, Any]]
    ) -> float:
        """
        Evaluate the sourcing quality based on verified facts.

        Args:
            report: Report text
            verified_facts: List of verified facts

        Returns:
            Sourcing score (0-1) based on fact verification confidence
        """
        if not verified_facts:
            return 0.3  # Low score if no facts available

        def _parse_confidence(val: Any) -> float:
            """Coerce various confidence representations into a 0.0-1.0 float.

            Also map qualitative strings like 'high','medium','low' to numeric values.
            """
            try:
                if val is None:
                    return 0.0
                # Map common qualitative values
                s = str(val).strip().lower()
                if s in ("high", "very high", "confirmed"):
                    return 0.9
                if s in ("medium", "med", "partial"):
                    return 0.6
                if s in ("low", "uncertain", "low confidence"):
                    return 0.3

                # If already numeric
                if isinstance(val, (int, float)):
                    num = float(val)
                else:
                    if s.endswith("%"):
                        num = float(s.rstrip("%")) / 100.0
                    else:
                        num = float(s.replace(",", ""))

                if num > 1.0 and num <= 100.0:
                    num = num / 100.0

                if num < 0.0:
                    return 0.0
                if num > 1.0:
                    return 1.0
                return num
            except Exception:
                logger.debug(f"Could not parse confidence value: {val}")
                return 0.0

        total = 0.0
        total_weight = 0
        for fact in verified_facts:
            conf = _parse_confidence(fact.get("confidence", 0) if isinstance(fact, dict) else 0)
            total += conf
            total_weight += 1

        avg_confidence = total / total_weight if total_weight else 0.0
        return min(avg_confidence, 1.0)

    def _evaluate_coherence(self, report: str) -> float:
        """
        Evaluate the logical coherence and structure of the report.

        Args:
            report: Report text

        Returns:
            Coherence score (0-1)
        """
        # Check for expected sections and structure
        sections = [
            "EXECUTIVE SUMMARY",
            "COMPANY",
            "FINANCIAL",
            "MARKET",
            "RISK",
            "CONCLUSION",
        ]
        found_sections = sum(1 for section in sections if section in report.upper())

        # Check for paragraph structure (multiple paragraphs)
        paragraphs = [p for p in report.split("\n\n") if p.strip()]
        paragraph_count = len(paragraphs)

        # Check for key transition words (indicates logical flow)
        transitions = [
            "therefore",
            "however",
            "moreover",
            "furthermore",
            "in addition",
            "consequently",
        ]
        transition_count = sum(1 for t in transitions if t in report.lower())

        # Composite coherence score
        section_score = found_sections / len(sections)
        paragraph_score = min(paragraph_count / 10, 1.0)  # Normalize to 0-1
        transition_score = min(transition_count / 5, 1.0)  # Normalize to 0-1

        coherence = (section_score * 0.4 + paragraph_score * 0.35 + transition_score * 0.25)
        return min(coherence, 1.0)

    def _evaluate_specificity(self, report: str, stock_data: Dict[str, Any]) -> float:
        """
        Evaluate the specificity and factual grounding of the report.

        Args:
            report: Report text
            stock_data: Stock/financial data

        Returns:
            Specificity score (0-1)
        """
        specificity = 0.5  # Default neutral score

        # Check for numeric data (prices, percentages, etc.)
        numeric_patterns = [
            "$",
            "%",
            "billion",
            "million",
            "thousand",
        ]
        numeric_count = sum(1 for pattern in numeric_patterns if pattern in report)
        numeric_score = min(numeric_count / 5, 1.0)

        # Check for date references (if stock_data has dates)
        date_indicators = ["2025", "2024", "quarter", "q1", "q2", "q3", "q4"]
        date_count = sum(1 for indicator in date_indicators if indicator in report.lower())
        date_score = min(date_count / 3, 1.0)

        specificity = numeric_score * 0.6 + date_score * 0.4
        return min(specificity, 1.0)

    def _get_reliability_assessment(self, score: float) -> str:
        """Get a textual assessment based on the reliability score."""
        if score >= 0.85:
            return "EXCELLENT - High confidence in report accuracy and consistency"
        elif score >= 0.70:
            return "GOOD - Report is well-sourced and coherent with minor gaps"
        elif score >= 0.55:
            return "FAIR - Report has decent coverage but some concerns with sourcing"
        else:
            return "LOW - Report reliability is questionable; recommend review"

    def _get_recommendation(self, score: float, verified_facts: List[Dict[str, Any]]) -> str:
        """Get a recommendation based on reliability score and facts."""
        if score < 0.55 or len(verified_facts) < 3:
            return (
                "⚠️  RECOMMEND REVIEW: Additional fact-checking and source verification needed "
                "before using this report for critical decisions."
            )
        elif score < 0.70:
            return (
                "✓ USE WITH CAUTION: Report is acceptable but should be cross-referenced with "
                "primary sources for critical claims."
            )
        else:
            return (
                "✓ HIGH CONFIDENCE: Report is well-researched and fact-checked. Suitable for "
                "decision-making with standard due diligence."
            )
