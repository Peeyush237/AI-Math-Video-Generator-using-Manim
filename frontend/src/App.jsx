import { useMemo, useState } from "react";
import UploadPanel from "./components/UploadPanel";
import StatusStepper from "./components/StatusStepper";
import VideoPlayer from "./components/VideoPlayer";

export default function App() {
  const [jobId, setJobId] = useState("");
  const [statusData, setStatusData] = useState({ status: "idle", error: null, video_url: null });

  const busy = useMemo(
    () => !!jobId && statusData.status !== "done" && statusData.status !== "failed",
    [jobId, statusData.status]
  );

  return (
    <main className="min-h-screen p-4 md:p-8">
      <div className="mx-auto w-full max-w-5xl">
        <header className="mb-6">
          <h1 className="text-4xl md:text-5xl font-bold">TheoremExplain</h1>
          <p className="text-slate-700 mt-2">
            Multi-agent AI video generator: PDF theorem extraction, scriptwriting, Manim rendering, and narration.
          </p>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-start">
          <UploadPanel
            disabled={busy}
            onJobCreated={(id) => {
              setJobId(id);
              setStatusData({ status: "extracting", error: null, video_url: null });
            }}
          />

          {jobId ? (
            <StatusStepper
              jobId={jobId}
              onStatusChange={(data) => {
                setStatusData(data);
              }}
            />
          ) : (
            <div className="glass-panel rounded-2xl p-6 shadow-xl text-slate-600">
              Upload a PDF to start the 5-step generation pipeline.
            </div>
          )}
        </div>

        <div className="mt-6">
          <VideoPlayer status={statusData.status} jobId={jobId} />
        </div>
      </div>
    </main>
  );
}
