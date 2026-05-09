/**
 * Shared utility functions for formatting, validation, and helpers
 */

// ── Date formatting ───────────────────────────────────────────────────────────

export function formatDate(dateStr, opts = {}) {
  if (!dateStr) return "—";
  try {
    return new Intl.DateTimeFormat("en-US", {
      month: "short",
      day:   "numeric",
      year:  "numeric",
      ...opts,
    }).format(new Date(dateStr));
  } catch {
    return dateStr;
  }
}

export function formatRelative(dateStr) {
  if (!dateStr) return "—";
  try {
    const diff = Date.now() - new Date(dateStr).getTime();
    const days  = Math.floor(diff / 86_400_000);
    const hours = Math.floor(diff / 3_600_000);
    const mins  = Math.floor(diff / 60_000);
    if (days  > 30)  return formatDate(dateStr);
    if (days  >= 1)  return `${days}d ago`;
    if (hours >= 1)  return `${hours}h ago`;
    if (mins  >= 1)  return `${mins}m ago`;
    return "just now";
  } catch {
    return dateStr;
  }
}

// ── Number / money formatting ─────────────────────────────────────────────────

export function formatSalary(min, max, currency = "USD") {
  if (!min && !max) return null;
  const fmt = (n) =>
    n >= 1000
      ? `$${(n / 1000).toFixed(0)}k`
      : `$${n.toLocaleString()}`;

  if (min && max) return `${fmt(min)} – ${fmt(max)}`;
  if (min)        return `From ${fmt(min)}`;
  return `Up to ${fmt(max)}`;
}

export function formatNumber(n) {
  if (n === null || n === undefined) return "—";
  return new Intl.NumberFormat("en-US").format(n);
}

// ── Score helpers ─────────────────────────────────────────────────────────────

export function scoreColor(score) {
  if (score >= 85) return "text-green-400";
  if (score >= 70) return "text-yellow-400";
  return "text-red-400";
}

export function scoreBg(score) {
  if (score >= 85) return "bg-green-500";
  if (score >= 70) return "bg-yellow-500";
  return "bg-red-500";
}

export function scoreLabel(score) {
  if (score >= 85) return "Excellent match";
  if (score >= 70) return "Good match";
  if (score >= 50) return "Partial match";
  return "Low match";
}

// ── String helpers ────────────────────────────────────────────────────────────

export function capitalize(str) {
  if (!str) return "";
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

export function truncate(str, max = 100) {
  if (!str) return "";
  return str.length > max ? str.slice(0, max) + "…" : str;
}

export function slugify(str) {
  return str?.toLowerCase().replace(/\s+/g, "-").replace(/[^\w-]/g, "") ?? "";
}

export function statusLabel(status) {
  const labels = {
    pending:      "Pending",
    applied:      "Applied",
    under_review: "Under Review",
    interview:    "Interview",
    rejected:     "Rejected",
    offer:        "Offer",
    withdrawn:    "Withdrawn",
  };
  return labels[status] ?? capitalize(status);
}

// ── Array / object helpers ────────────────────────────────────────────────────

export function groupBy(arr, key) {
  return arr.reduce((acc, item) => {
    const k = typeof key === "function" ? key(item) : item[key];
    (acc[k] = acc[k] || []).push(item);
    return acc;
  }, {});
}

export function uniqueBy(arr, key) {
  const seen = new Set();
  return arr.filter((item) => {
    const k = item[key];
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
}

// ── Validation helpers ────────────────────────────────────────────────────────

export function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

export function isValidUrl(url) {
  try { new URL(url); return true; } catch { return false; }
}

// ── Local storage helpers ─────────────────────────────────────────────────────

export function getStoredToken() {
  return localStorage.getItem("access_token");
}

export function setStoredToken(token) {
  localStorage.setItem("access_token", token);
}

export function clearStoredToken() {
  localStorage.removeItem("access_token");
}
