import { useState, useEffect } from "react";
import { CheckCircle, XCircle, Info, AlertTriangle, X } from "lucide-react";
import clsx from "clsx";

const ICONS = {
  success: CheckCircle,
  error:   XCircle,
  info:    Info,
  warning: AlertTriangle,
};

const COLORS = {
  success: "border-green-700 bg-green-950/40 text-green-300",
  error:   "border-red-700 bg-red-950/40 text-red-300",
  info:    "border-blue-700 bg-blue-950/40 text-blue-300",
  warning: "border-yellow-700 bg-yellow-950/40 text-yellow-300",
};

/**
 * InlineAlert - static alert banner inside a page
 *
 * Props:
 *   type     "success" | "error" | "info" | "warning"
 *   title    string
 *   message  string
 *   onClose  () => void  (optional, shows X button)
 */
export function InlineAlert({ type = "info", title, message, onClose }) {
  const Icon = ICONS[type] || Info;
  return (
    <div className={clsx("flex items-start gap-3 border rounded-xl p-4", COLORS[type])}>
      <Icon size={18} className="flex-shrink-0 mt-0.5" />
      <div className="flex-1 min-w-0">
        {title   && <p className="font-semibold text-sm">{title}</p>}
        {message && <p className="text-sm opacity-90 mt-0.5">{message}</p>}
      </div>
      {onClose && (
        <button onClick={onClose} className="flex-shrink-0 opacity-70 hover:opacity-100 transition-opacity">
          <X size={15} />
        </button>
      )}
    </div>
  );
}

/**
 * AutoDismissAlert - disappears after `duration` ms
 */
export function AutoDismissAlert({ type, title, message, duration = 5000, onDismiss }) {
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    const t = setTimeout(() => {
      setVisible(false);
      onDismiss?.();
    }, duration);
    return () => clearTimeout(t);
  }, [duration, onDismiss]);

  if (!visible) return null;
  return (
    <InlineAlert
      type={type}
      title={title}
      message={message}
      onClose={() => { setVisible(false); onDismiss?.(); }}
    />
  );
}

/**
 * NotificationBell - icon button showing unread count badge
 */
export function NotificationBell({ count = 0, onClick }) {
  return (
    <button
      onClick={onClick}
      className="relative p-2 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-slate-100 transition-colors"
    >
      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
        fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
        <path d="M13.73 21a2 2 0 0 1-3.46 0" />
      </svg>
      {count > 0 && (
        <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-violet-600 text-white text-[10px] font-bold rounded-full flex items-center justify-center">
          {count > 9 ? "9+" : count}
        </span>
      )}
    </button>
  );
}
