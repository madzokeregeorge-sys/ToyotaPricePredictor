"""
Toyota Car Scraper with Cloudflare Bypass (Version 3)
Uses undetected-chromedriver to bypass Cloudflare protection
"""

import json
import time
import re
from datetime import datetime
try:
    import undetected_chromedriver as uc
except ImportError:
    print("Installing undetected-chromedriver...")
    import subprocess
    subprocess.check_call(['pip', 'install', '-q', 'undetected-chromedriver'])
    import undetected_chromedriver as uc

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException


class ToyotaScraperV3:
    def __init__(self, headless=False):
        """Initialize scraper with undetected Chrome to bypass Cloudflare"""
        options = uc.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--window-size=1920,1080')
        
        # Use undetected chromedriver to bypass Cloudflare
        self.driver = uc.Chrome(options=options, version_main=None)
        self.wait = WebDriverWait(self.driver, 20)
        self.cars_data = []
    
    def wait_for_cloudflare(self, max_wait=30):
        """Wait for Cloudflare check to complete"""
        print("Waiting for Cloudflare check...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                # Check if we're past Cloudflare
                if "Just a moment" not in self.driver.page_source:
                    print("✓ Cloudflare check passed")
                    return True
                time.sleep(1)
            except:
                pass
        
        print("⚠️  Cloudflare check may still be active")
        return False
    
    def scroll_and_load(self):
        """Scroll page to load all dynamic content"""
        print("Scrolling to load content...")
        
        # Scroll down in increments
        for i in range(5):
            self.driver.execute_script(f"window.scrollTo(0, {(i+1) * 500});")
            time.sleep(0.5)
        
        # Scroll to bottom
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        
        # Scroll back up
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
    
    def extract_number(self, text):
        """Extract numeric value from text"""
        if not text:
            return None
        numbers = re.findall(r'\d+', text.replace(' ', '').replace(',', ''))
        return int(''.join(numbers)) if numbers else None
    
    def scrape_car_listing(self, listing_elem):
        """Extract data from a single car listing element"""
        try:
            car_data = {
                'make': 'Toyota',
                'scraped_at': datetime.now().isoformat()
            }
            
            # Get all text
            full_text = listing_elem.text
            car_data['full_text'] = full_text
            
            # Try to get URL
            try:
                links = listing_elem.find_elements(By.TAG_NAME, 'a')
                for link in links:
                    href = link.get_attribute('href')
                    if href and '/for-sale/' in href:
                        car_data['url'] = href
                        break
            except:
                car_data['url'] = None
            
            # Extract title/heading
            try:
                for tag in ['h1', 'h2', 'h3', 'h4', 'h5']:
                    try:
                        elem = listing_elem.find_element(By.TAG_NAME, tag)
                        if elem.text.strip():
                            car_data['title'] = elem.text.strip()
                            break
                    except:
                        continue
            except:
                pass
            
            if 'title' not in car_data:
                car_data['title'] = None
            
            # Extract price (look for R followed by numbers)
            price_match = re.search(r'R\s*([\d,\s]+)', full_text)
            if price_match:
                car_data['price_text'] = price_match.group(0).strip()
                car_data['price'] = self.extract_number(price_match.group(1))
            else:
                car_data['price'] = None
                car_data['price_text'] = None
            
            # Extract year
            year_match = re.search(r'(20[12]\d)', full_text)
            car_data['year'] = int(year_match.group(1)) if year_match else None
            
            # Extract mileage
            mileage_match = re.search(r'([\d,\s]+)\s*km', full_text, re.IGNORECASE)
            if mileage_match:
                car_data['mileage_text'] = mileage_match.group(0).strip()
                car_data['mileage'] = self.extract_number(mileage_match.group(1))
            else:
                car_data['mileage'] = None
                car_data['mileage_text'] = None
            
            return car_data
            
        except Exception as e:
            print(f"Error extracting data: {e}")
            return None
    
    def scrape_page(self, url):
        """Scrape a single page"""
        print(f"\n{'='*60}")
        print(f"Scraping: {url}")
        print(f"{'='*60}")
        
        self.driver.get(url)
        
        # Wait for Cloudflare
        self.wait_for_cloudflare()
        
        # Additional wait for page load
        time.sleep(5)
        
        # Scroll to load content
        self.scroll_and_load()
        
        # Save page source for debugging
        with open('current_page_source.html', 'w', encoding='utf-8') as f:
            f.write(self.driver.page_source)
        
        # Try multiple selectors to find car listings
        selectors = [
            'article[class*="listing"]',
            '[data-testid*="listing"]',
            '[class*="VehicleCard"]',
            '[class*="vehicle-card"]',
            '[class*="car-card"]',
            '[class*="listing-card"]',
            'div[class*="result"]',
            'li[class*="listing"]'
        ]
        
        listings = []
        for selector in selectors:
            try:
                found = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if found and len(found) >= 5:  # At least 5 listings
                    print(f"✓ Found {len(found)} listings with: {selector}")
                    listings = found
                    break
            except:
                continue
        
        if not listings:
            print("⚠️  No car listings found with standard selectors")
            print("Trying to find any elements with price indicators...")
            
            # Try to find elements containing "R " (price indicator)
            all_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'R ')]")
            print(f"Found {len(all_elements)} elements containing 'R '")
            
            if all_elements:
                # Get parent containers
                parent_containers = set()
                for elem in all_elements[:20]:  # Check first 20
                    try:
                        parent = elem.find_element(By.XPATH, '..')
                        parent_containers.add(parent)
                    except:
                        pass
                
                listings = list(parent_containers)
                print(f"Extracted {len(listings)} potential car listings")
        
        # Process listings
        if listings:
            print(f"\nProcessing {len(listings)} listings...")
            
            for i, listing in enumerate(listings, 1):
                try:
                    car_data = self.scrape_car_listing(listing)
                    if car_data and (car_data.get('price') or car_data.get('title')):
                        self.cars_data.append(car_data)
                        print(f"  [{i}/{len(listings)}] {car_data.get('title', 'Unknown')[:60]} - R{car_data.get('price', 'N/A')}")
                    else:
                        print(f"  [{i}/{len(listings)}] Skipped - insufficient data")
                except Exception as e:
                    print(f"  [{i}/{len(listings)}] Error: {e}")
        else:
            print("\n❌ Could not find any car listings on this page")
            print("Please check current_page_source.html to debug")
        
        print(f"\n✓ Total cars collected: {len(self.cars_data)}")
    
    def scrape_multiple_pages(self, base_url, max_pages=10):
        """Scrape multiple pages"""
        for page_num in range(1, max_pages + 1):
            url = re.sub(r'P=\d+', f'P={page_num}', base_url)
            if 'P=' not in url:
                url += f'&P={page_num}'
            
            self.scrape_page(url)
            
            if page_num < max_pages:
                print(f"\nWaiting 5 seconds before next page...")
                time.sleep(5)
    
    def save_to_json(self, filename='toyota_cars_data.json'):
        """Save scraped data to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.cars_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'='*60}")
        print(f"✓ Saved {len(self.cars_data)} car listings to {filename}")
        
        if self.cars_data:
            prices = [c['price'] for c in self.cars_data if c.get('price')]
            years = [c['year'] for c in self.cars_data if c.get('year')]
            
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
    base_url = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2016-2025&P=1"
    
    print("="*60)
    print("Toyota Car Scraper V3 (Cloudflare Bypass)")
    print("="*60)
    
    scraper = ToyotaScraperV3(headless=False)
    
    try:
        # Scrape pages
        scraper.scrape_multiple_pages(base_url, max_pages=10)
        scraper.save_to_json('toyota_cars_data.json')
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        if scraper.cars_data:
            scraper.save_to_json('toyota_cars_data_partial.json')
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        if scraper.cars_data:
            scraper.save_to_json('toyota_cars_data_partial.json')
    finally:
        scraper.close()


if __name__ == "__main__":
    main()
