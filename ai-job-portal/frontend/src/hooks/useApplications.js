import { useDispatch, useSelector } from "react-redux";
import { useCallback } from "react";
import {
  fetchApplications,
  fetchStats,
  setFilter,
  updateLocalStatus,
} from "../store/slices/applicationsSlice";
import { applicationsAPI } from "../services/api";
import toast from "react-hot-toast";

/**
 * useApplications - manages application list, stats and status updates
 */
export function useApplications() {
  const dispatch = useDispatch();
  const { list, stats, loading, filter } = useSelector((s) => s.applications);

  const load = useCallback(
    (params = {}) =>
      dispatch(fetchApplications(filter && filter !== "all" ? { status: filter, ...params } : params)),
    [dispatch, filter]
  );

  const loadStats = useCallback(() => dispatch(fetchStats()), [dispatch]);

  const filterBy = useCallback(
    (status) => {
      dispatch(setFilter(status));
      dispatch(fetchApplications(status && status !== "all" ? { status } : {}));
    },
    [dispatch]
  );

  const updateStatus = useCallback(
    async (id, status, extra = {}) => {
      try {
        await applicationsAPI.updateStatus(id, { status, ...extra });
        dispatch(updateLocalStatus({ id, status }));
        toast.success("Status updated");
        return true;
      } catch (err) {
        toast.error(err.response?.data?.detail || "Update failed");
        return false;
      }
    },
    [dispatch]
  );

  const filtered =
    filter && filter !== "all" ? list.filter((a) => a.status === filter) : list;

  return {
    applications: list,
    filtered,
    stats,
    loading,
    filter,
    load,
    loadStats,
    filterBy,
    updateStatus,
  };
}

export default useApplications;
