"""Email Service - Sends generated reports via Gmail."""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any
from config import GMAIL_EMAIL, GMAIL_PASSWORD

logger = logging.getLogger(__name__)


class EmailService:
    """Handles email sending via Gmail."""
    
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 587
    
    @staticmethod
    def send_report(recipient_email: str, subject: str, html_content: str) -> Dict[str, Any]:
        """
        Send financial report via email.
        
        Args:
            recipient_email: Recipient email address
            subject: Email subject
            html_content: HTML report content
        
        Returns:
            Dictionary with send status
        """
        try:
            logger.info(f"Preparing to send email to {recipient_email}")
            
            # Check credentials
            if not GMAIL_EMAIL or not GMAIL_PASSWORD:
                logger.error("Gmail credentials not configured in environment variables")
                return {
                    "success": False,
                    "error": "Gmail credentials not configured. Set GMAIL_EMAIL and GMAIL_PASSWORD."
                }
            
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = GMAIL_EMAIL
            message["To"] = recipient_email
            
            # Attach HTML
            part = MIMEText(html_content, "html")
            message.attach(part)
            
            # Send email
            with smtplib.SMTP(EmailService.SMTP_SERVER, EmailService.SMTP_PORT) as server:
                server.starttls()
                server.login(GMAIL_EMAIL, GMAIL_PASSWORD)
                server.send_message(message)
            
            logger.info(f"Email sent successfully to {recipient_email}")
            
            return {
                "success": True,
                "recipient": recipient_email,
                "subject": subject,
                "message": "Email sent successfully"
            }
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"Gmail authentication failed: {e}")
            return {
                "success": False,
                "error": "Gmail authentication failed. Check email and password."
            }
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {e}")
            return {
                "success": False,
                "error": f"SMTP error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def send_text_report(recipient_email: str, subject: str, text_content: str) -> Dict[str, Any]:
        """
        Send financial report as plain text via email.
        
        Args:
            recipient_email: Recipient email address
            subject: Email subject
            text_content: Plain text report content
        
        Returns:
            Dictionary with send status
        """
        try:
            logger.info(f"Preparing to send text email to {recipient_email}")
            
            # Check credentials
            if not GMAIL_EMAIL or not GMAIL_PASSWORD:
                logger.error("Gmail credentials not configured in environment variables")
                return {
                    "success": False,
                    "error": "Gmail credentials not configured. Set GMAIL_EMAIL and GMAIL_PASSWORD."
                }
            
            # Create message
            message = MIMEMultipart()
            message["Subject"] = subject
            message["From"] = GMAIL_EMAIL
            message["To"] = recipient_email
            
            # Attach text
            part = MIMEText(text_content, "plain")
            message.attach(part)
            
            # Send email
            with smtplib.SMTP(EmailService.SMTP_SERVER, EmailService.SMTP_PORT) as server:
                server.starttls()
                server.login(GMAIL_EMAIL, GMAIL_PASSWORD)
                server.send_message(message)
            
            logger.info(f"Text email sent successfully to {recipient_email}")
            
            return {
                "success": True,
                "recipient": recipient_email,
                "subject": subject,
                "message": "Email sent successfully"
            }
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return {
                "success": False,
                "error": str(e)
            }
