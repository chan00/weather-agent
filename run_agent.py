"""
Standalone Agent Runner
========================
Run the Weather Agent outside of `adk web`.
This script demonstrates the full MCP lifecycle:
  1. Create an MCP-connected agent
  2. Send a user query
  3. Process and print the response events
  4. Clean up the MCP connection
Usage:
    python run_agent.py
"""
import os
import sys
import asyncio
from dotenv import load_dotenv
# Load environment variables BEFORE importing google packages
load_dotenv()
from google.genai import types
from google.adk.agents.llm_agent import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
# Path to the MCP server script
MCP_SERVER_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "weather_mcp_server.py",
)
APP_NAME = "weather_mcp_app"
USER_ID = "user_1"
async def get_agent_async():
    """Creates an ADK Agent connected to the Weather MCP Server."""
    toolset = McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable,  # Use the current Python interpreter
                args=[MCP_SERVER_PATH],
            ),
        ),
    )
    agent = LlmAgent(
        model="gemini-2.5-flash",
        name="weather_agent",
        description="An AI weather assistant powered by MCP tools.",
        instruction="""You are a helpful weather assistant. You have access to weather
data tools via MCP that provide current conditions and forecasts for several cities.
When a user asks about the weather:
1. Use `get_weather` to fetch current conditions for a city.
2. Use `get_forecast` to get the forecast for a city.
3. Use `list_cities` to show available cities.
Present weather data clearly with temperature, conditions, humidity, wind speed.
Be conversational and helpful.""",
        tools=[toolset],
    )
    return agent, toolset
async def async_main():
    """Main execution: create agent, send query, process response."""
    # Create services
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        state={}, app_name=APP_NAME, user_id=USER_ID
    )
    # Create agent with MCP tools
    agent, toolset = await get_agent_async()
    # Create the runner
    runner = Runner(
        app_name=APP_NAME,
        agent=agent,
        session_service=session_service,
    )
    # Define the user query
    query = "What's the current weather in Tokyo? Also show me the 3-day forecast."
    print(f"\n{'='*60}")
    print(f"  Weather Agent (ADK + MCP)")
    print(f"{'='*60}")
    print(f"\n📝 User Query: {query}\n")
    # Send query to the agent
    content = types.Content(role="user", parts=[types.Part(text=query)])
    print("🔄 Running agent...\n")
    events_async = runner.run_async(
        session_id=session.id,
        user_id=session.user_id,
        new_message=content,
    )
    # Process response events
    async for event in events_async:
        if event.is_final_response():
            # Extract the final text response
            final_response = event.content.parts[0].text
            print(f"🤖 Agent Response:\n{'-'*40}")
            print(final_response)
            print(f"{'-'*40}\n")
        else:
            # Log intermediate events (tool calls, etc.)
            if hasattr(event, 'content') and event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        print(f"  🔧 Tool Call: {part.function_call.name}({dict(part.function_call.args)})")
                    elif hasattr(part, 'function_response') and part.function_response:
                        print(f"  ✅ Tool Response received from: {part.function_response.name}")
    # Clean up MCP connection
    print("🧹 Closing MCP server connection...")
    await toolset.close()
    print("✅ Done!\n")
if __name__ == "__main__":
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        print("\n Interrupted by user.")
    except Exception as e:
        print(f"\n Error: {e}")
        raise
