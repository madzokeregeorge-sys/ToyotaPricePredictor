"""
Toyota Car Price Scraper for cars.co.za
Scrapes Toyota car listings (2016-2025) for fine-tuning Llama 3 price prediction model
"""

import json
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from datetime import datetime


class ToyotaScraper:
    def __init__(self, headless=True):
        """Initialize the scraper with Chrome driver"""
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)
        self.cars_data = []
    
    def extract_price(self, price_text):
        """Extract numeric price from text"""
        if not price_text:
            return None
        # Remove 'R' and spaces, extract numbers
        price = re.sub(r'[^\d]', '', price_text)
        return int(price) if price else None
    
    def extract_mileage(self, mileage_text):
        """Extract numeric mileage from text"""
        if not mileage_text:
            return None
        # Extract numbers and convert km to numeric
        mileage = re.sub(r'[^\d]', '', mileage_text)
        return int(mileage) if mileage else None
    
    def scrape_car_listing(self, listing_element):
        """Extract data from a single car listing"""
        try:
            car_data = {}
            
            # Extract title (usually contains make, model, variant)
            try:
                title = listing_element.find_element(By.CSS_SELECTOR, 'h2, .listing-title, [class*="title"]').text
                car_data['title'] = title
            except NoSuchElementException:
                car_data['title'] = None
            
            # Extract price
            try:
                price_elem = listing_element.find_element(By.CSS_SELECTOR, '[class*="price"], .price')
                car_data['price'] = self.extract_price(price_elem.text)
                car_data['price_text'] = price_elem.text
            except NoSuchElementException:
                car_data['price'] = None
                car_data['price_text'] = None
            
            # Extract year
            try:
                year_elem = listing_element.find_element(By.CSS_SELECTOR, '[class*="year"]')
                car_data['year'] = int(re.search(r'\d{4}', year_elem.text).group())
            except (NoSuchElementException, AttributeError):
                # Try to extract from title
                year_match = re.search(r'(20\d{2})', car_data.get('title', ''))
                car_data['year'] = int(year_match.group(1)) if year_match else None
            
            # Extract mileage
            try:
                mileage_elem = listing_element.find_element(By.CSS_SELECTOR, '[class*="mileage"], [class*="km"]')
                car_data['mileage'] = self.extract_mileage(mileage_elem.text)
                car_data['mileage_text'] = mileage_elem.text
            except NoSuchElementException:
                car_data['mileage'] = None
                car_data['mileage_text'] = None
            
            # Extract location
            try:
                location_elem = listing_element.find_element(By.CSS_SELECTOR, '[class*="location"]')
                car_data['location'] = location_elem.text
            except NoSuchElementException:
                car_data['location'] = None
            
            # Extract description/features
            try:
                desc_elem = listing_element.find_element(By.CSS_SELECTOR, '[class*="description"], .features')
                car_data['description'] = desc_elem.text
            except NoSuchElementException:
                car_data['description'] = None
            
            # Extract link
            try:
                link_elem = listing_element.find_element(By.CSS_SELECTOR, 'a[href*="/for-sale/"]')
                car_data['url'] = link_elem.get_attribute('href')
            except NoSuchElementException:
                car_data['url'] = None
            
            # Add metadata
            car_data['scraped_at'] = datetime.now().isoformat()
            car_data['make'] = 'Toyota'
            
            return car_data
            
        except Exception as e:
            print(f"Error extracting car data: {e}")
            return None
    
    def scrape_page(self, url):
        """Scrape all listings from a single page"""
        print(f"Scraping: {url}")
        self.driver.get(url)
        
        # Wait for listings to load
        time.sleep(3)
        
        try:
            # Wait for car listings to appear
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[class*="listing"], .car-item, article')))
            
            # Find all car listing elements
            listings = self.driver.find_elements(By.CSS_SELECTOR, '[class*="listing"], .car-item, article')
            
            print(f"Found {len(listings)} listings on this page")
            
            for listing in listings:
                car_data = self.scrape_car_listing(listing)
                if car_data and car_data.get('price'):  # Only add if we got price data
                    self.cars_data.append(car_data)
                    print(f"Scraped: {car_data.get('title', 'Unknown')} - R{car_data.get('price', 'N/A')}")
            
        except TimeoutException:
            print("Timeout waiting for listings to load")
        except Exception as e:
            print(f"Error scraping page: {e}")
    
    def scrape_multiple_pages(self, base_url, max_pages=10):
        """Scrape multiple pages of listings"""
        for page_num in range(1, max_pages + 1):
            # Update page number in URL
            url = re.sub(r'P=\d+', f'P={page_num}', base_url)
            if 'P=' not in url:
                url += f'&P={page_num}'
            
            self.scrape_page(url)
            
            # Be respectful - add delay between pages
            time.sleep(2)
            
            print(f"Total cars scraped so far: {len(self.cars_data)}")
    
    def save_to_json(self, filename='toyota_cars_data.json'):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.cars_data, f, indent=2, ensure_ascii=False)
        print(f"\nSaved {len(self.cars_data)} car listings to {filename}")
    
    def close(self):
        """Close the browser"""
        self.driver.quit()


def main():
    """Main function to run the scraper"""
    # Base URL for Toyota cars 2016-2025
    base_url = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2016-2025&P=1"
    
    scraper = ToyotaScraper(headless=False)  # Set to True to run without browser window
    
    try:
        # Scrape first 20 pages (adjust as needed)
        scraper.scrape_multiple_pages(base_url, max_pages=20)
        
        # Save to JSON
        scraper.save_to_json('toyota_cars_data.json')
        
        # Print summary
        print(f"\n{'='*50}")
        print(f"Scraping Complete!")
        print(f"Total cars scraped: {len(scraper.cars_data)}")
        if scraper.cars_data:
            prices = [car['price'] for car in scraper.cars_data if car.get('price')]
            if prices:
                print(f"Price range: R{min(prices):,} - R{max(prices):,}")
                print(f"Average price: R{sum(prices)//len(prices):,}")
        print(f"{'='*50}")
        
    finally:
        scraper.close()


if __name__ == "__main__":
    main()
