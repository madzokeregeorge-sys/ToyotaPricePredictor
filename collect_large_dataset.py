"""
Toyota Car Scraper - Large Dataset Collection
Optimized for collecting 5000+ entries with ALL data points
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
from selenium.common.exceptions import StaleElementReferenceException


class LargeDatasetScraper:
    def __init__(self, headless=False):
        """Initialize scraper for large dataset collection"""
        options = uc.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--window-size=1920,1080')
        
        self.driver = uc.Chrome(options=options, version_main=None)
        self.wait = WebDriverWait(self.driver, 20)
        self.cars_data = []
        self.total_target = 5000
    
    def wait_for_cloudflare(self, max_wait=30):
        """Wait for Cloudflare check"""
        print("⏳ Waiting for Cloudflare check...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                if "Just a moment" not in self.driver.page_source:
                    print("✓ Cloudflare check passed")
                    return True
                time.sleep(1)
            except:
                pass
        
        return False
    
    def scroll_and_load(self):
        """Scroll to load dynamic content"""
        for i in range(5):
            self.driver.execute_script(f"window.scrollTo(0, {(i+1) * 500});")
            time.sleep(0.3)
        
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.5)
    
    def extract_all_data(self, listing_elem):
        """Extract ALL available data from a car listing - no filtering"""
        try:
            car_data = {
                'brand': 'Toyota',
                'scraped_at': datetime.now().isoformat()
            }
            
            # Get full text content
            full_text = listing_elem.text
            car_data['full_text'] = full_text
            
            # Extract title/model
            try:
                for tag in ['h1', 'h2', 'h3', 'h4', 'h5']:
                    try:
                        elem = listing_elem.find_element(By.TAG_NAME, tag)
                        if elem.text.strip():
                            car_data['title'] = elem.text.strip()
                            car_data['model'] = elem.text.strip()
                            break
                    except:
                        continue
            except:
                pass
            
            # Extract URL
            try:
                links = listing_elem.find_elements(By.TAG_NAME, 'a')
                for link in links:
                    href = link.get_attribute('href')
                    if href and '/for-sale/' in href:
                        car_data['url'] = href
                        break
            except:
                pass
            
            # Extract ALL text patterns - keep everything
            
            # Price - multiple formats
            price_patterns = [
                (r'R\s*([\d,\s]+)', 'price_text'),
                (r'([\d,\s]+)\s*p/m', 'monthly_payment'),
            ]
            for pattern, key in price_patterns:
                match = re.search(pattern, full_text)
                if match:
                    car_data[key] = match.group(0).strip()
                    # Also store numeric value
                    numbers = re.findall(r'\d+', match.group(1).replace(' ', '').replace(',', ''))
                    if numbers:
                        car_data[key + '_numeric'] = int(''.join(numbers))
            
            # Year
            year_matches = re.findall(r'(20[12]\d)', full_text)
            if year_matches:
                car_data['year'] = int(year_matches[0])
                if len(year_matches) > 1:
                    car_data['all_years'] = [int(y) for y in year_matches]
            
            # Mileage/Kilometers
            km_patterns = [
                r'([\d,\s]+)\s*[Kk]m',
                r'([\d,\s]+)\s*[Kk]ilometers',
            ]
            for pattern in km_patterns:
                match = re.search(pattern, full_text)
                if match:
                    car_data['mileage_text'] = match.group(0).strip()
                    numbers = re.findall(r'\d+', match.group(1).replace(' ', '').replace(',', ''))
                    if numbers:
                        car_data['mileage'] = int(''.join(numbers))
                    break
            
            # Location/Area
            location_patterns = [
                r'(Gauteng|Western Cape|Eastern Cape|KwaZulu-Natal|Limpopo|Mpumalanga|North West|Northern Cape|Free State)',
                r'(Johannesburg|Pretoria|Cape Town|Durban|Port Elizabeth|Bloemfontein|Polokwane|Nelspruit|Kimberley|Mahikeng)',
            ]
            for pattern in location_patterns:
                matches = re.findall(pattern, full_text, re.IGNORECASE)
                if matches:
                    car_data['location'] = matches[0]
                    if len(matches) > 1:
                        car_data['all_locations'] = matches
                    break
            
            # Transmission
            if re.search(r'\bAutomatic\b', full_text, re.IGNORECASE):
                car_data['transmission'] = 'Automatic'
            elif re.search(r'\bManual\b', full_text, re.IGNORECASE):
                car_data['transmission'] = 'Manual'
            
            # Fuel type
            fuel_patterns = ['Petrol', 'Diesel', 'Electric', 'Hybrid']
            for fuel in fuel_patterns:
                if re.search(rf'\b{fuel}\b', full_text, re.IGNORECASE):
                    car_data['fuel_type'] = fuel
                    break
            
            # Dealer/Seller info
            if 'Dealer' in full_text or 'dealer' in full_text:
                car_data['seller_type'] = 'Dealer'
            elif 'Private' in full_text or 'private' in full_text:
                car_data['seller_type'] = 'Private'
            
            # Condition
            if re.search(r'\bNew\b', full_text):
                car_data['condition'] = 'New'
            elif re.search(r'\bUsed\b', full_text):
                car_data['condition'] = 'Used'
            
            # Extract any numbers that might be useful
            all_numbers = re.findall(r'\d+', full_text)
            car_data['all_numbers_found'] = all_numbers[:20]  # First 20 numbers
            
            # Get HTML for reference
            try:
                car_data['html_snippet'] = listing_elem.get_attribute('outerHTML')[:500]
            except:
                pass
            
            return car_data
            
        except StaleElementReferenceException:
            return None
        except Exception as e:
            print(f"    Error extracting: {e}")
            return None
    
    def scrape_page(self, url, page_num):
        """Scrape a single page"""
        print(f"\n{'='*70}")
        print(f"📄 Page {page_num} | Target: {self.total_target} | Current: {len(self.cars_data)}")
        print(f"{'='*70}")
        
        self.driver.get(url)
        
        if page_num == 1:
            self.wait_for_cloudflare()
        
        time.sleep(3)
        self.scroll_and_load()
        
        # Find car listings
        selectors = [
            '[class*="VehicleCard"]',
            '[class*="vehicle-card"]',
            '[class*="car-card"]',
            '[class*="listing"]',
            'article',
        ]
        
        listings = []
        for selector in selectors:
            try:
                found = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if found and len(found) >= 5:
                    listings = found
                    print(f"✓ Found {len(found)} listings with: {selector}")
                    break
            except:
                continue
        
        if not listings:
            print("⚠️  No listings found on this page")
            return 0
        
        # Process all listings
        count = 0
        for i, listing in enumerate(listings, 1):
            try:
                car_data = self.extract_all_data(listing)
                if car_data:
                    self.cars_data.append(car_data)
                    count += 1
                    
                    # Show progress every 10 cars
                    if count % 10 == 0:
                        print(f"  Processed {count}/{len(listings)} listings...")
            except Exception as e:
                pass
        
        print(f"✓ Extracted {count} cars from this page")
        print(f"📊 Total collected: {len(self.cars_data)}/{self.total_target}")
        
        return count
    
    def scrape_multiple_pages(self, base_url, max_pages=100):
        """Scrape multiple pages until target reached"""
        print(f"\n{'='*70}")
        print(f"🚀 Starting Large Dataset Collection")
        print(f"Target: {self.total_target} cars")
        print(f"Max pages: {max_pages}")
        print(f"{'='*70}\n")
        
        for page_num in range(1, max_pages + 1):
            # Check if we've reached target
            if len(self.cars_data) >= self.total_target:
                print(f"\n🎯 Target reached! Collected {len(self.cars_data)} cars")
                break
            
            # Update URL with page number
            url = re.sub(r'P=\d+', f'P={page_num}', base_url)
            if 'P=' not in url:
                url += f'&P={page_num}'
            
            # Scrape page
            count = self.scrape_page(url, page_num)
            
            # If no cars found, might be end of results
            if count == 0:
                print(f"\n⚠️  No cars found on page {page_num}. Might be end of results.")
                if page_num > 5:  # Only stop if we've scraped at least 5 pages
                    break
            
            # Auto-save every 10 pages
            if page_num % 10 == 0:
                self.save_to_json('toyota_dataset_partial.json')
                print(f"💾 Auto-saved to toyota_dataset_partial.json")
            
            # Delay between pages
            if page_num < max_pages:
                delay = 3
                print(f"⏳ Waiting {delay}s before next page...")
                time.sleep(delay)
        
        print(f"\n{'='*70}")
        print(f"✅ Collection Complete!")
        print(f"Total cars collected: {len(self.cars_data)}")
        print(f"{'='*70}")
    
    def save_to_json(self, filename='toyota_large_dataset.json'):
        """Save dataset to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.cars_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'='*70}")
        print(f"💾 Saved {len(self.cars_data)} cars to {filename}")
        
        # Statistics
        if self.cars_data:
            with_price = sum(1 for c in self.cars_data if c.get('price_text_numeric'))
            with_year = sum(1 for c in self.cars_data if c.get('year'))
            with_mileage = sum(1 for c in self.cars_data if c.get('mileage'))
            with_location = sum(1 for c in self.cars_data if c.get('location'))
            
            print(f"\n📊 Dataset Statistics:")
            print(f"   Total entries: {len(self.cars_data)}")
            print(f"   With price: {with_price}")
            print(f"   With year: {with_year}")
            print(f"   With mileage: {with_mileage}")
            print(f"   With location: {with_location}")
            
            if with_price > 0:
                prices = [c['price_text_numeric'] for c in self.cars_data if c.get('price_text_numeric') and c['price_text_numeric'] < 10000000]
                if prices:
                    print(f"\n💰 Price Range:")
                    print(f"   Min: R{min(prices):,}")
                    print(f"   Max: R{max(prices):,}")
                    print(f"   Avg: R{sum(prices)//len(prices):,}")
        
        print(f"{'='*70}")
    
    def close(self):
        """Close browser"""
        self.driver.quit()


def main():
    """Main execution"""
    base_url = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2016-2025&P=1"
    
    scraper = LargeDatasetScraper(headless=False)
    
    try:
        # Scrape up to 100 pages to get 5000+ cars
        scraper.scrape_multiple_pages(base_url, max_pages=100)
        scraper.save_to_json('toyota_large_dataset.json')
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        if scraper.cars_data:
            scraper.save_to_json('toyota_dataset_interrupted.json')
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        if scraper.cars_data:
            scraper.save_to_json('toyota_dataset_error.json')
    finally:
        scraper.close()


if __name__ == "__main__":
    main()
