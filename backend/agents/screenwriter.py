import asyncio
import json
import os

from groq import Groq

from state import VideoGenState

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


async def run_screenwriter(state: VideoGenState) -> VideoGenState:
    client = Groq(api_key=os.environ["GROQ_API_KEY"])

    theorem_text = "\n\n".join([t["body"] for t in state["extracted_theorems"]])

    with open("prompts/screenwriter.txt", "r", encoding="utf-8") as f:
        system_prompt = f.read()

    user_prompt = f"Comprehensive Theorem Profile:\n{theorem_text}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    for _ in range(2):
        await asyncio.sleep(1)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.2,
            max_tokens=4096,
        )
        text = (response.choices[0].message.content or "").strip()

        if text.startswith("```"):
            parts = text.split("```")
            if len(parts) > 1:
                text = parts[1]
            text = text.removeprefix("json").strip()

        try:
            script = json.loads(text)
            if "scenes" not in script or not script["scenes"]:
                raise AssertionError("Missing scenes")
            state["script"] = script
            state["status"] = "coding"
            return state
        except (json.JSONDecodeError, AssertionError):
            messages.append({"role": "assistant", "content": text})
            messages.append({"role": "user", "content": "Fix the JSON syntax error and return only valid JSON."})
            await asyncio.sleep(1)

    state["status"] = "failed"
    state["error"] = "Screenwriter failed to produce valid JSON after 2 attempts"
    return state
