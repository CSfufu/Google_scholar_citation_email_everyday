# Installation Guide

## Quick Install

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/google-scholar-email-everyday.git
cd google-scholar-email-everyday
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure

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

### 4. Test Run

```bash
python3 main.py
```

### 5. Schedule Daily Runs

```bash
nohup python3 schedule_runner.py > scheduler_output.log 2>&1 &
echo $! > scheduler.pid
```

## Detailed Setup

### Getting Your Google Scholar ID

1. Go to your Google Scholar profile
2. Look at the URL: `https://scholar.google.com/citations?user=YOUR_ID_HERE`
3. Copy the `YOUR_ID_HERE` part
4. Use it as `user_id` in `config.json`

### Getting 163.com Authorization Code

1. Log in to 163.com webmail
2. Go to **Settings** → **POP3/SMTP/IMAP**
3. Enable **SMTP service**
4. Click **Generate Authorization Code**
5. Complete verification
6. Copy the authorization code (NOT your login password)
7. Use it as `sender_password` in `config.json`

### Getting SerpAPI Key (Optional but Recommended)

1. Go to https://serpapi.com/
2. Sign up for a free account
3. Go to dashboard
4. Copy your API key
5. Use it as `serpapi_key` in `config.json`

**Free tier**: 100 searches per month (sufficient for daily use)

### Alternative: Using scholarly Library

If you don't want to use SerpAPI:

1. Set `use_serpapi` to `false` in `config.json`
2. No API key needed
3. May be slower and less reliable

## System Requirements

- **Python**: 3.6 or higher
- **Operating System**: Linux, macOS, or Windows
- **Internet**: Required for API access
- **Email**: 163.com account (or modify code for other providers)

## Dependencies

All dependencies are listed in `requirements.txt`:

- `requests` - HTTP library
- `schedule` - Job scheduling
- `scholarly` - Google Scholar library (optional)

## Troubleshooting

### Import Error

```bash
# If you get import errors, reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Permission Denied

```bash
# Make scripts executable
chmod +x *.py
```

### Email Authentication Failed

- Ensure you're using authorization code, not login password
- Check if SMTP is enabled in 163.com settings
- Verify email address is correct

### SerpAPI Error

- Check API key is correct
- Verify you haven't exceeded quota
- Try using scholarly library instead

## Verification

After installation, verify everything works:

```bash
# Test scraping
python3 -c "from scholar_scraper import ScholarScraper; print('✅ Scraper OK')"

# Test email
python3 -c "from email_sender import send_email; print('✅ Email module OK')"

# Test scheduling
python3 -c "import schedule; print('✅ Schedule OK')"

# Run full test
python3 main.py
```

## Uninstall

```bash
# Stop scheduler if running
kill $(cat scheduler.pid) 2>/dev/null

# Remove directory
cd ..
rm -rf google-scholar-email-everyday
```

## Support

If you encounter issues:

1. Check the [README.md](README.md) for detailed documentation
2. Review [SUMMARY.md](SUMMARY.md) for project overview
3. Open an issue on GitHub

---

**Happy monitoring!** 📊📧🎉

