import type { Metadata } from "next";

import { BrandMark } from "@/components/shared/brand-mark";
import { PreferencesForm } from "@/features/candidate/components/preferences-form";
import { ROUTES } from "@/lib/routes";

export const metadata: Metadata = { title: "Preferences" };

export default function OnboardingPreferencesPage() {
  return (
    <div className="min-h-screen bg-background px-4 py-10">
      <div className="mx-auto mb-8 flex max-w-xl justify-center">
        <BrandMark href={ROUTES.appHome} />
      </div>
      <PreferencesForm mode="onboarding" />
    </div>
  );
}
