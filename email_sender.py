#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Email sender module for Google Scholar citation reports
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
import logging

logger = logging.getLogger(__name__)


def format_html_report(citation_data):
    """
    Format citation data into an HTML email report.
    
    Args:
        citation_data: Dictionary containing citation data
        
    Returns:
        HTML string for email body
    """
    if not citation_data.get('success'):
        return f"<p>❌ Unable to retrieve citation data: {citation_data.get('error', 'Unknown error')}</p>"
    
    name = citation_data.get('name', 'Unknown')
    affiliation = citation_data.get('affiliation', 'N/A')
    total_citations = citation_data.get('total_citations', 0)
    h_index = citation_data.get('h_index', 0)
    i10_index = citation_data.get('i10_index', 0)
    timestamp = citation_data.get('timestamp', 'N/A')
    publications = citation_data.get('publications', [])
    
    html = f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                max-width: 900px;
                margin: 0 auto;
                background-color: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
                margin-bottom: 20px;
            }}
            h2 {{
                color: #34495e;
                margin-top: 30px;
                margin-bottom: 15px;
            }}
            .author-info {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
            }}
            .author-info p {{
                margin: 8px 0;
                font-size: 16px;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 15px;
                margin: 20px 0;
            }}
            .stat-card {{
                background-color: #ecf0f1;
                padding: 20px;
                border-radius: 8px;
                text-align: center;
                border-left: 4px solid #3498db;
            }}
            .stat-value {{
                font-size: 32px;
                font-weight: bold;
                color: #e74c3c;
                margin: 10px 0;
            }}
            .stat-label {{
                font-size: 14px;
                color: #7f8c8d;
                text-transform: uppercase;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
                background-color: white;
            }}
            th {{
                background-color: #3498db;
                color: white;
                padding: 12px;
                text-align: left;
                font-weight: 600;
            }}
            td {{
                padding: 12px;
                border-bottom: 1px solid #ddd;
            }}
            tr:hover {{
                background-color: #f8f9fa;
            }}
            .rank {{
                font-weight: bold;
                color: #3498db;
                font-size: 16px;
            }}
            .citation-count {{
                font-weight: bold;
                color: #e74c3c;
                font-size: 16px;
            }}
            .footer {{
                margin-top: 40px;
                padding-top: 20px;
                border-top: 2px solid #ecf0f1;
                text-align: center;
                color: #7f8c8d;
                font-size: 12px;
            }}
            .timestamp {{
                background-color: #f8f9fa;
                padding: 10px;
                border-radius: 5px;
                margin: 15px 0;
                text-align: center;
                color: #555;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 Google Scholar Citation Report</h1>
            
            <div class="timestamp">
                <strong>📅 Report Generated:</strong> {timestamp}
            </div>
            
            <div class="author-info">
                <p><strong>👤 Scholar Name:</strong> {name}</p>
                <p><strong>🏛️ Affiliation:</strong> {affiliation}</p>
            </div>
            
            <h2>📈 Citation Statistics</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">Total Citations</div>
                    <div class="stat-value">{total_citations}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">H-Index</div>
                    <div class="stat-value">{h_index}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">i10-Index</div>
                    <div class="stat-value">{i10_index}</div>
                </div>
            </div>
            
            <h2>📑 Publication Citations (Total: {len(publications)})</h2>
            <table>
                <thead>
                    <tr>
                        <th style="width: 5%;">#</th>
                        <th style="width: 50%;">Title</th>
                        <th style="width: 20%;">Authors</th>
                        <th style="width: 10%;">Year</th>
                        <th style="width: 15%;">Citations</th>
                    </tr>
                </thead>
                <tbody>
    """
    
    for idx, pub in enumerate(publications, 1):
        title = pub.get('title', 'N/A')
        authors = pub.get('authors', 'N/A')
        # Truncate long author lists
        if len(str(authors)) > 50:
            authors = str(authors)[:47] + '...'
        year = pub.get('year', 'N/A')
        citations = pub.get('citations', 0)
        
        html += f"""
                    <tr>
                        <td class="rank">{idx}</td>
                        <td>{title}</td>
                        <td>{authors}</td>
                        <td>{year}</td>
                        <td class="citation-count">{citations}</td>
                    </tr>
        """
    
    html += """
                </tbody>
            </table>
            
            <div class="footer">
                <p>📧 This report was automatically generated by Google Scholar Citation Monitor</p>
                <p>🔗 Data source: Google Scholar</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html


def send_email(sender_email, sender_password, recipient_email, subject, html_content):
    """
    Send email via 163.com SMTP server.
    
    Args:
        sender_email: Sender's 163.com email address
        sender_password: Sender's authorization code
        recipient_email: Recipient's email address
        subject: Email subject
        html_content: HTML content of the email
        
    Returns:
        bool: True if successful, False otherwise
    """
    smtp_server = 'smtp.163.com'
    smtp_port = 465  # SSL port
    
    try:
        logger.info(f"Preparing email from {sender_email} to {recipient_email}")
        
        # Create message
        message = MIMEMultipart('alternative')
        message['From'] = formataddr((Header('Scholar Monitor', 'utf-8').encode(), sender_email))
        message['To'] = formataddr((Header('Recipient', 'utf-8').encode(), recipient_email))
        message['Subject'] = Header(subject, 'utf-8')
        
        # Attach HTML content
        html_part = MIMEText(html_content, 'html', 'utf-8')
        message.attach(html_part)
        
        # Connect and send
        logger.info(f"Connecting to {smtp_server}:{smtp_port}...")
        server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=30)
        
        logger.info("Logging in...")
        server.login(sender_email, sender_password)
        
        logger.info(f"Sending email to {recipient_email}...")
        server.sendmail(sender_email, [recipient_email], message.as_string())
        
        server.quit()
        logger.info("✅ Email sent successfully!")
        
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"❌ Authentication failed: {e}")
        logger.error("Please check your email address and authorization code")
        return False
        
    except smtplib.SMTPException as e:
        logger.error(f"❌ SMTP error: {e}")
        return False
        
    except Exception as e:
        logger.error(f"❌ Error sending email: {e}")
        return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Email sender module - use main.py to send reports")

