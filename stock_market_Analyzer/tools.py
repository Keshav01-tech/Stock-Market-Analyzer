from dotenv import load_dotenv
import os
from crewai.tools import BaseTool
import requests
from typing import ClassVar
from crewai import Crew,Task,LLM,Agent
from crewai.project import crew , task , CrewBase ,agent
from crewai import process
import yaml
import os
from crewai_tools import DirectoryReadTool,FileWriterTool ,FileReadTool,SerperDevTool
# Load environment variables from .env
_ = load_dotenv()
api_key = os.environ.get("SERPER_API_KEY")

class AlphaVantageTool(BaseTool):
    name: str = "AlphaVantageTool"
    description: str = "Get real-time stock price for a symbol using Alpha Vantage API"
    

    def _run(self, symbol: str) -> str:
        api_key = os.environ.get("ALPHA_VANTAGE_API_KEY")
        url = (
            f"https://www.alphavantage.co/query?"
            f"function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key}"
        )
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json().get("Global Quote")
            if data:
                # Extract useful fields (add more as needed)
                price = data.get("05. price", "N/A")
                volume = data.get("06. volume", "N/A")
                latest_day = data.get("07. latest trading day", "N/A")
                open_ = data.get("02. open", "N/A")
                high = data.get("03. high", "N/A")
                low = data.get("04. low", "N/A")
                prev_close = data.get("08. previous close", "N/A")
                change = data.get("09. change", "N/A")
                change_percent = data.get("10. change percent", "N/A")
                # You can format output as you like
                return (
                    f"Stock: {symbol}\n"
                    f"Latest Price: ${price}\n"
                    f"Open: ${open_}\n"
                    f"High: ${high}\n"
                    f"Low: ${low}\n"
                    f"Previous Close: ${prev_close}\n"
                    f"Change: {change} ({change_percent})\n"
                    f"Volume: {volume}\n"
                    f"Latest Trading Day: {latest_day}\n"
                )
            return f"Could not find data for {symbol}"

        else:
            return f"API request failed with status {response.status_code}"

'''def get_stock_price(symbol: str):
    tool = AlphaVantageTool()
    return tool._run(symbol)'''
from crewai.tools import BaseTool

class RecommendationTool(BaseTool):
    name: str = "RecommendationTool"
    description: str = "Generates buy, hold, or sell recommendations plus risk alerts based on analysis and user preferences."

    def _run(self, analysis_results: dict, user_goals: dict) -> str:
        symbol = analysis_results.get("symbol", "Unknown")
        trend = analysis_results.get("trend", "neutral").lower()
        volatility = analysis_results.get("volatility", "normal").lower()
        sentiment = analysis_results.get("news_sentiment", "neutral").lower()
        risk_tolerance = user_goals.get("risk_tolerance", "medium").lower()

        recommendation = "Hold"
        risk_alert = ""

        # Simple decision logic – extend as needed
        if trend == "up" and sentiment == "positive" and risk_tolerance != "low":
            recommendation = "Buy"
        elif trend == "down" or sentiment == "negative":
            recommendation = "Sell"

        if volatility == "high":
            risk_alert = (
                " High volatility detected! Consider hedging or reviewing your exposure."
            )

        advice = (
            f"Stock: {symbol}\n"
            f"Recommendation: {recommendation}\n"
            f"{risk_alert}"
        ).strip()

        return advice