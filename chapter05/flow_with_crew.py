# 예제 5.5: Flow 메서드에서 Crew를 호출하는 연결 방식만 보여 주는 축약 예제다.
# Agent, Task, Crew의 구체적인 정의를 생략했으므로 이 파일은 그대로 실행하지 않는다.
# 실행 가능한 완성 코드는 fund_flow.py를 참고한다.
from crewai import Agent, Crew, Process, Task
from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel

# Agent, Task, Crew 정의는 4장의 패턴과 같으므로 생략
analyst_crew: Crew = ...    # role="분석가", task.description="ticker {ticker}를 분석"


class State(BaseModel):
    ticker: str = ""
    report: str = ""


class CrewBindingFlow(Flow[State]):
    @start()
    def call_analyst(self):
        result = analyst_crew.kickoff(inputs={"ticker": self.state.ticker})
        self.state.report = str(result.raw)

    @listen(call_analyst)
    def show(self):
        print(self.state.report)
