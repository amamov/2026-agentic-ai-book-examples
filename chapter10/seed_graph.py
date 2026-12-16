from neo4j import GraphDatabase

URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "testpassword123")

driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()

# 검증 반복을 위해 기존 데이터를 비운다.
driver.execute_query("MATCH (n) DETACH DELETE n", database_="neo4j")

# 부서(revenue = 지난 분기 매출, 억 원)
departments = [
    {"name": "영업부", "revenue": 12.5, "quarter": "2026-Q1"},
    {"name": "개발부", "revenue": 8.0, "quarter": "2026-Q1"},
    {"name": "마케팅부", "revenue": 5.5, "quarter": "2026-Q1"},
    {"name": "인사부", "revenue": 0.0, "quarter": "2026-Q1"},
]
driver.execute_query(
    """UNWIND $rows AS row
       MERGE (d:Department {name: row.name})
       SET d.revenue = row.revenue, d.quarter = row.quarter""",
    rows=departments, database_="neo4j",
)

# 직원
employees = [
    {"name": "김영업", "title": "영업부장", "hire_year": 2018},
    {"name": "이개발", "title": "개발팀장", "hire_year": 2019},
    {"name": "박마케", "title": "마케팅팀장", "hire_year": 2020},
    {"name": "최인사", "title": "인사팀장", "hire_year": 2017},
    {"name": "정개발", "title": "개발자", "hire_year": 2021},
    {"name": "한영업", "title": "영업담당", "hire_year": 2022},
    {"name": "윤개발", "title": "개발자", "hire_year": 2023},
    {"name": "강마케", "title": "마케터", "hire_year": 2022},
    {"name": "조영업", "title": "영업담당", "hire_year": 2024},
]
driver.execute_query(
    """UNWIND $rows AS row
       MERGE (e:Employee {name: row.name})
       SET e.title = row.title, e.hire_year = row.hire_year""",
    rows=employees, database_="neo4j",
)

projects = [
    {"name": "차세대CRM", "status": "진행중", "budget": 3.0},
    {"name": "신규고객유치", "status": "진행중", "budget": 2.0},
    {"name": "브랜드리뉴얼", "status": "완료", "budget": 1.5},
    {"name": "사내복지개선", "status": "계획", "budget": 0.5},
    {"name": "데이터플랫폼", "status": "진행중", "budget": 4.0},
]
documents = [
    {"title": "CRM기획서", "type": "기획서", "created": "2026-01"},
    {"title": "영업전략보고서", "type": "보고서", "created": "2026-02"},
    {"title": "브랜드가이드", "type": "가이드", "created": "2026-01"},
    {"title": "데이터아키텍처", "type": "설계서", "created": "2026-03"},
    {"title": "복지정책안", "type": "제안서", "created": "2026-02"},
]
driver.execute_query(
    """UNWIND $rows AS row
    MERGE (p:Project {name: row.name})
    SET p.status = row.status, p.budget = row.budget""",
    rows=projects, database_="neo4j",
)
driver.execute_query(
    """UNWIND $rows AS row
    MERGE (doc:Document {title: row.title})
    SET doc.type = row.type, doc.created = row.created""",
    rows=documents, database_="neo4j",
)

# 직원 → 부서 소속(WORKS_IN)
works_in = [("김영업","영업부"),("이개발","개발부"),("박마케","마케팅부"),
            ("최인사","인사부"),("정개발","개발부"),("한영업","영업부"),
            ("윤개발","개발부"),("강마케","마케팅부"),("조영업","영업부")]
driver.execute_query(
    """UNWIND $rows AS row
       MATCH (e:Employee {name: row[0]}), (d:Department {name: row[1]})
       MERGE (e)-[:WORKS_IN]->(d)""",
    rows=works_in, database_="neo4j",
)

# 부서 리더(LEADS)
leads = [("김영업","영업부"),("이개발","개발부"),("박마케","마케팅부"),("최인사","인사부")]
driver.execute_query(
    """UNWIND $rows AS row
       MATCH (e:Employee {name: row[0]}), (d:Department {name: row[1]})
       MERGE (e)-[:LEADS]->(d)""",
    rows=leads, database_="neo4j",
)

# 직원 → 프로젝트 배정 (ASSIGNED_TO), Employee → Project
assigned_to = [("이개발","차세대CRM"),("정개발","차세대CRM"),("이개발","데이터플랫폼"),
               ("윤개발","데이터플랫폼"),("김영업","신규고객유치"),("한영업","신규고객유치"),
               ("조영업","신규고객유치"),("박마케","브랜드리뉴얼"),("강마케","브랜드리뉴얼"),
               ("최인사","사내복지개선")]
# 프로젝트 → 소유 부서 (OWNED_BY), Project → Department
owned_by = [("차세대CRM","개발부"),("신규고객유치","영업부"),("브랜드리뉴얼","마케팅부"),
            ("사내복지개선","인사부"),("데이터플랫폼","개발부")]
# 직원 → 문서 작성 (AUTHORED), Employee → Document
authored = [("이개발","CRM기획서"),("김영업","영업전략보고서"),("박마케","브랜드가이드"),
            ("이개발","데이터아키텍처"),("최인사","복지정책안")]
# 문서 → 프로젝트 (ABOUT), Document → Project
about = [("CRM기획서","차세대CRM"),("영업전략보고서","신규고객유치"),("브랜드가이드","브랜드리뉴얼"),
         ("데이터아키텍처","데이터플랫폼"),("복지정책안","사내복지개선")]

driver.execute_query(
    """UNWIND $rows AS row
    MATCH (e:Employee {name: row[0]}), (p:Project {name: row[1]})
    MERGE (e)-[:ASSIGNED_TO]->(p)""",
    rows=assigned_to, database_="neo4j",
)
driver.execute_query(
    """UNWIND $rows AS row
    MATCH (p:Project {name: row[0]}), (d:Department {name: row[1]})
    MERGE (p)-[:OWNED_BY]->(d)""",
    rows=owned_by, database_="neo4j",
)
driver.execute_query(
    """UNWIND $rows AS row
    MATCH (e:Employee {name: row[0]}), (doc:Document {title: row[1]})
    MERGE (e)-[:AUTHORED]->(doc)""",
    rows=authored, database_="neo4j",
)
driver.execute_query(
    """UNWIND $rows AS row
    MATCH (doc:Document {title: row[0]}), (p:Project {name: row[1]})
    MERGE (doc)-[:ABOUT]->(p)""",
    rows=about, database_="neo4j",
)

records, _, _ = driver.execute_query(
    """MATCH (n) WITH labels(n)[0] AS label, count(*) AS cnt
       RETURN label, cnt ORDER BY label""",
    database_="neo4j",
)
for r in records:
    print(f"{r['label']}: {r['cnt']}")

driver.close()
