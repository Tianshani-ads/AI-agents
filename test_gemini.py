import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("google_api_key")
genai.configure(api_key=api_key)

print("--- START TEST ---")
try:
    models = genai.list_models()
    for m in models:
        print(f"MODEL: {m.name}")
except Exception as e:
    print(f"ERROR: {e}")
print("--- END TEST ---")
