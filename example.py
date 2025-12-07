"""Quick start example for the Financial Research Agent."""

import logging
from main import run_research_agent
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Run a simple example research workflow."""
    
    # Example 1: Basic research without email
    logger.info("="*70)
    logger.info("Example 1: Basic Research (No Email)")
    logger.info("="*70)
    
    topic = "Microsoft Corporation financial analysis"
    logger.info(f"Researching: {topic}")
    
    results = run_research_agent(topic, recipient_email=None)
    
    # Log workflow status
    if results.get("status") == "completed":
        logger.info("Workflow completed successfully!")
        
        # Show research results
        stages = results.get("stages", {})
        
        if "research" in stages:
            research_data = stages["research"]
            logger.info(f"Research Summary: {research_data.get('summary', 'N/A')[:200]}")
        
        if "report_writing" in stages:
            report_data = stages["report_writing"]
            logger.info(f"Report Generated - Word Count: {report_data.get('word_count')}, Valid: {report_data.get('valid_length')}")
        
        if "html_formatting" in stages:
            html_data = stages["html_formatting"]
            if html_data.get("success"):
                logger.info("Report formatted as professional HTML")
    else:
        logger.warning(f"Workflow failed: {results.get('error')}")
    
    # Example 2: Research with specific stock ticker
    logger.info("="*70)
    logger.info("Example 2: Stock Research")
    logger.info("="*70)
    
    stock_topic = "Tesla Inc TSLA stock performance analysis"
    logger.info(f"Researching: {stock_topic}")
    
    results = run_research_agent(stock_topic, recipient_email=None)
    
    if results.get("status") == "completed":
        logger.info("Stock research completed successfully!")
    else:
        logger.warning(f"Research failed: {results.get('error')}")
    
    # Example 3: Sector analysis
    logger.info("="*70)
    logger.info("Example 3: Sector Analysis")
    logger.info("="*70)
    
    sector_topic = "Technology sector trends and market outlook"
    logger.info(f"Researching: {sector_topic}")
    
    results = run_research_agent(sector_topic, recipient_email=None)
    
    if results.get("status") == "completed":
        logger.info("Sector analysis completed successfully!")
        
        # Save results to file for inspection
        with open("example_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        logger.info("Results saved to: example_results.json")
    else:
        logger.warning(f"Analysis failed: {results.get('error')}")


if __name__ == "__main__":
    main()
