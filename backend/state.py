from typing import TypedDict, Optional, List, Dict, Any


class VideoGenState(TypedDict):
    pdf_path: str
    job_id: str
    extracted_theorems: List[dict]
    script: Dict[str, Any]
    manim_code: str
    manim_error: Optional[str]
    render_attempts: int
    rendered_video_path: Optional[str]
    audio_path: Optional[str]
    final_video_path: Optional[str]
    error: Optional[str]
    status: str
