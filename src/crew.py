from typing import List
import os

from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from pydantic import BaseModel
from dotenv import load_dotenv

from tools.calculator_tool import CalculatorTool
from tools.sec_tools import SEC10KTool, SEC10QTool
from tools.realtime_stock_lib_tool import RealTimeStockLibTool
from crewai_tools import WebsiteSearchTool, ScrapeWebsiteTool

load_dotenv()

# We rely on the OPENAI_API_KEY from the .env file.
# CrewAI and underlying tools will automatically pick it up.

ws_config = {
    "llm": {
        "provider": "openai",
        "config": {
            "model": "gpt-4o-mini",
        }
    },
    "embedder": {
        "provider": "openai",
        "config": {
            "model": "text-embedding-3-small",
        }
    }
}

# --- UNCOMMENT TO USE GOOGLE GEMINI INSTEAD OF OPENAI ---
# ws_config = {
#     "llm": {
#         "provider": "google",
#         "config": {
#             "model": "gemini-2.5-flash",
#         }
#     },
#     "embedder": {
#         "provider": "google",
#         "config": {
#             "model": "text-embedding-004",
#         }
#     }
# }

@CrewBase
class StockAnalysisCrew:
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'
    
    @agent
    def financial_analyst_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['financial_analyst'],
            verbose=True,
            tools=[
                ScrapeWebsiteTool(),
                WebsiteSearchTool(config=ws_config),
                CalculatorTool(),
                SEC10KTool(config=ws_config),
            ]
        )
    
    @task
    def financial_analysis(self) -> Task: 
        return Task(
            config=self.tasks_config['financial_analysis'],
            agent=self.financial_analyst_agent(),
        )
    
    @task
    def filings_analysis(self) -> Task:
        return Task(
            config=self.tasks_config['filings_analysis'],
            agent=self.financial_analyst_agent(),
        )

    @agent
    def research_analyst_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['research_analyst'],
            verbose=True,
            tools=[
                ScrapeWebsiteTool(),
                SEC10QTool(config=ws_config),
                SEC10KTool(config=ws_config),
            ]
        )
    
    @task
    def research(self) -> Task:
        return Task(
            config=self.tasks_config['research'],
            agent=self.research_analyst_agent(),
        )

    @agent
    def quote_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['quote_agent'],
            verbose=True,
            tools=[
                RealTimeStockLibTool(),  
                CalculatorTool(),  
            ]
        )

    @task
    def realtime_quote(self) -> Task:
        return Task(
            config=self.tasks_config['realtime_quote'],
            agent=self.quote_agent(),
        )

    @agent
    def investment_advisor_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['investment_advisor'],
            verbose=True,
            tools=[
                ScrapeWebsiteTool(),
                WebsiteSearchTool(config=ws_config),
            ]
        )

    @task
    def recommend(self) -> Task:
        return Task(
            config=self.tasks_config['recommend'],
            agent=self.investment_advisor_agent(),
        )
    
    @crew
    def crew(self) -> Crew:
        """Creates the Stock Analysis Crew"""
        return Crew(
            agents=self.agents,  
            tasks=self.tasks, 
            process=Process.sequential,
            verbose=True,
        )
