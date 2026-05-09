import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { authAPI, usersAPI } from "../../services/api";

export const login = createAsyncThunk("auth/login", async ({ email, password }, { rejectWithValue }) => {
  try {
    const res = await authAPI.login(email, password);
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Login failed");
  }
});

export const register = createAsyncThunk("auth/register", async (data, { rejectWithValue }) => {
  try {
    const res = await authAPI.register(data);
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Registration failed");
  }
});

export const fetchMe = createAsyncThunk("auth/fetchMe", async (_, { rejectWithValue }) => {
  try {
    const res = await usersAPI.getMe();
    return res.data;
  } catch (err) {
    return rejectWithValue(err.response?.data?.detail || "Failed to fetch profile");
  }
});

const saved = localStorage.getItem("access_token");

const authSlice = createSlice({
  name: "auth",
  initialState: {
    token:   saved || null,
    user:    null,
    loading: false,
    error:   null,
  },
  reducers: {
    logout(state) {
      state.token = null;
      state.user  = null;
      localStorage.removeItem("access_token");
    },
    clearError(state) {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Login
    builder
      .addCase(login.pending,   (s) => { s.loading = true;  s.error = null; })
      .addCase(login.fulfilled, (s, a) => {
        s.loading = false;
        s.token   = a.payload.access_token;
        s.user    = { id: a.payload.user_id, email: a.payload.email, full_name: a.payload.full_name };
        localStorage.setItem("access_token", a.payload.access_token);
      })
      .addCase(login.rejected,  (s, a) => { s.loading = false; s.error = a.payload; });

    // Register
    builder
      .addCase(register.pending,   (s) => { s.loading = true;  s.error = null; })
      .addCase(register.fulfilled, (s, a) => {
        s.loading = false;
        s.token   = a.payload.access_token;
        s.user    = { id: a.payload.user_id, email: a.payload.email, full_name: a.payload.full_name };
        localStorage.setItem("access_token", a.payload.access_token);
      })
      .addCase(register.rejected,  (s, a) => { s.loading = false; s.error = a.payload; });

    // FetchMe
    builder
      .addCase(fetchMe.fulfilled, (s, a) => { s.user = a.payload; })
      .addCase(fetchMe.rejected,  (s)    => { s.token = null; localStorage.removeItem("access_token"); });
  },
});

export const { logout, clearError } = authSlice.actions;
export default authSlice.reducer;
