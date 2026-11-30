import { and, eq } from "drizzle-orm";
import initialProject from "../data/project.json";
import { getDb } from "../db";
import { studioProjects } from "../db/schema";
import { ProjectError } from "./project-error";
import { appendTake, applyShotPatch, parseProject, recordTakeSchema, updateShotSchema, validateInput, validateProjectReplacement, type ProjectEnvelope, type StudioProject, type StudioTake } from "./project-schema";

let parsedSeed: StudioProject | undefined;
function getSeed() { return parsedSeed ??= parseProject(initialProject); }

function envelope(row: typeof studioProjects.$inferSelect): ProjectEnvelope {
  return { project: parseProject(JSON.parse(row.projectJson)), revision: row.revision, updatedAt: row.updatedAt };
}

export async function getProject(ownerId: string): Promise<ProjectEnvelope> {
  const db = getDb();
  const [existing] = await db.select().from(studioProjects).where(eq(studioProjects.ownerId, ownerId)).limit(1);
  if (existing) return envelope(existing);
  const now = new Date().toISOString();
  // Concurrent first reads converge on the same owner row without overwriting it.
  await db.insert(studioProjects).values({ ownerId, projectJson: JSON.stringify(getSeed()), revision: 0, createdAt: now, updatedAt: now }).onConflictDoNothing();
  const [created] = await db.select().from(studioProjects).where(eq(studioProjects.ownerId, ownerId)).limit(1);
  if (!created) throw new ProjectError(503, "STORAGE_UNAVAILABLE", "Le projet n’a pas pu être initialisé.");
  return envelope(created);
}

async function commitProject(ownerId: string, project: StudioProject, expectedRevision: number): Promise<ProjectEnvelope> {
  const db = getDb();
  const projectJson = JSON.stringify(project);
  if (new TextEncoder().encode(projectJson).byteLength > 1_900_000) throw new ProjectError(413, "PROJECT_TOO_LARGE", "Le projet atteint sa taille maximale. Conservez les médias dans les fichiers de production.");
  const now = new Date().toISOString();
  // Atomic compare-and-swap: two tabs cannot silently overwrite each other.
  const [saved] = await db.update(studioProjects)
    .set({ projectJson, revision: expectedRevision + 1, updatedAt: now })
    .where(and(eq(studioProjects.ownerId, ownerId), eq(studioProjects.revision, expectedRevision)))
    .returning();
  if (!saved) {
    const [current] = await db.select({ revision: studioProjects.revision }).from(studioProjects).where(eq(studioProjects.ownerId, ownerId)).limit(1);
    throw new ProjectError(409, "REVISION_CONFLICT", "Le projet a été modifié ailleurs. Rechargez la version enregistrée avant de fusionner vos changements.", { expectedRevision, currentRevision: current?.revision ?? null });
  }
  return envelope(saved);
}

function assertRevision(current: ProjectEnvelope, expectedRevision: number) {
  if (current.revision !== expectedRevision) throw new ProjectError(409, "REVISION_CONFLICT", "Le projet a été modifié ailleurs. Rechargez la version enregistrée avant de fusionner vos changements.", { expectedRevision, currentRevision: current.revision });
}

export async function replaceProject(ownerId: string, candidate: unknown, expectedRevision: number): Promise<ProjectEnvelope> {
  const current = await getProject(ownerId);
  assertRevision(current, expectedRevision);
  const project = validateProjectReplacement(current.project, candidate);
  return commitProject(ownerId, project, expectedRevision);
}

export async function updateShot(ownerId: string, input: unknown): Promise<ProjectEnvelope> {
  const args = validateInput(updateShotSchema, input);
  const current = await getProject(ownerId);
  assertRevision(current, args.expectedRevision);
  const project = applyShotPatch(current.project, args.shotId, args.patch);
  return commitProject(ownerId, project, args.expectedRevision);
}

export async function recordTake(ownerId: string, input: unknown): Promise<ProjectEnvelope & { take: StudioTake }> {
  const args = validateInput(recordTakeSchema, input);
  const current = await getProject(ownerId);
  assertRevision(current, args.expectedRevision);
  const shot = current.project.shots.find((item) => item.id === args.shotId);
  if (!shot) throw new ProjectError(404, "SHOT_NOT_FOUND", "Ce plan n’existe pas.");
  // A received or rejected take is a reference only; shot status and all
  // artistic approval data are preserved exactly.
  const take: StudioTake = { id: `take_${crypto.randomUUID()}`, url: args.url, status: args.status, ...(args.note === undefined ? {} : { note: args.note }), createdAt: new Date().toISOString() };
  const project = appendTake(current.project, args.shotId, take);
  const saved = await commitProject(ownerId, project, args.expectedRevision);
  return { ...saved, take };
}
