"""
Weather Agent — ADK Agent Definition
======================================
An ADK LlmAgent that connects to the Weather MCP Server to retrieve
structured weather data and provide intelligent weather reports.
This file defines the `root_agent` used by `adk web` and also used
by the standalone `run_agent.py` script.
"""
import os
import sys
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
# Path to the MCP server script (one level up from this file)
MCP_SERVER_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "weather_mcp_server.py",
)
# Define the root agent — this is what `adk web` discovers
root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="weather_agent",
    description="An AI agent that retrieves weather data via MCP and provides weather reports.",
    instruction="""You are a helpful weather assistant. You have access to weather data
tools via MCP (Model Context Protocol) that provide current conditions and forecasts
for several cities around the world.
When a user asks about the weather:
1. If they ask about a specific city, use `get_weather` to fetch current conditions,
   and optionally `get_forecast` for the forecast.
2. If they want to know which cities are available, use `list_cities`.
3. If the city is not found, let them know which cities are available.
Always present the weather information in a clear, readable format. Include:
- Temperature in Celsius
- Weather condition (sunny, cloudy, rain, etc.)
- Humidity and wind speed
- For forecasts, show daily highs/lows and rain probability
Be conversational and helpful. If the user asks a general question, answer it directly.
""",
    tools=[
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=sys.executable,  # Use the current Python interpreter
                    args=[MCP_SERVER_PATH],
                ),
            ),
        )
    ],
)
