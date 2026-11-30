import { z } from "zod";
import { ProjectError } from "./project-error";
import { applyCameraEdit } from "./camera-edit";

const identifier = z.string().min(1).max(100).regex(/^[A-Za-z0-9_.:-]+$/);
const finite = z.number().finite();
const frame = z.number().int().min(0).max(14_400);
const point = z.tuple([finite.min(-1000).max(1000), finite.min(-1000).max(1000), finite.min(-1000).max(1000)]);
const motion = z.enum(["idle", "walk", "talk", "listen"]);

export const cameraSchema = z.object({
  id: identifier,
  position: point,
  target: point,
  focalMm: finite.min(8).max(300),
  sensorHeightMm: finite.min(1).max(100),
}).passthrough();

export const actorSchema = z.object({
  id: identifier,
  position: point,
  yaw: finite.min(-100 * Math.PI).max(100 * Math.PI),
  motion,
  gaze: z.object({ targetActorId: identifier.optional(), targetPoint: point.optional() }).passthrough().optional(),
  keyframes: z.array(z.object({ frame, position: point, yaw: finite, motion }).passthrough()).max(1000).optional(),
}).passthrough();

export const takeSchema = z.object({
  id: identifier,
  url: z.string().max(4096).url().refine(isSafeTakeUrl, "Une URL HTTPS sans identifiants est requise."),
  status: z.enum(["received", "rejected"]),
  note: z.string().max(2000).optional(),
  createdAt: z.string().datetime(),
}).strict();

export const shotSchema = z.object({
  id: identifier,
  chapterId: identifier,
  sceneId: identifier,
  setId: identifier,
  startFrame: frame,
  endFrame: frame,
  durationFrames: z.number().int().min(1).max(14_400),
  camera: cameraSchema,
  actors: z.array(actorSchema).max(40),
  action: z.string().max(12_000),
  dialogue: z.array(z.object({
    speaker: z.string().min(1).max(100),
    text: z.string().max(12_000),
    startFrame: frame,
    endFrame: frame,
    status: z.string().max(100),
    audioUrl: z.string().max(4096).nullable(),
  }).passthrough()).max(100),
  status: z.enum(["draft_preproduction", "existing_edit"]),
  sourceRefs: z.array(z.unknown()).max(200),
  prompt: z.string().max(12_000).optional(),
  userNotes: z.string().max(5000).optional(),
  takes: z.array(takeSchema).max(100).optional(),
}).passthrough();

export const projectSchema = z.object({
  schemaVersion: z.literal("1.0"),
  id: identifier.optional(),
  fps: z.literal(24),
  totalFrames: z.literal(14_400),
  coordinateSystem: z.object({ up: z.literal("Y"), units: z.literal("meters"), actorForward: z.literal("+Z") }).passthrough(),
  chapters: z.array(z.object({
    id: identifier,
    title: z.string().max(500),
    startFrame: frame,
    endFrame: frame,
    status: z.string().max(100),
  }).passthrough()).min(1).max(100),
  shots: z.array(shotSchema).min(1).max(600),
}).passthrough().superRefine((project, ctx) => {
  const chapterIds = new Set<string>();
  for (const [index, chapter] of project.chapters.entries()) {
    if (chapterIds.has(chapter.id)) ctx.addIssue({ code: "custom", path: ["chapters", index, "id"], message: "Identifiant de chapitre dupliqué." });
    chapterIds.add(chapter.id);
    if (chapter.endFrame <= chapter.startFrame) ctx.addIssue({ code: "custom", path: ["chapters", index], message: "Intervalle de chapitre invalide." });
  }
  const shotIds = new Set<string>();
  for (const [index, shot] of project.shots.entries()) {
    const issue = (field: string, message: string) => ctx.addIssue({ code: "custom", path: ["shots", index, field], message });
    if (shotIds.has(shot.id)) issue("id", "Identifiant de plan dupliqué.");
    shotIds.add(shot.id);
    if (!chapterIds.has(shot.chapterId)) issue("chapterId", "Chapitre inconnu.");
    if (shot.endFrame - shot.startFrame !== shot.durationFrames) issue("durationFrames", "La durée doit correspondre à la fin moins le début.");
    const chapter = project.chapters.find((item) => item.id === shot.chapterId);
    if (chapter && (shot.startFrame < chapter.startFrame || shot.endFrame > chapter.endFrame)) issue("chapterId", "Le plan doit rester dans son chapitre.");
    const actorIds = new Set<string>();
    for (const actor of shot.actors) {
      if (actorIds.has(actor.id)) issue("actors", "Identifiant de personnage dupliqué.");
      actorIds.add(actor.id);
      if (actor.keyframes?.some((key) => key.frame > shot.durationFrames)) issue("actors", "Une image clé dépasse la durée du plan.");
    }
    for (const line of shot.dialogue) {
      if (line.startFrame > line.endFrame || line.endFrame > shot.durationFrames) issue("dialogue", "Le dialogue doit rester dans le temps local du plan.");
    }
    const [px, py, pz] = shot.camera.position;
    const [tx, ty, tz] = shot.camera.target;
    if (Math.hypot(px - tx, py - ty, pz - tz) < 0.001) issue("camera", "La caméra et sa cible doivent être distinctes.");
  }
});

export type StudioProject = z.infer<typeof projectSchema>;
export type StudioShot = z.infer<typeof shotSchema>;
export type StudioTake = z.infer<typeof takeSchema>;
export type ProjectEnvelope = { project: StudioProject; revision: number; updatedAt: string };

export const expectedRevisionSchema = z.number().int().min(0).max(Number.MAX_SAFE_INTEGER);
export const shotPatchSchema = z.object({
  prompt: z.string().max(12_000).optional(),
  userNotes: z.string().max(5000).optional(),
  camera: cameraSchema.partial().strict().optional(),
  actors: z.array(actorSchema).max(40).optional(),
  action: z.string().max(12_000).optional(),
}).strict().refine((value) => Object.keys(value).length > 0, "Le patch est vide.");

export const updateShotSchema = z.object({ shotId: identifier, expectedRevision: expectedRevisionSchema, patch: shotPatchSchema }).strict();
export const putProjectSchema = z.object({ project: z.unknown(), expectedRevision: expectedRevisionSchema }).strict();
export const recordTakeSchema = z.object({
  shotId: identifier,
  expectedRevision: expectedRevisionSchema,
  url: z.string().max(4096).url().refine(isSafeTakeUrl, "Une URL HTTPS sans identifiants est requise."),
  status: z.enum(["received", "rejected"]).default("received"),
  note: z.string().max(2000).optional(),
}).strict();

export function isSafeTakeUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return url.protocol === "https:" && !url.username && !url.password;
  } catch { return false; }
}

export function validateInput<T>(schema: z.ZodType<T, z.ZodTypeDef, unknown>, value: unknown): T {
  assertSafeJson(value);
  const result = schema.safeParse(value);
  if (!result.success) {
    throw new ProjectError(400, "VALIDATION_FAILED", "Les données du projet ne sont pas valides.", result.error.issues.slice(0, 20).map((issue) => ({ path: issue.path.join("."), message: issue.message })));
  }
  return result.data;
}

export function parseProject(value: unknown): StudioProject {
  return validateInput(projectSchema, value);
}

// Metadata from the existing bible remains intact, but is still bounded JSON.
export function assertSafeJson(value: unknown): void {
  let nodes = 0;
  function visit(item: unknown, depth: number) {
    nodes += 1;
    if (nodes > 100_000 || depth > 30) throw new ProjectError(400, "JSON_TOO_COMPLEX", "Le document JSON est trop complexe.");
    if (typeof item === "number" && !Number.isFinite(item)) throw new ProjectError(400, "INVALID_NUMBER", "Les nombres doivent être finis.");
    if (typeof item === "string" && item.length > 100_000) throw new ProjectError(400, "TEXT_TOO_LONG", "Un texte dépasse la taille maximale.");
    if (item !== null && typeof item === "object") {
      if (Array.isArray(item)) item.forEach((entry) => visit(entry, depth + 1));
      else {
        for (const [key, entry] of Object.entries(item)) {
          if (["__proto__", "prototype", "constructor"].includes(key)) throw new ProjectError(400, "UNSAFE_KEY", "Une clé JSON n’est pas autorisée.");
          visit(entry, depth + 1);
        }
      }
    }
  }
  visit(value, 0);
}

const editableShotKeys = new Set(["prompt", "userNotes", "camera", "actors", "action"]);
const withoutEditable = (shot: StudioShot) => Object.fromEntries(Object.entries(shot).filter(([key]) => !editableShotKeys.has(key)));

export function stableStringify(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(stableStringify).join(",")}]`;
  if (value !== null && typeof value === "object") return `{${Object.keys(value).sort().map((key) => `${JSON.stringify(key)}:${stableStringify((value as Record<string, unknown>)[key])}`).join(",")}}`;
  return JSON.stringify(value) ?? "null";
}

export function applyShotPatch(project: StudioProject, shotId: string, rawPatch: unknown): StudioProject {
  const patch = validateInput(shotPatchSchema, rawPatch);
  const shot = project.shots.find((item) => item.id === shotId);
  if (!shot) throw new ProjectError(404, "SHOT_NOT_FOUND", "Ce plan n’existe pas.");
  if (shot.status === "existing_edit" && patch.action !== undefined && patch.action !== shot.action) {
    throw new ProjectError(400, "EXISTING_EDIT_LOCKED", "L’action du montage existant est conservée. Utilisez les notes ou le prompt pour préparer une reprise.");
  }
  return parseProject({ ...project, shots: project.shots.map((item) => item.id !== shotId ? item : { ...item, ...patch, camera: patch.camera ? applyCameraEdit(item.camera, patch.camera) : item.camera }) });
}

export function appendTake(project: StudioProject, shotId: string, candidate: unknown): StudioProject {
  const take = validateInput(takeSchema, candidate);
  if (!project.shots.some((shot) => shot.id === shotId)) throw new ProjectError(404, "SHOT_NOT_FOUND", "Ce plan n’existe pas.");
  return parseProject({ ...project, shots: project.shots.map((shot) => shot.id !== shotId ? shot : { ...shot, takes: [...(shot.takes ?? []), take] }) });
}

export function validateProjectReplacement(current: StudioProject, incoming: unknown): StudioProject {
  const next = parseProject(incoming);
  const { shots: oldShots, ...oldMetadata } = current;
  const { shots: newShots, ...newMetadata } = next;
  if (stableStringify(oldMetadata) !== stableStringify(newMetadata) || oldShots.length !== newShots.length) {
    throw new ProjectError(400, "PROJECT_STRUCTURE_LOCKED", "La structure et le découpage de la saison sont conservés. Modifiez les caméras, placements, prompts ou notes des plans.");
  }
  for (let index = 0; index < oldShots.length; index++) {
    const oldShot = oldShots[index], nextShot = newShots[index];
    if (stableStringify(withoutEditable(oldShot)) !== stableStringify(withoutEditable(nextShot))) {
      throw new ProjectError(400, "SHOT_STRUCTURE_LOCKED", "Les identifiants, dialogues, timecodes, sources, statuts et prises sont conservés.", { shotId: oldShot.id });
    }
    if (oldShot.status === "existing_edit" && oldShot.action !== nextShot.action) {
      throw new ProjectError(400, "EXISTING_EDIT_LOCKED", "L’action du montage existant est conservée. Utilisez les notes ou le prompt pour préparer une reprise.", { shotId: oldShot.id });
    }
  }
  return next;
}
