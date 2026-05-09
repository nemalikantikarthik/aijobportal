import { useEffect, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { usersAPI } from "../services/api";
import { useDispatch } from "react-redux";
import { User, Settings, Zap, Bell } from "lucide-react";
import { Button, Input, Select, Card } from "../components/common/UI";
import toast from "react-hot-toast";

const WORK_MODES = [
  { value: "remote",  label: "Remote" },
  { value: "hybrid",  label: "Hybrid" },
  { value: "onsite",  label: "On-site" },
];

export default function ProfilePage() {
  const qc = useQueryClient();
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState("profile");

  const { data: user, isLoading } = useQuery({
    queryKey: ["profile"],
    queryFn:  () => usersAPI.getMe().then((r) => r.data),
  });

  const [form, setForm] = useState({});
  useEffect(() => { if (user) setForm(user); }, [user]);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));
  const setNum = (k) => (e) => setForm((f) => ({ ...f, [k]: Number(e.target.value) || null }));

  const handleSave = async () => {
    setSaving(true);
    try {
      await usersAPI.updateMe(form);
      toast.success("Profile saved!");
      qc.invalidateQueries({ queryKey: ["profile"] });
    } catch (err) {
      toast.error(err.response?.data?.detail || "Save failed");
    } finally {
      setSaving(false);
    }
  };

  if (isLoading) return <div className="text-slate-400 text-sm py-8 text-center">Loading profile...</div>;

  const tabs = [
    { key: "profile",   label: "Profile",          icon: User },
    { key: "preferences", label: "Job Preferences", icon: Settings },
    { key: "automation", label: "Auto-Apply",       icon: Zap },
  ];

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Profile & Settings</h1>
        <p className="text-slate-400 text-sm mt-1">Manage your account and job search preferences</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-slate-900 border border-slate-800 p-1 rounded-xl w-fit">
        {tabs.map(({ key, label, icon: Icon }) => (
          <button key={key} onClick={() => setActiveTab(key)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              activeTab === key ? "bg-violet-600 text-white" : "text-slate-400 hover:text-slate-200"
            }`}>
            <Icon size={14} />{label}
          </button>
        ))}
      </div>

      {/* Profile Tab */}
      {activeTab === "profile" && (
        <Card className="space-y-4">
          <h2 className="font-semibold text-slate-100">Personal Information</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Input label="Full Name"   value={form.full_name || ""}  onChange={set("full_name")} />
            <Input label="Email"       value={form.email || ""}       disabled className="opacity-60" />
            <Input label="Phone"       value={form.phone || ""}       onChange={set("phone")} placeholder="+1 (555) 000-0000" />
            <Input label="Location"    value={form.location || ""}    onChange={set("location")} placeholder="City, State" />
          </div>
          <h2 className="font-semibold text-slate-100 pt-2">Online Presence</h2>
          <div className="space-y-3">
            <Input label="LinkedIn URL"  value={form.linkedin_url || ""}  onChange={set("linkedin_url")} placeholder="https://linkedin.com/in/yourname" />
            <Input label="GitHub URL"    value={form.github_url || ""}    onChange={set("github_url")} placeholder="https://github.com/yourname" />
            <Input label="Portfolio URL" value={form.portfolio_url || ""} onChange={set("portfolio_url")} placeholder="https://yourportfolio.com" />
          </div>
        </Card>
      )}

      {/* Preferences Tab */}
      {activeTab === "preferences" && (
        <Card className="space-y-4">
          <h2 className="font-semibold text-slate-100">Job Preferences</h2>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-300">Desired Roles</label>
              <p className="text-xs text-slate-500 mb-1">Comma-separated list of job titles</p>
              <input
                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-violet-500"
                value={(form.desired_roles || []).join(", ")}
                onChange={(e) => setForm((f) => ({ ...f, desired_roles: e.target.value.split(",").map((s) => s.trim()).filter(Boolean) }))}
                placeholder="Software Engineer, Backend Developer, ..."
              />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-300">Preferred Locations</label>
              <p className="text-xs text-slate-500 mb-1">Comma-separated cities or "Remote"</p>
              <input
                className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-violet-500"
                value={(form.preferred_locations || []).join(", ")}
                onChange={(e) => setForm((f) => ({ ...f, preferred_locations: e.target.value.split(",").map((s) => s.trim()).filter(Boolean) }))}
                placeholder="Remote, New York, San Francisco"
              />
            </div>
            <Select label="Preferred Work Mode" options={WORK_MODES} value={form.preferred_work_mode || "remote"}
              onChange={set("preferred_work_mode")} />
            <div className="grid grid-cols-2 gap-4">
              <Input label="Min Salary (USD)" type="number" value={form.salary_min || ""} onChange={setNum("salary_min")} placeholder="80000" />
              <Input label="Max Salary (USD)" type="number" value={form.salary_max || ""} onChange={setNum("salary_max")} placeholder="150000" />
            </div>
          </div>
        </Card>
      )}

      {/* Automation Tab */}
      {activeTab === "automation" && (
        <Card className="space-y-5">
          <h2 className="font-semibold text-slate-100">Auto-Apply Settings</h2>
          <div className="flex items-center justify-between p-4 bg-slate-800 rounded-xl">
            <div>
              <p className="font-medium text-slate-100">Auto-Apply Enabled</p>
              <p className="text-xs text-slate-400">Automatically apply to jobs above your threshold</p>
            </div>
            <button
              onClick={() => setForm((f) => ({ ...f, auto_apply_enabled: !f.auto_apply_enabled }))}
              className={`w-12 h-6 rounded-full transition-colors relative ${form.auto_apply_enabled ? "bg-violet-600" : "bg-slate-600"}`}
            >
              <div className={`absolute top-1 w-4 h-4 bg-white rounded-full transition-all ${form.auto_apply_enabled ? "left-7" : "left-1"}`} />
            </button>
          </div>

          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium text-slate-300">
                Auto-Apply Threshold: <span className="text-violet-400">{form.auto_apply_threshold || 85}%</span>
              </label>
              <p className="text-xs text-slate-500 mb-2">Apply automatically when match score exceeds this</p>
              <input type="range" min="50" max="100" step="5"
                value={form.auto_apply_threshold || 85}
                onChange={setNum("auto_apply_threshold")}
                className="w-full accent-violet-600" />
            </div>
            <div>
              <label className="text-sm font-medium text-slate-300">
                Approval Required: <span className="text-yellow-400">{form.approval_threshold || 70}%</span>
              </label>
              <p className="text-xs text-slate-500 mb-2">Ask for approval when score is in this range</p>
              <input type="range" min="40" max="90" step="5"
                value={form.approval_threshold || 70}
                onChange={setNum("approval_threshold")}
                className="w-full accent-yellow-600" />
            </div>
            <Input label="Daily Application Limit" type="number" value={form.daily_apply_limit || 20}
              onChange={setNum("daily_apply_limit")} placeholder="20" />
          </div>

          <div className="bg-slate-800 rounded-xl p-4 text-xs text-slate-400 space-y-1">
            <p className="font-semibold text-slate-300">How it works:</p>
            <p>• Score ≥ {form.auto_apply_threshold || 85}% → Apply automatically</p>
            <p>• Score {form.approval_threshold || 70}–{(form.auto_apply_threshold || 85) - 1}% → Queued for your approval</p>
            <p>• Score &lt; {form.approval_threshold || 70}% → Saved as recommendation only</p>
          </div>
        </Card>
      )}

      <Button onClick={handleSave} loading={saving} className="w-full">
        Save Changes
      </Button>
    </div>
  );
}
