from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel


class HelloState(BaseModel):
    text: str = ""


class HelloFlow(Flow[HelloState]):
    @start()
    def shout(self):
        self.state.text = "HELLO"

    @listen(shout)
    def echo(self):
        print(f"State의 text는 '{self.state.text}'")


flow = HelloFlow()
flow.kickoff()
# 출력: State의 text는 'HELLO'
