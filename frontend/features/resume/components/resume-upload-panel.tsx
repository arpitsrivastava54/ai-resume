"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

import { FileUp } from "lucide-react";
import { EmptyState } from "@/components/shared/empty-state";
import { StatusBadge } from "@/components/shared/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  createResume,
  getResume,
  listResumes,
  reprocessResume,
  uploadMedia,
} from "@/features/resume/services/resume-service";
import type { ResumeResponse } from "@/features/resume/types";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";

const ACCEPT = ".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document";

export function ResumeUploadPanel() {
  const queryClient = useQueryClient();
  const [trackingId, setTrackingId] = useState<string | null>(null);

  const listQuery = useQuery({
    queryKey: ["resumes"],
    queryFn: listResumes,
  });

  const active =
    listQuery.data?.items.find((r) => r.is_active) ??
    listQuery.data?.items[0] ??
    null;

  const pollId = trackingId ?? active?.id ?? null;

  const detailQuery = useQuery({
    queryKey: ["resume", pollId],
    queryFn: () => getResume(pollId!),
    enabled: Boolean(pollId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "processing" || status === "uploaded" ? 2500 : false;
    },
  });

  useEffect(() => {
    if (detailQuery.data?.status === "ready") {
      void queryClient.invalidateQueries({ queryKey: ["resumes"] });
      void queryClient.invalidateQueries({ queryKey: ["profile"] });
    }
  }, [detailQuery.data?.status, queryClient]);

  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const media = await uploadMedia(file);
      return createResume(media.id, true);
    },
    onSuccess: (resume) => {
      setTrackingId(resume.id);
      toast.success("Resume uploaded — analyzing…");
      void queryClient.invalidateQueries({ queryKey: ["resumes"] });
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Upload failed");
    },
  });

  const reprocessMutation = useMutation({
    mutationFn: (id: string) => reprocessResume(id),
    onSuccess: (resume) => {
      setTrackingId(resume.id);
      toast.success("Reprocessing started");
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Reprocess failed");
    },
  });

  const onFile = useCallback(
    (file: File | undefined) => {
      if (!file) return;
      const lower = file.name.toLowerCase();
      if (!lower.endsWith(".pdf") && !lower.endsWith(".docx")) {
        toast.error("Please upload a PDF or DOCX file");
        return;
      }
      uploadMutation.mutate(file);
    },
    [uploadMutation],
  );

  const current: ResumeResponse | null = detailQuery.data ?? active;

  return (
    <div className="flex flex-col gap-6 pt-1">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Upload / Update Resume
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          PDF or DOCX. CareerMatch AI parses, structures, and scores it — then
          matches you with fitting roles.
        </p>
      </div>

      <Card className="cm-card">
        <CardHeader>
          <CardTitle className="text-base font-bold text-slate-900">
            Drop your file
          </CardTitle>
        </CardHeader>
        <CardContent>
          <label
            htmlFor="resume-file"
            className="flex cursor-pointer flex-col items-center justify-center gap-2 rounded-2xl border-2 border-dashed border-blue-200 bg-blue-50/40 px-6 py-14 text-center transition-colors hover:border-blue-400 hover:bg-blue-50/70"
          >
            <span className="flex size-12 items-center justify-center rounded-2xl bg-blue-100 text-blue-600">
              <FileUp className="size-6" />
            </span>
            <span className="font-bold text-slate-900">Choose PDF or DOCX</span>
            <span className="text-sm text-slate-500">
              Max size enforced by the API
            </span>
            <input
              id="resume-file"
              type="file"
              accept={ACCEPT}
              className="sr-only"
              disabled={uploadMutation.isPending}
              onChange={(e) => onFile(e.target.files?.[0])}
            />
          </label>
          {uploadMutation.isPending ? (
            <p className="text-muted-foreground mt-3 text-sm">Uploading…</p>
          ) : null}
        </CardContent>
      </Card>

      {current ? (
        <Card className="cm-card">
          <CardContent className="flex flex-col gap-4 py-6 sm:flex-row sm:items-center sm:justify-between">
            <div className="space-y-1">
              <p className="font-semibold">
                {current.media.original_filename}
              </p>
              <div className="flex items-center gap-2">
                <StatusBadge status={current.status} />
                {current.is_active ? (
                  <span className="text-muted-foreground text-xs font-semibold">
                    Active
                  </span>
                ) : null}
              </div>
              {current.status === "processing" || current.status === "uploaded" ? (
                <p className="text-muted-foreground text-sm">
                  We’re analyzing your resume…
                </p>
              ) : null}
              {current.status === "failed" && current.error_message ? (
                <p className="text-destructive text-sm">{current.error_message}</p>
              ) : null}
            </div>
            <div className="flex flex-wrap gap-2">
              {current.status === "failed" ? (
                <Button
                  variant="outline"
                  onClick={() => reprocessMutation.mutate(current.id)}
                  disabled={reprocessMutation.isPending}
                >
                  Retry
                </Button>
              ) : null}
              {current.status === "ready" ? (
                <>
                  <Button render={<Link href={ROUTES.profile} />}>
                    View profile
                  </Button>
                  <Button
                    variant="outline"
                    render={<Link href={ROUTES.resumeScore} />}
                  >
                    View score
                  </Button>
                </>
              ) : null}
            </div>
          </CardContent>
        </Card>
      ) : (
        <EmptyState
          icon={FileUp}
          title="No resume yet"
          description="Upload a PDF or DOCX to build your CareerMatch AI profile."
        />
      )}
    </div>
  );
}
