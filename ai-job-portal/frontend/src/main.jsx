import React from "react";
import ReactDOM from "react-dom/client";
import { Provider } from "react-redux";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "react-hot-toast";

import App from "./App";
import { store } from "./store";
import "./styles/index.css";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 30_000,
      refetchOnWindowFocus: false,
    },
  },
});

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <Provider store={store}>
      <QueryClientProvider client={queryClient}>
        <App />
        <Toaster
          position="top-right"
          toastOptions={{
            style: {
              background: "#1a1a2e",
              color: "#e2e8f0",
              border: "1px solid #2a2a4a",
              borderRadius: "12px",
              fontFamily: "'DM Sans', sans-serif",
            },
            success: { iconTheme: { primary: "#10b981", secondary: "#1a1a2e" } },
            error:   { iconTheme: { primary: "#ef4444", secondary: "#1a1a2e" } },
          }}
        />
      </QueryClientProvider>
    </Provider>
  </React.StrictMode>
);
