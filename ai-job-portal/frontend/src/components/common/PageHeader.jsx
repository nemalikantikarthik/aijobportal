import clsx from "clsx";

/**
 * PageHeader - consistent page title + subtitle + optional right slot
 *
 * Props:
 *   title      string
 *   subtitle   string (optional)
 *   children   React node rendered on the right side
 *   className  string
 */
export default function PageHeader({ title, subtitle, children, className }) {
  return (
    <div className={clsx("flex items-center justify-between gap-4 mb-6", className)}>
      <div>
        <h1 className="text-2xl font-bold text-slate-100 leading-tight">{title}</h1>
        {subtitle && (
          <p className="text-slate-400 text-sm mt-0.5">{subtitle}</p>
        )}
      </div>
      {children && (
        <div className="flex items-center gap-3 flex-shrink-0">
          {children}
        </div>
      )}
    </div>
  );
}
