import { Loader2 } from "lucide-react";
import clsx from "clsx";

// ── Button ───────────────────────────────────────────────────────────────────
export function Button({ children, variant = "primary", size = "md", loading, className, ...props }) {
  const base = "inline-flex items-center justify-center gap-2 font-medium rounded-lg transition-all focus:outline-none focus:ring-2 focus:ring-violet-500 focus:ring-offset-2 focus:ring-offset-slate-900 disabled:opacity-50 disabled:cursor-not-allowed";
  const variants = {
    primary:   "bg-violet-600 hover:bg-violet-500 text-white",
    secondary: "bg-slate-700 hover:bg-slate-600 text-slate-100",
    danger:    "bg-red-600 hover:bg-red-500 text-white",
    ghost:     "hover:bg-slate-800 text-slate-400 hover:text-slate-100",
    outline:   "border border-slate-700 hover:border-violet-500 text-slate-300 hover:text-white",
  };
  const sizes = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-4 py-2 text-sm",
    lg: "px-6 py-3 text-base",
  };

  return (
    <button className={clsx(base, variants[variant], sizes[size], className)} disabled={loading || props.disabled} {...props}>
      {loading && <Loader2 size={14} className="animate-spin" />}
      {children}
    </button>
  );
}

// ── Card ─────────────────────────────────────────────────────────────────────
export function Card({ children, className, ...props }) {
  return (
    <div className={clsx("bg-slate-900 border border-slate-800 rounded-xl p-5", className)} {...props}>
      {children}
    </div>
  );
}

// ── Input ────────────────────────────────────────────────────────────────────
export function Input({ label, error, className, ...props }) {
  return (
    <div className="space-y-1">
      {label && <label className="text-sm font-medium text-slate-300">{label}</label>}
      <input
        className={clsx(
          "w-full bg-slate-800 border rounded-lg px-3 py-2 text-sm text-slate-100 placeholder-slate-500",
          "focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent transition-colors",
          error ? "border-red-500" : "border-slate-700",
          className
        )}
        {...props}
      />
      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  );
}

// ── Select ───────────────────────────────────────────────────────────────────
export function Select({ label, options = [], className, ...props }) {
  return (
    <div className="space-y-1">
      {label && <label className="text-sm font-medium text-slate-300">{label}</label>}
      <select
        className={clsx(
          "w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100",
          "focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent",
          className
        )}
        {...props}
      >
        {options.map((o) => (
          <option key={o.value} value={o.value}>{o.label}</option>
        ))}
      </select>
    </div>
  );
}

// ── Badge ────────────────────────────────────────────────────────────────────
const BADGE_COLORS = {
  applied:      "bg-blue-900/50 text-blue-300 border-blue-700",
  under_review: "bg-yellow-900/50 text-yellow-300 border-yellow-700",
  interview:    "bg-green-900/50 text-green-300 border-green-700",
  rejected:     "bg-red-900/50 text-red-300 border-red-700",
  offer:        "bg-violet-900/50 text-violet-300 border-violet-700",
  pending:      "bg-slate-700 text-slate-300 border-slate-600",
  withdrawn:    "bg-slate-800 text-slate-400 border-slate-700",
  remote:       "bg-teal-900/50 text-teal-300 border-teal-700",
  hybrid:       "bg-orange-900/50 text-orange-300 border-orange-700",
  onsite:       "bg-pink-900/50 text-pink-300 border-pink-700",
};

export function Badge({ label, type }) {
  return (
    <span className={clsx("inline-flex items-center px-2 py-0.5 text-xs font-medium rounded-full border", BADGE_COLORS[type] || "bg-slate-800 text-slate-300 border-slate-700")}>
      {label}
    </span>
  );
}

// ── Spinner ──────────────────────────────────────────────────────────────────
export function Spinner({ size = 20, className }) {
  return <Loader2 size={size} className={clsx("animate-spin text-violet-400", className)} />;
}

// ── Empty State ──────────────────────────────────────────────────────────────
export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      {Icon && (
        <div className="w-16 h-16 bg-slate-800 rounded-full flex items-center justify-center mb-4">
          <Icon size={28} className="text-slate-500" />
        </div>
      )}
      <h3 className="text-lg font-semibold text-slate-300 mb-1">{title}</h3>
      {description && <p className="text-sm text-slate-500 mb-4 max-w-sm">{description}</p>}
      {action}
    </div>
  );
}

// ── Score Ring ───────────────────────────────────────────────────────────────
export function ScoreRing({ score, size = 60 }) {
  const color = score >= 85 ? "#22c55e" : score >= 70 ? "#f59e0b" : "#ef4444";
  const r = (size - 8) / 2;
  const circ = 2 * Math.PI * r;
  const dash = (score / 100) * circ;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} strokeWidth="5" fill="none" stroke="#334155" />
        <circle cx={size / 2} cy={size / 2} r={r} strokeWidth="5" fill="none" stroke={color}
          strokeDasharray={`${dash} ${circ}`} strokeLinecap="round" style={{ transition: "stroke-dasharray 0.5s ease" }} />
      </svg>
      <span className="absolute text-xs font-bold" style={{ color }}>{score}%</span>
    </div>
  );
}

// ── Stat Card ─────────────────────────────────────────────────────────────────
export function StatCard({ label, value, icon: Icon, color = "text-violet-400", trend }) {
  return (
    <Card className="flex items-center gap-4">
      <div className={clsx("w-12 h-12 rounded-xl flex items-center justify-center bg-slate-800", color.replace("text-", "text-"))}>
        {Icon && <Icon size={22} className={color} />}
      </div>
      <div>
        <p className="text-2xl font-bold text-slate-100">{value}</p>
        <p className="text-sm text-slate-400">{label}</p>
        {trend !== undefined && (
          <p className={clsx("text-xs mt-0.5", trend >= 0 ? "text-green-400" : "text-red-400")}>
            {trend >= 0 ? "↑" : "↓"} {Math.abs(trend)}% vs last week
          </p>
        )}
      </div>
    </Card>
  );
}
