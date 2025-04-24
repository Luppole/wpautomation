import argparse
import schedule
import time
from datetime import datetime
from news_fetcher import NewsFetcher
from email_sender import EmailSender
from config import EMAIL_CONFIG

def generate_and_send_digest():
    """
    Generate and send the news digest.
    """
    print(f"Generating digest at {datetime.now()}")
    
    # Initialize components
    fetcher = NewsFetcher()
    sender = EmailSender()
    
    # Fetch and filter news
    digest = fetcher.get_news_digest()
    
    # Print the digest for testing
    print("\n=== News Digest Preview ===")
    for category, articles in digest.items():
        print(f"\n{category.upper()} NEWS:")
        for article in articles[:3]:  # Show first 3 articles per category
            print(f"\nTitle: {article['title']}")
            print(f"Source: {article['source']}")
            print(f"Link: {article['link']}")
            print("-" * 50)
    
    # Send email
    if sender.send_digest(digest):
        print("\nDigest sent successfully!")
    else:
        print("\nFailed to send digest.")

def main():
    parser = argparse.ArgumentParser(description="Personalized News Digest Generator")
    parser.add_argument("--schedule", choices=['daily', 'weekly', 'now'],
                      default='now', help="When to send the digest")
    args = parser.parse_args()
    
    # Always generate and display the digest immediately
    generate_and_send_digest()
    
    # If scheduled mode is selected, continue with scheduling
    if args.schedule != 'now':
        if args.schedule == 'daily':
            schedule.every().day.at(EMAIL_CONFIG['time']).do(generate_and_send_digest)
        elif args.schedule == 'weekly':
            schedule.every().monday.at(EMAIL_CONFIG['time']).do(generate_and_send_digest)
        
        print(f"\nDigest scheduled for {args.schedule} delivery at {EMAIL_CONFIG['time']}")
        
        # Run the scheduler
        while True:
            schedule.run_pending()
            time.sleep(60)

if __name__ == "__main__":
    main() 