import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { fetchApplications, setFilter, updateLocalStatus } from "../store/slices/applicationsSlice";
import { applicationsAPI } from "../services/api";
import { ClipboardList, Building2, MapPin, Calendar, ChevronDown } from "lucide-react";
import { Card, Badge, Select, Spinner, EmptyState, ScoreRing } from "../components/common/UI";
import { format } from "date-fns";
import toast from "react-hot-toast";
import clsx from "clsx";

const STATUS_OPTIONS = [
  { value: "",             label: "All Applications" },
  { value: "applied",      label: "Applied" },
  { value: "under_review", label: "Under Review" },
  { value: "interview",    label: "Interview" },
  { value: "offer",        label: "Offer" },
  { value: "rejected",     label: "Rejected" },
];

const STATUS_NEXT = {
  applied:      ["under_review", "interview", "rejected", "withdrawn"],
  under_review: ["interview", "rejected", "withdrawn"],
  interview:    ["offer", "rejected", "withdrawn"],
  offer:        ["withdrawn"],
  rejected:     [],
  withdrawn:    [],
  pending:      ["applied", "withdrawn"],
};

export default function ApplicationsPage() {
  const dispatch = useDispatch();
  const { list, loading, filter } = useSelector((s) => s.applications);

  useEffect(() => {
    dispatch(fetchApplications(filter !== "all" && filter ? { status: filter } : {}));
  }, [dispatch, filter]);

  const filtered = filter && filter !== "all"
    ? list.filter((a) => a.status === filter)
    : list;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-100">Applications</h1>
          <p className="text-slate-400 text-sm mt-1">{list.length} total applications</p>
        </div>
        <div className="w-48">
          <Select
            options={STATUS_OPTIONS}
            value={filter || ""}
            onChange={(e) => dispatch(setFilter(e.target.value))}
          />
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-16"><Spinner size={32} /></div>
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={ClipboardList}
          title="No applications yet"
          description="Browse jobs and apply — your applications will appear here."
        />
      ) : (
        <div className="space-y-3">
          {filtered.map((app) => (
            <ApplicationCard key={app.id} app={app} dispatch={dispatch} />
          ))}
        </div>
      )}
    </div>
  );
}

function ApplicationCard({ app, dispatch }) {
  const [updating, setUpdating] = useState(false);
  const nextStatuses = STATUS_NEXT[app.status] || [];

  const handleStatusChange = async (newStatus) => {
    setUpdating(true);
    try {
      await applicationsAPI.updateStatus(app.id, { status: newStatus });
      dispatch(updateLocalStatus({ id: app.id, status: newStatus }));
      toast.success("Status updated");
    } catch {
      toast.error("Failed to update status");
    } finally {
      setUpdating(false);
    }
  };

  return (
    <Card className="flex items-start gap-4">
      <ScoreRing score={Math.round(app.match_score)} size={52} />

      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="font-semibold text-slate-100">{app.job?.title}</h3>
            <div className="flex items-center gap-2 mt-0.5">
              <Building2 size={12} className="text-slate-500" />
              <span className="text-sm text-slate-400">{app.job?.company}</span>
              {app.job?.location && (
                <>
                  <span className="text-slate-700">·</span>
                  <MapPin size={12} className="text-slate-500" />
                  <span className="text-sm text-slate-400">{app.job?.location}</span>
                </>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2 flex-shrink-0">
            <Badge label={app.status.replace("_", " ")} type={app.status} />
            {app.is_auto_applied && (
              <span className="text-xs bg-yellow-900/40 text-yellow-300 border border-yellow-700/50 px-2 py-0.5 rounded-full">
                Auto
              </span>
            )}
          </div>
        </div>

        <div className="flex items-center gap-4 mt-2">
          {app.applied_at && (
            <span className="flex items-center gap-1 text-xs text-slate-500">
              <Calendar size={11} />
              Applied {format(new Date(app.applied_at), "MMM d, yyyy")}
            </span>
          )}
          {app.interview_date && (
            <span className="text-xs text-green-400">
              Interview: {format(new Date(app.interview_date), "MMM d, yyyy")}
            </span>
          )}
        </div>

        {nextStatuses.length > 0 && (
          <div className="flex gap-2 mt-3">
            <span className="text-xs text-slate-500 self-center">Move to:</span>
            {nextStatuses.map((s) => (
              <button
                key={s}
                onClick={() => handleStatusChange(s)}
                disabled={updating}
                className="text-xs px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-md transition-colors disabled:opacity-50"
              >
                {s.replace("_", " ")}
              </button>
            ))}
          </div>
        )}
      </div>
    </Card>
  );
}
