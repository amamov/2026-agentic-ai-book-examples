import math

from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb)


client = OpenAI()
texts = [
    "김치찌개",                  # [0]
    "매운 한식 찌개",            # [1]
    "크림 파스타",               # [2]
    "돈카츠 만드는 법",          # [3]
]

resp = client.embeddings.create(model="text-embedding-3-small", input=texts)
vecs = [d.embedding for d in resp.data]

print(f"cos([0] 김치찌개, [1] 매운 한식 찌개)   = {cosine(vecs[0], vecs[1]):.4f}")
print(f"cos([0] 김치찌개, [2] 크림 파스타)      = {cosine(vecs[0], vecs[2]):.4f}")
print(f"cos([0] 김치찌개, [3] 돈카츠 만드는 법) = {cosine(vecs[0], vecs[3]):.4f}")
print(f"cos([2] 크림 파스타, [3] 돈카츠)        = {cosine(vecs[2], vecs[3]):.4f}")
