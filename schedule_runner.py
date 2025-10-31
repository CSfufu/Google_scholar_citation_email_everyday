#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scheduled runner for Google Scholar Citation Monitor
Alternative to crontab for environments without cron
"""

import time
import schedule
import logging
import subprocess
import sys
from datetime import datetime

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def run_monitor():
    """Run the citation monitor."""
    logger.info("=" * 80)
    logger.info(f"Starting scheduled run at {datetime.now()}")
    logger.info("=" * 80)
    
    try:
        # Run main.py
        result = subprocess.run(
            ['python3', 'main.py'],
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
        )
        
        if result.returncode == 0:
            logger.info("✅ Monitor run completed successfully")
            logger.info(result.stdout)
        else:
            logger.error("❌ Monitor run failed")
            logger.error(result.stderr)
            
    except subprocess.TimeoutExpired:
        logger.error("❌ Monitor run timed out (5 minutes)")
    except Exception as e:
        logger.error(f"❌ Error running monitor: {e}")
    
    logger.info("=" * 80)
    logger.info(f"Scheduled run completed at {datetime.now()}")
    logger.info("=" * 80)
    logger.info("")


def main():
    """Main function to set up and run the scheduler."""
    
    print("=" * 80)
    print("Google Scholar Citation Monitor - Scheduler")
    print("=" * 80)
    print()
    print("This script will run the citation monitor at scheduled times.")
    print()
    print("Current schedule:")
    print("  - Every day at 09:00")
    print()
    print("Press Ctrl+C to stop the scheduler")
    print("=" * 80)
    print()
    
    # Schedule job - Every day at 09:00
    schedule.every().day.at("09:00").do(run_monitor)
    
    logger.info("Scheduler started")
    logger.info("Scheduled time: 09:00 daily")
    logger.info(f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Next run will be at: {schedule.next_run()}")
    
    print(f"✅ Scheduler is running")
    print(f"⏰ Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📅 Next run: {schedule.next_run()}")
    print()
    print("Waiting for scheduled time...")
    print()
    
    # Keep running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print()
        print("=" * 80)
        print("Scheduler stopped by user")
        print("=" * 80)
        logger.info("Scheduler stopped by user")


if __name__ == "__main__":
    main()

