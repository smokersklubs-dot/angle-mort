import { ProjectError, publicError } from "./project-error";

export const MAX_BODY_BYTES = 2 * 1024 * 1024;

export function requireRequestUser(request: Request): string {
  // Sites dispatch supplies this trusted header. There is no development or
  // service-token identity fallback: a bypass token is not a visitor identity.
  const id = request.headers.get("oai-authenticated-user-id")?.trim();
  if (!id || id.length > 256 || /[\u0000-\u001f\u007f]/.test(id)) {
    throw new ProjectError(401, "AUTH_REQUIRED", "Connectez-vous à ce studio avec ChatGPT pour accéder à votre projet.");
  }
  return id;
}

export async function readJsonBody(request: Request): Promise<unknown> {
  const mediaType = request.headers.get("content-type")?.split(";", 1)[0].trim().toLowerCase();
  if (mediaType !== "application/json" && !/^application\/[a-z0-9.+-]+\+json$/.test(mediaType ?? "")) {
    throw new ProjectError(415, "JSON_CONTENT_TYPE_REQUIRED", "Utilisez le type de contenu application/json.");
  }
  const declared = Number(request.headers.get("content-length"));
  if (Number.isFinite(declared) && declared > MAX_BODY_BYTES) {
    throw new ProjectError(413, "BODY_TOO_LARGE", "Le projet dépasse la taille maximale de 2 Mo.");
  }
  if (!request.body) throw new ProjectError(400, "INVALID_JSON", "Un corps JSON est requis.");
  const reader = request.body.getReader();
  const chunks: Uint8Array[] = [];
  let length = 0;
  try {
    while (true) {
      const result = await reader.read();
      if (result.done) break;
      length += result.value.byteLength;
      if (length > MAX_BODY_BYTES) {
        await reader.cancel();
        throw new ProjectError(413, "BODY_TOO_LARGE", "Le projet dépasse la taille maximale de 2 Mo.");
      }
      chunks.push(result.value);
    }
  } finally {
    reader.releaseLock();
  }
  const bytes = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
  try {
    return JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes));
  } catch {
    throw new ProjectError(400, "INVALID_JSON", "Le corps de la requête doit être un JSON valide.");
  }
}

export function privateJson(value: unknown, status = 200, revision?: number): Response {
  return Response.json(value, {
    status,
    headers: {
      "Cache-Control": "private, no-store",
      Vary: "oai-authenticated-user-id",
      ...(revision === undefined ? {} : { ETag: `\"revision-${revision}\"` }),
    },
  });
}

export function routeError(error: unknown): Response {
  const result = publicError(error);
  return privateJson(result.body, result.status);
}
