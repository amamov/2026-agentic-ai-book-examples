from crewai.flow.flow import Flow, listen, or_, router, start
from pydantic import BaseModel


class State(BaseModel):
    market: str = ""
    summary: str = ""


class FanInFlow(Flow[State]):
    @start()
    def detect_market(self):
        pass

    @router(detect_market)
    def route(self):
        return self.state.market

    @listen("bull")
    def bull_path(self):
        self.state.summary = "강세장 분석 완료"

    @listen("bear")
    def bear_path(self):
        self.state.summary = "약세장 분석 완료"

    @listen("neutral")
    def neutral_path(self):
        self.state.summary = "중립장 분석 완료"

    @listen(or_(bull_path, bear_path, neutral_path))
    def synthesize(self):
        print(f"종합: {self.state.summary}")


flow = FanInFlow()
flow.state.market = "bull"
flow.kickoff()
# 출력: 종합: 강세장 분석 완료
