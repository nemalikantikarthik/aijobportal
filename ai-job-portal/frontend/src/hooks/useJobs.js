import { useDispatch, useSelector } from "react-redux";
import { useCallback } from "react";
import { fetchJobs, fetchMatchedJobs, setFilter, setPage } from "../store/slices/jobsSlice";
import { applyToJob } from "../store/slices/applicationsSlice";
import toast from "react-hot-toast";

/**
 * useJobs - manages job listing, filtering, and application actions
 *
 * Usage:
 *   const { jobs, matches, loading, apply, search } = useJobs();
 */
export function useJobs() {
  const dispatch = useDispatch();
  const { list, matches, total, page, loading, matchLoading, filters } = useSelector((s) => s.jobs);

  const loadJobs = useCallback(
    (params = {}) => dispatch(fetchJobs({ ...filters, page, ...params })),
    [dispatch, filters, page]
  );

  const loadMatches = useCallback(
    (params = {}) => dispatch(fetchMatchedJobs({ limit: 30, min_score: 0, ...params })),
    [dispatch]
  );

  const search = useCallback(
    (newFilters) => {
      dispatch(setFilter(newFilters));
      dispatch(setPage(1));
      dispatch(fetchJobs({ ...filters, ...newFilters, page: 1 }));
    },
    [dispatch, filters]
  );

  const changePage = useCallback(
    (newPage) => {
      dispatch(setPage(newPage));
      dispatch(fetchJobs({ ...filters, page: newPage }));
    },
    [dispatch, filters]
  );

  const apply = useCallback(
    async (jobId) => {
      const res = await dispatch(applyToJob(jobId));
      if (applyToJob.fulfilled.match(res)) {
        toast.success("Application submitted successfully!");
        return true;
      } else {
        toast.error(res.payload || "Failed to apply");
        return false;
      }
    },
    [dispatch]
  );

  return {
    jobs:         list,
    matches,
    total,
    page,
    filters,
    loading,
    matchLoading,
    loadJobs,
    loadMatches,
    search,
    changePage,
    apply,
  };
}

export default useJobs;
