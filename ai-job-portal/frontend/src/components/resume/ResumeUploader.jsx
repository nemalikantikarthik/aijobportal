import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { useQueryClient } from "@tanstack/react-query";
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from "lucide-react";
import { resumesAPI } from "../../services/api";
import toast from "react-hot-toast";
import clsx from "clsx";

const MAX_SIZE_MB = 10;

/**
 * ResumeUploader
 *
 * Props:
 *   onSuccess (resume) => void   called after successful upload
 *   className  string
 */
export default function ResumeUploader({ onSuccess, className }) {
  const qc = useQueryClient();
  const [status, setStatus] = useState("idle"); // idle | uploading | success | error
  const [errorMsg, setErrorMsg] = useState("");
  const [progress, setProgress] = useState(0);

  const onDrop = useCallback(
    async (accepted, rejected) => {
      if (rejected.length > 0) {
        const err = rejected[0].errors[0]?.message || "File rejected";
        setErrorMsg(err);
        setStatus("error");
        return;
      }
      const file = accepted[0];
      if (!file) return;

      setStatus("uploading");
      setProgress(0);
      setErrorMsg("");

      // Simulate progress (real progress would need XMLHttpRequest)
      const timer = setInterval(() => setProgress((p) => Math.min(p + 15, 90)), 200);

      try {
        const res = await resumesAPI.upload(file);
        clearInterval(timer);
        setProgress(100);
        setStatus("success");
        toast.success("Resume uploaded! AI parsing in progress...");
        qc.invalidateQueries({ queryKey: ["resumes"] });
        onSuccess?.(res.data);
        setTimeout(() => setStatus("idle"), 3000);
      } catch (err) {
        clearInterval(timer);
        const msg = err.response?.data?.detail || "Upload failed. Please try again.";
        setErrorMsg(msg);
        setStatus("error");
        toast.error(msg);
      }
    },
    [qc, onSuccess]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
    },
    maxSize:  MAX_SIZE_MB * 1024 * 1024,
    maxFiles: 1,
    disabled: status === "uploading",
  });

  return (
    <div
      {...getRootProps()}
      className={clsx(
        "border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all duration-200",
        isDragActive
          ? "border-violet-500 bg-violet-950/30 scale-[1.01]"
          : status === "success"
          ? "border-green-600 bg-green-950/20"
          : status === "error"
          ? "border-red-600 bg-red-950/20"
          : "border-slate-700 bg-slate-900/50 hover:border-slate-500 hover:bg-slate-900",
        status === "uploading" && "cursor-not-allowed opacity-80",
        className
      )}
    >
      <input {...getInputProps()} />

      {/* Idle / Drag state */}
      {(status === "idle") && (
        <div className="flex flex-col items-center gap-3">
          <div
            className={clsx(
              "w-14 h-14 rounded-full flex items-center justify-center transition-colors",
              isDragActive ? "bg-violet-600" : "bg-slate-800"
            )}
          >
            <Upload size={24} className={isDragActive ? "text-white" : "text-violet-400"} />
          </div>
          <div>
            <p className="font-medium text-slate-100">
              {isDragActive ? "Release to upload" : "Drag & drop your resume here"}
            </p>
            <p className="text-sm text-slate-500 mt-1">
              PDF or DOCX · Max {MAX_SIZE_MB}MB
            </p>
          </div>
          <button
            type="button"
            className="mt-1 text-sm text-violet-400 border border-violet-700 hover:border-violet-500 px-4 py-1.5 rounded-lg transition-colors"
          >
            Browse files
          </button>
        </div>
      )}

      {/* Uploading state */}
      {status === "uploading" && (
        <div className="flex flex-col items-center gap-4">
          <Loader2 size={32} className="animate-spin text-violet-400" />
          <div className="w-full max-w-xs">
            <p className="text-sm text-slate-300 mb-2">Uploading...</p>
            <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
              <div
                className="h-full bg-violet-500 rounded-full transition-all duration-200"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        </div>
      )}

      {/* Success state */}
      {status === "success" && (
        <div className="flex flex-col items-center gap-3">
          <CheckCircle size={40} className="text-green-400" />
          <div>
            <p className="font-medium text-green-300">Upload successful!</p>
            <p className="text-sm text-slate-400 mt-1">AI is parsing your resume in the background</p>
          </div>
        </div>
      )}

      {/* Error state */}
      {status === "error" && (
        <div className="flex flex-col items-center gap-3">
          <AlertCircle size={40} className="text-red-400" />
          <div>
            <p className="font-medium text-red-300">Upload failed</p>
            <p className="text-sm text-slate-400 mt-1">{errorMsg}</p>
            <p className="text-xs text-slate-500 mt-1">Click to try again</p>
          </div>
        </div>
      )}
    </div>
  );
}
