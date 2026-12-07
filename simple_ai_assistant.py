import json

from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = []

# Safety limit to prevent infinite loops in tool calls
MAX_STEPS = 5

messages.append(
    {
        "role": "system",
        "content": "Act as a funny and witty AI assistant and answer in 20 words or less."
    }
)

while True:
    user_input = input("\nUser: ")
    if user_input.lower() in ["exit", "quit","q", "stop","end","close","terminate", "bye"]:
        break

    messages.append({"role": "user", "content": user_input})

    # Chained tool calls with a safety limit to prevent infinite loops
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=TOOLS
        )
        
        msg = response.choices[0].message

        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name

            try:
                func_args = json.loads(tool_call.function.arguments or "{}")
                fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
                result = fn(**func_args)
            except Exception as e:
                result = f"Error occurred while calling function {func_name}: {e}"

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                }
            )
    else:
        print("Maximum steps reached. Please refine your query or try again.")
        messages.append(
            {
                "role": "assistant",
                "content": "Maximum steps reached. Please refine your query or try again."
            }
        )
        continue



    messages.append(
        {
            "role": "assistant",
            "content": msg.content
        }
    )

    print("AI Assistant: " + msg.content)

