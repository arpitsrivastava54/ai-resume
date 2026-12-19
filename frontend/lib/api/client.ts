import axios, { type AxiosError } from "axios";

import { ENV } from "@/lib/env";
import { AUTH_COOKIE, ROUTES } from "@/lib/routes";
import { ApiError, type ApiErrorBody } from "@/lib/api/errors";

export const apiClient = axios.create({
  baseURL: ENV.API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

apiClient.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const persisted = localStorage.getItem("pathline-auth");
    let token: string | null = null;
    if (persisted) {
      try {
        const parsed = JSON.parse(persisted) as { state?: { token?: string } };
        token = parsed.state?.token ?? null;
      } catch {
        token = null;
      }
    }
    if (!token) {
      const match = document.cookie
        .split("; ")
        .find((row) => row.startsWith(`${AUTH_COOKIE}=`));
      token = match ? decodeURIComponent(match.split("=")[1] ?? "") : null;
    }
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorBody>) => {
    const status = error.response?.status ?? 0;
    const body = error.response?.data;
    if (status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("pathline-auth");
      document.cookie = `${AUTH_COOKIE}=; Max-Age=0; path=/`;
      if (!window.location.pathname.startsWith(ROUTES.login)) {
        window.location.href = ROUTES.login;
      }
    }
    throw new ApiError(status, body ?? error.message);
  },
);
