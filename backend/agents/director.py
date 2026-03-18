import os

from gtts import gTTS
from moviepy.audio.AudioClip import AudioClip
from moviepy.editor import AudioFileClip, VideoFileClip, concatenate_audioclips

from state import VideoGenState


async def run_director(state: VideoGenState) -> VideoGenState:
    job_dir = f"./outputs/{state['job_id']}"
    os.makedirs(job_dir, exist_ok=True)

    full_narration = " ".join([scene["narration"] for scene in state["script"]["scenes"]])

    audio_path = f"{job_dir}/narration.mp3"
    tts = gTTS(text=full_narration, lang="en", slow=False)
    tts.save(audio_path)
    state["audio_path"] = audio_path

    video_clip = VideoFileClip(state["rendered_video_path"])
    audio_clip = AudioFileClip(audio_path)

    if audio_clip.duration > video_clip.duration:
        audio_clip = audio_clip.subclip(0, video_clip.duration)
    elif audio_clip.duration < video_clip.duration:
        silence_duration = video_clip.duration - audio_clip.duration
        silence = AudioClip(lambda t: 0.0, duration=silence_duration, fps=44100)
        audio_clip = concatenate_audioclips([audio_clip, silence])

    final_video = video_clip.set_audio(audio_clip)
    final_path = f"{job_dir}/final_output.mp4"
    final_video.write_videofile(
        final_path,
        codec="libx264",
        audio_codec="aac",
        fps=15,
        preset="ultrafast",
        logger=None,
    )

    final_video.close()
    video_clip.close()
    audio_clip.close()

    state["final_video_path"] = final_path
    state["status"] = "done"
    return state
