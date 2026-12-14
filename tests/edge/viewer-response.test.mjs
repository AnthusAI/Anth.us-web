import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, dirname } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { loadEdgeFunction, viewerResponseSource } from "./load-edge-function.mjs";

const REPOSITORY = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const handler = loadEdgeFunction("viewer-response.js");

function respond(statusCode, headers, accept) {
  const normalized = {};
  for (const [name, value] of Object.entries(headers)) normalized[name] = { value };
  const request = { headers: accept === undefined ? {} : { accept: { value: accept } } };
  return handler({ request, response: { statusCode, headers: normalized } });
}

test("the deployed viewer-response function is the standard Papyrus one, byte for byte, with no second copy", () => {
  const out = mkdtempSync(join(tmpdir(), "edge-"));
  const rendered = join(out, "template.yaml");
  execFileSync("python3", [join(REPOSITORY, "bin/render_edge_template.py"), rendered]);
  const template = readFileSync(rendered, "utf8");
  const indented = viewerResponseSource().replace(/\n$/, "").split("\n").map((line) => (line === "" ? line : `        ${line}`)).join("\n");
  assert.ok(template.includes(indented), "the rendered template carries markdown-content-type.js");
  assert.doesNotMatch(template, /previousContentType|HTML_CACHE_CONTROL/);
});

test("a browser is shown a Markdown twin as text, an agent gets Markdown", () => {
  const stored = { "content-type": "text/markdown; charset=utf-8", "cache-control": "public, max-age=0, s-maxage=3600" };
  assert.equal(respond(200, stored, "text/html,application/xhtml+xml,*/*;q=0.8").headers["content-type"].value, "text/plain; charset=utf-8");
  assert.equal(respond(200, stored, "text/markdown").headers["content-type"].value, "text/markdown; charset=utf-8");
  assert.equal(respond(200, stored).headers["content-type"].value, "text/markdown; charset=utf-8");
});

test("every other response keeps the type and cache-control the projection stored", () => {
  const html = respond(200, { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=0, s-maxage=3600" }, "text/html");
  assert.equal(html.headers["content-type"].value, "text/html; charset=utf-8");
  assert.equal(html.headers["cache-control"].value, "public, max-age=0, s-maxage=3600");
  assert.equal(respond(200, { "content-type": "application/xml" }).headers["content-type"].value, "application/xml");
});
