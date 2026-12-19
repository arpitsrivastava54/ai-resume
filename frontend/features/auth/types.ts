import type { Candidate } from "@/stores/auth-store";

export type AuthResponse = {
  access_token: string;
  token_type: string;
  candidate: Candidate;
};

export type RegisterPayload = {
  email: string;
  password: string;
  full_name: string;
};

export type LoginPayload = {
  email: string;
  password: string;
};
