"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { updateMe } from "@/features/candidate/services/candidate-service";
import { ApiError } from "@/lib/api/errors";
import { ROUTES } from "@/lib/routes";
import { useAuthStore } from "@/stores/auth-store";

const schema = z.object({
  target_role: z.string().min(1, "Target role is required").max(255),
  preferred_location: z.string().max(255).optional(),
  experience_level: z.enum(["intern", "entry", "mid", "senior", "lead"]),
  work_mode: z.enum(["remote", "hybrid", "onsite"]),
  bio: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function PreferencesForm({
  mode = "onboarding",
}: {
  mode?: "onboarding" | "settings";
}) {
  const candidate = useAuthStore((s) => s.candidate);
  const setCandidate = useAuthStore((s) => s.setCandidate);
  const router = useRouter();

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      target_role: candidate?.target_role ?? "",
      preferred_location: candidate?.preferred_location ?? "",
      experience_level:
        (candidate?.experience_level as FormValues["experience_level"]) ||
        "mid",
      work_mode:
        (candidate?.work_mode as FormValues["work_mode"]) || "hybrid",
      bio: candidate?.bio ?? "",
    },
  });

  async function onSubmit(values: FormValues) {
    try {
      const updated = await updateMe({
        target_role: values.target_role,
        preferred_location: values.preferred_location || null,
        experience_level: values.experience_level,
        work_mode: values.work_mode,
        bio: values.bio || null,
      });
      setCandidate(updated);
      toast.success("Preferences saved");
      if (mode === "onboarding") {
        router.replace(ROUTES.appHome);
      }
    } catch (err) {
      toast.error(
        err instanceof ApiError ? err.message : "Could not save preferences",
      );
    }
  }

  return (
    <Card className="cm-card mx-auto max-w-xl">
      <CardHeader>
        <CardTitle className="text-xl font-bold text-slate-900">
          {mode === "onboarding"
            ? "Tell us what you’re looking for"
            : "Career preferences"}
        </CardTitle>
        <p className="text-sm text-slate-600">
          These preferences help CareerMatch AI filter and rank jobs for you.
        </p>
      </CardHeader>
      <CardContent>
        <form className="flex flex-col gap-4" onSubmit={form.handleSubmit(onSubmit)}>
          <div className="space-y-2">
            <Label htmlFor="target_role">Target role</Label>
            <Input
              id="target_role"
              placeholder="Backend Engineer"
              {...form.register("target_role")}
            />
            {form.formState.errors.target_role ? (
              <p className="text-destructive text-xs">
                {form.formState.errors.target_role.message}
              </p>
            ) : null}
          </div>

          <div className="space-y-2">
            <Label htmlFor="preferred_location">Preferred location</Label>
            <Input
              id="preferred_location"
              placeholder="Bengaluru / Remote"
              {...form.register("preferred_location")}
            />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label>Experience level</Label>
              <Select
                value={form.watch("experience_level")}
                onValueChange={(value) =>
                  form.setValue(
                    "experience_level",
                    value as FormValues["experience_level"],
                    { shouldValidate: true },
                  )
                }
              >
                <SelectTrigger className="w-full">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="intern">Intern</SelectItem>
                  <SelectItem value="entry">Entry</SelectItem>
                  <SelectItem value="mid">Mid</SelectItem>
                  <SelectItem value="senior">Senior</SelectItem>
                  <SelectItem value="lead">Lead</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Work mode</Label>
              <Select
                value={form.watch("work_mode")}
                onValueChange={(value) =>
                  form.setValue("work_mode", value as FormValues["work_mode"], {
                    shouldValidate: true,
                  })
                }
              >
                <SelectTrigger className="w-full">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="remote">Remote</SelectItem>
                  <SelectItem value="hybrid">Hybrid</SelectItem>
                  <SelectItem value="onsite">Onsite</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="bio">Short bio (optional)</Label>
            <Textarea
              id="bio"
              rows={4}
              placeholder="A sentence or two about your focus…"
              {...form.register("bio")}
            />
          </div>

          <Button type="submit" disabled={form.formState.isSubmitting}>
            {form.formState.isSubmitting
              ? "Saving…"
              : mode === "onboarding"
                ? "Save & continue"
                : "Save preferences"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
