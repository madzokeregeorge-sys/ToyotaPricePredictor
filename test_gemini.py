import google.generativeai as genai
import os

def test_gemini():
    api_key = os.environ.get("GOOGLE_API_KEY")
    print(f"API Key found: {'Yes' if api_key else 'No'}")
    if api_key:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content("Say hello")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_gemini()
