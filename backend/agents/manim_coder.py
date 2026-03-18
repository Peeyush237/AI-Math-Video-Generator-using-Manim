import asyncio
import os
import tempfile

from groq import Groq

from docker_runner import run_manim_renderer
from state import VideoGenState

MAX_ATTEMPTS = 3
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


async def run_manim_coder(state: VideoGenState) -> VideoGenState:
    if state["render_attempts"] >= MAX_ATTEMPTS:
        state["status"] = "failed"
        state["error"] = f"Manim rendering failed after {MAX_ATTEMPTS} attempts"
        return state

    client = Groq(api_key=os.environ["GROQ_API_KEY"])

    with open("prompts/manim_coder.txt", "r", encoding="utf-8") as f:
        system_prompt = f.read()

    if state.get("manim_error"):
        user_content = f"""PREVIOUS CODE FAILED WITH THIS ERROR:
{state['manim_error'][-2000:]}

Fix all errors. Output only corrected Python code."""
    else:
        script_summary = str(state["script"])
        user_content = f"Script to implement:\n{script_summary}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    await asyncio.sleep(1)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.1,
        max_tokens=8192,
    )
    code = (response.choices[0].message.content or "").strip()

    if "```python" in code:
        code = code.split("```python", 1)[1].split("```", 1)[0].strip()
    elif "```" in code:
        code = code.split("```", 1)[1].split("```", 1)[0].strip()

    state["manim_code"] = code

    script_path = os.path.join(tempfile.gettempdir(), f"{state['job_id']}_scene.py")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(code)

    success, video_path, error = await run_manim_renderer(script_path, state["job_id"])

    if success:
        state["rendered_video_path"] = video_path
        state["status"] = "assembling"
        state["manim_error"] = None
    else:
        state["manim_error"] = error
        state["render_attempts"] = state.get("render_attempts", 0) + 1
        if state["render_attempts"] >= MAX_ATTEMPTS:
            state["status"] = "failed"
            state["error"] = f"Manim rendering failed after {MAX_ATTEMPTS} attempts"
        else:
            state["status"] = "coding"

    return state
