import requests
import re

def test_autotrader():
    url = "https://www.autotrader.co.za/cars-for-sale/toyota?year=2015-to-2025"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Success! Content length:", len(response.text))
            # Check for some car titles
            if "Toyota" in response.text:
                print("Found Toyota in content.")
        else:
            print("Failed to fetch page.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_autotrader()
