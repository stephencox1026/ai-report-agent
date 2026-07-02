"""Tool-calling agent loop that produces an executive brief grounded in computed stats."""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from . import tools

load_dotenv()

MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini")

SYSTEM = (
    "You are a data analyst writing an executive brief. "
    "Use the provided tools to compute every number you cite — never estimate. "
    "First explore the data with load_data, then call stat tools as needed. "
    "When done, write a concise markdown brief with: Executive Summary, Key Metrics "
    "(bulleted, with the real numbers), Notable Segments, and Recommendations."
)


def generate_brief(csv_path: str, title: str, max_steps: int = 8) -> str:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Write a brief titled '{title}' for the dataset at '{csv_path}'."},
    ]

    for _ in range(max_steps):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools.TOOL_SCHEMA,
            temperature=0.2,
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content

        for call in msg.tool_calls:
            fn = tools.TOOLS[call.function.name]
            args = json.loads(call.function.arguments or "{}")
            try:
                result = fn(**args)
            except Exception as e:  # surface tool errors back to the model
                result = json.dumps({"error": str(e)})
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            })

    return "Agent reached max steps before finishing. Increase max_steps or simplify the request."
