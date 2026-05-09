import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { applicationsAPI } from "../../services/api";

export const fetchApplications = createAsyncThunk("applications/fetch", async (params, { rejectWithValue }) => {
  try {
    const res = await applicationsAPI.list(params);
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Failed");
  }
});

export const applyToJob = createAsyncThunk("applications/apply", async (jobId, { rejectWithValue }) => {
  try {
    const res = await applicationsAPI.apply(jobId);
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Application failed");
  }
});

export const fetchStats = createAsyncThunk("applications/stats", async (_, { rejectWithValue }) => {
  try {
    const res = await applicationsAPI.stats();
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Failed");
  }
});

const applicationsSlice = createSlice({
  name: "applications",
  initialState: {
    list:    [],
    stats:   null,
    loading: false,
    error:   null,
    filter:  "all",
  },
  reducers: {
    setFilter(state, action) {
      state.filter = action.payload;
    },
    updateLocalStatus(state, action) {
      const { id, status } = action.payload;
      const app = state.list.find((a) => a.id === id);
      if (app) app.status = status;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchApplications.pending,   (s)    => { s.loading = true; s.error = null; })
      .addCase(fetchApplications.fulfilled, (s, a) => { s.loading = false; s.list = a.payload.applications; })
      .addCase(fetchApplications.rejected,  (s, a) => { s.loading = false; s.error = a.payload; });

    builder
      .addCase(fetchStats.fulfilled, (s, a) => { s.stats = a.payload; });
  },
});

export const { setFilter, updateLocalStatus } = applicationsSlice.actions;
export default applicationsSlice.reducer;
