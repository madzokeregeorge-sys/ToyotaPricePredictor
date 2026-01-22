import google.generativeai as genai
import os

def list_models():
    api_key = "AIzaSyAp3_WObBLxQ97Ipb_-zRPUEzS4kiVXkVQ"
    genai.configure(api_key=api_key)
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_models()
