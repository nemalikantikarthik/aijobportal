import { useState } from "react";
import { Search, SlidersHorizontal, X } from "lucide-react";
import { Button, Input, Select, Card } from "../common/UI";
import clsx from "clsx";

const WORK_MODE_OPTIONS = [
  { value: "",       label: "Any mode"  },
  { value: "remote", label: "Remote"    },
  { value: "hybrid", label: "Hybrid"    },
  { value: "onsite", label: "On-site"   },
];

const JOB_TYPE_OPTIONS = [
  { value: "",           label: "Any type"   },
  { value: "full_time",  label: "Full-time"  },
  { value: "part_time",  label: "Part-time"  },
  { value: "contract",   label: "Contract"   },
  { value: "freelance",  label: "Freelance"  },
  { value: "internship", label: "Internship" },
];

/**
 * JobFilters
 *
 * Props:
 *   onSearch (filters) => void
 *   initialFilters     object
 *   loading            bool
 */
export default function JobFilters({ onSearch, initialFilters = {}, loading = false }) {
  const [open, setOpen] = useState(false);
  const [filters, setFilters] = useState({
    search:    initialFilters.search    || "",
    location:  initialFilters.location  || "",
    work_mode: initialFilters.work_mode || "",
    job_type:  initialFilters.job_type  || "",
    ...initialFilters,
  });

  const set = (k) => (e) => setFilters((f) => ({ ...f, [k]: e.target.value }));

  const handleSearch = () => onSearch?.(filters);

  const handleClear = () => {
    const cleared = { search: "", location: "", work_mode: "", job_type: "" };
    setFilters(cleared);
    onSearch?.(cleared);
  };

  const hasFilters = Object.values(filters).some(Boolean);

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleSearch();
  };

  return (
    <Card className="space-y-3">
      {/* Main search row */}
      <div className="flex gap-3 items-center">
        <div className="flex-1 relative">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none" />
          <input
            className="w-full bg-slate-800 border border-slate-700 rounded-lg pl-9 pr-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent"
            placeholder="Search by title, company, or keyword..."
            value={filters.search}
            onChange={set("search")}
            onKeyDown={handleKeyDown}
          />
        </div>

        <Button
          variant="ghost"
          size="sm"
          onClick={() => setOpen((o) => !o)}
          className={clsx(open && "bg-slate-800 text-slate-100")}
          title="Toggle advanced filters"
        >
          <SlidersHorizontal size={15} />
          Filters
          {hasFilters && (
            <span className="w-2 h-2 bg-violet-500 rounded-full" />
          )}
        </Button>

        {hasFilters && (
          <Button variant="ghost" size="sm" onClick={handleClear} title="Clear all filters">
            <X size={14} />
          </Button>
        )}

        <Button onClick={handleSearch} loading={loading} size="sm">
          Search
        </Button>
      </div>

      {/* Advanced filters */}
      {open && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 pt-1 border-t border-slate-800">
          <Input
            label="Location"
            placeholder="e.g. New York, Remote"
            value={filters.location}
            onChange={set("location")}
            onKeyDown={handleKeyDown}
          />
          <Select
            label="Work Mode"
            options={WORK_MODE_OPTIONS}
            value={filters.work_mode}
            onChange={set("work_mode")}
          />
          <Select
            label="Job Type"
            options={JOB_TYPE_OPTIONS}
            value={filters.job_type}
            onChange={set("job_type")}
          />
        </div>
      )}
    </Card>
  );
}
