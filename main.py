"""Main entry point for the finance-research-agent.

Requires Python 3.9+ (tested with Python 3.14.2)
"""

import logging
import sys
from typing import Optional
from config import LOG_LEVEL, DEFAULT_RECIPIENT_EMAIL
from orchestrator import OrchestratorAgent

# Verify Python version
if sys.version_info < (3, 9):
    logger.error("finance-research-agent requires Python 3.9 or higher")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('financial_agent.log', mode='a', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)


class LLMClient:
    """Client that prefers LangChain ChatOpenAI with DeepSeek and falls back to OpenAI SDK.

    Provides a simple `invoke(prompt)` method used by agents.
    """

    def __init__(self):
        # initialize state
        self.langchain_client = None
        self.client = None
        self._HumanMessage = None

        try:
            from config import DEEPSEEK_API_KEY
        except Exception:
            DEEPSEEK_API_KEY = None

        if not DEEPSEEK_API_KEY:
            logger.warning("DEEPSEEK_API_KEY not set in environment.")
            return

        # Masked debug info (do not log full key)
        try:
            masked = DEEPSEEK_API_KEY
            if len(masked) > 8:
                masked = f"{DEEPSEEK_API_KEY[:4]}...{DEEPSEEK_API_KEY[-4:]}"
            logger.debug(f"DEEPSEEK_API_KEY present (masked): {masked}")
        except Exception:
            logger.debug("DEEPSEEK_API_KEY present (could not mask)")

        # Try to initialize LangChain ChatOpenAI first
        try:
            from langchain_openai import ChatOpenAI
            from langchain_core.messages import HumanMessage

            base_url = "https://api.deepseek.com/v1"
            try:
                self.langchain_client = ChatOpenAI(
                    model="deepseek-chat",
                    temperature=0.7,
                    api_key=DEEPSEEK_API_KEY,
                    base_url=base_url,
                )
                self._HumanMessage = HumanMessage
                logger.info("DeepSeek client initialized via LangChain ChatOpenAI")
                return
            except Exception as e:
                logger.debug(f"LangChain ChatOpenAI initialization failed: {e}")
        except Exception:
            logger.debug("LangChain not available; falling back to OpenAI SDK")

        # Fallback: OpenAI SDK client
        try:
            from openai import OpenAI

            base_url = "https://api.deepseek.com/v1"
            self.client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=base_url)
            logger.info("DeepSeek LLM client initialized via OpenAI SDK")
            # Validate key proactively (lightweight check)
            try:
                self._validate_key()
            except Exception:
                pass
        except ImportError:
            logger.error("openai package not found. Install with: pip install openai")
        except Exception as e:
            logger.error(f"Error initializing DeepSeek client: {e}")

    def invoke(self, prompt: str, model: str = "deepseek-chat", temperature: float = 0.7, max_tokens: int = 4000) -> str:
        """Invoke the configured LLM client (LangChain preferred).

        Returns model's text response or a placeholder on failure.
        """
        # LangChain path
        if self.langchain_client and self._HumanMessage:
            try:
                logger.info(f"Calling DeepSeek via LangChain ChatOpenAI, model={model}")
                # Create a message and call the LangChain chat model
                msg = self._HumanMessage(content=prompt)
                resp = self.langchain_client.invoke([msg])
                # resp is an AIMessage with .content attribute
                if isinstance(resp, str):
                    return resp
                if hasattr(resp, "content"):
                    return resp.content
                return str(resp)
            except Exception as e:
                logger.error(f"LangChain call failed: {e}")

        # OpenAI SDK path
        if self.client:
            try:
                logger.info(f"Calling DeepSeek API with model={model}, temp={temperature}, max_tokens={max_tokens}")
                message = self.client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                response = message.choices[0].message.content
                logger.debug(f"DeepSeek response received ({len(response)} chars)")
                return response
            except Exception as e:
                logger.error(f"Error calling DeepSeek API: {e}")
                return f"Error calling DeepSeek: {str(e)}"

        logger.warning("No LLM client available; returning placeholder response")
        return f"[Placeholder] Response for: {prompt[:100]}..."

    def _validate_key(self) -> bool:
        """Perform a lightweight API call to validate the API key and log result."""
        if not self.client:
            logger.debug("Skipping key validation: OpenAI SDK client not initialized")
            return False

        try:
            resp = self.client.models.list()
            logger.info(f"DeepSeek key validation: OK (models count: {len(getattr(resp, 'data', []))})")
            return True
        except Exception as e:
            msg = str(e)
            if "401" in msg or "authentication" in msg.lower() or "invalid" in msg.lower():
                logger.error(
                    "DeepSeek authentication failed (401). Check your DEEPSEEK_API_KEY:\n"
                    " - Ensure the key in your .env is correct, has no surrounding quotes or whitespace.\n"
                    " - Confirm your DeepSeek account and API key are active/authorized.\n"
                    " - If the key was just created, allow a minute for activation.\n"
                    " - Contact DeepSeek support if the issue persists."
                )
                try:
                    self.client = None
                except Exception:
                    pass
                return False

            logger.warning(f"DeepSeek key validation failed: {e}")
            return False


def run_research_agent(topic: str, recipient_email: Optional[str] = None):
    """
    Run the financial research agent workflow.
    
    Args:
        topic: Research topic
        recipient_email: Email to send report to (optional)
    """
    try:
        logger.info(f"Starting finance-research-agent for topic: {topic}")
        
        # Initialize LLM client
        llm_client = LLMClient()
        
        # Create orchestrator
        orchestrator = OrchestratorAgent(llm_client)
        
        # Use default recipient if not provided
        if not recipient_email:
            recipient_email = DEFAULT_RECIPIENT_EMAIL
        
        # Execute workflow
        results = orchestrator.execute_workflow(topic, recipient_email)
        
        # Log results
        logger.info(f"Workflow status: {results.get('status')}")
        
        if results.get("status") == "completed":
            logger.info("Financial report generated and sent successfully")
        else:
            logger.error(f"Workflow failed: {results.get('error')}")
        
        return results
        
    except Exception as e:
        logger.error(f"Error running research agent: {e}", exc_info=True)
        return {
            "status": "failed",
            "error": str(e)
        }


def main():
    """Main entry point for running the agent from the CLI."""
    import argparse

    parser = argparse.ArgumentParser(description="Run the finance-research-agent")
    parser.add_argument("topic", nargs="?", help="Research topic (optional)")
    parser.add_argument("--no-email", action="store_true", help="Don't send the email report")
    parser.add_argument("--email", default=DEFAULT_RECIPIENT_EMAIL, help="Recipient email address")
    args = parser.parse_args()

    topic = args.topic
    if not topic:
        try:
            topic = input("Enter research topic: ").strip()
        except Exception:
            topic = None

    if not topic:
        logger.info("No topic provided. Exiting.")
        return

    recipient_email = None if args.no_email else args.email

    # Run the workflow
    results = run_research_agent(topic, recipient_email)

    # Log results with structured output
    logger.info("=" * 70)
    logger.info("finance-research-agent - WORKFLOW RESULTS")
    logger.info("=" * 70)
    logger.info(f"Status: {results.get('status', 'unknown')}")
    logger.info(f"Topic: {results.get('topic', topic)}")

    if results.get("stages"):
        stages = results.get("stages", {})

        if "research" in stages:
            research = stages["research"]
            summary = research.get("summary", "N/A")
            logger.info(f"Research Summary: {summary[:150]}")

        if "report_writing" in stages:
            report = stages["report_writing"]
            logger.info(f"Report Word Count: {report.get('word_count', 'N/A')}")
            logger.info(f"Report Valid Length: {report.get('valid_length', 'N/A')}")

        if "email_delivery" in stages:
            email = stages["email_delivery"]
            if email.get("success"):
                logger.info(f"Email Sent: {email.get('recipient')}")
            else:
                logger.warning(f"Email Failed: {email.get('error')}")

    if results.get("error"):
        logger.error(f"Workflow Error: {results.get('error')}")

    logger.info("=" * 70)


if __name__ == "__main__":
    main()
