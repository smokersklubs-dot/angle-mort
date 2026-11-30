let token = "";
export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}
export async function connect() {
  const r = await fetch("/api/session");
  if (!r.ok)
    throw new Error("Le serveur local ne répond pas. Lancez studio.py serve.");
  const data = await r.json();
  token = data.token;
}
export async function api(path: string, body?: unknown, signal?: AbortSignal) {
  const r = await fetch(path, {
    method: body === undefined ? "GET" : "POST",
    headers:
      body === undefined
        ? {}
        : { "Content-Type": "application/json", "X-Studio-Token": token },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
  });
  let data;
  try {
    data = await r.json();
  } catch {
    throw new ApiError(
      "Réponse locale illisible (" + r.status + ").",
      r.status,
    );
  }
  if (!r.ok)
    throw new ApiError(
      typeof data.error === "string"
        ? data.error
        : data.error?.message || data.message || "La commande a échoué.",
      r.status,
    );
  return data;
}
export async function upload(file: File) {
  const r = await fetch(
    "/api/assets/upload?name=" + encodeURIComponent(file.name),
    {
      method: "POST",
      headers: {
        "Content-Type": "application/octet-stream",
        "X-Studio-Token": token,
      },
      body: file,
    },
  );
  const d = await r.json();
  if (!r.ok) throw new ApiError(d.error || "Import impossible", r.status);
  return d;
}
