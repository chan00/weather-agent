"""
Weather Data MCP Server
========================
A custom MCP server built with FastMCP that exposes weather data tools.
The ADK agent connects to this server via the Model Context Protocol (stdio transport).
"""
import json
import os
from fastmcp import FastMCP
# Initialize the MCP server
mcp = FastMCP("WeatherDataServer")
# Load weather data from the bundled JSON file
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_data", "weather_data.json")
def _load_weather_data() -> dict:
    """Load weather data from the JSON file."""
    with open(DATA_FILE, "r") as f:
        return json.load(f)
@mcp.tool()
def list_cities() -> dict:
    """
    List all available cities that have weather data.
    Returns a dictionary with city keys and their display names and countries.
    """
    data = _load_weather_data()
    cities = {}
    for key, city_data in data["cities"].items():
        cities[key] = {
            "name": city_data["name"],
            "country": city_data["country"],
        }
    return {"available_cities": cities}
@mcp.tool()
def get_weather(city: str) -> dict:
    """
    Get the current weather conditions for a specific city.
    Args:
        city: The city name to get weather for (e.g., 'tokyo', 'new_york', 'london', 'mumbai', 'sydney', 'paris').
              Use lowercase with underscores for multi-word city names.
    Returns:
        A dictionary containing current weather data including temperature,
        humidity, wind speed, condition, UV index, and visibility.
    """
    data = _load_weather_data()
    # Normalize the city name: lowercase, replace spaces with underscores
    city_key = city.lower().strip().replace(" ", "_")
    if city_key not in data["cities"]:
        available = ", ".join(data["cities"].keys())
        return {
            "error": f"City '{city}' not found. Available cities: {available}"
        }
    city_data = data["cities"][city_key]
    return {
        "city": city_data["name"],
        "country": city_data["country"],
        "current_conditions": city_data["current"],
    }
@mcp.tool()
def get_forecast(city: str, days: int = 3) -> dict:
    """
    Get the weather forecast for a specific city.
    Args:
        city: The city name to get the forecast for (e.g., 'tokyo', 'new_york', 'london').
              Use lowercase with underscores for multi-word city names.
        days: Number of forecast days to return (1-3). Defaults to 3.
    Returns:
        A dictionary containing the forecast data with daily high/low temperatures,
        conditions, and rain probability.
    """
    data = _load_weather_data()
    # Normalize the city name
    city_key = city.lower().strip().replace(" ", "_")
    if city_key not in data["cities"]:
        available = ", ".join(data["cities"].keys())
        return {
            "error": f"City '{city}' not found. Available cities: {available}"
        }
    # Clamp days to valid range
    days = max(1, min(days, 3))
    city_data = data["cities"][city_key]
    forecast = city_data["forecast"][:days]
    return {
        "city": city_data["name"],
        "country": city_data["country"],
        "forecast_days": days,
        "forecast": forecast,
    }
if __name__ == "__main__":
    # Run the MCP server using stdio transport (default)
    mcp.run()
