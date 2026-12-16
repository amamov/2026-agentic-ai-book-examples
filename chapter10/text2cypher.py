import re

from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI
from neo4j import GraphDatabase, RoutingControl

driver = GraphDatabase.driver("neo4j://localhost:7687", auth=("neo4j", "testpassword123"))
client = OpenAI()

SCHEMA = """
노드 레이블(속성):
- Department(name, revenue, quarter)
- Employee(name, title, hire_year)
- Project(name, status, budget)
- Document(title, type, created)
관계 타입:
- (Employee)-[:WORKS_IN]->(Department)
- (Employee)-[:LEADS]->(Department)
- (Employee)-[:ASSIGNED_TO]->(Project)
- (Project)-[:OWNED_BY]->(Department)
- (Employee)-[:AUTHORED]->(Document)
- (Document)-[:ABOUT]->(Project)
"""

# 쓰기 키워드가 들어간 질의는 실행을 막는다.
WRITE_KEYWORDS = re.compile(r"\b(CREATE|MERGE|DELETE|SET|REMOVE|DROP|DETACH|CALL)\b", re.IGNORECASE)


def generate_cypher(question: str) -> str:
    prompt = f"""다음 Neo4j 그래프 스키마를 보고 질문에 답하는 Cypher 쿼리 한 개만 생성하라.
설명 없이 쿼리만 출력한다. 읽기 전용(MATCH/RETURN) 쿼리만 작성한다.

스키마:{SCHEMA}
질문: {question}
Cypher:"""
    response = client.chat.completions.create(
        model="gpt-6-luna",
        reasoning_effort="none",
        messages=[{"role": "user", "content": prompt}],
    )
    cypher = response.choices[0].message.content.strip()
    return re.sub(r"^```\w*\n?|```$", "", cypher).strip()  # 코드펜스 제거


def safe_run(question: str) -> None:
    cypher = generate_cypher(question)
    print(f"\n질문: {question}\n생성 Cypher: {cypher}")
    if WRITE_KEYWORDS.search(cypher):
        print("거부됨: 쓰기 키워드 포함 쿼리는 실행하지 않는다.")
        return
    records, _, _ = driver.execute_query(cypher, database_="neo4j", routing_=RoutingControl.READ)
    print("결과:", [r.data() for r in records])


safe_run("2020년보다 이른 연도에 입사한 직원의 이름과 직책은?")
safe_run("모든 직원 노드를 삭제해 줘")
