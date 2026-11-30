import assert from "node:assert/strict";
import { test } from "node:test";
import seed from "../data/project.json";
import { ProjectError } from "./project-error";
import { appendTake, applyShotPatch, assertSafeJson, parseProject, recordTakeSchema, validateInput, validateProjectReplacement, type ProjectEnvelope } from "./project-schema";
import { requireRequestUser, readJsonBody } from "./request-helpers";
import { dispatchMcp, type StudioMcpServices } from "./mcp-protocol";
import { getShotPackage } from "./shot-package";
import { applyCameraEdit, type CameraPoint } from "./camera-edit";

const project = parseProject(seed);
const existing = project.shots.find((shot) => shot.status === "existing_edit")!;
const draft = project.shots.find((shot) => shot.status === "draft_preproduction")!;
const isProjectError = (code: string) => (error: unknown) => error instanceof ProjectError && error.code === code;

test("season seed is valid, exactly 600 seconds, and canon metadata survives parsing", () => {
  assert.equal(project.totalFrames / project.fps, 600);
  assert.equal(project.shots.length, 60);
  assert.deepEqual(project.sources, seed.sources);
  assert.equal(project.shots.reduce((total, shot) => total + shot.durationFrames, 0), 14400);
  let end = 0;
  for (const shot of project.shots) { assert.equal(shot.startFrame, end); end = shot.endFrame; }
  assert.equal(end, project.totalFrames);
});

test("bounded camera edits preserve existing film metadata and timecodes", () => {
  const next = applyShotPatch(project, existing.id, { camera: { focalMm: 70 }, userNotes: "Préparer une reprise." });
  assert.equal(next.shots[0].camera.focalMm, 70);
  assert.equal(next.shots[0].status, "existing_edit");
  assert.equal(next.shots[0].mediaRef, existing.mediaRef);
  assert.equal(next.shots[0].endFrame, existing.endFrame);
  assert.throws(() => applyShotPatch(project, existing.id, { status: "approved" }), isProjectError("VALIDATION_FAILED"));
  assert.throws(() => applyShotPatch(project, existing.id, { camera: { focalMm: 0 } }), isProjectError("VALIDATION_FAILED"));
  assert.throws(() => applyShotPatch(project, existing.id, { camera: { position: existing.camera.target } }), isProjectError("VALIDATION_FAILED"));
});

test("editing either real dolly moves its animated keys and preserves the path", () => {
  for (const id of ["P02_S14", "P03_S01"]) {
    const shot = project.shots.find((item) => item.id === id)!;
    const before = structuredClone(shot.camera);
    const originalKeys = before.keyframes as { frame: number; position: CameraPoint; target: CameraPoint }[];
    const position = before.position.map((coordinate, index) => coordinate + [2, 1, -3][index]) as CameraPoint;
    const target = before.target.map((coordinate, index) => coordinate + [-1, 0.5, 4][index]) as CameraPoint;
    const next = applyShotPatch(project, id, { camera: { position, target, focalMm: 50 } }).shots.find((item) => item.id === id)!;
    const movedKeys = next.camera.keyframes as typeof originalKeys;
    for (let index = 0; index < originalKeys.length; index++) {
      assert.deepEqual(movedKeys[index].position, originalKeys[index].position.map((coordinate, axis) => coordinate + [2, 1, -3][axis]));
      assert.deepEqual(movedKeys[index].target, originalKeys[index].target.map((coordinate, axis) => coordinate + [-1, 0.5, 4][axis]));
      assert.equal(movedKeys[index].frame, originalKeys[index].frame);
    }
    assert.deepEqual(movedKeys[1].position.map((coordinate, axis) => coordinate - movedKeys[0].position[axis]), originalKeys[1].position.map((coordinate, axis) => coordinate - originalKeys[0].position[axis]));
    assert.equal(next.camera.focalMm, 50);
    assert.equal(next.camera.movement, before.movement);
    assert.equal(next.durationFrames, shot.durationFrames);
    assert.deepEqual(shot.camera, before);
  }
});

test("camera lens edits shift animated focal lengths without changing frames or extras", () => {
  const current = {
    position: [0, 2, 10] as CameraPoint, target: [0, 1, 0] as CameraPoint, focalMm: 35,
    movement: "dolly", keyframes: [
      { frame: 0, position: [0, 2, 0], target: [0, 1, -5], focalMm: 35, easing: "linear" },
      { frame: 100, position: [0, 2, 11], target: [0, 1, 5], focalMm: 50, easing: "linear" },
    ],
  };
  const next = applyCameraEdit(current, { focalMm: 50 });
  assert.deepEqual(next.keyframes.map((key) => key.focalMm), [50, 65]);
  assert.deepEqual(next.keyframes.map((key) => key.frame), [0, 100]);
  assert.deepEqual(next.keyframes.map((key) => key.easing), ["linear", "linear"]);
  assert.deepEqual(current.keyframes.map((key) => key.focalMm), [35, 50]);
});

test("existing action and canonical dialogue are protected while proposed action can change", () => {
  assert.throws(() => applyShotPatch(project, existing.id, { action: "Une autre scène" }), isProjectError("EXISTING_EDIT_LOCKED"));
  const next = applyShotPatch(project, draft.id, { action: "Préparer le geste de Carla." });
  assert.equal(next.shots.find((shot) => shot.id === draft.id)!.action, "Préparer le geste de Carla.");
  const tampered = structuredClone(project);
  tampered.shots[0].dialogue = [{ speaker: "marvin", text: "Autre réplique", startFrame: 0, endFrame: 12, status: "proposed", audioUrl: null }];
  assert.throws(() => validateProjectReplacement(project, tampered), isProjectError("SHOT_STRUCTURE_LOCKED"));
});

test("full-project save tolerates key order but rejects timing/canon and take rewrites", () => {
  // A recursive key-sort changes order without dropping nested keys.
  const reverseKeys = (value: unknown): unknown => Array.isArray(value) ? value.map(reverseKeys) : value && typeof value === "object" ? Object.fromEntries(Object.entries(value).reverse().map(([key, item]) => [key, reverseKeys(item)])) : value;
  const next = validateProjectReplacement(project, reverseKeys(project));
  assert.equal(next.shots.length, project.shots.length);
  const changed = structuredClone(project);
  changed.shots[0].endFrame += 1;
  changed.shots[0].durationFrames += 1;
  assert.throws(() => validateProjectReplacement(project, changed), isProjectError("SHOT_STRUCTURE_LOCKED"));
  const forged = structuredClone(project);
  forged.shots[0].takes = [{ id: "take_fake", url: "https://example.com/take.mp4", status: "received", createdAt: "2026-11-30T12:00:00.000Z" }];
  assert.throws(() => validateProjectReplacement(project, forged), isProjectError("SHOT_STRUCTURE_LOCKED"));
});

test("received takes never change artistic or film status and accept HTTPS only", () => {
  const candidate = { id: "take_test", url: "https://example.com/take.mp4", status: "received", createdAt: "2026-11-30T12:00:00.000Z" };
  const next = appendTake(project, existing.id, candidate);
  assert.equal(next.shots[0].takes?.length, 1);
  assert.equal(next.shots[0].status, existing.status);
  assert.equal(next.shots[0].renderStatus, existing.renderStatus);
  for (const status of ["approved", "finished", "selected"]) assert.throws(() => validateInput(recordTakeSchema, { shotId: existing.id, expectedRevision: 0, url: candidate.url, status }), isProjectError("VALIDATION_FAILED"));
  for (const url of ["javascript:alert(1)", "http://example.com/video.mp4", "https://secret:token@example.com/a.mp4"]) assert.throws(() => validateInput(recordTakeSchema, { shotId: existing.id, expectedRevision: 0, url }), isProjectError("VALIDATION_FAILED"));
});

test("only Sites visitor identity is accepted; service token is not identity", () => {
  assert.throws(() => requireRequestUser(new Request("https://studio.example/api/project")), isProjectError("AUTH_REQUIRED"));
  assert.throws(() => requireRequestUser(new Request("https://studio.example/api/project", { headers: { "OAI-Sites-Authorization": "Bearer example" } })), isProjectError("AUTH_REQUIRED"));
  assert.equal(requireRequestUser(new Request("https://studio.example/api/project", { headers: { "oai-authenticated-user-id": "site-user-a" } })), "site-user-a");
});

test("invalid JSON and prototype keys are rejected before mutation", async () => {
  await assert.rejects(() => readJsonBody(new Request("https://studio.example/api/project", { method: "PUT", headers: { "Content-Type": "application/json" }, body: "{" })), isProjectError("INVALID_JSON"));
  await assert.rejects(() => readJsonBody(new Request("https://studio.example/api/takes", { method: "POST", body: "{}" })), isProjectError("JSON_CONTENT_TYPE_REQUIRED"));
  assert.throws(() => assertSafeJson(JSON.parse('{"__proto__":{"ownerId":"another-user"}}')), isProjectError("UNSAFE_KEY"));
});

test("shot package contains canon, camera, sources and honest disconnected handoff", () => {
  const marvinShot = project.shots.find((shot) => shot.actors.some((actor) => actor.id === "marvin"))!;
  const packet = getShotPackage(project, marvinShot);
  assert.equal(packet.handoff.connected, false);
  assert.equal(packet.timing.editDurationSeconds, marvinShot.durationFrames / 24);
  assert.ok(packet.prompt.includes("grillz"));
  assert.ok(JSON.stringify(packet.references).includes("MARVIN_MASTER_APPROUVE.png"));
  assert.equal(JSON.parse(packet.files.cameraJson).camera.focalMm, marvinShot.camera.focalMm);
  const authored = getShotPackage(project, { ...marvinShot, prompt: "Un seul prompt édité." });
  assert.equal(authored.prompt, "Un seul prompt édité.");
  assert.equal(authored.promptSource, "custom");
  assert.ok(authored.files.promptMarkdown.includes("Contraintes du projet"));
  const dylanShot = project.shots.find((shot) => shot.actors.some((actor) => actor.id === "dylan") && !shot.actors.some((actor) => actor.id === "marvin"))!;
  const dylanPacket = getShotPackage(project, dylanShot);
  assert.equal(dylanPacket.prompt.includes("Pour Marvin"), false);
  assert.ok(JSON.stringify(dylanPacket.references).includes("EXISTING_FRAME_V52"));
  assert.ok(JSON.stringify(dylanPacket.references).includes("DYLAN_UTILITAIRE_V52_720.jpg"));
});

test("JSON-RPC discovery, compatibility, tool errors and notification semantics", async () => {
  const owners: string[] = [];
  let mutations = 0;
  const envelope: ProjectEnvelope = { project, revision: 3, updatedAt: "2026-11-30T12:00:00.000Z" };
  const services: StudioMcpServices = {
    getProject: async (owner) => { owners.push(owner); return envelope; },
    updateShot: async () => { mutations++; throw new ProjectError(409, "REVISION_CONFLICT", "Conflit"); },
    recordTake: async () => { mutations++; return { ...envelope, take: {} }; },
  };
  const request = (method: string, params?: unknown) => ({ jsonrpc: "2.0", id: 1, method, ...(params ? { params } : {}) });
  const discovery = await dispatchMcp(request("server/discover"), "user-a", services);
  assert.deepEqual((discovery!.result as { supportedVersions: string[] }).supportedVersions, ["2026-07-28"]);
  const initialized = await dispatchMcp(request("initialize", { protocolVersion: "2025-03-26" }), "user-a", services);
  assert.equal((initialized!.result as { protocolVersion: string }).protocolVersion, "2025-03-26");
  const listed = await dispatchMcp(request("tools/list"), "user-a", services);
  assert.equal((listed!.result as { tools: unknown[] }).tools.length, 5);
  const call = await dispatchMcp(request("tools/call", { name: "list_shots", arguments: { chapterId: "P02" } }), "user-a", services);
  assert.equal((call!.result as { isError: boolean }).isError, false);
  assert.deepEqual(owners, ["user-a"]);
  const failure = await dispatchMcp(request("tools/call", { name: "update_shot", arguments: {} }), "user-a", services);
  assert.equal((failure!.result as { isError: boolean }).isError, true);
  const notification = await dispatchMcp({ jsonrpc: "2.0", method: "tools/call", params: { name: "record_take", arguments: {} } }, "user-a", services);
  assert.equal(notification, null);
  assert.equal(mutations, 1);
  assert.equal((await dispatchMcp(request("tools/call", { name: "unknown" }), "user-a", services))!.error?.code, -32602);
  assert.equal((await dispatchMcp([], "user-a", services))!.error?.code, -32600);
  assert.equal((await dispatchMcp(request("get_project"), "", services))!.error?.code, -32001);
});
