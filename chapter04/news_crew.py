from crewai import Agent, Crew, Process, Task
from crewai.llm import LLM

from tools import fetch_korean_news, fetch_global_news, extract_article_body

llm = LLM(
    model="openai/gpt-6-luna",
    temperature=0.2,
    extra_body={"reasoning_effort": "none"},
    additional_drop_params=["stop"],  # gpt-6-luna는 stop 파라미터를 받지 않는다
)

news_collector = Agent(
    role="시니어 IT와 AI 뉴스 리서처",
    goal="한국과 글로벌 AI 및 에이전트 분야의 주요 기사 메타데이터를 수집한다",
    backstory=(
        "15년 경력의 IT 전문 기자. 한국과 영어권 주요 매체의 RSS 구독과 "
        "기사 품질 판단에 익숙하다. 자극적 제목보다 실제 가치를 본다."
    ),
    tools=[fetch_korean_news, fetch_global_news],
    llm=llm,
    allow_delegation=False,
    verbose=True,
)

article_editor = Agent(
    role="시니어 기사 편집자 겸 번역가",
    goal="수집된 기사 URL 각각의 본문을 가져와 3~4문장 한국어 요약으로 정리한다",
    backstory=(
        "한국어와 영어 양방향 편집 10년 경력. 영문 원문의 핵심을 한국 독자가 "
        "바로 이해할 수 있는 평이한 한국어로 옮기는 데 능숙하다."
    ),
    tools=[extract_article_body],
    llm=llm,
    allow_delegation=False,
    verbose=True,
)

curator = Agent(
    role="AI 뉴스 큐레이션 데스크 에디터",
    goal="편집된 기사 중 오늘 가장 중요한 5~10건을 선별해 브리핑 리포트로 구성한다",
    backstory=(
        "20년 경력의 데스크 에디터. 독자의 시간을 귀하게 여기며, "
        "중복 및 광고성 기사를 가려내고 영향력 있는 소식을 상단에 배치하는 감각이 있다."
    ),
    tools=[],  # 큐레이터는 도구 없이 LLM 판단만 사용
    llm=llm,
    allow_delegation=False,
    verbose=True,
)


# news_crew.py에 이어서 작성
collect_korean_task = Task(
    description=(
        "fetch_korean_news 도구를 사용해 국내 AI 및 에이전트 관련 최신 기사 "
        "최대 10건의 메타데이터를 수집한다.\n\n"
        "반드시 도구를 호출하여 실제 데이터를 가져오고, 절대로 기사 목록을 "
        "임의로 생성하지 않는다. 수집 대상 주제는 '{topic}'이다."
    ),
    expected_output=(
        "각 기사가 title, link, summary, published 네 키를 가지는 JSON 배열. "
        "본문은 포함하지 않는다."
    ),
    agent=news_collector,
    output_file="output/korean_news.json",
)

collect_global_task = Task(
    description=(
        "fetch_global_news 도구를 사용해 영어권 AI 및 에이전트 관련 최신 기사 "
        "최대 10건의 메타데이터를 수집한다.\n\n"
        "반드시 도구를 호출하고, 목록을 임의로 생성하지 않는다. "
        "수집 대상 주제는 '{topic}' 이다."
    ),
    expected_output=(
        "각 기사가 title, link, summary, published 네 키를 가지는 JSON 배열."
    ),
    agent=news_collector,
    output_file="output/global_news.json",
)

edit_task = Task(
    description=(
        "이전 두 Task에서 수집된 한국·글로벌 기사 메타데이터를 합쳐, "
        "각 기사의 link에 대해 extract_article_body 도구를 호출하여 본문을 가져온다.\n\n"
        "가져온 본문을 바탕으로 3~4문장의 한국어 요약을 작성한다. "
        "본문 추출이 실패해 빈 문자열이 반환된 기사는 summary 필드의 값을 "
        "대신 사용해 요약한다.\n\n"
        "환각 금지: 본문에 없는 수치, 인물, 발언을 추가하지 않는다."
    ),
    expected_output=(
        "각 항목이 title, link, published, summary_ko, source 다섯 키를 가지는 "
        "JSON 배열. source는 한국 기사면 ko, 글로벌 기사면 global로 표시한다."
    ),
    agent=article_editor,
    context=[collect_korean_task, collect_global_task],
    output_file="output/edited_articles.json",
)

curate_task = Task(
    description=(
        "편집자가 정리한 기사 목록에서 오늘 독자가 반드시 알아야 할 5~10건을 선별한다.\n\n"
        "선별 기준:\n"
        " - 산업 및 기술 영향력\n"
        " - 중복되거나 광고성인 기사 제외\n"
        " - 한국과 글로벌 소식의 균형\n\n"
        "선별된 기사를 마크다운 브리핑 리포트로 구성한다. 포맷:\n"
        "  # {date} AI 뉴스 브리핑\n"
        "  ## 1. 기사 제목\n"
        "  - 출처: 원문 링크\n"
        "  - 요약: 3~4문장\n"
        "  ...\n"
    ),
    expected_output="마크다운 형식의 브리핑 리포트 한 편.",
    agent=curator,
    context=[edit_task],
    output_file="output/final_report.md",
)


# news_crew.py에 이어서 작성
news_crew = Crew(
    agents=[news_collector, article_editor, curator],
    tasks=[
        collect_korean_task,
        collect_global_task,
        edit_task,
        curate_task,
    ],
    process=Process.sequential,
    verbose=True,
)
