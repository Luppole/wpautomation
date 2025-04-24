import PyInstaller.__main__
import os
import sys

def create_executable():
    """Create an executable for the news digest application."""
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define the icon path (you'll need to add an icon file)
    icon_path = os.path.join(current_dir, 'icon.ico')
    
    # Define the main script path
    main_script = os.path.join(current_dir, 'gui.py')
    
    # Define the output directory
    output_dir = os.path.join(current_dir, 'dist')
    
    # Define PyInstaller arguments
    args = [
        main_script,  # Main script
        '--name=NewsDigest',  # Name of the executable
        '--onefile',  # Create a single executable
        '--windowed',  # Don't show console window
        f'--icon={icon_path}',  # Application icon
        '--add-data=styles.py;.',  # Include styles.py
        '--add-data=config.py;.',  # Include config.py
        '--add-data=news_fetcher.py;.',  # Include news_fetcher.py
        '--add-data=search_manager.py;.',  # Include search_manager.py
        '--add-data=email_sender.py;.',  # Include email_sender.py
        '--hidden-import=PyQt5',  # Include PyQt5
        '--hidden-import=PyQt5.QtCore',
        '--hidden-import=PyQt5.QtGui',
        '--hidden-import=PyQt5.QtWidgets',
        '--hidden-import=feedparser',
        '--hidden-import=beautifulsoup4',
        '--hidden-import=requests',
        '--hidden-import=python-dotenv',
        '--hidden-import=schedule',
        '--hidden-import=jinja2',
        '--hidden-import=flask',
        '--hidden-import=flask-wtf',
        '--clean',  # Clean PyInstaller cache
        f'--distpath={output_dir}',  # Output directory
    ]
    
    # Run PyInstaller
    PyInstaller.__main__.run(args)

if __name__ == '__main__':
    create_executable() 