"""Unit tests for the finance-research-agent."""

import unittest
from unittest.mock import Mock, patch, MagicMock
from research_agent import ResearchAgent
from fact_check_agent import FactCheckAgent
from report_writer_agent import ReportWriterAgent
from html_editor_agent import HTMLEditorAgent
from email_service import EmailService
from orchestrator import OrchestratorAgent


class TestResearchAgent(unittest.TestCase):
    """Test cases for Research Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.agent = ResearchAgent(self.mock_llm)
    
    def test_research_basic(self):
        """Test basic research functionality."""
        self.mock_llm.invoke.return_value = """{
            "summary": "Test summary",
            "findings": "Test findings with financial data"
        }"""
        
        result = self.agent.research("Apple Inc")
        
        self.assertIn("summary", result)
        self.assertIn("findings", result)
        self.mock_llm.invoke.assert_called()
    
    def test_extract_ticker(self):
        """Test ticker extraction from text."""
        ticker = self.agent._extract_ticker("Apple Inc AAPL stock analysis")
        self.assertEqual(ticker, "AAPL")
    
    def test_parse_text_response(self):
        """Test parsing plain text response."""
        response = "Summary line\nMore detailed findings here\nEven more details"
        result = self.agent._parse_text_response(response)
        
        self.assertIn("summary", result)
        self.assertIn("findings", result)


class TestFactCheckAgent(unittest.TestCase):
    """Test cases for Fact-Check Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.agent = FactCheckAgent(self.mock_llm)
    
    def test_verify_findings(self):
        """Test verification of findings."""
        self.mock_llm.invoke.return_value = """
        Verified Data: Revenue increased by 15%
        Unverified Data: Market share estimate
        Confidence: high
        """
        
        result = self.agent.verify("Test findings")
        
        self.assertIn("verified_data", result)
        self.assertIn("unverified_data", result)
        self.assertIn("confidence_level", result)
    
    def test_calculate_confidence(self):
        """Test confidence level calculation."""
        high_response = "verified data verified sources verified claims"
        medium_response = "verified data unverified info"
        low_response = "unverified unverified discrepancy discrepancy"
        
        high_conf = self.agent._calculate_confidence(high_response)
        medium_conf = self.agent._calculate_confidence(medium_response)
        low_conf = self.agent._calculate_confidence(low_response)
        
        self.assertEqual(high_conf, "high")
        self.assertEqual(medium_conf, "medium")
        self.assertEqual(low_conf, "low")


class TestReportWriterAgent(unittest.TestCase):
    """Test cases for Report Writer Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.agent = ReportWriterAgent(self.mock_llm)
    
    def test_write_report(self):
        """Test report writing."""
        report_text = " ".join(["word"] * 850)  # 850 words
        self.mock_llm.invoke.return_value = report_text
        
        result = self.agent.write_report("Test verified facts", "Apple Inc")
        
        self.assertIn("report", result)
        self.assertIn("word_count", result)
        self.assertIn("valid_length", result)
        self.assertTrue(result["valid_length"])
    
    def test_format_report_sections(self):
        """Test parsing report into sections."""
        report = """EXECUTIVE SUMMARY
Executive summary content here

FINANCIAL ANALYSIS
Financial analysis content here

CONCLUSION & OUTLOOK
Conclusion content here"""
        
        sections = self.agent.format_report_sections(report)
        
        self.assertIn("EXECUTIVE SUMMARY", sections)
        self.assertIn("FINANCIAL ANALYSIS", sections)
        self.assertIn("CONCLUSION & OUTLOOK", sections)


class TestHTMLEditorAgent(unittest.TestCase):
    """Test cases for HTML Editor Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.agent = HTMLEditorAgent(self.mock_llm)
    
    def test_format_html(self):
        """Test HTML formatting."""
        html_response = """<!DOCTYPE html>
<html>
<head><style>body { color: blue; }</style></head>
<body><h1>Report</h1><p>Content</p></body>
</html>"""
        
        self.mock_llm.invoke.return_value = html_response
        
        result = self.agent.format_html("Test report", "Test Title")
        
        self.assertIn("html", result)
        self.assertTrue(result["success"])
        self.assertIn("<!DOCTYPE", result["html"])
    
    def test_validate_html(self):
        """Test HTML validation."""
        valid_html = "<html><head></head><body>Content</body></html>"
        invalid_html = "<p>Missing html and body tags</p>"
        
        self.assertTrue(self.agent.validate_html(valid_html))
        self.assertFalse(self.agent.validate_html(invalid_html))


class TestEmailService(unittest.TestCase):
    """Test cases for Email Service."""
    
    @patch('email_service.smtplib.SMTP')
    def test_send_report_no_credentials(self, mock_smtp):
        """Test email sending without credentials."""
        with patch('email_service.GMAIL_EMAIL', ''):
            with patch('email_service.GMAIL_PASSWORD', ''):
                result = EmailService.send_report(
                    "test@example.com",
                    "Test Subject",
                    "<html>Test</html>"
                )
                
                self.assertFalse(result["success"])
                self.assertIn("error", result)


class TestOrchestratorAgent(unittest.TestCase):
    """Test cases for Orchestrator Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.orchestrator = OrchestratorAgent(self.mock_llm)
    
    @patch('orchestrator.ResearchAgent')
    @patch('orchestrator.FactCheckAgent')
    @patch('orchestrator.ReportWriterAgent')
    @patch('orchestrator.HTMLEditorAgent')
    def test_execute_workflow(self, mock_html, mock_report, mock_fact, mock_research):
        """Test complete workflow execution."""
        # Mock agent responses
        mock_research_instance = Mock()
        mock_research_instance.research.return_value = {
            "summary": "Test summary",
            "findings": "Test findings"
        }
        mock_research.return_value = mock_research_instance
        
        mock_fact_instance = Mock()
        mock_fact_instance.verify.return_value = {
            "verified_data": [],
            "confidence_level": "high"
        }
        mock_fact.return_value = mock_fact_instance
        
        mock_report_instance = Mock()
        mock_report_instance.write_report.return_value = {
            "report": "Test report content",
            "word_count": 900,
            "valid_length": True
        }
        mock_report.return_value = mock_report_instance
        
        mock_html_instance = Mock()
        mock_html_instance.format_html.return_value = {
            "html": "<html>Test</html>",
            "success": True
        }
        mock_html.return_value = mock_html_instance
        
        # Execute workflow
        result = self.orchestrator.execute_workflow("Test topic", None)
        
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["topic"], "Test topic")


class TestUtilityFunctions(unittest.TestCase):
    """Test cases for utility functions."""
    
    def test_format_financial_number(self):
        """Test financial number formatting."""
        from utils import format_financial_number
        
        # Test billions
        self.assertEqual(format_financial_number(1_500_000_000, "currency"), "$1.50B")
        
        # Test millions
        self.assertEqual(format_financial_number(50_000_000, "currency"), "$50.00M")
        
        # Test percentage
        result = format_financial_number(15.5, "percentage")
        self.assertIn("15.5", result)
    
    def test_validate_report_length(self):
        """Test report length validation."""
        from utils import validate_report_length
        
        short_report = " ".join(["word"] * 500)
        medium_report = " ".join(["word"] * 900)
        long_report = " ".join(["word"] * 1200)
        
        self.assertFalse(validate_report_length(short_report))
        self.assertTrue(validate_report_length(medium_report))
        self.assertFalse(validate_report_length(long_report))


if __name__ == "__main__":
    unittest.main()
