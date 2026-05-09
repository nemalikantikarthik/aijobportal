import { useQuery } from "@tanstack/react-query";
import { analyticsAPI } from "../services/api";
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { TrendingUp, Target, Zap, Award } from "lucide-react";
import { Card, StatCard, Spinner } from "../components/common/UI";

const COLORS = ["#8b5cf6", "#22c55e", "#f59e0b", "#ef4444", "#3b82f6", "#ec4899"];

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-3 text-sm">
      {label && <p className="text-slate-400 mb-1">{label}</p>}
      {payload.map((p) => (
        <p key={p.name} style={{ color: p.color }} className="font-medium">
          {p.name}: {p.value}
        </p>
      ))}
    </div>
  );
};

export default function AnalyticsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["analytics-dashboard"],
    queryFn:  () => analyticsAPI.dashboard().then((r) => r.data),
  });

  const { data: gapsData, isLoading: gapsLoading } = useQuery({
    queryKey: ["skill-gaps"],
    queryFn:  () => analyticsAPI.skillGaps().then((r) => r.data),
  });

  if (isLoading) return <div className="flex justify-center py-16"><Spinner size={32} /></div>;

  const summary = data?.summary || {};
  const statusData = Object.entries(data?.status_breakdown || {}).map(([name, value]) => ({ name: name.replace("_", " "), value }));
  const dailyData  = data?.daily_applications || [];
  const companies  = data?.top_companies || [];
  const gaps       = gapsData?.skill_gaps?.slice(0, 10) || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Analytics</h1>
        <p className="text-slate-400 text-sm mt-1">Track your job search performance and insights</p>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Applications"  value={summary.total_applications ?? 0}   icon={Target}    color="text-blue-400" />
        <StatCard label="Avg Match Score"      value={`${summary.avg_match_score ?? 0}%`} icon={TrendingUp} color="text-violet-400" />
        <StatCard label="Interview Rate"       value={`${summary.interview_rate ?? 0}%`}  icon={Award}     color="text-green-400" />
        <StatCard label="Auto-Applied"         value={summary.auto_applied ?? 0}          icon={Zap}       color="text-yellow-400" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Daily Applications Line Chart */}
        <Card>
          <h2 className="font-semibold text-slate-100 mb-4">Daily Applications (Last 30 Days)</h2>
          {dailyData.length === 0 ? (
            <div className="flex items-center justify-center h-48 text-slate-500 text-sm">No data yet</div>
          ) : (
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={dailyData}>
                <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#64748b" }} tickFormatter={(d) => d.slice(5)} />
                <YAxis tick={{ fontSize: 11, fill: "#64748b" }} allowDecimals={false} />
                <Tooltip content={<CustomTooltip />} />
                <Line type="monotone" dataKey="count" name="Applications" stroke="#8b5cf6" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          )}
        </Card>

        {/* Status Pie Chart */}
        <Card>
          <h2 className="font-semibold text-slate-100 mb-4">Application Status Breakdown</h2>
          {statusData.length === 0 ? (
            <div className="flex items-center justify-center h-48 text-slate-500 text-sm">No applications yet</div>
          ) : (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={statusData} cx="50%" cy="50%" outerRadius={80} dataKey="value" label={({ name, value }) => `${name}: ${value}`}
                  labelLine={false} fontSize={11}>
                  {statusData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          )}
        </Card>

        {/* Top Companies */}
        <Card>
          <h2 className="font-semibold text-slate-100 mb-4">Top Companies Applied To</h2>
          {companies.length === 0 ? (
            <div className="flex items-center justify-center h-48 text-slate-500 text-sm">No data yet</div>
          ) : (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={companies} layout="vertical">
                <XAxis type="number" tick={{ fontSize: 11, fill: "#64748b" }} allowDecimals={false} />
                <YAxis type="category" dataKey="company" tick={{ fontSize: 11, fill: "#64748b" }} width={100} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="count" name="Applications" fill="#8b5cf6" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </Card>

        {/* Skill Gaps */}
        <Card>
          <h2 className="font-semibold text-slate-100 mb-4">Top Skill Gaps to Fill</h2>
          {gapsLoading ? (
            <div className="flex justify-center py-8"><Spinner /></div>
          ) : gaps.length === 0 ? (
            <div className="flex items-center justify-center h-48 text-slate-500 text-sm">
              Great! No significant skill gaps detected
            </div>
          ) : (
            <div className="space-y-2">
              {gaps.map((gap, i) => (
                <div key={gap.skill} className="flex items-center gap-3">
                  <span className="text-xs text-slate-400 w-5 text-right">{i + 1}</span>
                  <div className="flex-1">
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-slate-300 font-medium">{gap.skill}</span>
                      <span className="text-slate-500">{gap.demand} jobs</span>
                    </div>
                    <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                      <div className="h-full bg-violet-500 rounded-full"
                        style={{ width: `${Math.min((gap.demand / (gaps[0]?.demand || 1)) * 100, 100)}%` }} />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
