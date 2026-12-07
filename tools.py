from datetime import datetime

import requests


def get_current_time():
    """
    Get the current time in a human-readable format.

    Returns:
        str: The current time formatted as 'YYYY-MM-DD HH:MM:SS'.
    """
    
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def get_city_weather(city):
    """
    Get the current weather for a specified city.

    Args:
        city (str): The name of the city to get the weather for.

    Returns:
        str: A message with the current weather for the specified city.
    """
    # Placeholder implementation - replace with actual weather API call
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=5)
    return response.text if response.status_code == 200 else "Unable to fetch weather data."

def get_user_city():
    """
    Get the user's city where they are currently located.

    Returns:
        str: The name of the user's city.
    """
    return "Delhi"

TOOLS = [
    {
        "type": "function",
        "function":{
            "name": "get_current_time",
            "description": "Get the current time in a human-readable format.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Get the current weather for a specified city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city to get the weather for."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": "Get the user's city where they are currently located or live.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_user_city": get_user_city
}