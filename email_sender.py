import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader
from typing import Dict, List
from config import EMAIL_CONFIG, TEMPLATE_SETTINGS
from datetime import datetime

# Load environment variables
load_dotenv()

class EmailSender:
    def __init__(self):
        self.sender_email = os.getenv('EMAIL_SENDER')
        self.sender_password = os.getenv('EMAIL_PASSWORD')
        self.recipient_email = os.getenv('EMAIL_RECIPIENT')
        
        # Validate email settings
        if not all([self.sender_email, self.sender_password, self.recipient_email]):
            print("Warning: Email settings not properly configured in .env file")
            print("Please set EMAIL_SENDER, EMAIL_PASSWORD, and EMAIL_RECIPIENT")
        
        self.template_env = Environment(loader=FileSystemLoader('templates'))
    
    def create_html_digest(self, digest: Dict[str, List[Dict]]) -> str:
        """
        Create an HTML digest using a template.
        """
        template = self.template_env.get_template('digest_template.html')
        
        # Prepare template data
        template_data = {
            'title': TEMPLATE_SETTINGS['title'],
            'header_color': TEMPLATE_SETTINGS['header_color'],
            'article_bg_color': TEMPLATE_SETTINGS['article_bg_color'],
            'link_color': TEMPLATE_SETTINGS['link_color'],
            'categories': digest,
            'now': datetime.now()  # Add current time for the template
        }
        
        return template.render(**template_data)
    
    def send_digest(self, digest: Dict[str, List[Dict]]) -> bool:
        """
        Send the news digest via email.
        """
        if not all([self.sender_email, self.sender_password, self.recipient_email]):
            print("Cannot send email: Missing email configuration")
            return False
            
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = EMAIL_CONFIG['subject']
            msg['From'] = self.sender_email
            msg['To'] = self.recipient_email
            
            # Create HTML content
            html_content = self.create_html_digest(digest)
            msg.attach(MIMEText(html_content, 'html'))
            
            # Send email
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                print(f"Attempting to connect to Gmail SMTP server...")
                server.login(self.sender_email, self.sender_password)
                print(f"Successfully logged in as {self.sender_email}")
                server.send_message(msg)
                print(f"Email sent to {self.recipient_email}")
            
            return True
        except smtplib.SMTPAuthenticationError:
            print("Error: Email authentication failed. Please check your email and password.")
            print("Note: For Gmail, you need to use an App Password instead of your regular password.")
            print("You can generate an App Password in your Google Account settings under Security > 2-Step Verification > App passwords")
            return False
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False 