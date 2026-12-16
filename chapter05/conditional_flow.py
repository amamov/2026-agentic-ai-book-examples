from crewai.flow.flow import Flow, listen, router, start
from pydantic import BaseModel


class State(BaseModel):
    market: str = ""    # "bull" | "bear" | "neutral"


class RoutingFlow(Flow[State]):
    @start()
    def detect_market(self):
        # 실제 환경에서는 시장 데이터를 조회한다.
        # 여기서는 미리 채워둔다.
        pass

    @router(detect_market)
    def route(self):
        return self.state.market    # "bull" | "bear" | "neutral" 문자열 반환

    @listen("bull")
    def handle_bull(self):
        print("강세장: 트렌드, 성장성 분석으로 진행")

    @listen("bear")
    def handle_bear(self):
        print("약세장: 안전성, 배당 분석으로 진행")

    @listen("neutral")
    def handle_neutral(self):
        print("중립장: 네 분석가 모두 호출")


flow = RoutingFlow()
flow.state.market = "bull"
flow.kickoff()
# 출력: 강세장: 트렌드, 성장성 분석으로 진행
