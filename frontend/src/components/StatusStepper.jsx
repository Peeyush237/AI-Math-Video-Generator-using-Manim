import { useEffect, useMemo, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const steps = [
  { key: "extracting", label: "Reading Paper" },
  { key: "scripting", label: "Writing Script" },
  { key: "coding", label: "Generating Animation" },
  { key: "assembling", label: "Adding Audio" },
  { key: "done", label: "Complete" },
];

export default function StatusStepper({ jobId, onStatusChange }) {
  const [statusData, setStatusData] = useState({
    status: "extracting",
    error: null,
    video_url: null,
  });

  const activeIndex = useMemo(() => {
    const idx = steps.findIndex((s) => s.key === statusData.status);
    return idx === -1 ? 0 : idx;
  }, [statusData.status]);

  useEffect(() => {
    if (!jobId) return undefined;

    let timer = null;
    let isMounted = true;

    const poll = async () => {
      try {
        const response = await fetch(`${API_URL}/status/${jobId}`);
        const data = await response.json();
        if (!isMounted) return;

        setStatusData(data);
        onStatusChange(data);

        if (data.status === "done" || data.status === "failed") {
          if (timer) clearInterval(timer);
        }
      } catch (err) {
        if (!isMounted) return;
        const failure = { status: "failed", error: "Status polling failed", video_url: null };
        setStatusData(failure);
        onStatusChange(failure);
        if (timer) clearInterval(timer);
      }
    };

    poll();
    timer = setInterval(poll, 4000);

    return () => {
      isMounted = false;
      if (timer) clearInterval(timer);
    };
  }, [jobId, onStatusChange]);

  return (
    <div className="glass-panel rounded-2xl p-6 shadow-xl">
      <h2 className="text-2xl font-bold mb-4">Pipeline Status</h2>

      <div className="space-y-3">
        {steps.map((step, idx) => {
          const done = idx < activeIndex || statusData.status === "done";
          const active = idx === activeIndex && statusData.status !== "done" && statusData.status !== "failed";

          return (
            <div
              key={step.key}
              className={`flex items-center justify-between rounded-lg border p-3 ${
                done ? "border-emerald-200 bg-emerald-50" : "border-slate-200 bg-white/70"
              }`}
            >
              <p className="font-medium text-sm">
                Step {idx + 1}: {step.label} {step.key === "done" && statusData.status === "done" ? "✓" : ""}
              </p>
              <div>
                {active && <span className="spinner inline-block" />}
                {!active && done && <span className="text-emerald-700 text-sm font-semibold">Done</span>}
              </div>
            </div>
          );
        })}
      </div>

      {statusData.status === "failed" && (
        <p className="mt-4 text-sm text-red-700 font-medium">
          Error: {statusData.error || "Unknown pipeline error"}
        </p>
      )}

      <p className="mt-4 text-xs text-slate-600">Job ID: {jobId}</p>
    </div>
  );
}
