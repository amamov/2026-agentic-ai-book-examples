import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("OPENAI_API_KEY")
if not key:
    raise RuntimeError("OPENAI_API_KEY가 설정돼 있지 않다. .env 파일을 확인하라.")
print(f"키 앞 7자리: {key[:7]}")
