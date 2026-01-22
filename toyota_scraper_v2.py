"""
Toyota Car Price Scraper for cars.co.za (Version 2 - Improved)
Handles dynamic JavaScript content loading
"""

import json
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from datetime import datetime


class ToyotaScraperV2:
    def __init__(self, headless=False):
        """Initialize the scraper with Chrome driver"""
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 15)
        self.cars_data = []
    
    def scroll_page(self):
        """Scroll the page to load dynamic content"""
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        while True:
            # Scroll down
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Calculate new scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                break
            last_height = new_height
        
        # Scroll back to top
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
    
    def extract_number(self, text):
        """Extract numeric value from text"""
        if not text:
            return None
        numbers = re.findall(r'\d+', text.replace(' ', '').replace(',', ''))
        return int(''.join(numbers)) if numbers else None
    
    def scrape_car_card(self, card_element):
        """Extract data from a single car card"""
        try:
            car_data = {
                'make': 'Toyota',
                'scraped_at': datetime.now().isoformat()
            }
            
            # Get all text from the card
            card_text = card_element.text
            
            # Try to get link/URL
            try:
                link = card_element.find_element(By.TAG_NAME, 'a')
                car_data['url'] = link.get_attribute('href')
            except:
                car_data['url'] = None
            
            # Extract title - try multiple approaches
            try:
                # Try h1, h2, h3 tags first
                for tag in ['h1', 'h2', 'h3', 'h4']:
                    try:
                        title_elem = card_element.find_element(By.TAG_NAME, tag)
                        car_data['title'] = title_elem.text.strip()
                        break
                    except:
                        continue
                
                # If no title found, try class-based selectors
                if 'title' not in car_data or not car_data['title']:
                    selectors = ['[class*="title"]', '[class*="name"]', '[class*="heading"]']
                    for selector in selectors:
                        try:
                            title_elem = card_element.find_element(By.CSS_SELECTOR, selector)
                            car_data['title'] = title_elem.text.strip()
                            if car_data['title']:
                                break
                        except:
                            continue
            except:
                car_data['title'] = None
            
            # Extract price
            try:
                # Look for price in various formats
                price_patterns = [
                    r'R\s*[\d,\s]+',
                    r'[\d,\s]+\s*ZAR',
                    r'Price:\s*R?\s*[\d,\s]+'
                ]
                
                for pattern in price_patterns:
                    match = re.search(pattern, card_text)
                    if match:
                        car_data['price_text'] = match.group(0).strip()
                        car_data['price'] = self.extract_number(car_data['price_text'])
                        break
                
                if 'price' not in car_data:
                    car_data['price'] = None
                    car_data['price_text'] = None
            except:
                car_data['price'] = None
                car_data['price_text'] = None
            
            # Extract year
            try:
                year_match = re.search(r'(20\d{2})', card_text)
                car_data['year'] = int(year_match.group(1)) if year_match else None
            except:
                car_data['year'] = None
            
            # Extract mileage
            try:
                mileage_patterns = [
                    r'([\d,\s]+)\s*km',
                    r'([\d,\s]+)\s*Km',
                    r'Mileage:\s*([\d,\s]+)'
                ]
                
                for pattern in mileage_patterns:
                    match = re.search(pattern, card_text, re.IGNORECASE)
                    if match:
                        car_data['mileage_text'] = match.group(0).strip()
                        car_data['mileage'] = self.extract_number(match.group(1))
                        break
                
                if 'mileage' not in car_data:
                    car_data['mileage'] = None
                    car_data['mileage_text'] = None
            except:
                car_data['mileage'] = None
                car_data['mileage_text'] = None
            
            # Store full card text for reference
            car_data['full_text'] = card_text
            
            return car_data
            
        except StaleElementReferenceException:
            print("Stale element, skipping...")
            return None
        except Exception as e:
            print(f"Error extracting car data: {e}")
            return None
    
    def scrape_page(self, url):
        """Scrape all car listings from a page"""
        print(f"\nScraping: {url}")
        self.driver.get(url)
        
        # Wait for initial load
        print("Waiting for page to load...")
        time.sleep(5)
        
        # Scroll to load all dynamic content
        print("Scrolling to load all content...")
        self.scroll_page()
        
        # Try to find car cards
        card_selectors = [
            '[class*="card"]',
            '[class*="Card"]',
            '[class*="listing"]',
            '[class*="vehicle"]',
            'article',
            '[data-testid*="car"]',
            '[data-testid*="listing"]'
        ]
        
        cards = []
        for selector in card_selectors:
            try:
                found_cards = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if found_cards and len(found_cards) > 5:  # Reasonable number of cards
                    print(f"Found {len(found_cards)} elements with selector: {selector}")
                    cards = found_cards
                    break
            except:
                continue
        
        if not cards:
            print("⚠️  No car cards found! Saving page source for debugging...")
            with open('debug_page_source.html', 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            print("Saved to debug_page_source.html")
            return
        
        print(f"Processing {len(cards)} car cards...")
        
        # Extract data from each card
        for i, card in enumerate(cards, 1):
            try:
                car_data = self.scrape_car_card(card)
                if car_data:
                    # Only add if we have meaningful data (at least a title or price)
                    if car_data.get('title') or car_data.get('price'):
                        self.cars_data.append(car_data)
                        print(f"  [{i}/{len(cards)}] {car_data.get('title', 'Unknown')[:50]} - R{car_data.get('price', 'N/A')}")
                    else:
                        print(f"  [{i}/{len(cards)}] Skipped - no title or price")
            except Exception as e:
                print(f"  [{i}/{len(cards)}] Error: {e}")
        
        print(f"✓ Scraped {len(self.cars_data)} cars from this page")
    
    def scrape_multiple_pages(self, base_url, max_pages=10):
        """Scrape multiple pages"""
        for page_num in range(1, max_pages + 1):
            # Update page number
            url = re.sub(r'P=\d+', f'P={page_num}', base_url)
            if 'P=' not in url:
                url += f'&P={page_num}'
            
            self.scrape_page(url)
            
            print(f"\n📊 Total cars collected: {len(self.cars_data)}")
            
            # Delay between pages
            if page_num < max_pages:
                print(f"Waiting before next page...")
                time.sleep(3)
    
    def save_to_json(self, filename='toyota_cars_data.json'):
        """Save data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.cars_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'='*60}")
        print(f"✓ Saved {len(self.cars_data)} car listings to {filename}")
        
        # Print statistics
        if self.cars_data:
            prices = [car['price'] for car in self.cars_data if car.get('price')]
            years = [car['year'] for car in self.cars_data if car.get('year')]
            
            if prices:
                print(f"\n📈 Price Statistics:")
                print(f"   Min: R{min(prices):,}")
                print(f"   Max: R{max(prices):,}")
                print(f"   Avg: R{sum(prices)//len(prices):,}")
                print(f"   Cars with prices: {len(prices)}/{len(self.cars_data)}")
            
            if years:
                print(f"\n📅 Year Range: {min(years)} - {max(years)}")
        
        print(f"{'='*60}")
    
    def close(self):
        """Close browser"""
        self.driver.quit()


def main():
    """Main execution"""
    base_url = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2016-2025&P=1"
    
    print("="*60)
    print("Toyota Car Scraper for cars.co.za")
    print("="*60)
    
    scraper = ToyotaScraperV2(headless=False)
    
    try:
        # Start with fewer pages for testing, increase as needed
        scraper.scrape_multiple_pages(base_url, max_pages=5)
        scraper.save_to_json('toyota_cars_data.json')
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        scraper.save_to_json('toyota_cars_data_partial.json')
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        scraper.close()


if __name__ == "__main__":
    main()
