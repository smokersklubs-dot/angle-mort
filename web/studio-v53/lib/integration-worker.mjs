/**
 * Isolated integration test of the compiled Worker and a temporary local D1.
 * No preview server, external service, production identity or persisted DB is used.
 * Run after build: node lib/integration-worker.mjs
 */
import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { resolve, join } from "node:path";
import { Miniflare } from "miniflare";

async function listModules(directory) {
  const files = [];
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) files.push(...await listModules(path));
    else if (/\.m?js$/.test(entry.name)) files.push(path);
  }
  return files;
}
const entrypoint = resolve("dist/server/index.js");
// Vinext uses dynamic route imports: enumerate the emitted Worker modules rather
// than asking Miniflare to infer their dependency graph.
const modulePaths = [entrypoint, ...(await listModules(resolve("dist/server"))).filter((path) => path !== entrypoint)];
const mf = new Miniflare({
  modules: modulePaths.map((path) => ({ type: "ESModule", path })),
  compatibilityDate: "2026-05-15",
  compatibilityFlags: ["nodejs_compat"],
  d1Databases: { DB: "angle-mort-qa-fixture" },
  d1Persist: false,
  cf: false,
});

const passed = [];
const userA = "qa-fixture-user-a";
const userB = "qa-fixture-user-b";

async function request(path, { user = userA, method = "GET", body } = {}) {
  const headers = {};
  if (user) headers["oai-authenticated-user-id"] = user;
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const response = await mf.dispatchFetch(`https://qa-fixture.invalid${path}`, { method, headers, ...(body === undefined ? {} : { body: JSON.stringify(body) }) });
  const text = await response.text();
  let data;
  try { data = JSON.parse(text); } catch { data = text.slice(0, 1000); }
  return { status: response.status, data };
}

const rpc = (method, params = {}, id = 1) => request("/mcp", { method: "POST", body: { jsonrpc: "2.0", id, method, params } });

try {
  const db = await mf.getD1Database("DB");
  const migrations = (await readdir("drizzle")).filter((name) => name.endsWith(".sql")).sort();
  assert.ok(migrations.length, "Generate the D1 migration before running the integration test.");
  for (const migration of migrations) {
    const sql = await readFile(resolve("drizzle", migration), "utf8");
    for (const statement of sql.split("--> statement-breakpoint").map((value) => value.trim()).filter(Boolean)) await db.prepare(statement).run();
  }

  assert.equal((await request("/api/project", { user: null })).status, 401);
  assert.equal((await request("/mcp", { user: null, method: "POST", body: { jsonrpc: "2.0", id: 1, method: "tools/list" } })).status, 401);
  passed.push("anonymous REST/MCP rejected");

  const first = await request("/api/project");
  assert.equal(first.status, 200, JSON.stringify(first.data));
  assert.equal(first.data.project.shots.length, 60);
  assert.equal(first.data.project.totalFrames, 14400);
  assert.equal(first.data.revision, 0);
  const original = structuredClone(first.data.project);
  const shotId = original.shots[0].id;
  passed.push("compiled Worker seeds a valid 600-second project in D1");

  const edited = structuredClone(original);
  edited.shots[0].userNotes = "QA fixture — persistence and isolation";
  const saved = await request("/api/project", { method: "PUT", body: { project: edited, expectedRevision: 0 } });
  assert.equal(saved.status, 200, JSON.stringify(saved.data));
  assert.equal(saved.data.revision, 1);
  const reloaded = await request("/api/project");
  assert.equal(reloaded.data.project.shots[0].userNotes, edited.shots[0].userNotes);
  const separate = await request("/api/project", { user: userB });
  assert.equal(separate.data.revision, 0);
  assert.equal(separate.data.project.shots[0].userNotes, original.shots[0].userNotes);
  passed.push("D1 persistence and per-user isolation");

  const stale = await request("/api/project", { method: "PUT", body: { project: original, expectedRevision: 0 } });
  assert.equal(stale.status, 409);
  assert.equal(stale.data.error.code, "REVISION_CONFLICT");
  const invalid = structuredClone(saved.data.project);
  invalid.shots[0].status = "draft_preproduction";
  const invalidSave = await request("/api/project", { method: "PUT", body: { project: invalid, expectedRevision: 1 } });
  assert.equal(invalidSave.status, 400);
  assert.equal(invalidSave.data.error.code, "SHOT_STRUCTURE_LOCKED");
  passed.push("stale saves and canon status rewrites rejected");

  const take = await request("/api/takes", { method: "POST", body: { shotId, expectedRevision: 1, url: "https://example.com/qa-fixture.mp4", status: "received", note: "QA fixture, no media uploaded" } });
  assert.equal(take.status, 201, JSON.stringify(take.data));
  assert.equal(take.data.revision, 2);
  assert.equal(take.data.project.shots[0].status, original.shots[0].status);
  assert.equal(take.data.project.shots[0].takes[0].status, "received");
  assert.equal(take.data.project.shots[0].takes[0].id, take.data.take.id);
  passed.push("take stored on its shot without artistic approval");

  const discover = await rpc("server/discover");
  assert.equal(discover.status, 200);
  assert.deepEqual(discover.data.result.supportedVersions, ["2026-07-28"]);
  assert.equal((await rpc("tools/list")).data.result.tools.length, 5);
  assert.equal((await rpc("initialize", { protocolVersion: "2025-03-26" })).data.result.protocolVersion, "2025-03-26");
  const packageReply = await rpc("tools/call", { name: "get_shot_package", arguments: { shotId } });
  assert.equal(packageReply.data.result.isError, false);
  assert.equal(packageReply.data.result.structuredContent.package.shotId, shotId);
  passed.push("real route discovery, initialize and shot package");

  const update = await rpc("tools/call", { name: "update_shot", arguments: { shotId, expectedRevision: 2, patch: { userNotes: "QA fixture updated through MCP" } } });
  assert.equal(update.data.result.isError, false, JSON.stringify(update.data));
  assert.equal(update.data.result.structuredContent.revision, 3);
  assert.equal((await request("/api/project")).data.project.shots[0].userNotes, "QA fixture updated through MCP");
  const refusedApproval = await rpc("tools/call", { name: "record_take", arguments: { shotId, expectedRevision: 3, url: "https://example.com/not-approved.mp4", status: "approved" } });
  assert.equal(refusedApproval.data.result.isError, true);
  assert.equal(refusedApproval.data.result.structuredContent.error.code, "VALIDATION_FAILED");
  passed.push("MCP and REST share storage; fake approval rejected");

  const a = structuredClone((await request("/api/project")).data.project);
  const b = structuredClone(a);
  a.shots[0].userNotes = "QA fixture concurrent A";
  b.shots[0].userNotes = "QA fixture concurrent B";
  const concurrent = await Promise.all([
    request("/api/project", { method: "PUT", body: { project: a, expectedRevision: 3 } }),
    request("/api/project", { method: "PUT", body: { project: b, expectedRevision: 3 } }),
  ]);
  assert.deepEqual(concurrent.map((response) => response.status).sort(), [200, 409]);
  assert.equal((await request("/api/project")).data.revision, 4);
  passed.push("atomic D1 compare-and-swap under simultaneous writes");

  console.log(JSON.stringify({ status: "passed", environment: "isolated Miniflare + temporary D1; fixture identities only", checks: passed }, null, 2));
} finally {
  await mf.dispose();
}
