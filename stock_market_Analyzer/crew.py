from dotenv import load_dotenv
import os
from crewai.tools import BaseTool
import requests
from typing import ClassVar
from crewai import Crew,Task,LLM,Agent
from crewai.project import crew , task , CrewBase ,agent
from crewai import Process
import yaml
import os
from crewai_tools import DirectoryReadTool,FileWriterTool ,FileReadTool,SerperDevTool
from tools  import RecommendationTool
from tools import AlphaVantageTool
from flask import Flask , request , render_template ,jsonify
from flask_cors import CORS
# Load environment variables from .env
_ = load_dotenv()
llm = LLM(
    model="gemini/gemini-2.0-flash",  # or "gemini-2.0-flash" depending on LiteLLM version
    temperature=0.7,
    api_key=os.environ.get("GEMINI_API_KEY"))
serper_api_key = os.environ.get("SERPER_API_KEY")
@CrewBase
class MarketCrew:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    agent_confiq_path = os.path.join(base_dir, 'config', 'market_agents.yaml')
    task_confiq_path = os.path.join(base_dir, 'config', 'market_task.yaml')

    with open(agent_confiq_path, 'r') as file:
        agent_confiq = yaml.safe_load(file)

    with open(task_confiq_path, 'r') as file:
        task_confiq = yaml.safe_load(file)
    @agent
    def researcher_agent(self) -> Agent:
        return Agent(
            config=self.agent_confiq['research_agent'],
            reasoning=False,
            llm=llm,
            allow_delegation=False,
            max_rpm=3,
            tools=[AlphaVantageTool()]
        )
    def analysis_agent(self) ->Agent:
        return Agent(
            config=self.agent_confiq['analysis_agent'],
            reasoning=False,
            llm=llm,
            allow_delegation=False,

            max_rpm=3
        )
    def advisor_agent(self) ->Agent:
        return Agent(
            config=self.agent_confiq['advisory_agent'],
            reasoning=False,
            llm= llm,
            allow_delegation=False,
            tools=[RecommendationTool()],
            max_rpm=3
        )
    @task
    def research_task(self) ->Task:
        return Task(
            config=self.task_confiq['research_task'],
            agent=self.researcher_agent()
        )
    @task
    def analysis_task(self) ->Task:
        return Task(config=self.task_confiq['analysis_task'],
                    agent=self.analysis_agent())
    @task
    def advisory_task(self) ->Task:
        return Task(
            config=self.task_confiq['advice_task'],
            agent=self.advisor_agent()
        )
    @crew
    def marketingcrew(self) ->Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process= Process.sequential,
            verbose=True,
            planning=True,
            planning_llm=llm,
            max_rpm=3
        )
#if __name__ == "__main__":
    # Prepare the inputs for the stock market workflow
#inputs = {
        "symbol": "AAPL"}
    # Instantiate your stock market crew (replace MeetingCrew with your class)
crew = MarketCrew()  # or the appropriate class for your project

    # Kick off the crew workflow with your inputs
#crew.marketingcrew().kickoff(inputs=inputs)

print("Stock market preparation crew has been successfully created and run.")
app =  Flask(
    __name__,
    static_folder="static",
    template_folder="template"

)
CORS(app , resources={r"/*":{"origin":"*"}})
app.config["JSONIFY_PRETTYPRINT_REGULAR"] = True
app.config["JSON_SORT_KEYS"] = False
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
@app.get("/")
def index():
    return render_template("index.html")
@app.get("/health")
def health():
    return jsonify({"status":"ok"}),200 
@app.post("/ask")
def ask():
    try:
        data = request.get_json(force=True , silent= False)
        inputs = str(data.get("inputs","")).strip()
        if not inputs:
            return jsonify({"error":"missing inputs argument"})
        answer = crew.marketingcrew().kickoff(inputs=inputs)
        return jsonify({"answer": answer}),200
    except Exception as e:
        return jsonify({"error":str(e)}),500

    
