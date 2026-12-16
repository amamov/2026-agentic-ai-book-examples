from neo4j import GraphDatabase

URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "testpassword123")
_driver = GraphDatabase.driver(URI, auth=AUTH)


def get_top_department() -> dict:
    """매출(revenue)이 가장 높은 부서와 그 부서의 리더를 반환한다.
    '매출 1위 부서', '가장 잘 나가는 부서의 팀장' 같은 질문에 사용한다."""
    records, _, _ = _driver.execute_query(
        """MATCH (d:Department)
           WITH d ORDER BY d.revenue DESC LIMIT 1
           MATCH (leader:Employee)-[:LEADS]->(d)
           RETURN leader.name AS leader, d.name AS dept, d.revenue AS revenue""",
        database_="neo4j",
    )
    if not records:
        return {"found": False}
    r = records[0]
    return {"found": True, "department": r["dept"],
            "leader": r["leader"], "revenue": r["revenue"]}


def get_project_team(project_name: str) -> dict:
    """주어진 프로젝트에 배정된 직원들과 각자의 소속 부서를 반환한다."""
    records, _, _ = _driver.execute_query(
        """MATCH (e:Employee)-[:ASSIGNED_TO]->(p:Project {name: $project_name})
           MATCH (e)-[:WORKS_IN]->(d:Department)
           RETURN e.name AS employee, d.name AS dept ORDER BY e.name""",
        project_name=project_name, database_="neo4j",
    )
    return {"project": project_name,
            "members": [{"employee": r["employee"], "dept": r["dept"]} for r in records]}


def get_department_projects(department_name: str) -> dict:
    """주어진 부서가 소유한 프로젝트 목록을 반환한다."""
    records, _, _ = _driver.execute_query(
        """MATCH (p:Project)-[:OWNED_BY]->(d:Department {name: $department_name})
           RETURN p.name AS project, p.status AS status, p.budget AS budget
           ORDER BY p.budget DESC""",
        department_name=department_name, database_="neo4j",
    )
    return {"department": department_name, "projects": [r.data() for r in records]}


def get_document_author(document_title: str) -> dict:
    """주어진 문서의 작성자와 작성자의 소속 부서를 반환한다."""
    records, _, _ = _driver.execute_query(
        """MATCH (doc:Document {title: $document_title})<-[:AUTHORED]-(e:Employee)-[:WORKS_IN]->(d:Department)
           RETURN e.name AS author, d.name AS dept""",
        document_title=document_title, database_="neo4j",
    )
    if not records:
        return {"found": False}
    r = records[0]
    return {"found": True, "document": document_title, "author": r["author"], "dept": r["dept"]}
