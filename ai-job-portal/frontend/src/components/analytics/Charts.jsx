import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  AreaChart, Area, XAxis, YAxis, Tooltip, Legend,
  ResponsiveContainer, CartesianGrid,
} from "recharts";
import { Card } from "../common/UI";

// ── Shared theme ──────────────────────────────────────────────────────────────

const COLORS   = ["#8b5cf6", "#22c55e", "#f59e0b", "#ef4444", "#3b82f6", "#ec4899", "#14b8a6"];
const GRID_COLOR = "#1e293b";
const TICK_STYLE = { fontSize: 11, fill: "#64748b" };

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-xl px-4 py-2 shadow-xl text-sm">
      {label && <p className="text-slate-400 mb-1 text-xs">{label}</p>}
      {payload.map((p, i) => (
        <p key={i} style={{ color: p.color || p.fill }} className="font-medium">
          {p.name}: {typeof p.value === "number" ? p.value.toLocaleString() : p.value}
        </p>
      ))}
    </div>
  );
}

// ── Daily Applications Area Chart ─────────────────────────────────────────────

export function DailyApplicationsChart({ data = [], height = 220 }) {
  const formatted = data.map((d) => ({
    ...d,
    label: d.date?.slice(5) ?? d.date, // show MM-DD
  }));

  return (
    <Card>
      <h3 className="font-semibold text-slate-100 mb-4">Daily Applications</h3>
      {data.length === 0 ? (
        <EmptyChart height={height} />
      ) : (
        <ResponsiveContainer width="100%" height={height}>
          <AreaChart data={formatted}>
            <defs>
              <linearGradient id="grad-violet" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%"  stopColor="#8b5cf6" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}   />
              </linearGradient>
            </defs>
            <CartesianGrid stroke={GRID_COLOR} strokeDasharray="3 3" />
            <XAxis dataKey="label" tick={TICK_STYLE} />
            <YAxis tick={TICK_STYLE} allowDecimals={false} />
            <Tooltip content={<CustomTooltip />} />
            <Area
              type="monotone"
              dataKey="count"
              name="Applications"
              stroke="#8b5cf6"
              strokeWidth={2}
              fill="url(#grad-violet)"
            />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}

// ── Status Pie Chart ──────────────────────────────────────────────────────────

export function StatusPieChart({ data = {}, height = 220 }) {
  const chartData = Object.entries(data).map(([name, value]) => ({
    name: name.replace("_", " "),
    value,
  }));

  return (
    <Card>
      <h3 className="font-semibold text-slate-100 mb-4">Status Breakdown</h3>
      {chartData.length === 0 ? (
        <EmptyChart height={height} />
      ) : (
        <ResponsiveContainer width="100%" height={height}>
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              outerRadius={80}
              innerRadius={40}
              dataKey="value"
              paddingAngle={3}
            >
              {chartData.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
            <Legend
              formatter={(value) => (
                <span style={{ color: "#94a3b8", fontSize: 12 }}>{value}</span>
              )}
            />
          </PieChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}

// ── Top Companies Bar Chart ───────────────────────────────────────────────────

export function TopCompaniesChart({ data = [], height = 220 }) {
  return (
    <Card>
      <h3 className="font-semibold text-slate-100 mb-4">Top Companies Applied To</h3>
      {data.length === 0 ? (
        <EmptyChart height={height} />
      ) : (
        <ResponsiveContainer width="100%" height={height}>
          <BarChart data={data} layout="vertical">
            <CartesianGrid stroke={GRID_COLOR} strokeDasharray="3 3" horizontal={false} />
            <XAxis type="number" tick={TICK_STYLE} allowDecimals={false} />
            <YAxis type="category" dataKey="company" tick={TICK_STYLE} width={110} />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="count" name="Applications" fill="#8b5cf6" radius={[0, 6, 6, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}

// ── Skill Gaps Bar Chart ──────────────────────────────────────────────────────

export function SkillGapsChart({ data = [], height = 220 }) {
  const max = data[0]?.demand || 1;
  return (
    <Card>
      <h3 className="font-semibold text-slate-100 mb-4">Top Skill Gaps</h3>
      {data.length === 0 ? (
        <div className="flex items-center justify-center text-green-400 text-sm py-10">
          ✅ No significant skill gaps detected
        </div>
      ) : (
        <div className="space-y-2.5">
          {data.slice(0, 10).map((gap, i) => (
            <div key={gap.skill} className="flex items-center gap-3">
              <span className="text-xs text-slate-500 w-4 text-right">{i + 1}</span>
              <div className="flex-1">
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-300 font-medium">{gap.skill}</span>
                  <span className="text-slate-500">{gap.demand} jobs</span>
                </div>
                <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-violet-500 rounded-full transition-all duration-500"
                    style={{ width: `${(gap.demand / max) * 100}%` }}
                  />
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}

// ── Match Score Distribution ──────────────────────────────────────────────────

export function MatchScoreChart({ data = [], height = 220 }) {
  // Bin scores into ranges: 0-50, 50-70, 70-85, 85-100
  const bins = [
    { range: "0–50%",    count: data.filter((d) => d.match_score < 50).length },
    { range: "50–70%",   count: data.filter((d) => d.match_score >= 50 && d.match_score < 70).length },
    { range: "70–85%",   count: data.filter((d) => d.match_score >= 70 && d.match_score < 85).length },
    { range: "85–100%",  count: data.filter((d) => d.match_score >= 85).length },
  ];

  return (
    <Card>
      <h3 className="font-semibold text-slate-100 mb-4">Match Score Distribution</h3>
      {data.length === 0 ? (
        <EmptyChart height={height} />
      ) : (
        <ResponsiveContainer width="100%" height={height}>
          <BarChart data={bins}>
            <CartesianGrid stroke={GRID_COLOR} strokeDasharray="3 3" />
            <XAxis dataKey="range" tick={TICK_STYLE} />
            <YAxis tick={TICK_STYLE} allowDecimals={false} />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="count" name="Applications" radius={[6, 6, 0, 0]}>
              {bins.map((_, i) => (
                <Cell key={i} fill={COLORS[i]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </Card>
  );
}

// ── Shared empty state ────────────────────────────────────────────────────────

function EmptyChart({ height = 220 }) {
  return (
    <div
      className="flex items-center justify-center text-slate-500 text-sm"
      style={{ height }}
    >
      No data available yet — keep applying!
    </div>
  );
}
