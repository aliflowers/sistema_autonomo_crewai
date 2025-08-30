import os
from crewai_tools import SerperDevTool

os.environ["SERPER_API_KEY"] = os.getenv("SERPER_API_KEY", "")
web_search_tool = SerperDevTool()
