import { useRef, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function UploadPanel({ onJobCreated, disabled }) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");

  const validatePdf = (file) => {
    if (!file) return false;
    const isPdf = file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
    if (!isPdf) {
      setError("Please select a .pdf file only.");
      return false;
    }
    setError("");
    return true;
  };

  const onPickFile = (file) => {
    if (validatePdf(file)) {
      setSelectedFile(file);
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragOver(false);
    if (disabled || uploading) return;
    const file = event.dataTransfer.files?.[0];
    onPickFile(file);
  };

  const handleSubmit = async () => {
    if (!selectedFile || disabled) return;

    setUploading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(`${API_URL}/generate-video/`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      onJobCreated(data.job_id);
    } catch (err) {
      setError(err.message || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="glass-panel rounded-2xl p-6 shadow-xl">
      <h2 className="text-2xl font-bold mb-2">Upload Research Paper</h2>
      <p className="text-slate-600 mb-4 text-sm">
        Drop the Burges (1998) SVM PDF or any theorem-heavy paper to generate a narrated animation.
      </p>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled && !uploading) setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        className={`rounded-xl border-2 border-dashed p-8 text-center transition-all ${
          dragOver ? "border-cyan-700 bg-cyan-50" : "border-slate-300 bg-white/60"
        } ${disabled ? "opacity-60 cursor-not-allowed" : "cursor-pointer"}`}
        onClick={() => !disabled && !uploading && inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          className="hidden"
          disabled={disabled || uploading}
          onChange={(e) => onPickFile(e.target.files?.[0])}
        />
        <p className="font-medium">Drag and drop PDF here, or click to browse</p>
      </div>

      {selectedFile && (
        <div className="mt-4 rounded-lg bg-emerald-50 border border-emerald-200 p-3 text-sm">
          <p className="font-semibold">Selected: {selectedFile.name}</p>
          <p className="text-slate-600">Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB</p>
        </div>
      )}

      {error && <p className="text-red-700 mt-3 text-sm">{error}</p>}

      <button
        type="button"
        disabled={!selectedFile || disabled || uploading}
        onClick={handleSubmit}
        className="mt-5 w-full rounded-xl bg-cyan-700 px-4 py-3 text-white font-semibold disabled:bg-slate-400"
      >
        {uploading ? "Uploading..." : "Generate Video"}
      </button>
    </div>
  );
}
