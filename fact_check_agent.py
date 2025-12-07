"""Fact-Check Agent - Verifies financial data and claims."""

import logging
import re
from typing import Dict, Any, List
from utils import extract_json_from_text

logger = logging.getLogger(__name__)


class FactCheckAgent:
    """Handles verification of financial data and claims."""
    
    def __init__(self, llm_client):
        """
        Initialize Fact-Check Agent.
        
        Args:
            llm_client: Language model client (DeepSeek)
        """
        self.llm_client = llm_client
        self.system_prompt = """You are a financial fact-checking specialist with rigorous verification standards.

Your task:
1. Verify all financial data and claims against multiple independent sources
2. Mark data as "verified" ONLY if it appears in at least 2 independent, credible financial sources
3. Pay special attention to:
   - Financial figures (revenue, earnings, valuations) - verify exact numbers
   - Dates and time periods - ensure accuracy
   - Percentage changes and growth rates - recalculate if possible
   - Market data - cross-reference with multiple sources
4. Flag any discrepancies between sources
5. Mark data as "unverified" if only one source or if sources conflict

Return your verification results in a structured format with:
- Verified financial data (confirmed by 2+ sources with exact figures)
- Unverified data (insufficient confirmation or conflicting sources)
- Source count for each data point
- Discrepancies (any conflicts between sources with details)
- Confidence level (high/medium/low) for each verified item"""

    def verify(self, findings: str) -> Dict[str, Any]:
        """
        Verify financial data and claims.
        
        Args:
            findings: Research findings to verify
        
        Returns:
            Dictionary with verification results
        """
        try:
            logger.info("Starting fact-check verification")
            
            # Query LLM for verification
            verification_prompt = f"Verify these financial findings and data:\n\n{findings}"
            
            response = self.llm_client.invoke(verification_prompt)
            
            # Parse response
            result = extract_json_from_text(response) or self._parse_verification_response(response)
            
            logger.info("Fact-check completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error during fact-check: {e}")
            return {
                "verified_data": [],
                "unverified_data": [],
                "discrepancies": [],
                "confidence_level": "low",
                "error": str(e)
            }
    
    def _parse_verification_response(self, response: str) -> Dict[str, Any]:
        """Parse verification response into structured format."""
        return {
            "verified_data": self._extract_verified_claims(response),
            "unverified_data": self._extract_unverified_claims(response),
            "discrepancies": self._extract_discrepancies(response),
            "confidence_level": self._calculate_confidence(response),
            "raw_response": response
        }
    
    def _extract_verified_claims(self, response: str) -> List[Dict[str, Any]]:
        """Extract verified data points from response."""
        verified = []
        
        # Simple parsing for verified sections
        if "verified" in response.lower():
            lines = response.split("\n")
            in_verified_section = False
            
            for line in lines:
                if "verified" in line.lower():
                    in_verified_section = True
                    continue
                
                if in_verified_section and line.strip():
                    if any(x in line.lower() for x in ["unverified", "discrepancy", "error"]):
                        break
                    
                    verified.append({
                        "claim": line.strip(),
                        "sources": ["Multiple sources"],
                        "confidence": "high"
                    })
        
        return verified
    
    def _extract_unverified_claims(self, response: str) -> List[Dict[str, Any]]:
        """Extract unverified data points from response."""
        unverified = []
        
        # Simple parsing for unverified sections
        if "unverified" in response.lower():
            lines = response.split("\n")
            in_unverified_section = False
            
            for line in lines:
                if "unverified" in line.lower():
                    in_unverified_section = True
                    continue
                
                if in_unverified_section and line.strip():
                    if any(x in line.lower() for x in ["verified", "discrepancy", "error"]):
                        break
                    
                    unverified.append({
                        "claim": line.strip(),
                        "reason": "Insufficient source confirmation"
                    })
        
        return unverified
    
    def _extract_discrepancies(self, response: str) -> List[Dict[str, Any]]:
        """Extract discrepancies between sources."""
        discrepancies = []
        
        # Simple parsing for discrepancies
        if "discrepanc" in response.lower():
            lines = response.split("\n")
            in_discrepancy_section = False
            
            for line in lines:
                if "discrepanc" in line.lower():
                    in_discrepancy_section = True
                    continue
                
                if in_discrepancy_section and line.strip():
                    if any(x in line.lower() for x in ["verified", "unverified", "error"]):
                        break
                    
                    discrepancies.append({
                        "data_point": line.strip(),
                        "explanation": "Sources conflict on this data"
                    })
        
        return discrepancies
    
    def _calculate_confidence(self, response: str) -> str:
        """Calculate overall confidence level from response."""
        # Use word-boundary regex to avoid counting 'verified' inside 'unverified'
        text = response.lower()
        verified_count = len(re.findall(r"\bverified\b", text))
        unverified_count = len(re.findall(r"\bunverified\b", text))
        discrepancy_count = len(re.findall(r"\bdiscrepanc\w*\b", text))
        # If there are more verified items than unverified and no discrepancies -> high
        if verified_count > unverified_count and discrepancy_count == 0:
            return "high"
        # If there are any verified items but also some unverified/discrepancies -> medium
        if verified_count > 0:
            return "medium"
        # Otherwise, low confidence
        return "low"
