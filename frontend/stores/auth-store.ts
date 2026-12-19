"use client";

import Cookies from "js-cookie";
import { create } from "zustand";
import { persist } from "zustand/middleware";

import { AUTH_COOKIE } from "@/lib/routes";

export type Candidate = {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  target_role: string | null;
  experience_level: string | null;
  preferred_location: string | null;
  work_mode: string | null;
  bio: string | null;
  created_at: string;
  updated_at: string;
};

type AuthState = {
  token: string | null;
  candidate: Candidate | null;
  setAuth: (token: string, candidate: Candidate) => void;
  setCandidate: (candidate: Candidate) => void;
  clearAuth: () => void;
  isAuthenticated: () => boolean;
};

function syncCookie(token: string | null) {
  if (typeof window === "undefined") return;
  if (token) {
    Cookies.set(AUTH_COOKIE, token, { expires: 7, sameSite: "lax" });
  } else {
    Cookies.remove(AUTH_COOKIE);
  }
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      token: null,
      candidate: null,
      setAuth: (token, candidate) => {
        syncCookie(token);
        set({ token, candidate });
      },
      setCandidate: (candidate) => set({ candidate }),
      clearAuth: () => {
        syncCookie(null);
        set({ token: null, candidate: null });
      },
      isAuthenticated: () => Boolean(get().token),
    }),
    {
      name: "pathline-auth",
      partialize: (state) => ({
        token: state.token,
        candidate: state.candidate,
      }),
      onRehydrateStorage: () => (state) => {
        if (state?.token) syncCookie(state.token);
      },
    },
  ),
);
