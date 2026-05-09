import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Briefcase, ClipboardList, TrendingUp, Zap, ChevronRight, Bot } from "lucide-react";
import { analyticsAPI } from "../services/api";
import { fetchStats } from "../store/slices/applicationsSlice";
import { fetchMatchedJobs } from "../store/slices/jobsSlice";
import { Card, StatCard, Badge, ScoreRing, Spinner } from "../components/common/UI";

export default function DashboardPage() {
  const dispatch = useDispatch();
  const user     = useSelector((s) => s.auth.user);
  const { stats } = useSelector((s) => s.applications);
  const { matches, matchLoading } = useSelector((s) => s.jobs);

  const { data: analytics, isLoading: analyticsLoading } = useQuery({
    queryKey: ["analytics-dashboard"],
    queryFn:  () => analyticsAPI.dashboard().then((r) => r.data),
  });

  useEffect(() => {
    dispatch(fetchStats());
    dispatch(fetchMatchedJobs({ limit: 5, min_score: 70 }));
  }, [dispatch]);

  const summary = analytics?.summary || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-100">
            Good morning{user?.full_name ? `, ${user.full_name.split(" ")[0]}` : ""} 👋
          </h1>
          <p className="text-slate-400 text-sm mt-1">Here's what's happening with your job search</p>
        </div>
        <div className="flex items-center gap-2 bg-green-900/30 border border-green-700 text-green-400 text-xs font-medium px-3 py-1.5 rounded-full">
          <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
          Auto-apply active
        </div>
      </div>

      {/* Stat Cards */}
      {analyticsLoading ? (
        <div className="flex justify-center py-8"><Spinner /></div>
      ) : (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Total Applications" value={summary.total_applications ?? 0}        icon={ClipboardList} color="text-blue-400" />
          <StatCard label="Avg Match Score"    value={`${summary.avg_match_score ?? 0}%`}     icon={TrendingUp}    color="text-violet-400" />
          <StatCard label="Interview Rate"     value={`${summary.interview_rate ?? 0}%`}      icon={Briefcase}     color="text-green-400" />
          <StatCard label="Auto-Applied"       value={summary.auto_applied ?? 0}              icon={Zap}           color="text-yellow-400" />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top AI Matches */}
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-slate-100">Top AI Matches</h2>
            <Link to="/jobs" className="text-xs text-violet-400 hover:text-violet-300 flex items-center gap-1">
              View all <ChevronRight size={12} />
            </Link>
          </div>
          {matchLoading ? (
            <div className="flex justify-center py-8"><Spinner /></div>
          ) : matches.length === 0 ? (
            <div className="text-center py-8">
              <Bot size={32} className="text-slate-600 mx-auto mb-2" />
              <p className="text-sm text-slate-500">Upload a resume to get AI matches</p>
            </div>
          ) : (
            <div className="space-y-3">
              {matches.slice(0, 5).map((job) => (
                <div key={job.id} className="flex items-center gap-3 p-3 bg-slate-800 rounded-lg hover:bg-slate-750 transition-colors">
                  <ScoreRing score={Math.round(job.match_score)} size={52} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-slate-100 truncate">{job.title}</p>
                    <p className="text-xs text-slate-400">{job.company}</p>
                    <div className="flex gap-1.5 mt-1">
                      {job.work_mode && <Badge label={job.work_mode} type={job.work_mode} />}
                    </div>
                  </div>
                  <Link to="/jobs" className="text-violet-400 hover:text-violet-300">
                    <ChevronRight size={16} />
                  </Link>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Application Status */}
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-slate-100">Application Pipeline</h2>
            <Link to="/applications" className="text-xs text-violet-400 hover:text-violet-300 flex items-center gap-1">
              View all <ChevronRight size={12} />
            </Link>
          </div>
          <div className="space-y-3">
            {[
              { label: "Applied",       key: "applied",       color: "bg-blue-500" },
              { label: "Under Review",  key: "under_review",  color: "bg-yellow-500" },
              { label: "Interview",     key: "interview",     color: "bg-green-500" },
              { label: "Offer",         key: "offer",         color: "bg-violet-500" },
              { label: "Rejected",      key: "rejected",      color: "bg-red-500" },
            ].map(({ label, key, color }) => {
              const count = analytics?.status_breakdown?.[key] || 0;
              const total = summary.total_applications || 1;
              const pct   = Math.round((count / total) * 100);
              return (
                <div key={key}>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-slate-400">{label}</span>
                    <span className="text-slate-200 font-medium">{count}</span>
                  </div>
                  <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                    <div className={`h-full ${color} rounded-full transition-all duration-500`} style={{ width: `${pct}%` }} />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>
    </div>
  );
}
