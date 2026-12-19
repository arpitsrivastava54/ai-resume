import { redirect } from "next/navigation";

import { ROUTES } from "@/lib/routes";

export const instant = false;

export default function AppIndexPage() {
  redirect(ROUTES.appHome);
}
