"""
Configuration settings for the News Digest Generator.
"""

# News Sources Configuration
NEWS_SOURCES = {
    'general': [
        {
            'name': 'Ynet',
            'url': 'https://www.ynet.co.il/Integration/StoryRss2.xml',
            'type': 'rss'
        },
        {
            'name': 'Walla News',
            'url': 'https://news.walla.co.il/feed/1',
            'type': 'rss'
        },
        {
            'name': 'Israel Hayom',
            'url': 'https://www.israelhayom.co.il/rss/',
            'type': 'rss'
        },
        {
            'name': 'Haaretz',
            'url': 'https://www.haaretz.co.il/cmlink/1.161',
            'type': 'rss'
        }
    ],
    'english': [
        {
            'name': 'The Jerusalem Post',
            'url': 'https://www.jpost.com/Rss/RssFeedsHeadlines.aspx',
            'type': 'rss'
        },
        {
            'name': 'The Times of Israel',
            'url': 'https://www.timesofisrael.com/feed/',
            'type': 'rss'
        },
        {
            'name': 'i24NEWS',
            'url': 'https://www.i24news.tv/en/rss',
            'type': 'rss'
        },
        {
            'name': 'All Israel News',
            'url': 'https://allisrael.com/feed',
            'type': 'rss'
        }
    ],
    'business': [
        {
            'name': 'Globes',
            'url': 'https://www.globes.co.il/webservice/rss/rss',
            'type': 'rss'
        },
        {
            'name': 'Calcalist',
            'url': 'https://www.calcalist.co.il/Integration/StoryRss2.xml',
            'type': 'rss'
        },
        {
            'name': 'TheMarker',
            'url': 'https://www.themarker.com/Integration/StoryRss2.xml',
            'type': 'rss'
        }
    ],
    'politics': [
        {
            'name': 'Israel National News',
            'url': 'https://www.israelnationalnews.com/Rss/RssFeedsHeadlines.aspx',
            'type': 'rss'
        },
        {
            'name': 'Makor Rishon',
            'url': 'https://www.makorrishon.co.il/rss/',
            'type': 'rss'
        },
        {
            'name': 'Srugim',
            'url': 'https://www.srugim.co.il/feed',
            'type': 'rss'
        }
    ]
}

# Keywords for filtering articles
KEYWORDS = {
    'general': [
        'ישראל',
        'ירושלים',
        'תל אביב',
        'חדשות',
        'מדינה',
        'חברה',
        'תרבות',
        'חינוך',
        'בריאות',
        'תחבורה'
    ],
    'english': [
        'Israel',
        'Jerusalem',
        'Tel Aviv',
        'news',
        'politics',
        'society',
        'culture',
        'education',
        'health',
        'transportation'
    ],
    'business': [
        'כלכלה',
        'בורסה',
        'הייטק',
        'סטארט-אפ',
        'עסקים',
        'תעשייה',
        'נדל"ן',
        'תעסוקה',
        'צרכנות',
        'שוק ההון'
    ],
    'politics': [
        'פוליטיקה',
        'כנסת',
        'ממשלה',
        'בחירות',
        'מפלגות',
        'דיפלומטיה',
        'ביטחון',
        'צבא',
        'מדיניות',
        'חוקים'
    ]
}

# Email Configuration
EMAIL_CONFIG = {
    'subject': 'Your Israeli News Digest',
    'schedule': 'daily',  # Options: 'daily', 'weekly', 'custom'
    'time': '08:00',  # 24-hour format
    'max_articles': 10  # Maximum number of articles per category
}

# HTML Template Settings
TEMPLATE_SETTINGS = {
    'title': 'Your Daily Israeli News Digest',
    'header_color': '#2c3e50',
    'article_bg_color': '#f8f9fa',
    'link_color': '#3498db'
}

# Filtering Options
FILTER_OPTIONS = {
    'date_range': {
        'enabled': False,  # Disable date filtering for testing
        'default': '24h',  # Options: '24h', '7d', '30d', 'custom'
        'custom_range': None  # For custom date range
    },
    'min_word_count': {
        'enabled': False,  # Disable word count filtering for testing
        'value': 100
    },
    'exclude_keywords': {
        'enabled': True,
        'keywords': ['sponsored', 'advertisement', 'promotion', 'פרסומת', 'מודעה']
    },
    'language': {
        'enabled': False,  # Disable language filtering for testing
        'default': 'he'  # Default to Hebrew
    }
} 