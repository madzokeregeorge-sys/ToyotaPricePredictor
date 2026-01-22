"""
Quick test script to verify the scraper can access cars.co.za and find listings
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Setup Chrome
options = webdriver.ChromeOptions()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')

driver = webdriver.Chrome(options=options)

try:
    url = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2016-2025&P=1"
    print(f"Loading: {url}")
    driver.get(url)
    
    # Wait for page to load
    print("Waiting for page to load...")
    time.sleep(5)
    
    # Try different selectors to find car listings
    selectors_to_try = [
        'article',
        '[class*="listing"]',
        '[class*="card"]',
        '[class*="vehicle"]',
        '[class*="car"]',
        '.result-item',
        '[data-testid*="listing"]'
    ]
    
    for selector in selectors_to_try:
        elements = driver.find_elements(By.CSS_SELECTOR, selector)
        if elements:
            print(f"\n✓ Found {len(elements)} elements with selector: {selector}")
            
            # Print first element's HTML to see structure
            if elements:
                print(f"\nFirst element HTML (truncated):")
                html = elements[0].get_attribute('outerHTML')
                print(html[:500] + "...")
                break
        else:
            print(f"✗ No elements found with selector: {selector}")
    
    # Get page source to examine
    print("\n" + "="*50)
    print("Page title:", driver.title)
    print("Current URL:", driver.current_url)
    
    # Save page source for inspection
    with open('page_source.html', 'w', encoding='utf-8') as f:
        f.write(driver.page_source)
    print("\nSaved page source to page_source.html for inspection")
    
finally:
    driver.quit()
    print("\nBrowser closed")
