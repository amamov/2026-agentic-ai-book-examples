from dotenv import load_dotenv
from crewai import Agent, Crew, LLM, Process, Task

load_dotenv()

greeter = Agent(
    role="인사 담당자",
    goal="주어진 주제에 맞춰 짧고 따뜻한 인사말을 작성한다",
    backstory="첫인상이 중요한 호텔 프런트 근무 경력 10년.",
    llm=LLM(
        model="openai/gpt-6-luna",
        temperature=0.2,
        extra_body={"reasoning_effort": "none"},
        additional_drop_params=["stop"],  # gpt-6-luna는 stop 파라미터를 받지 않는다
    ),
    verbose=False,
)

greet_task = Task(
    description=(
        "'{occasion}' 상황에 어울리는 인사말을 한 줄로 작성하라. "
        "이모지 사용 금지."
    ),
    expected_output="한 문장짜리 인사말.",
    agent=greeter,
)

crew = Crew(agents=[greeter], tasks=[greet_task], process=Process.sequential)
result = crew.kickoff(inputs={"occasion": "첫 출근일"})
print(result)
