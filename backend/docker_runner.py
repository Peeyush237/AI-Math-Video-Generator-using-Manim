import asyncio
import os
import subprocess
import traceback
from typing import Tuple


def _find_rendered_mp4(output_dir: str) -> str:
    for root, _, files in os.walk(output_dir):
        for file_name in files:
            if file_name.endswith(".mp4"):
                return os.path.join(root, file_name)
    return ""


def _run_subprocess(cmd: list[str], timeout: int) -> Tuple[int, str, str]:
    """Run a subprocess synchronously and return (returncode, stdout, stderr)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", f"Process timed out after {timeout} seconds"
    except FileNotFoundError as e:
        return -2, "", f"FileNotFoundError: {str(e)}"
    except Exception as e:
        return -3, "", f"{type(e).__name__}: {str(e)}"


async def run_manim_in_docker(script_path: str, job_id: str) -> Tuple[bool, str, str]:
    output_dir = os.path.abspath(f"./outputs/{job_id}")
    os.makedirs(output_dir, exist_ok=True)
    abs_script = os.path.abspath(script_path)

    cmd = [
        "docker",
        "run",
        "--rm",
        "--memory=512m",
        "--cpus=1.0",
        "--network=none",
        "-v",
        f"{abs_script}:/manim/scene.py:ro",
        "-v",
        f"{output_dir}:/manim/output",
        "theoremexplain_manim",
        "manim",
        "/manim/scene.py",
        "TheoremScene",
        "-ql",
        "--media_dir",
        "/manim/output",
    ]

    try:
        returncode, stdout, stderr = await asyncio.to_thread(_run_subprocess, cmd, 180)

        if returncode == 0:
            video_path = _find_rendered_mp4(output_dir)
            if video_path:
                return True, video_path, ""
            return False, "", "Render succeeded but no .mp4 file found"

        if returncode == -1:
            return False, "", "Docker render timed out after 180 seconds"
        if returncode == -2:
            return False, "", stderr

        err_text = stderr if stderr.strip() else stdout
        return False, "", err_text

    except Exception as e:
        return False, "", f"Docker execution error: {str(e)}"


async def run_manim_locally(script_path: str, job_id: str) -> Tuple[bool, str, str]:
    output_dir = os.path.abspath(f"./outputs/{job_id}")
    os.makedirs(output_dir, exist_ok=True)
    abs_script = os.path.abspath(script_path)

    manim_bin = os.getenv("MANIM_BIN", "manim")
    cmd = [
        manim_bin,
        abs_script,
        "TheoremScene",
        "-ql",
        "--media_dir",
        output_dir,
        "--disable_caching",
        "--flush_cache",
    ]

    # Debug log
    debug_log = os.path.join(output_dir, "manim_debug.log")
    with open(debug_log, "a", encoding="utf-8") as dbg:
        dbg.write(f"\n{'='*60}\n")
        dbg.write(f"Job: {job_id}\n")
        dbg.write(f"Command: {cmd}\n")
        dbg.write(f"Script exists: {os.path.exists(abs_script)}\n")
        dbg.write(f"MANIM_BIN exists: {os.path.exists(manim_bin)}\n")

    try:
        returncode, stdout, stderr = await asyncio.to_thread(_run_subprocess, cmd, 240)

        with open(debug_log, "a", encoding="utf-8") as dbg:
            dbg.write(f"Return code: {returncode}\n")
            dbg.write(f"STDERR (last 500):\n{stderr[-500:]}\n")

        if returncode == -2:
            return (
                False,
                "",
                "Local render mode is enabled, but 'manim' is not installed or not on PATH. "
                "Install Manim 0.18.1 or set MANIM_BIN to the executable path.",
            )

        if returncode == -1:
            return False, "", "Local Manim render timed out after 240 seconds"

        if returncode == 0:
            video_path = _find_rendered_mp4(output_dir)
            with open(debug_log, "a", encoding="utf-8") as dbg:
                dbg.write(f"Found video: {video_path}\n")
            if video_path:
                return True, video_path, ""
            return False, "", "Local render succeeded but no .mp4 file found"

        err_text = stderr if stderr.strip() else stdout
        return False, "", err_text

    except Exception as e:
        tb = traceback.format_exc()
        with open(debug_log, "a", encoding="utf-8") as dbg:
            dbg.write(f"Exception: {type(e).__name__}: {str(e)}\n{tb}\n")
        return False, "", f"Local Manim execution error: {type(e).__name__}: {str(e)}"


async def run_manim_renderer(script_path: str, job_id: str) -> Tuple[bool, str, str]:
    render_mode = os.getenv("RENDER_MODE", "local").strip().lower()
    if render_mode == "docker":
        return await run_manim_in_docker(script_path, job_id)
    return await run_manim_locally(script_path, job_id)

