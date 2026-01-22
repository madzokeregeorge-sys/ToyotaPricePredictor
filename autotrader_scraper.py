import requests
from bs4 import BeautifulSoup
import json
import re
import time
import os
from datetime import datetime

class AutoTraderScraper:
    def __init__(self, data_file='toyota_autotrader_dataset.json', seen_ids_file='seen_ids_autotrader.txt'):
        self.data_file = data_file
        self.seen_ids_file = seen_ids_file
        self.seen_ids = self._load_seen_ids()
        self.cars_data = self._load_existing_data()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        }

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
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.cars_data, f, indent=2, ensure_ascii=False)
        with open(self.seen_ids_file, 'w') as f:
            for sid in self.seen_ids:
                f.write(f"{sid}\n")

    def extract_id_from_url(self, url):
        match = re.search(r'/(\d+)(\?|$)', url)
        return match.group(1) if match else None

    def scrape_page(self, page_num):
        url = f"https://www.autotrader.co.za/cars-for-sale/toyota?year=2015-to-2025&pagenumber={page_num}"
        print(f"📄 Scraping Page {page_num}...")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            if response.status_code != 200:
                print(f"❌ Failed to fetch page {page_num}. Status: {response.status_code}")
                return 0

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # AutoTrader listings are usually in divs with specific classes
            # Based on the markdown, they are in a list or grid
            listings = soup.find_all('div', class_=re.compile(r'e-listing-card|m-listing-card|listing-card'))
            
            if not listings:
                # Fallback: find all links that look like car listings
                listings = soup.find_all('a', href=re.compile(r'/car-for-sale/toyota/'))

            new_count = 0
            for listing in listings:
                try:
                    # If listing is an 'a' tag, use it. If it's a div, find the 'a' tag inside.
                    link_elem = listing if listing.name == 'a' else listing.find('a', href=re.compile(r'/car-for-sale/toyota/'))
                    if not link_elem: continue
                    
                    href = link_elem.get('href')
                    if not href.startswith('http'):
                        href = "https://www.autotrader.co.za" + href
                    
                    car_id = self.extract_id_from_url(href)
                    if not car_id or car_id in self.seen_ids:
                        continue

                    # Extract data from the listing text
                    text = listing.get_text(separator='|', strip=True)
                    
                    car = {
                        'id': car_id,
                        'url': href,
                        'source': 'AutoTrader',
                        'scraped_at': datetime.now().isoformat(),
                        'full_text': text
                    }

                    # Heuristic extraction from text
                    # Price: R followed by numbers
                    price_match = re.search(r'R\s*([\d\s\xa0]+)', text)
                    if price_match:
                        car['price'] = int(re.sub(r'[^\d]', '', price_match.group(1)))

                    # Year: 4 digits
                    year_match = re.search(r'\b(20\d{2})\b', text)
                    if year_match:
                        car['year'] = int(year_match.group(1))

                    # Mileage: numbers followed by km
                    mileage_match = re.search(r'([\d\s\xa0]+)\s*km', text, re.I)
                    if mileage_match:
                        car['mileage'] = int(re.sub(r'[^\d]', '', mileage_match.group(1)))

                    # Title: Usually the first part of the text or contains Toyota
                    parts = [p.strip() for p in text.split('|') if p.strip()]
                    for p in parts:
                        if 'Toyota' in p:
                            car['title'] = p
                            break
                    
                    if car.get('price') and car.get('year'):
                        self.cars_data.append(car)
                        self.seen_ids.add(car_id)
                        new_count += 1
                except Exception as e:
                    continue

            return new_count

        except Exception as e:
            print(f"❌ Error on page {page_num}: {e}")
            return 0

    def run(self, max_pages=100):
        print(f"🚀 Starting AutoTrader Scraper. Target: {max_pages} pages.")
        for p in range(1, max_pages + 1):
            new_cars = self.scrape_page(p)
            print(f"   Added {new_cars} new cars. Total: {len(self.cars_data)}")
            
            if p % 5 == 0:
                self.save_state()
                print("💾 Progress saved.")
            
            # Respectful delay
            time.sleep(2)
            
            if new_cars == 0 and p > 10:
                print("🛑 No new cars found. Might be end of results.")
                break
        
        self.save_state()
        print(f"✅ Finished! Total cars collected: {len(self.cars_data)}")

if __name__ == "__main__":
    scraper = AutoTraderScraper()
    scraper.run(max_pages=200) # Aim for 200 pages to get a lot of data
