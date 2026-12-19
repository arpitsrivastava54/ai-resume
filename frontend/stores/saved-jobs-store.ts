"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

type SavedJobsState = {
  savedJobIds: string[];
  toggleSaveJob: (jobId: string) => void;
  isSaved: (jobId: string) => boolean;
};

export const useSavedJobsStore = create<SavedJobsState>()(
  persist(
    (set, get) => ({
      savedJobIds: [],
      toggleSaveJob: (jobId) =>
        set((state) => ({
          savedJobIds: state.savedJobIds.includes(jobId)
            ? state.savedJobIds.filter((id) => id !== jobId)
            : [...state.savedJobIds, jobId],
        })),
      isSaved: (jobId) => get().savedJobIds.includes(jobId),
    }),
    {
      name: "careermatch-saved-jobs",
    },
  ),
);
