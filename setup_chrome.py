"""
Chrome WebDriver Setup Script
Automatically downloads and sets up ChromeDriver
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import os

def setup_chrome_driver():
    """Setup Chrome WebDriver with automatic driver management"""
    
    print("🔧 Setting up Chrome WebDriver...")
    
    # Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in background
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    try:
        # Automatically download and setup ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print("✅ Chrome WebDriver setup successful!")
        
        # Test the driver
        driver.get("https://www.google.com")
        print(f"✅ Test successful - Page title: {driver.title}")
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"❌ Chrome WebDriver setup failed: {e}")
        print("\n🔍 Troubleshooting tips:")
        print("1. Make sure Chrome browser is installed")
        print("2. Check your internet connection")
        print("3. Try running: pip install --upgrade selenium webdriver-manager")
        return False

if __name__ == "__main__":
    setup_chrome_driver()