"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { createJob } from "@/features/jobs/services/job-service";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";

const schema = z.object({
  raw_description: z
    .string()
    .min(40, "Paste a fuller job description (at least 40 characters)"),
  title_hint: z.string().max(255).optional(),
  company_hint: z.string().max(255).optional(),
  job_url: z.string().url("Enter a valid URL").optional().or(z.literal("")),
});

type FormValues = z.infer<typeof schema>;

export function PasteJobForm() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      raw_description: "",
      title_hint: "",
      company_hint: "",
      job_url: "",
    },
  });

  const mutation = useMutation({
    mutationFn: createJob,
    onSuccess: (job) => {
      toast.success("Job submitted — parsing…");
      void queryClient.invalidateQueries({ queryKey: ["jobs"] });
      router.push(ROUTES.jobDetail(job.id));
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Could not create job");
    },
  });

  return (
    <div className="flex flex-col gap-6 pt-1">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Add Job (Paste JD)
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          CareerMatch AI parses the job description, builds a structured job
          profile, and matches it against your resume.
        </p>
      </div>

      <Card className="cm-card">
        <CardHeader>
          <CardTitle className="text-base font-bold text-slate-900">
            Job details
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-col gap-4"
            onSubmit={form.handleSubmit((values) =>
              mutation.mutate({
                raw_description: values.raw_description,
                title_hint: values.title_hint || undefined,
                company_hint: values.company_hint || undefined,
                job_url: values.job_url || undefined,
              }),
            )}
          >
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="title_hint">Title hint (optional)</Label>
                <Input
                  id="title_hint"
                  placeholder="Backend Engineer"
                  {...form.register("title_hint")}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="company_hint">Company hint (optional)</Label>
                <Input
                  id="company_hint"
                  placeholder="Acme"
                  {...form.register("company_hint")}
                />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="job_url">Job URL (optional)</Label>
              <Input
                id="job_url"
                placeholder="https://"
                {...form.register("job_url")}
              />
              {form.formState.errors.job_url ? (
                <p className="text-destructive text-xs">
                  {form.formState.errors.job_url.message}
                </p>
              ) : null}
            </div>
            <div className="space-y-2">
              <Label htmlFor="raw_description">Job description</Label>
              <Textarea
                id="raw_description"
                rows={14}
                placeholder="Paste the full job description here…"
                {...form.register("raw_description")}
              />
              {form.formState.errors.raw_description ? (
                <p className="text-destructive text-xs">
                  {form.formState.errors.raw_description.message}
                </p>
              ) : null}
            </div>
            <Button type="submit" className="w-fit rounded-xl px-6" disabled={mutation.isPending}>
              {mutation.isPending ? "Submitting…" : "Parse job"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
