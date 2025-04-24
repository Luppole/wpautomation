import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QPushButton, QLabel, QComboBox, 
                           QTextEdit, QTabWidget, QScrollArea, QFrame,
                           QProgressBar, QLineEdit, QDateEdit, QCheckBox,
                           QDialog, QListWidget, QInputDialog, QToolTip,
                           QMenu, QAction)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QDate, QPoint
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon, QCursor
from news_fetcher import NewsFetcher
from email_sender import EmailSender
from search_manager import SearchManager
from config import NEWS_SOURCES, KEYWORDS, FILTER_OPTIONS, EMAIL_CONFIG
from styles import STYLE_SHEET, FONTS, COLORS
from typing import Dict, List
import datetime
import re
import json
import os

class AdvancedSearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("חיפוש מתקדם")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        # Keywords
        layout.addWidget(QLabel("מילות מפתח:"))
        self.keywords = QLineEdit()
        layout.addWidget(self.keywords)
        
        # Sources
        layout.addWidget(QLabel("מקורות:"))
        self.sources = QListWidget()
        self.sources.setSelectionMode(QListWidget.MultiSelection)
        for source in NEWS_SOURCES.keys():
            self.sources.addItem(source)
        layout.addWidget(self.sources)
        
        # Date range
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("מ:"))
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-7))
        date_layout.addWidget(self.start_date)
        
        date_layout.addWidget(QLabel("עד:"))
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        date_layout.addWidget(self.end_date)
        layout.addLayout(date_layout)
        
        # Save search
        self.save_search = QCheckBox("שמור חיפוש")
        layout.addWidget(self.save_search)
        
        # Buttons
        button_layout = QHBoxLayout()
        search_btn = QPushButton("חפש")
        search_btn.clicked.connect(self.accept)
        button_layout.addWidget(search_btn)
        
        cancel_btn = QPushButton("ביטול")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
    
    def get_filters(self) -> Dict:
        """Get search filters from dialog."""
        filters = {
            'keywords': self.keywords.text(),
            'sources': [item.text() for item in self.sources.selectedItems()],
            'date_range': {
                'start': self.start_date.date().toString('yyyy-MM-dd'),
                'end': self.end_date.date().toString('yyyy-MM-dd')
            }
        }
        return filters

class NewsDigestGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("מאגד חדשות ישראלי")
        self.setMinimumSize(1000, 800)
        
        # Initialize components
        self.fetcher = NewsFetcher()
        self.sender = EmailSender()
        self.search_manager = SearchManager()
        
        # Initialize article management
        self.read_articles = set()
        self.bookmarked_articles = set()
        self.article_history = []
        self.load_article_state()
        
        # Initialize dark mode
        self.dark_mode = False
        
        # Apply stylesheet
        self.setStyleSheet(STYLE_SHEET)
        
        # Create main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Create header
        header = QLabel("מאגד חדשות ישראלי")
        header.setObjectName("header")
        header.setFont(QFont(*FONTS['header']))
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        
        # Create search and filter panel
        search_panel = QWidget()
        search_layout = QHBoxLayout(search_panel)
        
        # Search bar
        self.search_bar = QLineEdit()
        self.search_bar.setObjectName("searchBar")
        self.search_bar.setPlaceholderText("חיפוש כתבות...")
        self.search_bar.setFont(QFont(*FONTS['search']))
        self.search_bar.textChanged.connect(self.filter_articles)
        search_layout.addWidget(self.search_bar)
        
        # Advanced search button
        advanced_search_btn = QPushButton("חיפוש מתקדם")
        advanced_search_btn.clicked.connect(self.show_advanced_search)
        search_layout.addWidget(advanced_search_btn)
        
        # Saved searches
        self.saved_searches = QComboBox()
        self.saved_searches.addItem("חיפושים שמורים")
        self.saved_searches.currentTextChanged.connect(self.load_saved_search)
        search_layout.addWidget(self.saved_searches)
        
        # Date range filters
        date_filter = QWidget()
        date_layout = QHBoxLayout(date_filter)
        
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-7))
        self.start_date.dateChanged.connect(self.filter_articles)
        date_layout.addWidget(QLabel("מ:"))
        date_layout.addWidget(self.start_date)
        
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.dateChanged.connect(self.filter_articles)
        date_layout.addWidget(QLabel("עד:"))
        date_layout.addWidget(self.end_date)
        
        search_layout.addWidget(date_filter)
        
        # Dark mode toggle
        self.dark_mode_btn = QPushButton("🌙")
        self.dark_mode_btn.setObjectName("darkModeBtn")
        self.dark_mode_btn.clicked.connect(self.toggle_dark_mode)
        search_layout.addWidget(self.dark_mode_btn)
        
        layout.addWidget(search_panel)
        
        # Create control panel
        control_panel = QWidget()
        control_layout = QHBoxLayout(control_panel)
        
        # Add refresh button
        refresh_btn = QPushButton("רענן חדשות")
        refresh_btn.setFont(QFont(*FONTS['button']))
        refresh_btn.clicked.connect(self.refresh_news)
        control_layout.addWidget(refresh_btn)
        
        # Add view options
        view_options = QComboBox()
        view_options.addItems(["תצוגת רשימה", "תצוגת רשת"])
        view_options.currentTextChanged.connect(self.change_view_mode)
        control_layout.addWidget(view_options)
        
        # Add sort options
        sort_options = QComboBox()
        sort_options.addItems(["תאריך", "מקור", "כותרת"])
        sort_options.currentTextChanged.connect(self.sort_articles)
        control_layout.addWidget(sort_options)
        
        layout.addWidget(control_panel)
        
        # Add progress bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        
        # Create tab widget for categories
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # Create tabs for each category
        for category in NEWS_SOURCES.keys():
            tab = QWidget()
            tab_layout = QVBoxLayout(tab)
            
            # Create scroll area for articles
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            
            # Create widget to hold articles
            articles_widget = QWidget()
            articles_layout = QVBoxLayout(articles_widget)
            articles_layout.setAlignment(Qt.AlignTop)
            
            scroll.setWidget(articles_widget)
            tab_layout.addWidget(scroll)
            
            # Translate category name to Hebrew
            hebrew_category = self.translate_category(category)
            self.tab_widget.addTab(tab, hebrew_category)
        
        # Set up timer for scheduled updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_news)
        
        # Initial news fetch
        self.refresh_news()
        
        # Update saved searches
        self.update_saved_searches()
    
    def show_advanced_search(self):
        """Show advanced search dialog."""
        dialog = AdvancedSearchDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            filters = dialog.get_filters()
            if dialog.save_search.isChecked():
                name, ok = QInputDialog.getText(self, "שמור חיפוש", "שם החיפוש:")
                if ok and name:
                    self.search_manager.add_saved_search(name, filters)
                    self.update_saved_searches()
            self.apply_filters(filters)
    
    def update_saved_searches(self):
        """Update saved searches combo box."""
        self.saved_searches.clear()
        self.saved_searches.addItem("חיפושים שמורים")
        for name in self.search_manager.get_saved_searches().keys():
            self.saved_searches.addItem(name)
    
    def load_saved_search(self, name: str):
        """Load a saved search."""
        if name != "חיפושים שמורים":
            filters = self.search_manager.get_saved_searches().get(name)
            if filters:
                self.apply_filters(filters)
    
    def apply_filters(self, filters: Dict):
        """Apply search filters to articles."""
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            scroll = tab.findChild(QScrollArea)
            articles_widget = scroll.widget()
            
            # Get all articles
            articles = []
            for i in range(articles_widget.layout().count()):
                article_widget = articles_widget.layout().itemAt(i).widget()
                if isinstance(article_widget, QFrame):
                    article_data = article_widget.property("article_data")
                    if article_data:
                        articles.append(article_data)
            
            # Filter articles
            filtered_articles = self.search_manager.filter_articles(articles, filters)
            
            # Update UI
            for i in reversed(range(articles_widget.layout().count())):
                articles_widget.layout().itemAt(i).widget().setParent(None)
            
            for article in filtered_articles:
                article_widget = self.create_article_widget(article)
                articles_widget.layout().addWidget(article_widget)
    
    def create_article_widget(self, article: Dict) -> QWidget:
        """Create a widget for displaying an article."""
        article_widget = QFrame()
        article_widget.setObjectName("article")
        article_widget.setProperty("article_data", article)
        article_layout = QVBoxLayout(article_widget)
        
        # Title
        title = QLabel(article['title'])
        title.setObjectName("title")
        title.setFont(QFont(*FONTS['title']))
        title.setWordWrap(True)
        title.setTextFormat(Qt.RichText)
        title.setOpenExternalLinks(True)
        title.setText(f'<a href="{article["link"]}">{article["title"]}</a>')
        
        # Set RTL
        title.setProperty("rtl", "true")
        article_widget.setLayoutDirection(Qt.RightToLeft)
        
        article_layout.addWidget(title)
        
        # Source and date
        meta = QLabel(f"מקור: {article['source']} | {article['published']}")
        meta.setObjectName("meta")
        meta.setFont(QFont(*FONTS['meta']))
        meta.setProperty("rtl", "true")
        article_layout.addWidget(meta)
        
        # Summary
        if article['summary']:
            summary = QLabel(article['summary'])
            summary.setObjectName("summary")
            summary.setFont(QFont(*FONTS['summary']))
            summary.setWordWrap(True)
            summary.setProperty("rtl", "true")
            article_layout.addWidget(summary)
        
        # Article management buttons
        button_layout = QHBoxLayout()
        
        # Bookmark button
        bookmark_btn = QPushButton("🔖")
        bookmark_btn.setObjectName("bookmarkBtn")
        bookmark_btn.setProperty("article_id", article['link'])
        bookmark_btn.clicked.connect(lambda: self.toggle_bookmark(article['link']))
        if article['link'] in self.bookmarked_articles:
            bookmark_btn.setText("📑")
        button_layout.addWidget(bookmark_btn)
        
        # Mark as read button
        read_btn = QPushButton("✓")
        read_btn.setObjectName("readBtn")
        read_btn.setProperty("article_id", article['link'])
        read_btn.clicked.connect(lambda: self.toggle_read(article['link']))
        if article['link'] in self.read_articles:
            read_btn.setText("✓")
            article_widget.setProperty("read", "true")
        button_layout.addWidget(read_btn)
        
        # Share button
        share_btn = QPushButton("📤")
        share_btn.setObjectName("shareBtn")
        share_btn.clicked.connect(lambda: self.share_article(article))
        button_layout.addWidget(share_btn)
        
        # Add tooltip for buttons
        bookmark_btn.setToolTip("שמור למועדפים")
        read_btn.setToolTip("סמן כנקרא")
        share_btn.setToolTip("שתף כתבה")
        
        article_layout.addLayout(button_layout)
        
        # Add separator
        line = QFrame()
        line.setObjectName("separator")
        article_layout.addWidget(line)
        
        # Add tooltip for article
        article_widget.setToolTip(f"לחץ לפתיחת הכתבה: {article['title']}")
        
        return article_widget
    
    def share_article(self, article: Dict):
        """Share article via system share dialog."""
        # Create a menu for sharing options
        menu = QMenu(self)
        
        # Add sharing options
        copy_link = QAction("העתק קישור", self)
        copy_link.triggered.connect(lambda: self.copy_to_clipboard(article['link']))
        menu.addAction(copy_link)
        
        copy_title = QAction("העתק כותרת", self)
        copy_title.triggered.connect(lambda: self.copy_to_clipboard(article['title']))
        menu.addAction(copy_title)
        
        # Show menu at cursor position
        menu.exec_(QCursor.pos())

    def copy_to_clipboard(self, text: str):
        """Copy text to clipboard."""
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        self.statusBar().showMessage("הטקסט הועתק ללוח", 2000)
    
    def translate_category(self, category: str) -> str:
        """Translate category name to Hebrew."""
        translations = {
            'general': 'כללי',
            'politics': 'פוליטיקה',
            'business': 'כלכלה',
            'technology': 'טכנולוגיה',
            'sports': 'ספורט',
            'entertainment': 'בידור',
            'health': 'בריאות',
            'science': 'מדע',
            'world': 'עולם'
        }
        return translations.get(category.lower(), category)
    
    def load_article_state(self):
        """Load saved article state from file."""
        try:
            if os.path.exists('article_state.json'):
                with open('article_state.json', 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    self.read_articles = set(state.get('read', []))
                    self.bookmarked_articles = set(state.get('bookmarked', []))
                    self.article_history = state.get('history', [])
        except Exception as e:
            print(f"Error loading article state: {e}")
    
    def save_article_state(self):
        """Save article state to file."""
        try:
            state = {
                'read': list(self.read_articles),
                'bookmarked': list(self.bookmarked_articles),
                'history': self.article_history
            }
            with open('article_state.json', 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving article state: {e}")
    
    def toggle_dark_mode(self):
        """Toggle dark mode on/off."""
        self.dark_mode = not self.dark_mode
        self.setProperty("darkMode", self.dark_mode)
        self.style().unpolish(self)
        self.style().polish(self)
        self.dark_mode_btn.setText("☀️" if self.dark_mode else "🌙")
    
    def filter_articles(self):
        """Filter articles based on search text and date range."""
        search_text = self.search_bar.text().lower()
        start_date = self.start_date.date().toPyDate()
        end_date = self.end_date.date().toPyDate()
        
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            scroll = tab.findChild(QScrollArea)
            articles_widget = scroll.widget()
            
            for i in range(articles_widget.layout().count()):
                article_widget = articles_widget.layout().itemAt(i).widget()
                if isinstance(article_widget, QFrame):
                    article_data = article_widget.property("article_data")
                    if article_data:
                        # Check if article matches search criteria
                        matches_search = (search_text in article_data['title'].lower() or 
                                       search_text in article_data['summary'].lower())
                        
                        # Check if article is within date range
                        try:
                            article_date = self.search_manager.parse_date(article_data['published'])
                            matches_date = start_date <= article_date <= end_date
                        except Exception as e:
                            print(f"Error parsing date: {e}")
                            matches_date = True  # Show article if date parsing fails
                        
                        # Show/hide article based on filters
                        article_widget.setVisible(matches_search and matches_date)
        
        # Update article count
        self.update_article_count()

    def update_article_count(self):
        """Update the article count display."""
        total_articles = 0
        visible_articles = 0
        
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            scroll = tab.findChild(QScrollArea)
            articles_widget = scroll.widget()
            
            for i in range(articles_widget.layout().count()):
                article_widget = articles_widget.layout().itemAt(i).widget()
                if isinstance(article_widget, QFrame):
                    total_articles += 1
                    if article_widget.isVisible():
                        visible_articles += 1
        
        self.statusBar().showMessage(f"מציג {visible_articles} מתוך {total_articles} כתבות")
    
    def sort_articles(self, sort_by):
        """Sort articles by the selected criteria."""
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            scroll = tab.findChild(QScrollArea)
            articles_widget = scroll.widget()
            
            # Get all articles
            articles = []
            for i in range(articles_widget.layout().count()):
                article_widget = articles_widget.layout().itemAt(i).widget()
                if isinstance(article_widget, QFrame):
                    article_data = article_widget.property("article_data")
                    if article_data:
                        articles.append((article_widget, article_data))
            
            # Sort articles
            if sort_by == "תאריך":
                articles.sort(key=lambda x: x[1]['published'], reverse=True)
            elif sort_by == "מקור":
                articles.sort(key=lambda x: x[1]['source'])
            elif sort_by == "כותרת":
                articles.sort(key=lambda x: x[1]['title'])
            
            # Reorder articles in layout
            for article_widget, _ in articles:
                articles_widget.layout().removeWidget(article_widget)
                articles_widget.layout().addWidget(article_widget)
    
    def change_view_mode(self, mode):
        """Change between list and grid view."""
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            scroll = tab.findChild(QScrollArea)
            articles_widget = scroll.widget()
            
            if mode == "תצוגת רשת":
                articles_widget.layout().setSpacing(10)
                articles_widget.layout().setContentsMargins(10, 10, 10, 10)
            else:
                articles_widget.layout().setSpacing(5)
                articles_widget.layout().setContentsMargins(5, 5, 5, 5)
    
    def toggle_bookmark(self, article_id):
        """Toggle bookmark status for an article."""
        if article_id in self.bookmarked_articles:
            self.bookmarked_articles.remove(article_id)
        else:
            self.bookmarked_articles.add(article_id)
        self.save_article_state()
        self.refresh_news()  # Refresh to update UI
    
    def toggle_read(self, article_id):
        """Toggle read status for an article."""
        if article_id in self.read_articles:
            self.read_articles.remove(article_id)
        else:
            self.read_articles.add(article_id)
            # Add to history
            if article_id not in self.article_history:
                self.article_history.append(article_id)
                if len(self.article_history) > 100:  # Keep last 100 articles
                    self.article_history.pop(0)
        self.save_article_state()
        self.refresh_news()  # Refresh to update UI
    
    def refresh_news(self):
        """Fetch and display news articles."""
        self.progress.setVisible(True)
        self.progress.setValue(0)
        
        try:
            # Fetch articles
            digest = self.fetcher.get_news_digest()
            self.progress.setValue(50)
            
            # Update each category tab
            for i, (category, articles) in enumerate(digest.items()):
                tab = self.tab_widget.widget(i)
                scroll = tab.findChild(QScrollArea)
                articles_widget = scroll.widget()
                
                # Clear existing articles
                for i in reversed(range(articles_widget.layout().count())): 
                    articles_widget.layout().itemAt(i).widget().setParent(None)
                
                # Add new articles with animation
                for article in articles[:10]:  # Show top 10 articles
                    article_widget = self.create_article_widget(article)
                    articles_widget.layout().addWidget(article_widget)
                    
                    # Add fade-in animation
                    animation = QPropertyAnimation(article_widget, b"windowOpacity")
                    animation.setDuration(500)
                    animation.setStartValue(0)
                    animation.setEndValue(1)
                    animation.setEasingCurve(QEasingCurve.InOutQuad)
                    animation.start()
            
            self.progress.setValue(100)
            self.statusBar().showMessage("החדשות עודכנו בהצלחה", 2000)
        except Exception as e:
            self.statusBar().showMessage(f"שגיאה בטעינת חדשות: {str(e)}", 5000)
        finally:
            self.progress.setVisible(False)
            self.update_article_count()

def main():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show the main window
    window = NewsDigestGUI()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main() 