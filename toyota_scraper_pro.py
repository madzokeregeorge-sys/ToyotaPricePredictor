"""
Toyota Car Scraper Pro - Robust & Duplicate-Aware
Features:
- Unique ID tracking to avoid duplicates
- Strict selectors to avoid junk data
- State management (resume from last page)
- Detailed logging
"""

import json
import time
import re
import os
from datetime import datetime
try:
    import undetected_chromedriver as uc
except ImportError:
    import subprocess
    subprocess.check_call(['pip', 'install', '-q', 'undetected-chromedriver'])
    import undetected_chromedriver as uc

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class ToyotaScraperPro:
    def __init__(self, data_file='toyota_pro_dataset.json', seen_ids_file='seen_ids.txt'):
        self.data_file = data_file
        self.seen_ids_file = seen_ids_file
        self.seen_ids = self._load_seen_ids()
        self.cars_data = self._load_existing_data()
        
        options = uc.ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('--window-size=1920,1080')
        print("Initializing Chrome driver...")
        self.driver = uc.Chrome(options=options)
        print("Chrome driver initialized.")
        self.wait = WebDriverWait(self.driver, 15)

    def _load_seen_ids(self):
        if os.path.exists(self.seen_ids_file):
            with open(self.seen_ids_file, 'r') as f:
                return set(line.strip() for line in f if line.strip())
        return set()

    def _load_existing_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_state(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.cars_data, f, indent=2)
        with open(self.seen_ids_file, 'w') as f:
            for sid in self.seen_ids:
                f.write(f"{sid}\n")

    def extract_listing(self, element):
        try:
            # Get unique ID
            vehicle_id = element.get_attribute('data-vehicle-id') or element.get_attribute('id')
            if not vehicle_id or vehicle_id in self.seen_ids:
                return None

            full_text = element.text
            if not full_text: return None

            car = {
                'id': vehicle_id,
                'brand': 'Toyota',
                'scraped_at': datetime.now().isoformat(),
                'full_text': full_text
            }

            # Price
            price_match = re.search(r'R\s*([\d\s]+)', full_text)
            if price_match:
                car['price'] = int(re.sub(r'\D', '', price_match.group(1)))

            # Year
            year_match = re.search(r'\b(20\d{2})\b', full_text)
            if year_match:
                car['year'] = int(year_match.group(1))

            # Mileage
            mileage_match = re.search(r'([\d\s]+)\s*km', full_text, re.I)
            if mileage_match:
                # Fix concatenation if mileage > 600k and starts with year
                val = int(re.sub(r'\D', '', mileage_match.group(1)))
                if car.get('year') and str(val).startswith(str(car['year'])) and val > 600000:
                    val = int(str(val)[4:]) if len(str(val)) > 4 else 0
                car['mileage'] = val

            # Title/Model
            lines = [l.strip() for l in full_text.split('\n') if l.strip()]
            for line in lines:
                if 'Toyota' in line:
                    car['title'] = line
                    break

            return car
        except:
            return None

    def scrape(self, base_url, start_page=1, end_page=50):
        print(f"🚀 Starting scrape from page {start_page} to {end_page}...")
        try:
            for p in range(start_page, end_page + 1):
                url = f"{base_url}&P={p}"
                print(f"📄 Page {p} | Total: {len(self.cars_data)}")
                self.driver.get(url)
                time.sleep(5) # Wait for load
                
                # Scroll
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
                time.sleep(1)
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

                # Strict selector for Vehicle Cards
                listings = self.driver.find_elements(By.CSS_SELECTOR, '[class*="VehicleCard_vehicleCard"]')
                
                new_on_page = 0
                for l in listings:
                    data = self.extract_listing(l)
                    if data and data.get('price') and data.get('year'):
                        self.cars_data.append(data)
                        self.seen_ids.add(data['id'])
                        new_on_page += 1
                
                print(f"   Added {new_on_page} new cars.")
                self.save_state()
                
                if new_on_page == 0 and p > start_page + 5:
                    print("🛑 No new cars found for several pages. Stopping.")
                    break
        finally:
            self.driver.quit()

if __name__ == "__main__":
    base = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2015-2025"
    scraper = ToyotaScraperPro()
    scraper.scrape(base, start_page=1, end_page=100)
