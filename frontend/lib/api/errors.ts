export type ApiErrorBody = {
  code?: string;
  message?: string;
  details?: unknown;
};

export class ApiError extends Error {
  status: number;
  code: string;
  details: unknown;

  constructor(status: number, body: ApiErrorBody | string) {
    const message =
      typeof body === "string"
        ? body
        : body.message || "Something went wrong";
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = typeof body === "string" ? "api_error" : body.code || "api_error";
    this.details = typeof body === "string" ? undefined : body.details;
  }
}
