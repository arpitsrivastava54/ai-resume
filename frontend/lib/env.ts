function requirePublic(key: string, fallback?: string): string {
  const value = process.env[key]?.trim();
  if (value) return value;
  if (fallback !== undefined) return fallback;
  throw new Error(`Missing required environment variable: ${key}`);
}

export const ENV = {
  APP_URL: requirePublic("NEXT_PUBLIC_APP_URL", "http://localhost:3000"),
  APP_NAME: requirePublic("NEXT_PUBLIC_APP_NAME", "CareerMatch AI"),
  API_BASE_URL: requirePublic(
    "NEXT_PUBLIC_API_BASE_URL",
    "http://localhost:8000/api/v1",
  ),
} as const;
