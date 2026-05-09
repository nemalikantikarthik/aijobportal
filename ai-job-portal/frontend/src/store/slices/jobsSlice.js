import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { jobsAPI } from "../../services/api";

export const fetchJobs = createAsyncThunk("jobs/fetchJobs", async (params, { rejectWithValue }) => {
  try {
    const res = await jobsAPI.list(params);
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Failed to fetch jobs");
  }
});

export const fetchMatchedJobs = createAsyncThunk("jobs/fetchMatches", async (params, { rejectWithValue }) => {
  try {
    const res = await jobsAPI.matches(params);
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Failed to fetch matches");
  }
});

const jobsSlice = createSlice({
  name: "jobs",
  initialState: {
    list:         [],
    matches:      [],
    total:        0,
    page:         1,
    loading:      false,
    matchLoading: false,
    error:        null,
    filters: {
      search:    "",
      location:  "",
      work_mode: "",
    },
  },
  reducers: {
    setFilter(state, action) {
      state.filters = { ...state.filters, ...action.payload };
      state.page = 1;
    },
    setPage(state, action) {
      state.page = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchJobs.pending,   (s)    => { s.loading = true;  s.error = null; })
      .addCase(fetchJobs.fulfilled, (s, a) => {
        s.loading = false;
        s.list    = a.payload.jobs;
        s.total   = a.payload.total;
      })
      .addCase(fetchJobs.rejected,  (s, a) => { s.loading = false; s.error = a.payload; });

    builder
      .addCase(fetchMatchedJobs.pending,   (s)    => { s.matchLoading = true; })
      .addCase(fetchMatchedJobs.fulfilled, (s, a) => { s.matchLoading = false; s.matches = a.payload.matches; })
      .addCase(fetchMatchedJobs.rejected,  (s)    => { s.matchLoading = false; });
  },
});

export const { setFilter, setPage } = jobsSlice.actions;
export default jobsSlice.reducer;
