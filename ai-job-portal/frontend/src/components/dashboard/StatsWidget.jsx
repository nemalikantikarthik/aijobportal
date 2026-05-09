import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useQuery } from "@tanstack/react-query";
import { Briefcase, Zap, TrendingUp, Star, Clock, Award } from "lucide-react";
import { fetchStats } from "../../store/slices/applicationsSlice";
import { analyticsAPI } from "../../services/api";
import { StatCard, Spinner } from "../common/UI";

/**
 * StatsWidget
 * Renders the top-level KPI stat cards on the dashboard.
 * Self-contained: fetches its own data.
 */
export default function StatsWidget() {
  const dispatch = useDispatch();
  const { stats } = useSelector((s) => s.applications);

  const { data: analytics, isLoading } = useQuery({
    queryKey: ["analytics-summary"],
    queryFn:  () => analyticsAPI.dashboard().then((r) => r.data),
    staleTime: 60_000,
  });

  useEffect(() => { dispatch(fetchStats()); }, [dispatch]);

  if (isLoading) {
    return (
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="bg-slate-900 border border-slate-800 rounded-xl p-5 h-20 flex items-center justify-center">
            <Spinner size={20} />
          </div>
        ))}
      </div>
    );
  }

  const s = analytics?.summary || {};

  const cards = [
    {
      label: "Total Applications",
      value: s.total_applications ?? 0,
      icon:  Briefcase,
      color: "text-blue-400",
    },
    {
      label: "Auto-Applied",
      value: s.auto_applied ?? 0,
      icon:  Zap,
      color: "text-yellow-400",
    },
    {
      label: "Avg Match Score",
      value: `${s.avg_match_score ?? 0}%`,
      icon:  TrendingUp,
      color: "text-violet-400",
    },
    {
      label: "Interview Rate",
      value: `${s.interview_rate ?? 0}%`,
      icon:  Award,
      color: "text-green-400",
    },
    {
      label: "Pending Review",
      value: stats?.by_status?.pending ?? 0,
      icon:  Clock,
      color: "text-orange-400",
    },
    {
      label: "Offers Received",
      value: stats?.by_status?.offer ?? 0,
      icon:  Star,
      color: "text-pink-400",
    },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
      {cards.map((c) => (
        <StatCard key={c.label} label={c.label} value={c.value} icon={c.icon} color={c.color} />
      ))}
    </div>
  );
}
