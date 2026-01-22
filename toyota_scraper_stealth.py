import json
import time
import re
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth

class ToyotaScraperStealth:
    def __init__(self, data_file='toyota_pro_dataset.json', seen_ids_file='seen_ids.txt'):
        self.data_file = data_file
        self.seen_ids_file = seen_ids_file
        self.seen_ids = self._load_seen_ids()
        self.cars_data = self._load_existing_data()
        
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
        stealth(self.driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                )
        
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

            price_match = re.search(r'R\s*([\d\s]+)', full_text)
            if price_match:
                car['price'] = int(re.sub(r'\D', '', price_match.group(1)))

            year_match = re.search(r'\b(20\d{2})\b', full_text)
            if year_match:
                car['year'] = int(year_match.group(1))

            mileage_match = re.search(r'([\d\s]+)\s*km', full_text, re.I)
            if mileage_match:
                val = int(re.sub(r'\D', '', mileage_match.group(1)))
                if car.get('year') and str(val).startswith(str(car['year'])) and val > 600000:
                    val = int(str(val)[4:]) if len(str(val)) > 4 else 0
                car['mileage'] = val

            lines = [l.strip() for l in full_text.split('\n') if l.strip()]
            for line in lines:
                if 'Toyota' in line:
                    car['title'] = line
                    break

            return car
        except:
            return None

    def scrape(self, base_url, start_page=1, end_page=50):
        print(f"🚀 Starting stealth scrape from page {start_page} to {end_page}...")
        try:
            for p in range(start_page, end_page + 1):
                url = f"{base_url}&P={p}"
                print(f"📄 Page {p} | Total: {len(self.cars_data)}")
                self.driver.get(url)
                time.sleep(5)
                
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
                time.sleep(1)
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

                listings = self.driver.find_elements(By.CSS_SELECTOR, '[class*="VehicleCard_vehicleCard"]')
                
                if not listings:
                    print(f"⚠️ No listings found on page {p}. Saving source for debug.")
                    with open(f'debug_page_{p}.html', 'w') as f:
                        f.write(self.driver.page_source)
                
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
                    print("🛑 No new cars found. Stopping.")
                    break
        finally:
            self.driver.quit()

if __name__ == "__main__":
    base = "https://www.cars.co.za/usedcars/?make_model_variant=Toyota&sort=sort_rank&price_type=listing_price&vfs_year=2015-2025"
    scraper = ToyotaScraperStealth()
    scraper.scrape(base, start_page=1, end_page=100)
