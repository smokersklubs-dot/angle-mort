import { dispatchMcp, rpcError } from "../../lib/mcp-protocol";
import { getProject, recordTake, updateShot } from "../../lib/project-store";
import { ProjectError } from "../../lib/project-error";
import { privateJson, readJsonBody, requireRequestUser } from "../../lib/request-helpers";

export const dynamic = "force-dynamic";
const services = { getProject, recordTake, updateShot };

export async function POST(request: Request) {
  try {
    const userId = requireRequestUser(request);
    const payload = await readJsonBody(request);
    const reply = await dispatchMcp(payload, userId, services);
    if (reply === null) return new Response(null, { status: 202, headers: { "Cache-Control": "private, no-store" } });
    return privateJson(reply);
  } catch (error) {
    if (error instanceof ProjectError) {
      return privateJson(rpcError(null, error.code === "INVALID_JSON" ? -32700 : error.status === 401 ? -32001 : -32600, error.message, { code: error.code }), error.status);
    }
    return privateJson(rpcError(null, -32603, "Le serveur du studio est temporairement indisponible."), 503);
  }
}

export function GET() {
  return new Response(null, { status: 405, headers: { Allow: "POST", "Cache-Control": "no-store" } });
}
