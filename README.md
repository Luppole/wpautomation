# Personalized News Digest Generator

A Python application that creates personalized news digests from your favorite sources and delivers them via email.

## Features

- Fetch news from multiple RSS feeds and websites
- Filter articles based on keywords and topics
- Generate a beautifully formatted HTML digest
- Send digests via email on a schedule
- Support for multiple news sources
- Customizable filtering rules

## Setup

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file with your email settings:
   ```
   EMAIL_SENDER=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   EMAIL_RECIPIENT=recipient@email.com
   ```

## Configuration

Edit `config.py` to:
- Add your preferred news sources
- Set up filtering keywords
- Configure digest schedule
- Customize email settings

## Usage

Run the main script:
```bash
python news_digest.py
```

For scheduled delivery, use:
```bash
python news_digest.py --schedule daily
```

## Project Structure

- `news_digest.py`: Main script
- `config.py`: Configuration settings
- `news_fetcher.py`: News fetching utilities
- `email_sender.py`: Email delivery functionality
- `templates/`: HTML templates for digest formatting

## Requirements

- Python 3.8+
- Gmail account (for sending emails)
- Internet connection

## License

MIT 