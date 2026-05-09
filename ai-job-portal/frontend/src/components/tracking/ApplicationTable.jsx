import { useState } from "react";
import { ExternalLink, ChevronUp, ChevronDown, MoreHorizontal, Check, X } from "lucide-react";
import { Badge, ScoreRing } from "../common/UI";
import { formatDate, statusLabel } from "../../utils/formatters";
import { applicationsAPI } from "../../services/api";
import { useDispatch } from "react-redux";
import { updateLocalStatus } from "../../store/slices/applicationsSlice";
import toast from "react-hot-toast";
import clsx from "clsx";

const COLUMNS = [
  { key: "job",         label: "Position",       sortable: true  },
  { key: "match_score", label: "Match",           sortable: true  },
  { key: "status",      label: "Status",          sortable: true  },
  { key: "applied_at",  label: "Applied",         sortable: true  },
  { key: "type",        label: "Type",            sortable: false },
  { key: "actions",    label: "",                sortable: false },
];

const QUICK_STATUS = ["under_review", "interview", "offer", "rejected", "withdrawn"];

/**
 * ApplicationTable
 *
 * Props:
 *   applications  array of application objects
 */
export default function ApplicationTable({ applications = [] }) {
  const dispatch = useDispatch();
  const [sortKey, setSortKey]     = useState("applied_at");
  const [sortDir, setSortDir]     = useState("desc");
  const [menuId,  setMenuId]      = useState(null);
  const [updating, setUpdating]   = useState(null);

  const handleSort = (key) => {
    if (sortKey === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir("asc");
    }
  };

  const sorted = [...applications].sort((a, b) => {
    let av = a[sortKey], bv = b[sortKey];
    if (sortKey === "job")   { av = a.job?.title ?? ""; bv = b.job?.title ?? ""; }
    if (typeof av === "string") av = av.toLowerCase();
    if (typeof bv === "string") bv = bv.toLowerCase();
    if (av < bv) return sortDir === "asc" ? -1 : 1;
    if (av > bv) return sortDir === "asc" ?  1 : -1;
    return 0;
  });

  const handleStatusChange = async (id, status) => {
    setUpdating(id);
    setMenuId(null);
    try {
      await applicationsAPI.updateStatus(id, { status });
      dispatch(updateLocalStatus({ id, status }));
      toast.success(`Moved to ${statusLabel(status)}`);
    } catch {
      toast.error("Failed to update status");
    } finally {
      setUpdating(null);
    }
  };

  const SortIcon = ({ col }) => {
    if (!col.sortable) return null;
    if (sortKey !== col.key) return <ChevronUp size={12} className="text-slate-600" />;
    return sortDir === "asc"
      ? <ChevronUp size={12} className="text-violet-400" />
      : <ChevronDown size={12} className="text-violet-400" />;
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-800">
            {COLUMNS.map((col) => (
              <th
                key={col.key}
                onClick={() => col.sortable && handleSort(col.key)}
                className={clsx(
                  "px-4 py-3 text-left text-xs font-medium text-slate-400 uppercase tracking-wide",
                  col.sortable && "cursor-pointer hover:text-slate-200 select-none"
                )}
              >
                <span className="flex items-center gap-1">
                  {col.label}
                  <SortIcon col={col} />
                </span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800">
          {sorted.map((app) => (
            <tr key={app.id} className="hover:bg-slate-800/50 transition-colors">
              {/* Position */}
              <td className="px-4 py-3">
                <div>
                  <p className="font-medium text-slate-100 truncate max-w-[200px]">{app.job?.title}</p>
                  <p className="text-xs text-slate-400 truncate max-w-[200px]">{app.job?.company}</p>
                </div>
              </td>

              {/* Match Score */}
              <td className="px-4 py-3">
                <ScoreRing score={Math.round(app.match_score)} size={44} />
              </td>

              {/* Status */}
              <td className="px-4 py-3">
                <Badge label={statusLabel(app.status)} type={app.status} />
              </td>

              {/* Applied Date */}
              <td className="px-4 py-3 text-slate-400 text-xs whitespace-nowrap">
                {app.applied_at ? formatDate(app.applied_at) : "—"}
              </td>

              {/* Type */}
              <td className="px-4 py-3">
                {app.is_auto_applied ? (
                  <span className="text-xs bg-yellow-900/40 text-yellow-300 border border-yellow-700/50 px-2 py-0.5 rounded-full">
                    Auto
                  </span>
                ) : (
                  <span className="text-xs text-slate-500">Manual</span>
                )}
              </td>

              {/* Actions */}
              <td className="px-4 py-3 relative">
                <div className="flex items-center gap-1">
                  {app.job?.source_url && (
                    <a
                      href={app.job.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="p-1.5 rounded hover:bg-slate-700 text-slate-400 hover:text-slate-200 transition-colors"
                    >
                      <ExternalLink size={13} />
                    </a>
                  )}
                  <div className="relative">
                    <button
                      onClick={() => setMenuId(menuId === app.id ? null : app.id)}
                      className="p-1.5 rounded hover:bg-slate-700 text-slate-400 hover:text-slate-200 transition-colors"
                      disabled={updating === app.id}
                    >
                      <MoreHorizontal size={15} />
                    </button>

                    {menuId === app.id && (
                      <>
                        <div className="fixed inset-0 z-10" onClick={() => setMenuId(null)} />
                        <div className="absolute right-0 top-8 z-20 w-44 bg-slate-800 border border-slate-700 rounded-xl shadow-xl overflow-hidden">
                          <p className="px-3 py-2 text-xs text-slate-500 font-medium uppercase tracking-wide">
                            Move to
                          </p>
                          {QUICK_STATUS.filter((s) => s !== app.status).map((s) => (
                            <button
                              key={s}
                              onClick={() => handleStatusChange(app.id, s)}
                              className="w-full text-left px-3 py-2 text-sm text-slate-300 hover:bg-slate-700 transition-colors"
                            >
                              {statusLabel(s)}
                            </button>
                          ))}
                        </div>
                      </>
                    )}
                  </div>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {sorted.length === 0 && (
        <div className="text-center py-12 text-slate-500 text-sm">
          No applications to display
        </div>
      )}
    </div>
  );
}
