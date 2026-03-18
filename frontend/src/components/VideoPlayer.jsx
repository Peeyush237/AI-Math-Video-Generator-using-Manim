const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function VideoPlayer({ status, jobId }) {
  if (status !== "done" || !jobId) return null;

  const videoUrl = `${API_URL}/video/${jobId}`;

  return (
    <div className="glass-panel rounded-2xl p-6 shadow-xl">
      <h2 className="text-2xl font-bold mb-4">Generated Video</h2>
      <video
        controls
        autoPlay={false}
        muted={false}
        className="w-full rounded-xl border border-slate-300 bg-black"
      >
        <source src={videoUrl} type="video/mp4" />
        Your browser does not support the video tag.
      </video>

      <a
        href={videoUrl}
        download={`theorem_video_${jobId}.mp4`}
        className="inline-block mt-4 rounded-xl bg-amber-500 px-4 py-2 text-slate-900 font-semibold"
      >
        Download MP4
      </a>
    </div>
  );
}
