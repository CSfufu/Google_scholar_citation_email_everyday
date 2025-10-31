#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main script to scrape Google Scholar data and send email report
"""

import logging
import json
import os
from datetime import datetime
from scholar_scraper import ScholarScraper
from email_sender import format_html_report, send_email

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def load_config(config_file='config.json'):
    """Load configuration from JSON file."""
    if not os.path.exists(config_file):
        logger.error(f"Configuration file {config_file} not found!")
        return None
    
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    return config


def save_citation_data(data, output_file='citation_data.json'):
    """Save citation data to JSON file."""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Citation data saved to {output_file}")
    except Exception as e:
        logger.error(f"Failed to save citation data: {e}")


def main():
    """Main function to run the citation monitor."""
    
    print("=" * 80)
    print("Google Scholar Citation Monitor")
    print("=" * 80)
    print()
    
    # Load configuration
    logger.info("Loading configuration...")
    config = load_config()
    
    if not config:
        print("❌ Error: Configuration file not found!")
        print("Please create config.json with the following structure:")
        print("""
{
  "user_id": "YOUR_GOOGLE_SCHOLAR_ID",
  "sender_email": "your_email@163.com",
  "sender_password": "your_authorization_code",
  "recipient_email": "recipient@example.com",
  "use_serpapi": true,
  "serpapi_key": "your_serpapi_key_optional"
}
        """)
        return
    
    # Extract configuration
    user_id = config.get('user_id')
    sender_email = config.get('sender_email')
    sender_password = config.get('sender_password')
    recipient_email = config.get('recipient_email')
    use_serpapi = config.get('use_serpapi', False)
    serpapi_key = config.get('serpapi_key')
    
    # Validate configuration
    if not user_id:
        logger.error("Google Scholar user_id not configured!")
        return
    
    if not sender_email or not sender_password:
        logger.error("Email credentials not configured!")
        return
    
    if not recipient_email:
        logger.error("Recipient email not configured!")
        return
    
    if use_serpapi and not serpapi_key:
        logger.error("SerpAPI key not configured but use_serpapi is True!")
        return
    
    # Initialize scraper
    logger.info(f"Initializing scraper for user: {user_id}")
    logger.info(f"Using {'SerpAPI' if use_serpapi else 'scholarly library'}")
    
    try:
        scraper = ScholarScraper(
            user_id=user_id,
            use_serpapi=use_serpapi,
            serpapi_key=serpapi_key,
            max_retries=3,
            retry_delay=5,
            language="en"
        )
    except ValueError as e:
        logger.error(f"Failed to initialize scraper: {e}")
        return
    
    # Fetch citation data
    print()
    logger.info("🔍 Fetching citation data from Google Scholar...")
    citation_data = scraper.get_citation_data()
    
    if not citation_data.get('success'):
        logger.error(f"❌ Failed to fetch citation data: {citation_data.get('error')}")
        return
    
    # Display results
    print()
    print("=" * 80)
    print("✅ Successfully retrieved citation data!")
    print("=" * 80)
    print(f"Name:              {citation_data['name']}")
    print(f"Affiliation:       {citation_data['affiliation']}")
    print(f"Total Citations:   {citation_data['total_citations']}")
    print(f"h-index:           {citation_data['h_index']}")
    print(f"i10-index:         {citation_data['i10_index']}")
    print(f"Publications:      {len(citation_data['publications'])}")
    print("=" * 80)
    print()
    
    # Save citation data
    save_citation_data(citation_data)
    
    # Format email report
    logger.info("Formatting email report...")
    html_content = format_html_report(citation_data)
    
    # Send email
    print()
    logger.info("📧 Sending email report...")
    subject = f"Google Scholar Citation Report - {citation_data['name']} - {datetime.now().strftime('%Y-%m-%d')}"
    
    success = send_email(
        sender_email=sender_email,
        sender_password=sender_password,
        recipient_email=recipient_email,
        subject=subject,
        html_content=html_content
    )
    
    if success:
        print()
        print("=" * 80)
        print("✅ Email sent successfully!")
        print(f"📧 Sent from: {sender_email}")
        print(f"📬 Sent to: {recipient_email}")
        print("=" * 80)
    else:
        print()
        print("=" * 80)
        print("❌ Failed to send email!")
        print("Please check the logs for details.")
        print("=" * 80)


if __name__ == "__main__":
    main()

