# Google Scholar Email Everyday

Automatically scrape Google Scholar citation data and send daily email reports.

## Features

- 📊 **Automatic Data Collection**: Fetch citation data from Google Scholar
- 📧 **Email Reports**: Send beautiful HTML email reports
- ⏰ **Daily Scheduling**: Run automatically every day at 09:00
- 🔄 **Multiple Data Sources**: Support both SerpAPI and scholarly library
- 📈 **Comprehensive Metrics**: Track total citations, h-index, i10-index, and per-paper citations

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure

Copy the example configuration file and edit it:

```bash
cp config.json.example config.json
```

Edit `config.json` with your information:

```json
{
  "user_id": "YOUR_GOOGLE_SCHOLAR_ID",
  "sender_email": "your_email@163.com",
  "sender_password": "your_163_authorization_code",
  "recipient_email": "recipient@example.com",
  "use_serpapi": true,
  "serpapi_key": "your_serpapi_key_optional"
}
```

**Configuration Fields:**

- `user_id`: Your Google Scholar user ID (found in your profile URL)
- `sender_email`: Your 163.com email address
- `sender_password`: 163.com authorization code (NOT your login password)
- `recipient_email`: Email address to receive reports
- `use_serpapi`: Whether to use SerpAPI (recommended for reliability)
- `serpapi_key`: Your SerpAPI key (get free tier at https://serpapi.com/ and can get 250 searches monthly)

#### Getting 163.com Authorization Code

1. Log in to 163.com webmail
2. Go to Settings → POP3/SMTP/IMAP
3. Enable SMTP service
4. Generate authorization code
5. Use this code (not your login password) in `config.json`

### 3. Run

#### Run Once (Test)

```bash
python3 main.py
```

#### Run Daily at 09:00 (Scheduled)

```bash
# Start scheduler in background
nohup python3 schedule_runner.py > scheduler_output.log 2>&1 &

# Save process ID
echo $! > scheduler.pid
```

## Usage

### Manual Run

```bash
python3 main.py
```

This will:
1. Fetch citation data from Google Scholar
2. Generate an HTML email report
3. Send the email to the configured recipient
4. Save data to `citation_data.json`

### Scheduled Run

```bash
# Start scheduler
nohup python3 schedule_runner.py > scheduler_output.log 2>&1 &
echo $! > scheduler.pid

# Check status
ps -p $(cat scheduler.pid)

# View logs
tail -f scheduler.log

# Stop scheduler
kill $(cat scheduler.pid) && rm scheduler.pid
```

## Email Report Contents

The email report includes:

### Scholar Information
- 👤 Name
- 🏛️ Affiliation
- 🔗 Google Scholar profile link

### Citation Statistics
- 📈 Total Citations (highlighted)
- 📊 H-Index
- 📊 i10-Index

### Publications Table
- Ranking
- Paper title
- Authors
- Publication year
- Citation count

All publications are sorted by citation count (descending).

## Configuration Options

### Modify Schedule Time

Edit `schedule_runner.py`, line 79:

```python
# Current: Every day at 09:00
schedule.every().day.at("09:00").do(run_monitor)

# Change to other times:
schedule.every().day.at("08:00").do(run_monitor)  # 8:00 AM
schedule.every().day.at("12:00").do(run_monitor)  # 12:00 PM
schedule.every().day.at("20:00").do(run_monitor)  # 8:00 PM
```

### Add Multiple Schedule Times

```python
schedule.every().day.at("09:00").do(run_monitor)  # 9:00 AM
schedule.every().day.at("18:00").do(run_monitor)  # 6:00 PM
```

### Use scholarly Library Instead of SerpAPI

In `config.json`:

```json
{
  "use_serpapi": false
}
```

Note: scholarly library is free but may be less reliable and slower than SerpAPI.

## Project Structure

```
google_scholar_email_everyday/
├── main.py                 # Main program
├── scholar_scraper.py      # Data scraping module
├── email_sender.py         # Email sending module
├── schedule_runner.py      # Scheduling module
├── config.json.example     # Example configuration
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore file
└── README.md              # This file
```

## Troubleshooting

### Email Sending Fails

**Problem**: Authentication error or connection timeout

**Solution**:
1. Ensure you're using the authorization code, not login password
2. Check network connection
3. Verify SMTP service is enabled in 163.com settings

### Data Scraping Fails

**Problem**: SerpAPI returns error

**Solution**:
1. Check API key is correct
2. Verify API quota (free tier: 100 searches/month)
3. Check network connection
4. Try using scholarly library instead

### Scheduler Not Running

**Problem**: Process not found

**Solution**:
```bash
# Check if running
ps aux | grep schedule_runner

# Restart
nohup python3 schedule_runner.py > scheduler_output.log 2>&1 &
echo $! > scheduler.pid
```

## Requirements

- Python 3.6+
- Internet connection
- 163.com email account
- Google Scholar profile
- SerpAPI key (optional but recommended)

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

If you encounter any issues:
1. Check the logs: `tail -f scheduler.log`
2. Test manual run: `python3 main.py`
3. Verify configuration in `config.json`
4. Check network connectivity

## Acknowledgments

- [SerpAPI](https://serpapi.com/) for providing Google Scholar API
- [scholarly](https://github.com/scholarly-python-package/scholarly) library for alternative scraping method

---

**Happy monitoring!** 📊📧🎉

