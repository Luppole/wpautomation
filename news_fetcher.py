import feedparser
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import datetime
from config import NEWS_SOURCES, KEYWORDS, FILTER_OPTIONS
import re
import urllib3
import ssl

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class NewsFetcher:
    def __init__(self):
        self.sources = NEWS_SOURCES
        self.keywords = KEYWORDS
        self.filter_options = FILTER_OPTIONS
    
    def fetch_rss_feed(self, url: str) -> List[Dict]:
        """
        Fetch and parse an RSS feed.
        """
        try:
            print(f"Fetching RSS feed: {url}")
            
            # First try to fetch the feed content
            response = requests.get(url, verify=False)
            if response.status_code != 200:
                print(f"Failed to fetch feed: HTTP {response.status_code}")
                return []
            
            # Parse the feed content
            feed = feedparser.parse(response.content)
            
            if feed.bozo:  # Check for parsing errors
                print(f"Warning: Feed parsing issues for {url}: {feed.bozo_exception}")
            
            articles = []
            for entry in feed.entries:
                # Clean and normalize the title and summary
                title = entry.title.strip() if hasattr(entry, 'title') else ''
                summary = entry.summary.strip() if hasattr(entry, 'summary') else ''
                link = entry.link if hasattr(entry, 'link') else ''
                published = entry.get('published', '') if hasattr(entry, 'published') else ''
                source = feed.feed.title if hasattr(feed.feed, 'title') else url
                
                if title and link:  # Only include articles with at least a title and link
                    article = {
                        'title': title,
                        'link': link,
                        'published': published,
                        'summary': summary,
                        'source': source
                    }
                    articles.append(article)
            
            print(f"Successfully fetched {len(articles)} articles from {url}")
            return articles
        except Exception as e:
            print(f"Error fetching RSS feed {url}: {str(e)}")
            return []
    
    def fetch_webpage(self, url: str) -> List[Dict]:
        """
        Fetch and parse a webpage for news articles.
        """
        try:
            print(f"Fetching webpage: {url}")
            response = requests.get(url, verify=False)  # Disable SSL verification
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # This is a basic implementation. You might need to customize
            # the selectors based on the specific website structure
            articles = []
            for article in soup.find_all('article'):
                title = article.find('h2')
                link = article.find('a')
                
                if title and link:
                    articles.append({
                        'title': title.text.strip(),
                        'link': link['href'],
                        'published': datetime.datetime.now().isoformat(),
                        'summary': article.find('p').text.strip() if article.find('p') else '',
                        'source': url
                    })
            
            print(f"Successfully fetched {len(articles)} articles from {url}")
            return articles
        except Exception as e:
            print(f"Error fetching webpage {url}: {str(e)}")
            return []
    
    def apply_date_filter(self, articles: List[Dict]) -> List[Dict]:
        """
        Filter articles based on date range.
        """
        if not self.filter_options['date_range']['enabled']:
            return articles
        
        now = datetime.datetime.now()
        date_range = self.filter_options['date_range']['default']
        
        if date_range == '24h':
            cutoff = now - datetime.timedelta(hours=24)
        elif date_range == '7d':
            cutoff = now - datetime.timedelta(days=7)
        elif date_range == '30d':
            cutoff = now - datetime.timedelta(days=30)
        else:
            return articles
        
        filtered_articles = []
        for article in articles:
            try:
                published = datetime.datetime.strptime(
                    article['published'],
                    '%a, %d %b %Y %H:%M:%S %z'
                )
                if published > cutoff:
                    filtered_articles.append(article)
            except (ValueError, TypeError):
                # If date parsing fails, include the article
                filtered_articles.append(article)
        
        return filtered_articles
    
    def apply_word_count_filter(self, articles: List[Dict]) -> List[Dict]:
        """
        Filter articles based on minimum word count.
        """
        if not self.filter_options['min_word_count']['enabled']:
            return articles
        
        min_words = self.filter_options['min_word_count']['value']
        return [
            article for article in articles
            if len(article['summary'].split()) >= min_words
        ]
    
    def apply_exclude_keywords_filter(self, articles: List[Dict]) -> List[Dict]:
        """
        Filter out articles containing excluded keywords.
        """
        if not self.filter_options['exclude_keywords']['enabled']:
            return articles
        
        exclude_keywords = self.filter_options['exclude_keywords']['keywords']
        return [
            article for article in articles
            if not any(keyword.lower() in article['title'].lower() or
                      keyword.lower() in article['summary'].lower()
                      for keyword in exclude_keywords)
        ]
    
    def filter_articles(self, articles: List[Dict], category: str) -> List[Dict]:
        """
        Apply all filters to articles.
        """
        if not articles:
            print(f"No articles to filter for category: {category}")
            return []
            
        if category not in self.keywords:
            print(f"No keywords defined for category: {category}")
            return articles
        
        print(f"\nFiltering {len(articles)} articles for category: {category}")
        print(f"Keywords for {category}: {self.keywords[category]}")
        
        # Apply keyword filter
        filtered_articles = []
        for article in articles:
            # Check if any keyword is in the title or summary
            if any(keyword.lower() in article['title'].lower() or 
                  keyword.lower() in article['summary'].lower() 
                  for keyword in self.keywords[category]):
                filtered_articles.append(article)
        
        print(f"After keyword filtering: {len(filtered_articles)} articles")
        
        # If no articles match keywords, include all articles
        if not filtered_articles:
            print("No articles matched keywords, including all articles")
            filtered_articles = articles
        
        # Apply additional filters
        filtered_articles = self.apply_date_filter(filtered_articles)
        print(f"After date filtering: {len(filtered_articles)} articles")
        
        filtered_articles = self.apply_word_count_filter(filtered_articles)
        print(f"After word count filtering: {len(filtered_articles)} articles")
        
        filtered_articles = self.apply_exclude_keywords_filter(filtered_articles)
        print(f"After exclude keywords filtering: {len(filtered_articles)} articles")
        
        return filtered_articles
    
    def get_news_digest(self) -> Dict[str, List[Dict]]:
        """
        Fetch and filter news from all sources.
        """
        digest = {}
        
        for category, sources in self.sources.items():
            print(f"\nProcessing category: {category}")
            category_articles = []
            
            for source in sources:
                if source['type'] == 'rss':
                    articles = self.fetch_rss_feed(source['url'])
                else:
                    articles = self.fetch_webpage(source['url'])
                
                category_articles.extend(articles)
            
            print(f"Total articles fetched for {category}: {len(category_articles)}")
            
            # Filter articles for this category
            filtered_articles = self.filter_articles(category_articles, category)
            
            # Sort by published date (newest first)
            filtered_articles.sort(
                key=lambda x: x['published'],
                reverse=True
            )
            
            digest[category] = filtered_articles
            print(f"Final article count for {category}: {len(filtered_articles)}")
        
        return digest 