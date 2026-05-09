import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { fetchMatchedJobs, fetchJobs, setFilter, setPage } from "../store/slices/jobsSlice";
import { applyToJob } from "../store/slices/applicationsSlice";
import { Search, MapPin, Briefcase, ExternalLink, Zap, Filter } from "lucide-react";
import { Button, Input, Select, Badge, ScoreRing, Card, Spinner, EmptyState } from "../components/common/UI";
import toast from "react-hot-toast";

const WORK_MODES = [
  { value: "", label: "Any mode" },
  { value: "remote", label: "Remote" },
  { value: "hybrid", label: "Hybrid" },
  { value: "onsite", label: "On-site" },
];

export default function JobsPage() {
  const dispatch = useDispatch();
  const { list, matches, loading, matchLoading, total, page, filters } = useSelector((s) => s.jobs);
  const applyingIds = useState(new Set())[0];
  const [activeTab, setActiveTab] = useState("matches");
  const [localFilters, setLocalFilters] = useState({ search: "", location: "", work_mode: "" });

  useEffect(() => {
    dispatch(fetchMatchedJobs({ limit: 30, min_score: 0 }));
  }, [dispatch]);

  useEffect(() => {
    if (activeTab === "all") {
      dispatch(fetchJobs({ ...filters, page }));
    }
  }, [dispatch, activeTab, filters, page]);

  const handleSearch = () => {
    dispatch(setFilter(localFilters));
    dispatch(setPage(1));
    if (activeTab === "all") dispatch(fetchJobs({ ...localFilters, page: 1 }));
  };

  const handleApply = async (jobId) => {
    const res = await dispatch(applyToJob(jobId));
    if (applyToJob.fulfilled.match(res)) {
      toast.success("Application submitted!");
    } else {
      toast.error(res.payload || "Application failed");
    }
  };

  const displayJobs = activeTab === "matches" ? matches : list;
  const isLoading   = activeTab === "matches" ? matchLoading : loading;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Jobs</h1>
        <p className="text-slate-400 text-sm mt-1">Browse and apply to matching positions</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-slate-900 border border-slate-800 p-1 rounded-xl w-fit">
        {[
          { key: "matches", label: "AI Matches", icon: Zap },
          { key: "all",     label: "All Jobs",   icon: Briefcase },
        ].map(({ key, label, icon: Icon }) => (
          <button
            key={key}
            onClick={() => setActiveTab(key)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              activeTab === key ? "bg-violet-600 text-white" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Icon size={15} />
            {label}
          </button>
        ))}
      </div>

      {/* Filters (All Jobs only) */}
      {activeTab === "all" && (
        <Card className="flex flex-wrap gap-3 items-end">
          <div className="flex-1 min-w-48">
            <Input placeholder="Search title or company..." value={localFilters.search}
              onChange={(e) => setLocalFilters({ ...localFilters, search: e.target.value })} />
          </div>
          <div className="w-40">
            <Input placeholder="Location..." value={localFilters.location}
              onChange={(e) => setLocalFilters({ ...localFilters, location: e.target.value })} />
          </div>
          <div className="w-40">
            <Select options={WORK_MODES} value={localFilters.work_mode}
              onChange={(e) => setLocalFilters({ ...localFilters, work_mode: e.target.value })} />
          </div>
          <Button onClick={handleSearch} size="md">
            <Search size={15} /> Search
          </Button>
        </Card>
      )}

      {/* Job List */}
      {isLoading ? (
        <div className="flex justify-center py-16"><Spinner size={32} /></div>
      ) : displayJobs.length === 0 ? (
        <EmptyState icon={Briefcase} title="No jobs found"
          description={activeTab === "matches" ? "Upload a resume to get personalized AI matches." : "Try adjusting your search filters."} />
      ) : (
        <div className="space-y-3">
          {activeTab === "all" && (
            <p className="text-xs text-slate-500">{total} jobs found</p>
          )}
          {displayJobs.map((job) => (
            <JobCard key={job.id} job={job} onApply={handleApply} showScore={activeTab === "matches"} />
          ))}
        </div>
      )}

      {/* Pagination for All Jobs */}
      {activeTab === "all" && total > 20 && (
        <div className="flex justify-center gap-2">
          <Button variant="outline" size="sm" disabled={page === 1} onClick={() => dispatch(setPage(page - 1))}>Previous</Button>
          <span className="px-4 py-1.5 text-sm text-slate-400">Page {page}</span>
          <Button variant="outline" size="sm" disabled={list.length < 20} onClick={() => dispatch(setPage(page + 1))}>Next</Button>
        </div>
      )}
    </div>
  );
}

function JobCard({ job, onApply, showScore }) {
  const [applying, setApplying] = useState(false);

  const handleApply = async () => {
    setApplying(true);
    await onApply(job.id);
    setApplying(false);
  };

  return (
    <Card className="flex items-start gap-4 hover:border-slate-700 transition-colors">
      {showScore && <ScoreRing score={Math.round(job.match_score || 0)} size={58} />}

      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="font-semibold text-slate-100">{job.title}</h3>
            <p className="text-sm text-slate-400">{job.company}</p>
          </div>
          <div className="flex gap-2 flex-shrink-0">
            {job.source_url && (
              <a href={job.source_url} target="_blank" rel="noopener noreferrer">
                <Button variant="ghost" size="sm"><ExternalLink size={13} /></Button>
              </a>
            )}
            <Button size="sm" loading={applying} onClick={handleApply}>
              Apply
            </Button>
          </div>
        </div>

        <div className="flex flex-wrap gap-2 mt-2">
          {job.location && (
            <span className="flex items-center gap-1 text-xs text-slate-400">
              <MapPin size={11} /> {job.location}
            </span>
          )}
          {job.work_mode && <Badge label={job.work_mode} type={job.work_mode} />}
          {job.salary_min && (
            <span className="text-xs text-slate-400">
              ${(job.salary_min / 1000).toFixed(0)}k – ${((job.salary_max || job.salary_min * 1.3) / 1000).toFixed(0)}k
            </span>
          )}
        </div>

        {job.required_skills?.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2">
            {job.required_skills.slice(0, 6).map((s) => (
              <span key={s} className="bg-slate-800 text-slate-300 text-xs px-2 py-0.5 rounded-md">{s}</span>
            ))}
            {job.required_skills.length > 6 && (
              <span className="text-xs text-slate-500">+{job.required_skills.length - 6} more</span>
            )}
          </div>
        )}
      </div>
    </Card>
  );
}
