import openai
from typing import List, Dict
import hashlib
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ArticleSummarizer:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables. Please set it in .env file")
        
        self.client = openai.OpenAI(api_key=api_key)
        print("OpenAI client initialized successfully")
    
    def is_duplicate(self, article: Dict, seen_articles: List[Dict]) -> bool:
        """
        Check if an article is a duplicate based on content similarity.
        """
        # Create a hash of the article's title and first 100 characters of summary
        content = f"{article['title']}{article['summary'][:100]}"
        article_hash = hashlib.md5(content.encode()).hexdigest()
        
        for seen_article in seen_articles:
            seen_content = f"{seen_article['title']}{seen_article['summary'][:100]}"
            seen_hash = hashlib.md5(seen_content.encode()).hexdigest()
            
            if article_hash == seen_hash:
                return True
        
        return False
    
    def summarize_article(self, article: Dict) -> Dict:
        """
        Generate a concise summary of the article using GPT.
        """
        try:
            prompt = f"""
            Summarize the following news article in a concise way:
            
            Title: {article['title']}
            Content: {article['summary']}
            
            Provide a brief summary (2-3 sentences) that captures the main points.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=150
            )
            
            summary = response.choices[0].message.content.strip()
            
            # Add the AI summary to the article
            article['ai_summary'] = summary
            return article
            
        except Exception as e:
            print(f"Error summarizing article: {str(e)}")
            article['ai_summary'] = article['summary']
            return article
    
    def process_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        Process articles: remove duplicates and add AI summaries.
        """
        seen_articles = []
        processed_articles = []
        
        for article in articles:
            if not self.is_duplicate(article, seen_articles):
                # Add AI summary
                article = self.summarize_article(article)
                processed_articles.append(article)
                seen_articles.append(article)
        
        return processed_articles
    
    def categorize_articles(self, articles: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Categorize articles based on their content using GPT.
        """
        try:
            # Prepare the prompt with all articles
            articles_text = "\n\n".join([
                f"Title: {article['title']}\nSummary: {article['ai_summary']}"
                for article in articles
            ])
            
            prompt = f"""
            Categorize the following news articles into these categories:
            - General News
            - Politics
            - Business
            - Technology
            - Culture
            - Sports
            
            For each article, provide the most appropriate category.
            
            Articles:
            {articles_text}
            
            Format the response as a JSON object with categories as keys and article indices as values.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            # Parse the response and organize articles
            categories = eval(response.choices[0].message.content)
            categorized_articles = {category: [] for category in categories.keys()}
            
            for category, indices in categories.items():
                for idx in indices:
                    if idx < len(articles):
                        categorized_articles[category].append(articles[idx])
            
            return categorized_articles
            
        except Exception as e:
            print(f"Error categorizing articles: {str(e)}")
            # Return all articles in a single category if categorization fails
            return {"General News": articles} 