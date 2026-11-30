export class ProjectError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details?: unknown;

  constructor(status: number, code: string, message: string, details?: unknown) {
    super(message);
    this.name = "ProjectError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export function publicError(error: unknown) {
  if (error instanceof ProjectError) {
    return {
      status: error.status,
      body: { error: { code: error.code, message: error.message, ...(error.details === undefined ? {} : { details: error.details }) } },
    };
  }
  return {
    status: 503,
    body: { error: { code: "STORAGE_UNAVAILABLE", message: "Le stockage du studio est temporairement indisponible. Votre copie locale n’a pas été enregistrée." } },
  };
}
