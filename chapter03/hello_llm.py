from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

llm = ChatOpenAI(model="gpt-6-luna", temperature=0.3, reasoning_effort="none")
response = llm.invoke("파이썬에서 리스트와 튜플의 차이를 한 문장으로 알려 줘.")
print(response.content)
