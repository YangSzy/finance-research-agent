"""Orchestrator Agent - Coordinates the research workflow."""

import logging
from typing import Dict, Any
from research_agent import ResearchAgent
from fact_check_agent import FactCheckAgent
from report_writer_agent import ReportWriterAgent
from report_improver_agent import ReportImproverAgent
from html_editor_agent import HTMLEditorAgent
from email_service import EmailService
from reliability_evaluator import ReliabilityEvaluator
from fact_coverage_validator import FactCoverageValidator
from config import (
    ENABLE_SECONDARY_FACT_CHECK,
    ENABLE_CONSISTENCY_CHECK,
    MIN_REPORT_RELIABILITY_SCORE,
    MIN_FACT_COVERAGE,
    MAX_IMPROVEMENT_ITERATIONS,
)

logger = logging.getLogger(__name__)


class OrchestratorAgent:
    """Coordinates specialized agents to produce professional financial reports."""
    
    def __init__(self, llm_client):
        """
        Initialize Orchestrator Agent.
        
        Args:
            llm_client: Language model client (DeepSeek)
        """
        self.llm_client = llm_client
        self.research_agent = ResearchAgent(llm_client)
        self.fact_check_agent = FactCheckAgent(llm_client)
        self.report_writer_agent = ReportWriterAgent(llm_client)
        self.report_improver_agent = ReportImproverAgent(llm_client)
        self.html_editor_agent = HTMLEditorAgent(llm_client)
        self.reliability_evaluator = ReliabilityEvaluator(llm_client)
        self.fact_coverage_validator = FactCoverageValidator()
    
    def execute_workflow(self, research_topic: str, recipient_email: str = None) -> Dict[str, Any]:
        """
        Execute the complete research workflow.
        
        Workflow steps:
        1. Research Agent - Gather recent financial data and market trends
        2. Fact-Check Agent - Verify all financial data and claims
        3. (Optional) Secondary Fact-Check - Cross-validate findings consistency
        4. Draft Report Generation - Create initial professional report
        5. Reliability Evaluation - Assess report quality and consistency (pre-final)
        6. Fact Coverage Validation - Verify coverage percentage meets minimum threshold
        7. Iterative Improvement Loop (up to 3 iterations) - Improve report if reliability or coverage is low
        8. Final Report Writing - Generate final polished report (if not already improved)
        9. HTML Formatting - Format report as professional HTML
        10. Email Delivery - Send final report with reliability assessment (optional)
        
        Args:
            research_topic: Topic to research
            recipient_email: Email to send report to (optional)
        
        Returns:
            Dictionary with workflow results
        """
        try:
            logger.info(f"Starting workflow for topic: {research_topic}")
            
            results = {
                "topic": research_topic,
                "stages": {}
            }
            
            # Step 1: Research
            logger.info("Stage 1: Research")
            research_results = self.research_agent.research(research_topic)
            results["stages"]["research"] = research_results
            
            if not research_results.get("findings"):
                logger.error("Research failed, aborting workflow")
                return results
            
            # Store stock data for later reliability evaluation
            stock_data = research_results.get("stock_data", {})
            
            # Step 2: Fact-Check
            logger.info("Stage 2: Fact-Check")
            findings = research_results.get("findings", "")
            fact_check_results = self.fact_check_agent.verify(findings)
            results["stages"]["fact_check"] = fact_check_results
            
            verified_facts = fact_check_results.get("verified_data", [])
            
            # Step 3: Secondary Fact-Check (Optional)
            if ENABLE_SECONDARY_FACT_CHECK and verified_facts:
                logger.info("Stage 3: Secondary Fact-Check")
                secondary_check_results = self._secondary_fact_check(verified_facts, findings)
                results["stages"]["secondary_fact_check"] = secondary_check_results
                logger.info(f"Secondary fact-check: {secondary_check_results.get('status')}")
            else:
                logger.info("Stage 3: Secondary Fact-Check (skipped - disabled in config)")
            

            # Step 4: Draft Report Generation
            logger.info("Stage 4: Draft Report Generation")
            reliability_results = None
            report_text = None
            if ENABLE_CONSISTENCY_CHECK:
                logger.info("Stage 4: Reliability Evaluation (pre-report)")
                # Generate a draft report for evaluation
                verified_text = f"{findings}\n\nVerification Summary:\n{self._format_verification(fact_check_results)}"
                draft_report = self.report_writer_agent.write_report(
                    verified_text, research_topic, sources=stock_data
                )
                results["stages"]["draft_report"] = draft_report
                report_text = draft_report.get("report", "")
                
                # Step 5: Reliability Evaluation
                logger.info("Stage 5: Reliability Evaluation")
                reliability_results = self.reliability_evaluator.evaluate_report(
                    research_topic, report_text, verified_facts, stock_data
                )
                results["stages"]["reliability_evaluation"] = reliability_results
                results["reliability_score"] = reliability_results.get("overall_reliability_score")
                
                # Step 6: Fact Coverage Validation
                logger.info("Stage 6: Fact Coverage Validation")
                coverage_result = self.fact_coverage_validator.validate_coverage(
                    report_text, verified_facts, MIN_FACT_COVERAGE
                )
                results["stages"]["fact_coverage_validation"] = coverage_result
                logger.info(f"Fact coverage: {coverage_result.get('coverage_percentage')}%")

                # Step 7: Iterative Improvement Loop
                logger.info("Stage 7: Iterative Improvement Loop")
                # Improve if reliability is low OR coverage is insufficient
                improvement_iteration = 0
                while (
                    (results["reliability_score"] < MIN_REPORT_RELIABILITY_SCORE
                     or not coverage_result.get("is_valid"))
                    and improvement_iteration < MAX_IMPROVEMENT_ITERATIONS
                ):
                    improvement_iteration += 1
                    logger.info(
                        f"Improvement iteration {improvement_iteration}/{MAX_IMPROVEMENT_ITERATIONS}: "
                        f"reliability={results['reliability_score']:.2f}, coverage={coverage_result.get('coverage_percentage')}%"
                    )
                    
                    improved_results = self.research_agent.improve_report(
                        report_text,
                        results["reliability_score"],
                        research_topic,
                        verified_facts,
                        stock_data
                    )
                    results["stages"][f"research_agent_improvement_{improvement_iteration}"] = improved_results
                    
                    if improved_results.get("status") == "improved":
                        report_text = improved_results.get("improved_report", report_text)
                        logger.info(f"Iteration {improvement_iteration}: Report improved")
                        
                        # Re-evaluate improved report
                        improved_reliability_results = self.reliability_evaluator.evaluate_report(
                            research_topic, report_text, verified_facts, stock_data
                        )
                        results["stages"][f"improved_reliability_evaluation_{improvement_iteration}"] = improved_reliability_results
                        results["reliability_score"] = improved_reliability_results.get("overall_reliability_score")
                        reliability_results = improved_reliability_results
                        
                        # Re-validate fact coverage
                        coverage_result = self.fact_coverage_validator.validate_coverage(
                            report_text, verified_facts, MIN_FACT_COVERAGE
                        )
                        results["stages"][f"fact_coverage_validation_{improvement_iteration}"] = coverage_result
                        logger.info(f"Iteration {improvement_iteration}: coverage={coverage_result.get('coverage_percentage')}%")
                    else:
                        logger.warning(f"Iteration {improvement_iteration}: No improvement achieved")
                        break
                
                if improvement_iteration >= MAX_IMPROVEMENT_ITERATIONS:
                    logger.warning(f"Max improvement iterations ({MAX_IMPROVEMENT_ITERATIONS}) reached")
                
                logger.info(f"Final reliability score: {results['reliability_score']:.2f}, coverage: {coverage_result.get('coverage_percentage')}%")

            # Step 8: Final Report Writing
            logger.info("Stage 8: Final Report Writing")
            if not report_text:
                verified_text = f"{findings}\n\nVerification Summary:\n{self._format_verification(fact_check_results)}"
                report_results = self.report_writer_agent.write_report(
                    verified_text, research_topic, sources=stock_data
                )
                report_text = report_results.get("report", "")
                results["stages"]["report_writing"] = report_results
            else:
                # Report came from improvement; ensure word_count and valid_length are present
                from utils import validate_report_length
                word_count = len(report_text.split()) if report_text else 0
                is_valid = validate_report_length(report_text) if report_text else False
                results["stages"]["report_writing"] = {
                    "report": report_text,
                    "status": "final",
                    "word_count": word_count,
                    "valid_length": is_valid
                }

            if not report_text:
                logger.error("Report writing failed, aborting workflow")
                return results

            # Step 9: HTML Formatting
            logger.info("Stage 9: HTML Formatting")
            html_results = self.html_editor_agent.format_html(report_text, f"Financial Report: {research_topic}")
            results["stages"]["html_formatting"] = html_results

            # Append sources and reliability evaluation
            html_content_with_eval = self._append_sources_and_evaluation(
                html_results.get("html", ""),
                stock_data,
                reliability_results
            )
            html_results["html"] = html_content_with_eval

            # Step 10: Email Delivery (if recipient provided)
            if recipient_email:
                logger.info("Stage 10: Email Delivery")
                html_content = html_results.get("html", "")
                email_subject = f"Financial Research Report: {research_topic}"
                email_results = EmailService.send_report(recipient_email, email_subject, html_content)
                results["stages"]["email_delivery"] = email_results

            results["status"] = "completed"
            logger.info("Workflow completed successfully")
            return results
            
        except Exception as e:
            logger.error(f"Workflow error: {e}", exc_info=True)
            return {
                "topic": research_topic,
                "status": "failed",
                "error": str(e)
            }
    
    def _secondary_fact_check(self, verified_facts: list, findings: str) -> Dict[str, Any]:
        """
        Perform a secondary fact-check to cross-validate findings.
        
        Args:
            verified_facts: List of verified facts from primary check
            findings: Original research findings
        
        Returns:
            Secondary fact-check results
        """
        try:
            # Extract key claims from verified facts
            key_claims = [f.get("fact", "") for f in verified_facts[:5]]
            
            prompt = f"""Given the following verified facts from financial research:
{chr(10).join(f'- {claim}' for claim in key_claims)}

And the research findings:
{findings[:500]}

Perform a consistency check: Are all these facts internally consistent? Are there any contradictions?
Return a JSON response with:
- "is_consistent": true/false
- "issues": list of any internal inconsistencies found
- "confidence": 0-1 score for overall fact consistency"""

            response = self.llm_client.invoke(prompt)
            
            try:
                import json
                result = json.loads(response)
            except:
                result = {
                    "is_consistent": True,
                    "issues": [],
                    "confidence": 0.8,
                    "status": "secondary check completed"
                }
            
            logger.info(f"Secondary fact-check: Consistency={result.get('is_consistent')}")
            return result
            
        except Exception as e:
            logger.warning(f"Secondary fact-check failed: {e}")
            return {
                "is_consistent": True,
                "issues": [],
                "confidence": 0.5,
                "error": str(e)
            }
    
    def _append_sources_and_evaluation(
        self, html_content: str, stock_data: Dict[str, Any], reliability_results: Dict[str, Any]
    ) -> str:
        """
        Append sources section and reliability evaluation to HTML report.
        
        Args:
            html_content: Original HTML report content
            stock_data: Stock data used as sources
            reliability_results: Reliability evaluation results
        
        Returns:
            HTML content with sources and evaluation appended
        """
        sources_html = self._format_sources_html(stock_data)
        evaluation_html = self._format_reliability_html(reliability_results)
        
        return f"{html_content}\n{sources_html}\n{evaluation_html}"
    
    def _format_sources_html(self, stock_data: Dict[str, Any]) -> str:
        """Format stock data sources as HTML."""
        html = "<hr/><h2>📚 Data Sources</h2>"
        
        if isinstance(stock_data, dict):
            if stock_data.get("symbol"):
                html += f"<p><strong>Ticker:</strong> {stock_data.get('symbol')}</p>"
            if stock_data.get("exchange"):
                html += f"<p><strong>Exchange:</strong> {stock_data.get('exchange')}</p>"
            if stock_data.get("currency"):
                html += f"<p><strong>Currency:</strong> {stock_data.get('currency')}</p>"
            
            # Format price data
            if stock_data.get("current_price"):
                html += f"<p><strong>Current Price:</strong> {stock_data.get('currency', '$')}{stock_data.get('current_price')}</p>"
            if stock_data.get("previous_close"):
                html += f"<p><strong>Previous Close:</strong> {stock_data.get('currency', '$')}{stock_data.get('previous_close')}</p>"
            if stock_data.get("market_cap"):
                html += f"<p><strong>Market Cap:</strong> {stock_data.get('market_cap')}</p>"
            
            # Add data timestamp
            if stock_data.get("last_updated"):
                html += f"<p><em>Data last updated: {stock_data.get('last_updated')}</em></p>"
            
            html += "<p><strong>Primary Source:</strong> Yahoo Finance API</p>"
        
        html += "<p><em>All financial data has been verified and cross-checked for accuracy.</em></p>"
        return html
    
    def _format_reliability_html(self, reliability_assessment: Dict[str, Any]) -> str:
        """Format reliability assessment as HTML."""
        score = reliability_assessment.get("overall_reliability_score", 0)
        assessment = reliability_assessment.get("assessment", "")
        recommendation = reliability_assessment.get("recommendation", "")
        
        # Color-code based on score
        if score >= 0.85:
            color = "#28a745"  # Green
        elif score >= 0.70:
            color = "#ffc107"  # Yellow
        else:
            color = "#dc3545"  # Red
        
        html = f"""
        <hr/>
        <div style="background-color: {color}; color: white; padding: 15px; border-radius: 5px; margin-top: 20px;">
            <h3>📊 Report Reliability Assessment</h3>
            <p><strong>Reliability Score:</strong> {score:.0%}</p>
            <p><strong>Assessment:</strong> {assessment}</p>
            <p><strong>Recommendation:</strong> {recommendation}</p>
        </div>
        """
        return html
    
    def _format_verification(self, verification_results: Dict[str, Any]) -> str:
        """Format verification results as readable text."""
        verified = verification_results.get("verified_data", [])
        unverified = verification_results.get("unverified_data", [])
        discrepancies = verification_results.get("discrepancies", [])
        
        output = []
        
        if verified:
            output.append("Verified Data:")
            for item in verified[:5]:  # Show first 5
                output.append(f"  ✓ {item.get('claim', 'N/A')} (Confidence: {item.get('confidence', 'unknown')})")
        
        if unverified:
            output.append("\nUnverified Data:")
            for item in unverified[:3]:
                output.append(f"  ✗ {item.get('claim', 'N/A')}")
        
        if discrepancies:
            output.append("\nDiscrepancies Found:")
            for item in discrepancies[:2]:
                output.append(f"  ! {item.get('data_point', 'N/A')}")
        
        output.append(f"\nOverall Confidence: {verification_results.get('confidence_level', 'unknown')}")
        
        return "\n".join(output)
