import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { resumesAPI } from "../services/api";
import { Upload, FileText, Star, Trash2, ChevronDown, ChevronUp, Award } from "lucide-react";
import { Button, Card, Badge, Spinner, EmptyState } from "../components/common/UI";
import toast from "react-hot-toast";
import clsx from "clsx";

export default function ResumesPage() {
  const qc = useQueryClient();
  const [uploading, setUploading] = useState(false);
  const [expanded, setExpanded]   = useState(null);

  const { data, isLoading } = useQuery({
    queryKey: ["resumes"],
    queryFn:  () => resumesAPI.list().then((r) => r.data.resumes),
  });

  const onDrop = useCallback(async (files) => {
    const file = files[0];
    if (!file) return;
    setUploading(true);
    try {
      await resumesAPI.upload(file);
      toast.success("Resume uploaded! Parsing in background...");
      qc.invalidateQueries({ queryKey: ["resumes"] });
    } catch (err) {
      toast.error(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  }, [qc]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "application/pdf": [".pdf"], "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"] },
    maxSize: 10 * 1024 * 1024,
    multiple: false,
  });

  const handleSetPrimary = async (id) => {
    try {
      await resumesAPI.setPrimary(id);
      toast.success("Primary resume updated");
      qc.invalidateQueries({ queryKey: ["resumes"] });
    } catch {
      toast.error("Failed to update");
    }
  };

  const handleDelete = async (id) => {
    try {
      await resumesAPI.delete(id);
      toast.success("Resume deleted");
      qc.invalidateQueries({ queryKey: ["resumes"] });
    } catch {
      toast.error("Delete failed");
    }
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Resumes</h1>
        <p className="text-slate-400 text-sm mt-1">Upload and manage your resumes. AI will parse and score them automatically.</p>
      </div>

      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={clsx(
          "border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all",
          isDragActive
            ? "border-violet-500 bg-violet-950/30"
            : "border-slate-700 hover:border-slate-600 bg-slate-900/50"
        )}
      >
        <input {...getInputProps()} />
        {uploading ? (
          <div className="flex flex-col items-center gap-3">
            <Spinner size={32} />
            <p className="text-sm text-slate-400">Uploading...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-3">
            <div className="w-14 h-14 bg-slate-800 rounded-full flex items-center justify-center">
              <Upload size={24} className="text-violet-400" />
            </div>
            <div>
              <p className="text-slate-200 font-medium">
                {isDragActive ? "Drop your resume here" : "Drag & drop your resume"}
              </p>
              <p className="text-slate-500 text-sm mt-1">PDF or DOCX, max 10MB</p>
            </div>
            <Button variant="outline" size="sm" type="button">Browse Files</Button>
          </div>
        )}
      </div>

      {/* Resume List */}
      {isLoading ? (
        <div className="flex justify-center py-8"><Spinner /></div>
      ) : !data?.length ? (
        <EmptyState icon={FileText} title="No resumes yet" description="Upload your first resume to start applying to jobs automatically." />
      ) : (
        <div className="space-y-4">
          {data.map((resume) => (
            <ResumeCard
              key={resume.id}
              resume={resume}
              isExpanded={expanded === resume.id}
              onToggle={() => setExpanded(expanded === resume.id ? null : resume.id)}
              onSetPrimary={() => handleSetPrimary(resume.id)}
              onDelete={() => handleDelete(resume.id)}
            />
          ))}
        </div>
      )}
    </div>
  );
}

function ResumeCard({ resume, isExpanded, onToggle, onSetPrimary, onDelete }) {
  const atsColor = resume.ats_score >= 80 ? "text-green-400" : resume.ats_score >= 60 ? "text-yellow-400" : "text-red-400";

  const { data: detail } = useQuery({
    queryKey: ["resume", resume.id],
    queryFn:  () => resumesAPI.get(resume.id).then((r) => r.data),
    enabled:  isExpanded,
  });

  return (
    <Card className="space-y-3">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-violet-900/50 rounded-lg flex items-center justify-center flex-shrink-0">
          <FileText size={18} className="text-violet-400" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className="font-medium text-slate-100 truncate">{resume.filename}</span>
            {resume.is_primary && (
              <span className="flex items-center gap-1 text-xs bg-violet-900/50 text-violet-300 border border-violet-700 px-2 py-0.5 rounded-full">
                <Star size={10} /> Primary
              </span>
            )}
          </div>
          <div className="flex items-center gap-3 mt-0.5">
            {resume.ats_score != null && (
              <span className={clsx("text-xs font-medium", atsColor)}>
                ATS Score: {resume.ats_score}%
              </span>
            )}
            <span className="text-xs text-slate-500">{resume.skills?.length || 0} skills detected</span>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {!resume.is_primary && (
            <Button variant="ghost" size="sm" onClick={onSetPrimary} title="Set as primary">
              <Star size={14} />
            </Button>
          )}
          <Button variant="ghost" size="sm" onClick={onDelete} className="hover:text-red-400">
            <Trash2 size={14} />
          </Button>
          <Button variant="ghost" size="sm" onClick={onToggle}>
            {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </Button>
        </div>
      </div>

      {isExpanded && detail && (
        <div className="border-t border-slate-800 pt-4 space-y-4">
          {/* Skills */}
          {detail.skills?.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">Detected Skills</p>
              <div className="flex flex-wrap gap-1.5">
                {detail.skills.map((s) => (
                  <span key={s} className="bg-slate-800 text-slate-300 text-xs px-2 py-1 rounded-md">{s}</span>
                ))}
              </div>
            </div>
          )}

          {/* ATS Feedback */}
          {detail.ats_feedback?.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">
                <Award size={12} className="inline mr-1" />ATS Optimization Tips
              </p>
              <ul className="space-y-1">
                {detail.ats_feedback.map((tip, i) => (
                  <li key={i} className="flex items-start gap-2 text-xs text-slate-300">
                    <span className="text-yellow-400 mt-0.5">→</span> {tip}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Experience */}
          {detail.experience?.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">Experience</p>
              <div className="space-y-2">
                {detail.experience.slice(0, 3).map((exp, i) => (
                  <div key={i} className="text-xs text-slate-300">
                    <span className="font-medium">{exp.title}</span>
                    {exp.company && <span className="text-slate-400"> at {exp.company}</span>}
                    {(exp.start_date || exp.end_date) && (
                      <span className="text-slate-500"> · {exp.start_date} – {exp.end_date || "Present"}</span>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </Card>
  );
}
