import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("access_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

export default api;

export const authAPI = {
  register: (data) => api.post("/auth/register", data),
  login: (email, password) =>
    api.post("/auth/login", new URLSearchParams({ username: email, password }), {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    }),
};

export const usersAPI = {
  getMe:    ()     => api.get("/users/me"),
  updateMe: (data) => api.put("/users/me", data),
};

export const resumesAPI = {
  upload: (file) => {
    const fd = new FormData();
    fd.append("file", file);
    return api.post("/resumes/upload", fd, { headers: { "Content-Type": "multipart/form-data" } });
  },
  list:       ()   => api.get("/resumes/"),
  get:        (id) => api.get(`/resumes/${id}`),
  setPrimary: (id) => api.patch(`/resumes/${id}/set-primary`),
  delete:     (id) => api.delete(`/resumes/${id}`),
};

export const jobsAPI = {
  list:    (params) => api.get("/jobs/", { params }),
  matches: (params) => api.get("/jobs/matches", { params }),
  get:     (id)     => api.get(`/jobs/${id}`),
};

export const applicationsAPI = {
  list:         (params)   => api.get("/applications/", { params }),
  apply:        (jobId)    => api.post(`/applications/apply/${jobId}`),
  updateStatus: (id, data) => api.patch(`/applications/${id}/status`, data),
  stats:        ()         => api.get("/applications/stats"),
};

export const analyticsAPI = {
  dashboard: () => api.get("/analytics/dashboard"),
  skillGaps: () => api.get("/analytics/skill-gaps"),
};
