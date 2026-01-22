import undetected_chromedriver as uc
import time

def test_uc():
    print("Starting test...")
    options = uc.ChromeOptions()
    options.add_argument('--no-sandbox')
    # options.add_argument('--headless') # Try headless first to see if it works
    try:
        driver = uc.Chrome(options=options)
        driver.get('https://www.google.com')
        print(f"Title: {driver.title}")
        time.sleep(2)
        driver.quit()
        print("Test successful!")
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    test_uc()
