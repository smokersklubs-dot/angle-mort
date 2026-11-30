import { z } from "zod";
import { ProjectError, publicError } from "./project-error";
import { validateInput, type ProjectEnvelope } from "./project-schema";
import { getShotPackage } from "./shot-package";

const idSchema = z.string().min(1).max(100).regex(/^[A-Za-z0-9_.:-]+$/);
const listArgs = z.object({ chapterId: idSchema.optional(), episodeId: idSchema.optional() }).strict();
const shotArgs = z.object({ shotId: idSchema }).strict();
const emptyArgs = z.object({}).strict();

export type StudioMcpServices = {
  getProject: (ownerId: string) => Promise<ProjectEnvelope>;
  updateShot: (ownerId: string, input: unknown) => Promise<ProjectEnvelope>;
  recordTake: (ownerId: string, input: unknown) => Promise<ProjectEnvelope & { take: unknown }>;
};

const identifier = { type: "string", minLength: 1, maxLength: 100, pattern: "^[A-Za-z0-9_.:-]+$" };
const revision = { type: "integer", minimum: 0, description: "Révision lue via get_project/list_shots ; requise pour empêcher un écrasement concurrent." };
const point = { type: "array", items: { type: "number", minimum: -1000, maximum: 1000 }, minItems: 3, maxItems: 3 };
const camera = {
  type: "object", additionalProperties: false,
  properties: { id: identifier, position: point, target: point, focalMm: { type: "number", minimum: 8, maximum: 300 }, sensorHeightMm: { type: "number", minimum: 1, maximum: 100 } },
};
const actor = {
  type: "object", required: ["id", "position", "yaw", "motion"], additionalProperties: true,
  properties: {
    id: identifier, position: point, yaw: { type: "number", minimum: -314.16, maximum: 314.16 }, motion: { type: "string", enum: ["idle", "walk", "talk", "listen"] },
    gaze: { type: "object", properties: { targetActorId: identifier, targetPoint: point } },
    keyframes: {
      type: "array", maxItems: 1000,
      items: {
        type: "object", required: ["frame", "position", "yaw", "motion"],
        properties: { frame: { type: "integer", minimum: 0, maximum: 14400 }, position: point, yaw: { type: "number" }, motion: { type: "string", enum: ["idle", "walk", "talk", "listen"] } },
      },
    },
  },
};

export const MCP_TOOLS = [
  {
    name: "get_project", title: "Lire le projet ANGLE MORT",
    description: "Lit la copie privée du projet de l’utilisateur connecté et sa révision. Les 600 s de préproduction et les plans cinéma existants restent distincts.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
  },
  {
    name: "list_shots", title: "Lister les plans",
    description: "Liste les plans de la copie privée avec timecodes, caméra, état de préparation et nombre de prises. chapterId filtre un chapitre ; episodeId est un alias compatible.",
    inputSchema: { type: "object", properties: { chapterId: identifier, episodeId: identifier }, additionalProperties: false },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
  },
  {
    name: "get_shot_package", title: "Préparer un paquet de plan",
    description: "Produit le prompt, contraintes, caméra, acteurs, dialogues et références d’un plan. Aucun upload ni appel de génération Higgsfield n’est lancé.",
    inputSchema: { type: "object", properties: { shotId: identifier }, required: ["shotId"], additionalProperties: false },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
  },
  {
    name: "update_shot", title: "Modifier la préparation d’un plan",
    description: "Modifie uniquement prompt, notes, caméra et placements ; l’action peut être modifiée pour les plans proposés. Timecodes, dialogues, sources et états de validation sont conservés. Une modification de prévisualisation ne modifie pas la vidéo cinéma existante.",
    inputSchema: {
      type: "object", required: ["shotId", "expectedRevision", "patch"], additionalProperties: false,
      properties: { shotId: identifier, expectedRevision: revision, patch: { type: "object", minProperties: 1, additionalProperties: false, properties: { prompt: { type: "string", maxLength: 12000 }, userNotes: { type: "string", maxLength: 5000 }, action: { type: "string", maxLength: 12000 }, camera, actors: { type: "array", maxItems: 40, items: actor } } } },
    },
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
  },
  {
    name: "record_take", title: "Enregistrer une prise à contrôler",
    description: "Enregistre une URL HTTPS de prise reçue ou rejetée. N’importe aucun média, ne lance aucune génération et ne valide jamais artistiquement un plan.",
    inputSchema: {
      type: "object", required: ["shotId", "expectedRevision", "url"], additionalProperties: false,
      properties: { shotId: identifier, expectedRevision: revision, url: { type: "string", format: "uri", maxLength: 4096, pattern: "^https://" }, status: { type: "string", enum: ["received", "rejected"], default: "received" }, note: { type: "string", maxLength: 2000 } },
    },
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
  },
] as const;

type RpcId = string | number | null;
export type RpcReply = { jsonrpc: "2.0"; id: RpcId; result?: unknown; error?: { code: number; message: string; data?: unknown } };

export function rpcError(id: RpcId, code: number, message: string, data?: unknown): RpcReply {
  return { jsonrpc: "2.0", id, error: { code, message, ...(data === undefined ? {} : { data }) } };
}

function toolSuccess(result: unknown) {
  return { content: [{ type: "text", text: JSON.stringify(result) }], structuredContent: result, isError: false };
}

async function callTool(services: StudioMcpServices, ownerId: string, name: string, input: unknown) {
  try {
    if (name === "get_project") {
      validateInput(emptyArgs, input);
      return toolSuccess(await services.getProject(ownerId));
    }
    if (name === "list_shots") {
      const args = validateInput(listArgs, input);
      if (args.chapterId && args.episodeId && args.chapterId !== args.episodeId) throw new ProjectError(400, "CHAPTER_CONFLICT", "chapterId et episodeId doivent désigner le même chapitre.");
      const chapterId = args.chapterId ?? args.episodeId;
      const value = await services.getProject(ownerId);
      if (chapterId && !value.project.chapters.some((chapter) => chapter.id === chapterId)) throw new ProjectError(404, "CHAPTER_NOT_FOUND", "Ce chapitre n’existe pas.");
      const shots = value.project.shots.filter((shot) => !chapterId || shot.chapterId === chapterId).map((shot) => ({ id: shot.id, chapterId: shot.chapterId, sceneId: shot.sceneId, setId: shot.setId, startFrame: shot.startFrame, endFrame: shot.endFrame, durationFrames: shot.durationFrames, cameraId: shot.camera.id, action: shot.action, status: shot.status, takeCount: shot.takes?.length ?? 0 }));
      return toolSuccess({ revision: value.revision, updatedAt: value.updatedAt, fps: value.project.fps, totalFrames: value.project.totalFrames, shots });
    }
    if (name === "get_shot_package") {
      const args = validateInput(shotArgs, input);
      const value = await services.getProject(ownerId);
      const shot = value.project.shots.find((item) => item.id === args.shotId);
      if (!shot) throw new ProjectError(404, "SHOT_NOT_FOUND", "Ce plan n’existe pas.");
      return toolSuccess({ revision: value.revision, package: getShotPackage(value.project, shot) });
    }
    if (name === "update_shot") return toolSuccess(await services.updateShot(ownerId, input));
    if (name === "record_take") return toolSuccess(await services.recordTake(ownerId, input));
    throw new ProjectError(400, "UNKNOWN_TOOL", "Outil inconnu.");
  } catch (error) {
    const publicResult = publicError(error);
    return { content: [{ type: "text", text: JSON.stringify(publicResult.body) }], structuredContent: publicResult.body, isError: true };
  }
}

/** Stateless JSON-RPC. Identity is supplied only by the authenticated route. */
export async function dispatchMcp(payload: unknown, ownerId: string, services: StudioMcpServices): Promise<RpcReply | null> {
  if (payload === null || typeof payload !== "object" || Array.isArray(payload)) return rpcError(null, -32600, "Invalid Request");
  const request = payload as Record<string, unknown>;
  const hasId = Object.prototype.hasOwnProperty.call(request, "id");
  const validId = request.id === null || typeof request.id === "string" || (typeof request.id === "number" && Number.isFinite(request.id));
  if (request.jsonrpc !== "2.0" || typeof request.method !== "string" || (hasId && !validId)) return rpcError(null, -32600, "Invalid Request");
  const id = hasId ? request.id as RpcId : null;
  if (request.params !== undefined && (request.params === null || typeof request.params !== "object" || Array.isArray(request.params))) return rpcError(id, -32602, "Invalid params");
  const params = (request.params ?? {}) as Record<string, unknown>;
  if (!ownerId) return rpcError(id, -32001, "Authentication required");
  if (!hasId) {
    // Notifications must not invoke write tools without a recoverable response.
    // The only expected notifications here are initialized/cancelled.
    return null;
  }
  if (request.method === "server/discover") return { jsonrpc: "2.0", id, result: { supportedVersions: ["2026-07-28"], capabilities: { tools: {} }, serverInfo: { name: "angle-mort-studio", version: "1.0.0" } } };
  if (request.method === "initialize") {
    const compatibilityVersions = ["2026-07-28", "2025-06-18", "2025-03-26", "2024-11-05"];
    const protocolVersion = typeof params.protocolVersion === "string" && compatibilityVersions.includes(params.protocolVersion) ? params.protocolVersion : "2026-07-28";
    return { jsonrpc: "2.0", id, result: { protocolVersion, capabilities: { tools: {} }, serverInfo: { name: "angle-mort-studio", version: "1.0.0" }, instructions: "Studio privé de préproduction ANGLE MORT. Les outils lisent et modifient les préparations de plans de l’utilisateur connecté. Les prises reçues ne sont pas des validations artistiques. Aucun outil ne lance de génération Higgsfield." } };
  }
  if (request.method === "ping") return { jsonrpc: "2.0", id, result: {} };
  if (request.method === "tools/list") return { jsonrpc: "2.0", id, result: { tools: MCP_TOOLS } };
  if (request.method === "tools/call") {
    if (typeof params.name !== "string" || !MCP_TOOLS.some((tool) => tool.name === params.name)) return rpcError(id, -32602, "Unknown tool");
    const input = params.arguments ?? {};
    if (typeof input !== "object" || input === null || Array.isArray(input)) return rpcError(id, -32602, "Invalid tool arguments");
    return { jsonrpc: "2.0", id, result: await callTool(services, ownerId, params.name, input) };
  }
  return rpcError(id, -32601, "Method not found");
}
