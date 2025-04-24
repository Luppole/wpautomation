"""
Stylesheet for the News Digest GUI.
"""

STYLE_SHEET = """
QMainWindow {
    background-color: #f8f9fa;
}

/* RTL specific styles */
QWidget {
    layout-direction: rtl;
}

/* Dark mode styles */
QMainWindow[darkMode="true"] {
    background-color: #1a1a1a;
}

QLabel {
    color: #2c3e50;
}

QMainWindow[darkMode="true"] QLabel {
    color: #ffffff;
}

/* Header styles */
QLabel#header {
    color: #2c3e50;
    font-size: 28px;
    font-weight: bold;
    padding: 20px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3498db, stop:1 #2980b9);
    color: white;
    border-radius: 10px;
    margin: 10px;
}

QMainWindow[darkMode="true"] QLabel#header {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2c3e50, stop:1 #34495e);
}

/* Search bar styles */
QLineEdit#searchBar {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 20px;
    padding: 10px 20px;
    font-size: 14px;
    min-width: 300px;
    selection-background-color: #3498db;
    text-align: right;
}

QMainWindow[darkMode="true"] QLineEdit#searchBar {
    background-color: #2d2d2d;
    border-color: #404040;
    color: #ffffff;
}

QLineEdit#searchBar:focus {
    border-color: #3498db;
}

/* Button styles */
QPushButton {
    background-color: #3498db;
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 20px;
    font-weight: bold;
    min-width: 120px;
}

QPushButton:hover {
    background-color: #2980b9;
}

QPushButton:pressed {
    background-color: #2472a4;
}

QMainWindow[darkMode="true"] QPushButton {
    background-color: #2c3e50;
}

QMainWindow[darkMode="true"] QPushButton:hover {
    background-color: #34495e;
}

/* Special button styles */
QPushButton#bookmarkBtn, QPushButton#readBtn, QPushButton#darkModeBtn, QPushButton#shareBtn {
    background-color: transparent;
    border: none;
    padding: 5px;
    min-width: 30px;
    font-size: 16px;
}

QPushButton#bookmarkBtn:hover, QPushButton#readBtn:hover, QPushButton#shareBtn:hover {
    background-color: #f0f0f0;
    border-radius: 15px;
}

QMainWindow[darkMode="true"] QPushButton#bookmarkBtn:hover,
QMainWindow[darkMode="true"] QPushButton#readBtn:hover,
QMainWindow[darkMode="true"] QPushButton#shareBtn:hover {
    background-color: #404040;
}

/* ComboBox styles */
QComboBox {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 20px;
    padding: 8px 15px;
    min-width: 150px;
    selection-background-color: #3498db;
    text-align: right;
}

QComboBox:hover {
    border-color: #3498db;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox::down-arrow {
    image: url(down_arrow.png);
    width: 12px;
    height: 12px;
}

QMainWindow[darkMode="true"] QComboBox {
    background-color: #2d2d2d;
    border-color: #404040;
    color: #ffffff;
}

/* Tab styles */
QTabWidget::pane {
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    background-color: white;
    top: -1px;
}

QTabBar::tab {
    background-color: #f8f9fa;
    color: #2c3e50;
    padding: 12px 25px;
    border: 2px solid #e0e0e0;
    border-bottom: none;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 2px solid #3498db;
}

QMainWindow[darkMode="true"] QTabWidget::pane {
    background-color: #2d2d2d;
    border-color: #404040;
}

QMainWindow[darkMode="true"] QTabBar::tab {
    background-color: #1a1a1a;
    color: #ffffff;
    border-color: #404040;
}

QMainWindow[darkMode="true"] QTabBar::tab:selected {
    background-color: #2d2d2d;
    border-bottom: 2px solid #3498db;
}

/* Article styles */
QFrame#article {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    margin: 10px;
    padding: 15px;
}

QFrame#article:hover {
    border-color: #3498db;
    background-color: #f8f9fa;
}

QMainWindow[darkMode="true"] QFrame#article {
    background-color: #2d2d2d;
    border-color: #404040;
}

QMainWindow[darkMode="true"] QFrame#article:hover {
    background-color: #363636;
    border-color: #3498db;
}

/* Article title styles */
QLabel#title {
    font-size: 16px;
    font-weight: bold;
    color: #2c3e50;
    padding: 5px 0;
    text-align: right;
}

QLabel#title a {
    color: #3498db;
    text-decoration: none;
}

QLabel#title a:hover {
    color: #2980b9;
    text-decoration: underline;
}

QMainWindow[darkMode="true"] QLabel#title {
    color: #ffffff;
}

QMainWindow[darkMode="true"] QLabel#title a {
    color: #3498db;
}

/* Article meta styles */
QLabel#meta {
    font-size: 12px;
    color: #7f8c8d;
    padding: 5px 0;
    text-align: right;
}

QMainWindow[darkMode="true"] QLabel#meta {
    color: #bdc3c7;
}

/* Article summary styles */
QLabel#summary {
    font-size: 14px;
    color: #34495e;
    line-height: 1.6;
    padding: 10px 0;
    text-align: right;
}

QMainWindow[darkMode="true"] QLabel#summary {
    color: #ecf0f1;
}

/* Status indicators */
QLabel#readStatus {
    color: #27ae60;
    font-size: 12px;
    padding: 5px;
    background-color: rgba(39, 174, 96, 0.1);
    border-radius: 5px;
    text-align: right;
}

QLabel#bookmarkStatus {
    color: #f39c12;
    font-size: 12px;
    padding: 5px;
    background-color: rgba(243, 156, 18, 0.1);
    border-radius: 5px;
    text-align: right;
}

/* Progress bar styles */
QProgressBar {
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    text-align: center;
    background-color: #f8f9fa;
    height: 20px;
}

QProgressBar::chunk {
    background-color: #3498db;
    border-radius: 8px;
}

QMainWindow[darkMode="true"] QProgressBar {
    background-color: #2d2d2d;
    border-color: #404040;
}

QMainWindow[darkMode="true"] QProgressBar::chunk {
    background-color: #3498db;
}

/* Date picker styles */
QDateEdit {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 20px;
    padding: 8px 15px;
    selection-background-color: #3498db;
    text-align: right;
}

QDateEdit:hover {
    border-color: #3498db;
}

QMainWindow[darkMode="true"] QDateEdit {
    background-color: #2d2d2d;
    border-color: #404040;
    color: #ffffff;
}

/* Scroll area styles */
QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    border: none;
    background-color: #f0f0f0;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #c0c0c0;
    border-radius: 5px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background-color: #a0a0a0;
}

QMainWindow[darkMode="true"] QScrollBar:vertical {
    background-color: #2d2d2d;
}

QMainWindow[darkMode="true"] QScrollBar::handle:vertical {
    background-color: #404040;
}

QMainWindow[darkMode="true"] QScrollBar::handle:vertical:hover {
    background-color: #505050;
}

/* Dialog styles */
QDialog {
    background-color: white;
    border-radius: 10px;
}

QMainWindow[darkMode="true"] QDialog {
    background-color: #2d2d2d;
}

/* List widget styles */
QListWidget {
    background-color: white;
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    padding: 5px;
}

QMainWindow[darkMode="true"] QListWidget {
    background-color: #2d2d2d;
    border-color: #404040;
    color: #ffffff;
}

QListWidget::item {
    padding: 5px;
    border-radius: 5px;
}

QListWidget::item:selected {
    background-color: #3498db;
    color: white;
}

QMainWindow[darkMode="true"] QListWidget::item:selected {
    background-color: #2980b9;
}

/* Checkbox styles */
QCheckBox {
    spacing: 5px;
}

QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border: 2px solid #e0e0e0;
    border-radius: 3px;
}

QCheckBox::indicator:checked {
    background-color: #3498db;
    border-color: #3498db;
}

QMainWindow[darkMode="true"] QCheckBox::indicator {
    border-color: #404040;
}

QMainWindow[darkMode="true"] QCheckBox::indicator:checked {
    background-color: #3498db;
    border-color: #3498db;
}
"""

# Font settings
FONTS = {
    'header': ('Segoe UI', 28, 700),  # 700 is bold
    'title': ('Segoe UI', 16, 700),   # 700 is bold
    'meta': ('Segoe UI', 12, 400),    # 400 is normal
    'summary': ('Segoe UI', 14, 400), # 400 is normal
    'button': ('Segoe UI', 12, 700),  # 700 is bold
    'tab': ('Segoe UI', 12, 400),     # 400 is normal
    'search': ('Segoe UI', 14, 400)   # 400 is normal
}

# Color scheme
COLORS = {
    'primary': '#3498db',
    'secondary': '#2c3e50',
    'background': '#f8f9fa',
    'text': '#2c3e50',
    'text_light': '#7f8c8d',
    'border': '#e0e0e0',
    'hover': '#2980b9',
    'active': '#2472a4',
    'success': '#27ae60',
    'warning': '#f39c12',
    'error': '#e74c3c'
} 