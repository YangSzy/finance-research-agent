"""finance-research-agent - Professional AI-powered financial report generation."""

__version__ = "1.0.0"
__author__ = "finance-research-agent Team"
__description__ = "Generate professional financial research reports using AI"

from main import run_research_agent, LLMClient
from orchestrator import OrchestratorAgent
from research_agent import ResearchAgent
from fact_check_agent import FactCheckAgent
from report_writer_agent import ReportWriterAgent
from html_editor_agent import HTMLEditorAgent
from email_service import EmailService

__all__ = [
    "run_research_agent",
    "LLMClient",
    "OrchestratorAgent",
    "ResearchAgent",
    "FactCheckAgent",
    "ReportWriterAgent",
    "HTMLEditorAgent",
    "EmailService",
]
