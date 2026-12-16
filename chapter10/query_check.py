from neo4j import GraphDatabase

URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "testpassword123")

driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()

records, _, _ = driver.execute_query(
  """MATCH (d:Department)
    WITH d ORDER BY d.revenue DESC LIMIT 1
    MATCH (leader:Employee)-[:LEADS]->(d)
    RETURN leader.name AS leader, d.name AS dept, d.revenue AS revenue""",
  database_="neo4j",
)
print(records[0].data())

records, _, _ = driver.execute_query(
  """MATCH (doc:Document {title: $title})-[:ABOUT]->(p:Project)-[:OWNED_BY]->(d:Department)
    RETURN doc.title AS document, p.name AS project, d.name AS owner_dept""",
  title="데이터아키텍처", database_="neo4j",
)
print(records[0].data())

records, _, _ = driver.execute_query(
  """MATCH (e:Employee)-[:WORKS_IN]->(d:Department)
    RETURN d.name AS dept, count(e) AS headcount
    ORDER BY headcount DESC, dept""",
  database_="neo4j",
)
for r in records:
  print(r.data())

driver.close()
