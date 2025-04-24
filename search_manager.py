from typing import Dict, List, Set
import datetime
import json
import os
import re

class SearchManager:
    def __init__(self):
        self.saved_searches = {}
        self.load_saved_searches()
    
    def load_saved_searches(self):
        """Load saved searches from file."""
        try:
            if os.path.exists('saved_searches.json'):
                with open('saved_searches.json', 'r', encoding='utf-8') as f:
                    self.saved_searches = json.load(f)
        except Exception as e:
            print(f"Error loading saved searches: {e}")
    
    def save_searches(self):
        """Save searches to file."""
        try:
            with open('saved_searches.json', 'w', encoding='utf-8') as f:
                json.dump(self.saved_searches, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving searches: {e}")
    
    def add_saved_search(self, name: str, filters: Dict):
        """Add a new saved search."""
        self.saved_searches[name] = filters
        self.save_searches()
    
    def remove_saved_search(self, name: str):
        """Remove a saved search."""
        if name in self.saved_searches:
            del self.saved_searches[name]
            self.save_searches()
    
    def get_saved_searches(self) -> Dict:
        """Get all saved searches."""
        return self.saved_searches
    
    def parse_date(self, date_str: str) -> datetime.date:
        """Parse date string in various formats."""
        # Try different date formats
        formats = [
            '%Y-%m-%d %H:%M:%S',  # Standard format
            '%a, %d %b %Y %H:%M:%S %z',  # RSS format
            '%Y-%m-%dT%H:%M:%S%z',  # ISO format
            '%d %b %Y %H:%M:%S',  # Simple format
            '%Y-%m-%d'  # Date only
        ]
        
        for fmt in formats:
            try:
                return datetime.datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        # If all formats fail, try to extract date using regex
        date_pattern = r'(\d{4}-\d{2}-\d{2})'
        match = re.search(date_pattern, date_str)
        if match:
            try:
                return datetime.datetime.strptime(match.group(1), '%Y-%m-%d').date()
            except ValueError:
                pass
        
        # If all parsing attempts fail, return current date
        return datetime.date.today()
    
    def filter_articles(self, articles: List[Dict], filters: Dict) -> List[Dict]:
        """Filter articles based on search criteria."""
        filtered_articles = articles.copy()
        
        # Keyword filtering
        if 'keywords' in filters and filters['keywords']:
            keywords = filters['keywords'].lower().split()
            filtered_articles = [
                article for article in filtered_articles
                if any(keyword in article['title'].lower() or 
                      keyword in article['summary'].lower()
                      for keyword in keywords)
            ]
        
        # Source filtering
        if 'sources' in filters and filters['sources']:
            filtered_articles = [
                article for article in filtered_articles
                if article['source'] in filters['sources']
            ]
        
        # Date range filtering
        if 'date_range' in filters:
            start_date = filters['date_range'].get('start')
            end_date = filters['date_range'].get('end')
            
            if start_date:
                start_date = datetime.datetime.strptime(start_date, '%Y-%m-%d').date()
                filtered_articles = [
                    article for article in filtered_articles
                    if self.parse_date(article['published']) >= start_date
                ]
            
            if end_date:
                end_date = datetime.datetime.strptime(end_date, '%Y-%m-%d').date()
                filtered_articles = [
                    article for article in filtered_articles
                    if self.parse_date(article['published']) <= end_date
                ]
        
        # Category filtering
        if 'categories' in filters and filters['categories']:
            filtered_articles = [
                article for article in filtered_articles
                if article.get('category') in filters['categories']
            ]
        
        return filtered_articles 