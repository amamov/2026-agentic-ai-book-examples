from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI

client = OpenAI()

resp = client.embeddings.create(
    model="text-embedding-3-small",
    input=["김치찌개"],
)

vec = resp.data[0].embedding
print(f"차원: {len(vec)}")
print(f"앞 5개: {vec[:5]}")
print(f"토큰 사용: {resp.usage.total_tokens}")
