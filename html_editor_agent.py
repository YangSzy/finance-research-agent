"""HTML Editor Agent - Formats reports as professional HTML."""

import logging
from typing import Dict, Any
from utils import clean_html, extract_json_from_text

logger = logging.getLogger(__name__)


class HTMLEditorAgent:
    """Handles HTML formatting of financial reports."""
    
    HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Financial Research Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 40px 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #1a5490;
            border-bottom: 3px solid #1a5490;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }}
        h2 {{
            color: #2c7ab8;
            margin-top: 30px;
            margin-bottom: 15px;
            border-left: 4px solid #2c7ab8;
            padding-left: 15px;
        }}
        h3 {{
            color: #444;
            margin-top: 20px;
            margin-bottom: 10px;
        }}
        p {{
            margin-bottom: 15px;
            text-align: justify;
        }}
        ul, ol {{
            margin: 15px 0;
            padding-left: 30px;
        }}
        li {{
            margin-bottom: 8px;
        }}
        .metric {{
            background-color: #f0f7ff;
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #2c7ab8;
            border-radius: 4px;
        }}
        .highlight {{
            background-color: #fff3cd;
            padding: 2px 6px;
            border-radius: 3px;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            font-size: 0.9em;
            color: #666;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th {{
            background-color: #1a5490;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
    </style>
</head>
<body>
    <div class="container">
        {content}
    </div>
</body>
</html>"""

    def __init__(self, llm_client):
        """
        Initialize HTML Editor Agent.
        
        Args:
            llm_client: Language model client (DeepSeek)
        """
        self.llm_client = llm_client
        self.system_prompt = """You are an HTML formatting specialist for financial reports.

Your task:
1. Convert the provided plain text financial report into professional HTML format
2. Apply proper HTML structure with semantic tags (h1, h2, h3, p, ul, li)
3. Use professional styling appropriate for financial reports:
   - Clear section headings with proper hierarchy
   - Readable font and spacing
   - Professional color scheme (dark text on light background)
   - Proper formatting for numbers and percentages
4. Maintain all content exactly as provided - do not modify text, numbers, or analysis
5. Ensure the HTML is well-formed and renders properly in email clients
6. Include inline CSS for styling (email-safe)

Return the complete HTML document ready for email delivery."""

    def format_html(self, report_text: str, title: str = "Financial Research Report") -> Dict[str, Any]:
        """
        Convert plain text report to professional HTML.
        
        Args:
            report_text: Plain text report
            title: Report title
        
        Returns:
            Dictionary with HTML content
        """
        try:
            logger.info("Starting HTML formatting")
            
            # Query LLM to format as HTML
            html_prompt = f"""Convert this financial report to professional HTML format with proper structure and styling:

{report_text}

Return ONLY the complete HTML document, ready for email delivery."""
            
            response = self.llm_client.invoke(html_prompt)
            
            # Clean HTML
            html_content = clean_html(response)
            
            # Ensure it has proper structure
            if "<!DOCTYPE" not in html_content and "<html>" not in html_content.lower():
                html_content = self._wrap_in_template(html_content, title)
            
            logger.info("HTML formatting completed successfully")
            
            return {
                "html": html_content,
                "title": title,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error during HTML formatting: {e}")
            return {
                "html": self._create_error_html(str(e)),
                "title": title,
                "success": False,
                "error": str(e)
            }
    
    def _wrap_in_template(self, content: str, title: str = "Report") -> str:
        """Wrap content in HTML template."""
        return self.HTML_TEMPLATE.format(
            content=f"<h1>{title}</h1>\n{content}"
        )
    
    def _create_error_html(self, error_message: str) -> str:
        """Create error HTML."""
        return f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .error {{ color: #d32f2f; padding: 20px; background-color: #ffebee; border-radius: 4px; }}
    </style>
</head>
<body>
    <div class="error">
        <h2>Error Generating Report</h2>
        <p>{error_message}</p>
    </div>
</body>
</html>"""
    
    def validate_html(self, html: str) -> bool:
        """
        Validate HTML structure.
        
        Args:
            html: HTML content to validate
        
        Returns:
            Boolean indicating if HTML is valid
        """
        required_tags = ["<html", "</html>", "<body", "</body>"]
        
        html_lower = html.lower()
        return all(tag in html_lower for tag in required_tags)
