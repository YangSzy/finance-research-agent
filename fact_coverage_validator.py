"""Fact Coverage Validator - Ensures reports adequately cite verified facts."""

import logging
import re
import string
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class FactCoverageValidator:
    """Validates that reports adequately reference and cover verified facts."""

    def __init__(self):
        """Initialize the fact coverage validator."""
        pass

    def validate_coverage(
        self, report: str, verified_facts: List[Dict[str, Any]], min_coverage: float = 0.60
    ) -> Dict[str, Any]:
        """
        Validate that the report covers a minimum percentage of verified facts.

        Args:
            report: Generated report text
            verified_facts: List of verified facts from fact-check stage
            min_coverage: Minimum coverage threshold (0-1)

        Returns:
            Dictionary with coverage metrics and validation result
        """
        if not verified_facts:
            logger.warning("No verified facts provided; coverage validation skipped")
            return {
                "is_valid": True,
                "coverage_ratio": 0.0,
                "coverage_percentage": 0.0,
                "facts_referenced": 0,
                "facts_total": 0,
                "missing_facts": [],
                "notes": "No verified facts to validate against"
            }

        # Extract claims from verified facts - try multiple possible keys and clean them
        fact_claims = []
        for fact in verified_facts:
            claim_text = None
            if isinstance(fact, dict):
                claim_text = (
                    fact.get("claim")
                    or fact.get("fact")
                    or fact.get("claim_text")
                    or fact.get("statement")
                )
            elif isinstance(fact, (str, int, float)):
                claim_text = str(fact)

            if claim_text:
                # Clean markdown, bullets and excessive whitespace
                cleaned = self._clean_text(claim_text)
                fact_claims.append(cleaned)

        logger.debug(f"Extracted {len(fact_claims)} fact claims from {len(verified_facts)} verified facts")
        logger.debug(f"Sample cleaned claims: {fact_claims[:3]}")

        if not fact_claims:
            logger.warning(f"No extractable claims from verified facts. Raw data: {verified_facts[:2]}")
            return {
                "is_valid": True,
                "coverage_ratio": 0.0,
                "coverage_percentage": 0.0,
                "facts_referenced": 0,
                "facts_total": len(verified_facts),
                "missing_facts": [],
                "notes": "Verified facts had no extractable claims"
            }

        # Count how many facts are referenced in the report using fuzzy token overlap
        report_clean = self._clean_text(report)
        report_tokens = self._token_set(report_clean)
        referenced_count = 0
        missing_facts = []

        for i, claim in enumerate(fact_claims):
            if not claim:
                continue
            claim_tokens = self._token_set(claim)
            overlap = claim_tokens.intersection(report_tokens)
            # Token overlap ratio relative to claim size
            ratio = len(overlap) / max(len(claim_tokens), 1)

            # Also check numeric match (if claim contains numbers)
            numbers_in_claim = re.findall(r"\d[\d,\.]*", claim)
            numeric_match = False
            for num in numbers_in_claim:
                if num.replace(',', '') in report_clean:
                    numeric_match = True
                    break

            logger.debug(f"Claim #{i+1} token_count={len(claim_tokens)} overlap={len(overlap)} ratio={ratio:.2f} numeric_match={numeric_match}")

            # Consider fact referenced if token overlap is sufficient or numeric evidence present
            if ratio >= 0.35 or numeric_match or self._has_citation_reference(claim, report):
                referenced_count += 1
            else:
                missing_facts.append(claim[:200])  # Store trimmed claim

        # Calculate coverage ratio
        coverage_ratio = referenced_count / len(fact_claims) if fact_claims else 0.0
        coverage_percentage = coverage_ratio * 100.0

        is_valid = coverage_ratio >= min_coverage

        result = {
            "is_valid": is_valid,
            "coverage_ratio": round(coverage_ratio, 2),
            "coverage_percentage": round(coverage_percentage, 1),
            "facts_referenced": referenced_count,
            "facts_total": len(fact_claims),
            "missing_facts": missing_facts[:10],  # Top 10 unreferenced facts
            "notes": f"Report covers {coverage_percentage:.1f}% of verified facts (threshold: {min_coverage*100:.0f}%)"
        }

        logger.info(
            f"Fact coverage validation: {coverage_percentage:.1f}% "
            f"({referenced_count}/{len(fact_claims)} facts referenced)"
        )

        return result

    def _is_fact_in_report(self, fact: str, report_lower: str) -> bool:
        """
        Check if a fact is referenced in the report (loose matching).

        Args:
            fact: Fact claim to search for
            report_lower: Lowercased report text

        Returns:
            True if fact is found (loosely matched)
        """
        if not fact or len(fact) < 3:
            return False

        fact_lower = fact.lower()
        if fact_lower in report_lower:
            return True

        parts = fact_lower.replace('-', ' ').split()
        key_words = [p for p in parts if len(p) > 3]
        if not key_words:
            return False
        # If at least two key words appear in report, consider it referenced
        count = sum(1 for w in key_words if w in report_lower)
        return count >= 2

    def _clean_text(self, text: str) -> str:
        """Remove markdown, punctuation and normalize whitespace."""
        s = str(text)
        # Remove markdown headings/bullets
        s = re.sub(r"[#>*\-]{1,}\s*", " ", s)
        # Remove bracketed citations like [fact_1] or (Fact 1)
        s = re.sub(r"\[.*?\]", " ", s)
        s = re.sub(r"\(fact\s*\d+\)", " ", s, flags=re.I)
        # Strip punctuation
        s = s.translate(str.maketrans(string.punctuation, ' ' * len(string.punctuation)))
        # Collapse whitespace and lower
        s = re.sub(r"\s+", " ", s).strip().lower()
        return s

    def _token_set(self, text: str) -> set:
        """Return a set of significant tokens (remove short/stop words)."""
        stopwords = {
            'the','and','for','with','that','this','are','is','in','on','of','to','a','an','by','as','at','from'
        }
        tokens = [t for t in text.split() if len(t) > 2 and t not in stopwords]
        return set(tokens)

    def _has_citation_reference(self, claim: str, report: str) -> bool:
        """Detect if report includes an explicit citation referencing the claim id or short tag."""
        # Look for explicit [fact_N] style citations or 'see fact' patterns
        if re.search(r"\[fact[_\- ]?\d+\]", report, flags=re.I):
            return True
        if re.search(r"see (fact|claim)[: ]?\d+", report, flags=re.I):
            return True
        return False

    def get_coverage_score(self, coverage_ratio: float) -> str:
        """Get a textual assessment of coverage ratio."""
        if coverage_ratio >= 0.90:
            return "EXCELLENT - Comprehensive coverage of verified facts"
        elif coverage_ratio >= 0.75:
            return "GOOD - Substantial coverage with minor gaps"
        elif coverage_ratio >= 0.60:
            return "FAIR - Adequate coverage of core facts"
        elif coverage_ratio >= 0.40:
            return "POOR - Significant gaps in fact coverage"
        else:
            return "CRITICAL - Majority of facts not referenced"
