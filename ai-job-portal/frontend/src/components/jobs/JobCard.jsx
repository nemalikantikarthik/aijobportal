import { useState } from "react";
import { ExternalLink, MapPin, Briefcase, DollarSign, Zap } from "lucide-react";
import { Button, Badge, ScoreRing, Card } from "../common/UI";
import { formatSalary, formatRelative, truncate } from "../../utils/formatters";
import clsx from "clsx";

/**
 * JobCard
 *
 * Props:
 *   job         - job object from API
 *   onApply     - async (jobId) => void
 *   showScore   - bool, show match score ring
 *   compact     - bool, minimal view
 *   alreadyApplied - bool, disable apply button
 */
export default function JobCard({
  job,
  onApply,
  showScore   = false,
  compact     = false,
  alreadyApplied = false,
}) {
  const [applying, setApplying] = useState(false);

  const handleApply = async (e) => {
    e.stopPropagation();
    if (!onApply || alreadyApplied) return;
    setApplying(true);
    try {
      await onApply(job.id);
    } finally {
      setApplying(false);
    }
  };

  const salary = formatSalary(job.salary_min, job.salary_max);

  return (
    <Card
      className={clsx(
        "flex items-start gap-4 hover:border-slate-600 transition-all duration-200",
        compact && "py-3 px-4"
      )}
    >
      {/* Score Ring */}
      {showScore && job.match_score != null && (
        <div className="flex-shrink-0">
          <ScoreRing score={Math.round(job.match_score)} size={compact ? 48 : 58} />
        </div>
      )}

      {/* Company Logo Placeholder */}
      {!showScore && (
        <div className="w-10 h-10 bg-slate-800 rounded-lg flex-shrink-0 flex items-center justify-center">
          <Briefcase size={16} className="text-slate-500" />
        </div>
      )}

      {/* Content */}
      <div className="flex-1 min-w-0">
        {/* Title + actions */}
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <h3 className={clsx("font-semibold text-slate-100 truncate", compact ? "text-sm" : "text-base")}>
              {job.title}
            </h3>
            <p className="text-sm text-slate-400 truncate">{job.company}</p>
          </div>

          <div className="flex items-center gap-1.5 flex-shrink-0">
            {job.source_url && (
              <a
                href={job.source_url}
                target="_blank"
                rel="noopener noreferrer"
                onClick={(e) => e.stopPropagation()}
              >
                <Button variant="ghost" size="sm" title="View original posting">
                  <ExternalLink size={13} />
                </Button>
              </a>
            )}
            <Button
              size="sm"
              variant={alreadyApplied ? "secondary" : "primary"}
              loading={applying}
              disabled={alreadyApplied}
              onClick={handleApply}
            >
              {alreadyApplied ? "Applied" : (
                <>
                  {job.match_score >= 85 && <Zap size={12} />}
                  Apply
                </>
              )}
            </Button>
          </div>
        </div>

        {/* Meta row */}
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 mt-1.5 text-xs text-slate-400">
          {job.location && (
            <span className="flex items-center gap-1">
              <MapPin size={10} /> {job.location}
            </span>
          )}
          {salary && (
            <span className="flex items-center gap-1">
              <DollarSign size={10} /> {salary}
            </span>
          )}
          {job.posted_at && (
            <span className="text-slate-500">{formatRelative(job.posted_at)}</span>
          )}
        </div>

        {/* Badges */}
        <div className="flex flex-wrap gap-1.5 mt-2">
          {job.work_mode && <Badge label={job.work_mode}   type={job.work_mode} />}
          {job.job_type  && <Badge label={job.job_type.replace("_", " ")} type="muted" />}
          <span className="text-xs text-slate-600 capitalize">{job.source}</span>
        </div>

        {/* Skills */}
        {!compact && job.required_skills?.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2">
            {job.required_skills.slice(0, 7).map((s) => (
              <span key={s} className="bg-slate-800 text-slate-300 text-xs px-2 py-0.5 rounded-md">
                {s}
              </span>
            ))}
            {job.required_skills.length > 7 && (
              <span className="text-xs text-slate-500 self-center">
                +{job.required_skills.length - 7}
              </span>
            )}
          </div>
        )}
      </div>
    </Card>
  );
}
